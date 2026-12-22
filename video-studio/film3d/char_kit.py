"""film3d/char_kit.py - film-style characters for Blender (bpy) built on Blender Studio's CC0 "stylized body".
build_char(spec) -> Char with armature, face shape keys (visemes + emotions), film eyes, strand hair, clothes.
All sculpting happens in the SOURCE space of the base mesh, then `prop()` turns it into the character's proportions."""
import bpy, math, glob, os, random
import numpy as np
from mathutils import Vector, Matrix, Quaternion
from mathutils.kdtree import KDTree
from mathutils.bvhtree import BVHTree

WORK = os.environ.get('FILM3D_WORK', '/home/user/v1work')
EYE = np.array([0.047, -0.080, 1.463]); EYE_R = 0.0375

def ss(a, b, x):
    t = np.clip((x - a) / (b - a + 1e-12), 0, 1); return t * t * (3 - 2 * t)
def bump(x, c, w): return np.exp(-((x - c) / w) ** 2)
def lin(h):
    h = h.lstrip('#'); c = [int(h[i:i+2], 16) / 255 for i in (0, 2, 4)]
    return tuple(((v + .055) / 1.055) ** 2.4 if v > .04045 else v / 12.92 for v in c) + (1.0,)

# ---------------------------------------------------------------- materials
def mat(name, color=(.5, .5, .5, 1), rough=.6, tex=None, scale=1., bump_=0., sheen=0., tint=None, spec=.5, coord='rest', nor=.6, wrinkle=0.):
    """Principled material. tex = a polyhaven folder in ph/ -> box mapped on `rest` (skinned) or Object coords."""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; L = nt.links
    p = N['Principled BSDF']; p.inputs['Base Color'].default_value = color; p.inputs['Roughness'].default_value = rough
    p.inputs['Specular IOR Level'].default_value = spec
    if sheen: p.inputs['Sheen Weight'].default_value = sheen; p.inputs['Sheen Roughness'].default_value = .4; p.inputs['Sheen Tint'].default_value = color
    if coord == 'rest': c = N.new('ShaderNodeAttribute'); c.attribute_name = 'rest'; vec = c.outputs['Vector']
    else: c = N.new('ShaderNodeTexCoord'); vec = c.outputs[coord]
    normal = None
    if tex:
        mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (scale,) * 3; L.new(vec, mp.inputs[0])
        def img(f, cs):
            i = N.new('ShaderNodeTexImage'); i.image = bpy.data.images.load(f'{WORK}/ph/{tex}/{f}.jpg', check_existing=True); i.image.colorspace_settings.name = cs
            i.projection = 'BOX'; i.projection_blend = .25; L.new(mp.outputs[0], i.inputs[0]); return i
        d = img('diff', 'sRGB')
        if tint:   # recolour: keep only the weave brightness
            bw = N.new('ShaderNodeRGBToBW'); L.new(d.outputs[0], bw.inputs[0])
            r = N.new('ShaderNodeMapRange'); r.inputs[1].default_value = tint.get('lo', .1); r.inputs[2].default_value = tint.get('hi', .8); r.inputs[3].default_value = tint.get('a', .6); r.inputs[4].default_value = tint.get('b', 1.2); L.new(bw.outputs[0], r.inputs[0])
            mx = N.new('ShaderNodeVectorMath'); mx.operation = 'SCALE'; mx.inputs[0].default_value = color[:3]; L.new(r.outputs[0], mx.inputs['Scale']); L.new(mx.outputs[0], p.inputs['Base Color'])
        else: L.new(d.outputs[0], p.inputs['Base Color'])
        n = img('nor', 'Non-Color'); nm = N.new('ShaderNodeNormalMap'); nm.inputs[0].default_value = nor; L.new(n.outputs[0], nm.inputs[1]); normal = nm.outputs[0]
        if os.path.exists(f'{WORK}/ph/{tex}/rough.jpg') and not tint: L.new(img('rough', 'Non-Color').outputs[0], p.inputs['Roughness'])
    if wrinkle:
        mp2 = N.new('ShaderNodeMapping'); mp2.inputs['Scale'].default_value = (1., 1., .62); mp2.inputs['Rotation'].default_value = (.3, .5, 0); L.new(vec, mp2.inputs[0])
        nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 13; nz.inputs['Detail'].default_value = 3; nz.inputs['Distortion'].default_value = 1.4; L.new(mp2.outputs[0], nz.inputs[0])
        b = N.new('ShaderNodeBump'); b.inputs['Strength'].default_value = .9; b.inputs['Distance'].default_value = wrinkle; L.new(nz.outputs[0], b.inputs['Height'])
        if normal: L.new(normal, b.inputs['Normal'])
        normal = b.outputs[0]
    if normal: L.new(normal, p.inputs['Normal'])
    return m

def skin_mat(name, base, lip, blush, freckle=0., sss=.12, hair=(.03, .015, .01, 1)):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; L = nt.links; p = N['Principled BSDF']
    a = N.new('ShaderNodeAttribute'); a.attribute_name = 'mask'; sep = N.new('ShaderNodeSeparateColor'); L.new(a.outputs['Color'], sep.inputs[0])
    r = N.new('ShaderNodeAttribute'); r.attribute_name = 'rest'
    def mix(fac, A, B):
        x = N.new('ShaderNodeMix'); x.data_type = 'RGBA'
        if hasattr(fac, 'links'): L.new(fac, x.inputs[0])
        else: x.inputs[0].default_value = fac
        for s, v in ((6, A), (7, B)):
            if hasattr(v, 'links'): L.new(v, x.inputs[s])
            else: x.inputs[s].default_value = v
        return x.outputs[2]
    def math_(op, A, B):
        x = N.new('ShaderNodeMath'); x.operation = op
        for s, v in ((0, A), (1, B)):
            if hasattr(v, 'links'): L.new(v, x.inputs[s])
            else: x.inputs[s].default_value = v
        return x.outputs[0]
    nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 38; nz.inputs['Detail'].default_value = 4; L.new(r.outputs['Vector'], nz.inputs[0])
    dark = tuple(c * k for c, k in zip(base[:3], (.90, .80, .76))) + (1,)
    col = mix(math_('MULTIPLY', nz.outputs[0], .75), base, dark)
    col = mix(sep.outputs[0], col, blush)
    if freckle:
        for sc, th in ((190, .27), (300, .24)):
            v = N.new('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value = sc; v.inputs['Randomness'].default_value = 1; L.new(r.outputs['Vector'], v.inputs[0])
            rnd = N.new('ShaderNodeSeparateColor'); L.new(v.outputs['Color'], rnd.inputs[0])
            size = math_('MULTIPLY', rnd.outputs[0], th * 2)       # freckles of different size, some missing
            f = N.new('ShaderNodeMapRange'); f.interpolation_type = 'SMOOTHSTEP'; L.new(v.outputs['Distance'], f.inputs[0]); L.new(size, f.inputs[2]); f.inputs[1].default_value = 0; f.inputs[3].default_value = 1; f.inputs[4].default_value = 0
            col = mix(math_('MULTIPLY', math_('MULTIPLY', f.outputs[0], sep.outputs[2]), freckle), col, tuple(c * k for c, k in zip(base[:3], (.55, .34, .22))) + (1,))
    col = mix(sep.outputs[1], col, lip)
    a2 = N.new('ShaderNodeAttribute'); a2.attribute_name = 'mask2'; s2 = N.new('ShaderNodeSeparateColor'); L.new(a2.outputs['Color'], s2.inputs[0])
    col = mix(s2.outputs[0], col, (.035, .015, .01, 1)); col = mix(math_('MULTIPLY', s2.outputs[1], .85), col, hair)
    L.new(col, p.inputs['Base Color'])
    rg = N.new('ShaderNodeMapRange'); L.new(sep.outputs[1], rg.inputs[0]); rg.inputs[3].default_value = .50; rg.inputs[4].default_value = .33; L.new(rg.outputs[0], p.inputs['Roughness'])
    p.inputs['Subsurface Weight'].default_value = sss; p.inputs['Subsurface Radius'].default_value = (1, .35, .2); p.inputs['Subsurface Scale'].default_value = .012; p.inputs['Specular IOR Level'].default_value = .42
    pn = N.new('ShaderNodeTexNoise'); pn.inputs['Scale'].default_value = 700; pn.inputs['Detail'].default_value = 2; L.new(r.outputs['Vector'], pn.inputs[0])
    b = N.new('ShaderNodeBump'); b.inputs['Strength'].default_value = .10; b.inputs['Distance'].default_value = .0006; L.new(pn.outputs[0], b.inputs['Height']); L.new(b.outputs[0], p.inputs['Normal'])
    return m

def hair_mat(name, color, rough=.38):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; L = nt.links; N.clear()
    h = N.new('ShaderNodeBsdfHairPrincipled'); h.parametrization = 'COLOR'; h.inputs['Color'].default_value = color; h.inputs['Roughness'].default_value = rough; h.inputs['Radial Roughness'].default_value = .5
    [setattr(i, 'default_value', .3) for i in h.inputs if i.name.startswith('Random ')]
    i = N.new('ShaderNodeHairInfo'); L.new(i.outputs['Random'], h.inputs['Random'])
    o = N.new('ShaderNodeOutputMaterial'); L.new(h.outputs[0], o.inputs[0]); return m

def eye_mats(name, iris, ri):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; L = nt.links; p = N['Principled BSDF']
    tc = N.new('ShaderNodeAttribute'); tc.attribute_name = 'rest'; sx = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Vector'], sx.inputs[0])
    cb = N.new('ShaderNodeCombineXYZ'); L.new(sx.outputs[0], cb.inputs[0]); L.new(sx.outputs[2], cb.inputs[1])
    ln = N.new('ShaderNodeVectorMath'); ln.operation = 'LENGTH'; L.new(cb.outputs[0], ln.inputs[0])
    nrm = N.new('ShaderNodeVectorMath'); nrm.operation = 'NORMALIZE'; L.new(cb.outputs[0], nrm.inputs[0])
    nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 9; nz.inputs['Detail'].default_value = 4; L.new(nrm.outputs[0], nz.inputs[0])   # radial fibres
    add = N.new('ShaderNodeMath'); add.operation = 'MULTIPLY_ADD'; L.new(nz.outputs[0], add.inputs[0]); add.inputs[1].default_value = .10; L.new(ln.outputs['Value'], add.inputs[2])
    dv = N.new('ShaderNodeMath'); dv.operation = 'DIVIDE'; L.new(ln.outputs['Value'], dv.inputs[0]); dv.inputs[1].default_value = ri
    r = N.new('ShaderNodeValToRGB'); e = r.color_ramp.elements
    d = tuple(c * .18 for c in iris[:3]) + (1,); li = tuple(min(1, c * 1.9 + .03) for c in iris[:3]) + (1,); w = (.80, .775, .75, 1)
    e[0].position = .35; e[0].color = (.002, .002, .003, 1); e[1].position = .40; e[1].color = d
    for ps, c in ((.62, li), (.80, iris), (.93, d), (1.0 - 1e-3, (.10, .08, .08, 1))): x = e.new(ps); x.color = c
    # fibre jitter only inside the iris
    j = N.new('ShaderNodeMath'); j.operation = 'MULTIPLY_ADD'; sb = N.new('ShaderNodeMath'); sb.operation = 'SUBTRACT'; L.new(nz.outputs[0], sb.inputs[0]); sb.inputs[1].default_value = .5
    L.new(sb.outputs[0], j.inputs[0]); j.inputs[1].default_value = .22; L.new(dv.outputs[0], j.inputs[2])
    mm = N.new('ShaderNodeMix'); mm.data_type = 'FLOAT'; k = N.new('ShaderNodeMapRange'); L.new(dv.outputs[0], k.inputs[0]); k.inputs[1].default_value = .45; k.inputs[2].default_value = .62
    k2 = N.new('ShaderNodeMapRange'); L.new(dv.outputs[0], k2.inputs[0]); k2.inputs[1].default_value = .95; k2.inputs[2].default_value = .80
    km = N.new('ShaderNodeMath'); km.operation = 'MULTIPLY'; L.new(k.outputs[0], km.inputs[0]); L.new(k2.outputs[0], km.inputs[1])
    L.new(km.outputs[0], mm.inputs[0]); L.new(dv.outputs[0], mm.inputs[2]); L.new(j.outputs[0], mm.inputs[3]); L.new(mm.outputs[0], r.inputs[0])
    sc = N.new('ShaderNodeMix'); sc.data_type = 'RGBA'; kk = N.new('ShaderNodeMapRange'); L.new(dv.outputs[0], kk.inputs[0]); kk.inputs[1].default_value = .97; kk.inputs[2].default_value = 1.06
    L.new(kk.outputs[0], sc.inputs[0]); L.new(r.outputs[0], sc.inputs[6])
    red = N.new('ShaderNodeMix'); red.data_type = 'RGBA'; kr = N.new('ShaderNodeMapRange'); L.new(dv.outputs[0], kr.inputs[0]); kr.inputs[1].default_value = 1.5; kr.inputs[2].default_value = 2.2; kr.inputs[4].default_value = .5
    L.new(kr.outputs[0], red.inputs[0]); red.inputs[6].default_value = w; red.inputs[7].default_value = (.70, .42, .38, 1); L.new(red.outputs[2], sc.inputs[7])
    L.new(sc.outputs[2], p.inputs['Base Color']); p.inputs['Roughness'].default_value = .5; p.inputs['Subsurface Weight'].default_value = .0; p.inputs['Specular IOR Level'].default_value = .2
    c = bpy.data.materials.new(name + '_cornea'); c.use_nodes = True; nt = c.node_tree; N = nt.nodes; N.clear()
    g = N.new('ShaderNodeBsdfAnisotropic'); g.inputs['Roughness'].default_value = .06; t = N.new('ShaderNodeBsdfTransparent'); f = N.new('ShaderNodeFresnel'); f.inputs[0].default_value = 1.42
    x = N.new('ShaderNodeMixShader'); o = N.new('ShaderNodeOutputMaterial'); l = nt.links.new
    l(f.outputs[0], x.inputs[0]); l(t.outputs[0], x.inputs[1]); l(g.outputs[0], x.inputs[2]); l(x.outputs[0], o.inputs[0])
    return m, c

# ---------------------------------------------------------------- mesh helpers
def new_mesh(name, co, faces, material=None, rest=None, smooth=True):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(c) for c in co], [], [tuple(int(i) for i in f) for f in faces]); me.update()
    if smooth: me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    if rest is not None:
        a = me.attributes.new('rest', 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set('vector', np.asarray(rest, dtype=np.float32).ravel())
    if material: me.materials.append(material)
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o

def laplace(co, edges, it, lam=.5, w=None):
    n = len(co); deg = np.zeros(n); np.add.at(deg, edges[:, 0], 1); np.add.at(deg, edges[:, 1], 1); deg = np.maximum(deg, 1)[:, None]
    co = co.copy(); w = 1. if w is None else w[:, None]
    for _ in range(it):
        s = np.zeros_like(co); np.add.at(s, edges[:, 0], co[edges[:, 1]]); np.add.at(s, edges[:, 1], co[edges[:, 0]])
        co += lam * w * (s / deg - co)
    return co

def edges_of(faces):
    e = set()
    for f in faces:
        for i in range(len(f)): a, b = int(f[i]), int(f[(i + 1) % len(f)]); e.add((min(a, b), max(a, b)))
    return np.array(sorted(e))
def boundary_loops(faces):
    d = {}
    for f in faces:
        for i in range(len(f)): d[(int(f[i]), int(f[(i + 1) % len(f)]))] = 1
    nx = {a: b for (a, b) in d if (b, a) not in d}; loops = []
    while nx:
        s = next(iter(nx)); l = [s]; c = nx.pop(s)
        while c != s and c in nx: l.append(c); c = nx.pop(c)
        loops.append(l)
    return loops
def normals(co, faces):
    n = np.zeros_like(co)
    for f in faces:
        a, b, c = co[f[0]], co[f[1]], co[f[2]]; k = np.cross(b - a, c - a)
        for i in f: n[i] += k
    return n / np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]
def tube(path, r, seg=10, closed=False, flat=1., up=(0, 0, 1)):
    P = np.asarray(path, float); n = len(P); r = np.broadcast_to(np.asarray(r, float), (n,)); V = []; F = []
    for i in range(n):
        a = P[(i + 1) % n] if (closed or i < n - 1) else P[i]; b = P[i - 1] if (closed or i > 0) else P[i]
        t = a - b; t = t / (np.linalg.norm(t) + 1e-12); u = np.asarray(up[i] if np.ndim(up) == 2 else up, float); s = np.cross(t, u); s /= np.linalg.norm(s) + 1e-12; q = np.cross(s, t)
        for k in range(seg): w = 2 * math.pi * k / seg; V.append(P[i] + r[i] * (math.cos(w) * s * flat + math.sin(w) * q))
    m = n if closed else n - 1
    for i in range(m):
        for k in range(seg): a = i * seg + k; b = i * seg + (k + 1) % seg; c = ((i + 1) % n) * seg + (k + 1) % seg; d = ((i + 1) % n) * seg + k; F.append((a, b, c, d))
    if not closed: F.append(tuple(range(seg))[::-1]); F.append(tuple((n - 1) * seg + k for k in range(seg)))
    return np.array(V), F

# ---------------------------------------------------------------- the base mesh
class Base: pass
def load_base():
    F = glob.glob(f'{WORK}/base/*/human_base_meshes_bundle.blend')[0]
    with bpy.data.libraries.load(F) as (a, b): b.objects = ['GEO-body_female_stylized', 'Jaw - Stylized ']
    o, j = b.objects; B = Base(); me = o.data
    B.co = np.array([v.co for v in me.vertices]); B.faces = [tuple(p.vertices) for p in me.polygons]
    B.fs = np.array([d.value for d in me.attributes['.sculpt_face_set'].data]); B.edges = edges_of(B.faces)
    B.vfs = [set() for _ in B.co]
    for f, s in zip(B.faces, B.fs):
        for i in f: B.vfs[i].add(int(s))
    jm = j.data; B.jco = np.array([v.co for v in jm.vertices]); B.jf = [tuple(p.vertices) for p in jm.polygons]
    bpy.data.objects.remove(o); bpy.data.objects.remove(j); return B
def infs(B, *s): s = set(s); return np.array([bool(v & s) for v in B.vfs])

HEADFS = (27, 28, 29, 37, 44, 45, 46, 47, 48)

def face_shapes(B, co, eye, eye_r):
    """dict name -> (n,3) deltas in source space. co = the sculpted source coordinates."""
    n = len(co); x, y, z = co.T; ax = np.abs(x); sg = np.sign(x) + (x == 0); D = {}
    zero = lambda: np.zeros((n, 3))
    lowlip = infs(B, 48) & ~infs(B, 47); jawf = infs(B, 46); head = infs(B, *HEADFS); inner = infs(B, 47, 48) & (y > -.105)
    up = infs(B, 47) & ~infs(B, 48)
    corner = infs(B, 47) & infs(B, 48)
    ml = co[corner & (y < -.09)]; mz = float(ml[:, 2].mean()) if len(ml) else 1.383
    # --- jaw
    w = np.zeros(n); w[lowlip] = 1; chin = ss(mz + .012, mz - .020, z) * ss(-.0, -.07, y) * ss(1.30, 1.335, z); w = np.maximum(w, chin * head * ~up)
    w[infs(B, 47)] = 0; w[corner] = .45
    e = B.edges; free = (~infs(B, 47) & ~lowlip & ~corner)
    for _ in range(14):
        s = np.zeros(n); d = np.zeros(n); np.add.at(s, e[:, 0], w[e[:, 1]]); np.add.at(s, e[:, 1], w[e[:, 0]]); np.add.at(d, e[:, 0], 1); np.add.at(d, e[:, 1], 1)
        w = np.where(free, .5 * w + .5 * s / np.maximum(d, 1), w)
    a = math.radians(17); py, pz = -.005, 1.425; d = zero(); dy, dz = y - py, z - pz
    d[:, 1] = (dy * math.cos(a) - dz * -math.sin(a) * -1 - dy); d[:, 1] = dy * math.cos(a) - dz * math.sin(a) - dy; d[:, 2] = dy * math.sin(a) + dz * math.cos(a) - dz
    D['jaw'] = d * w[:, None]; D['_jaww'] = w; D['_mz'] = mz
    mouth = bump(z, mz, .020) * ss(-.055, -.10, y) * head; cx = .041
    cor = np.exp(-(((ax - cx) / .017) ** 2 + ((z - mz) / .015) ** 2)) * ss(-.05, -.09, y) * head
    cheek = np.exp(-(((ax - .062) / .024) ** 2 + ((z - (mz + .034)) / .020) ** 2)) * ss(-.03, -.08, y) * head
    d = zero(); d[:, 0] = sg * (.0105 * cor + .005 * cheek); d[:, 2] = .0150 * cor + .0085 * cheek; d[:, 1] = .009 * cor - .005 * cheek; D['smile'] = d
    d = zero(); d[:, 0] = sg * .002 * cor; d[:, 2] = -.0085 * cor + .0018 * bump(ax, 0, .02) * mouth * lowlip; D['frown'] = d
    d = zero(); d[:, 0] = -x * .42 * mouth * ss(.062, .03, ax); d[:, 1] = -.009 * mouth * ss(.045, .0, ax); D['oo'] = d
    d = zero(); d[:, 0] = sg * .007 * cor; d[:, 1] = .004 * cor; D['ee'] = d
    d = zero(); lw = np.exp(-((z - mz) / .010) ** 2) * ss(.05, .03, ax) * ss(-.09, -.115, y); d[:, 1] = .004 * lw; d[:, 2] = -(z - mz) * .35 * lw; D['press'] = d
    d = zero(); uw = up * ss(.045, .01, ax) * ss(-.10, -.12, y); d[:, 2] = .005 * uw; D['lipup'] = d
    # --- brows
    bz = eye[2] + .040; br = bump(z, bz, .020) * ss(-.03, -.09, y) * head * (z > eye[2] + .012)
    inn = ss(.055, .018, ax); out = ss(.035, .07, ax)
    d = zero(); d[:, 2] = .012 * br * inn; d[:, 0] = -sg * .002 * br * inn; D['browInUp'] = d
    d = zero(); d[:, 2] = .010 * br * out; D['browOutUp'] = d
    d = zero(); d[:, 2] = -.010 * br * inn - .004 * br * out; d[:, 0] = -sg * .0045 * br * inn; d[:, 1] = -.002 * br * inn; D['browDown'] = d
    # --- lids: rotate around the eyeball
    lid = infs(B, 28, 37, 27); ex = np.where(x > 0, eye[0], -eye[0]); rx = x - ex; ry = y - eye[1]; rz = z - eye[2]
    th = np.arctan2(rz, -ry); rad = np.hypot(ry, rz)
    rim = infs(B, 28)
    def rimcurve(top):
        sel = rim & (x > 0) & ((rz > .0) if top else (rz < .0)); xs = rx[sel]; ts = th[sel]; b = np.linspace(-.034, .034, 13); o = []
        for q in b:
            k = np.abs(xs - q) < .005; o.append((ts[k].min() if top else ts[k].max()) if k.any() else np.nan)
        o = np.array(o); g = ~np.isnan(o); return lambda v: np.interp(v, b[g], o[g])
    tu, tl = rimcurve(True), rimcurve(False); mir = np.where(x > 0, rx, -rx); U = tu(mir); Lw = tl(mir); inx = ss(.050, .041, np.abs(rx)) * ss(eye[2] + .034, eye[2] + .024, z) * (lid | (bump(z, eye[2], .05) > .3)) * ss(-.02, -.06, y) * head
    def lidmove(amt_u, amt_l):
        d = zero(); gap = np.maximum(U - Lw, 0)
        wu = ss(1.0, 0., (th - U) / .75) * (th > (U + Lw) / 2); wl = ss(1.0, 0, (Lw - th) / .6) * (th <= (U + Lw) / 2)
        nt = th - amt_u * gap * wu * inx + amt_l * gap * wl * inx
        lift = np.maximum(rad, np.sqrt(np.maximum((eye_r + .0022) ** 2 - rx ** 2, 0))); r2 = rad + (lift - rad) * np.clip(np.abs(nt - th) * 6, 0, 1)
        d[:, 1] = -np.cos(nt) * r2 - ry; d[:, 2] = np.sin(nt) * r2 - rz; d[~(lid | (inx > 0))] = 0; return d
    D['blink'] = lidmove(.86, .16); D['wide'] = lidmove(-.20, -.10); D['squint'] = lidmove(.22, .30)
    # --- nose sneer / breath
    d = zero(); nn = infs(B, 45); d[:, 0] = x * .14 * nn * ss(1.43, 1.405, z); D['nostril'] = d
    return D

# ---------------------------------------------------------------- build
class Char:
    def set_face(s, **kv):
        for o in s.keyed:
            kb = o.data.shape_keys.key_blocks
            for k in kb[1:]: k.value = kv.get(k.name, 0.)
        s.face = kv
    def look(s, target):
        """aim both eyes at a world point (call after the pose is final)"""
        bpy.context.view_layer.update(); T = Vector(target)
        for e in s.eyes:
            base = s.arm.matrix_world @ s.arm.pose.bones['head'].matrix @ Matrix.Translation((0, s.arm.pose.bones['head'].length, 0)) @ e.matrix_parent_inverse
            loc = base.inverted() @ T - e.location; d = loc.normalized()
            yaw = math.atan2(d.x, -d.y); pitch = math.asin(max(-1, min(1, d.z)))
            yaw = max(-.44, min(.44, yaw)); pitch = max(-.45, min(.45, pitch)); e.rotation_euler = (-pitch, 0, yaw)
    def rot(s, bone, x=0, y=0, z=0):
        """degrees, in WORLD-parallel axes of the armature rest pose (x nod, y roll, z turn)"""
        pb = s.arm.pose.bones[bone]; R = pb.bone.matrix_local.to_3x3(); q = (Matrix.Rotation(math.radians(z), 3, 'Z') @ Matrix.Rotation(math.radians(y), 3, 'Y') @ Matrix.Rotation(math.radians(x), 3, 'X'))
        pb.rotation_mode = 'QUATERNION'; pb.rotation_quaternion = (R.inverted() @ q @ R).to_quaternion()
    def curl(s, side, amt=25, thumb=15, spread=0, fingers=(1, 1, 1, 1)):
        for f in range(4):
            for k in range(3): 
                pb = s.arm.pose.bones.get(f'f{f}{k}.{side}')
                if pb: pb.rotation_mode = 'XYZ'; pb.rotation_euler = (math.radians(-amt * fingers[f] * (1 if k else .8)) * s.curl_sign, 0, 0)
        for k in range(3):
            pb = s.arm.pose.bones.get(f'thumb{k}.{side}')
            if pb: pb.rotation_mode = 'XYZ'; pb.rotation_euler = (math.radians(-thumb) * s.curl_sign, 0, 0)
    def hand(s, side, fdir, palm, w=1.):
        """point the fingers along fdir with the palm facing `palm` (world vectors). Call after the IK targets are set; w = blend from the resting hand"""
        bpy.context.view_layer.update(); pb = s.arm.pose.bones[f'hand.{side}']; db = s.arm.data.bones; h = lambda n: db[n].head_local; f0 = (db[f'hand.{side}'].tail_local - h(f'hand.{side}')).normalized(); k = h(f'f30.{side}') - h(f'f00.{side}'); n0 = f0.cross(k).normalized() * (1 if side == 'R' else -1)
        fr = lambda a, b: Matrix((a, b, a.cross(b))).transposed(); W = s.arm.matrix_world.to_3x3().normalized().inverted(); f1 = (W @ Vector(fdir)).normalized(); n1 = W @ Vector(palm); n1 = (n1 - f1 * n1.dot(f1)).normalized()
        R = fr(f1, n1) @ fr(f0, n0).inverted() @ pb.bone.matrix_local.to_3x3(); cur = pb.matrix.copy(); pb.rotation_mode = 'QUATERNION'; q = cur.to_quaternion().slerp(R.to_quaternion(), w); pb.matrix = Matrix.LocRotScale(cur.to_translation(), q, cur.to_scale()); bpy.context.view_layer.update()
    def tip(s, side, ikobj, point, fdir, palm, finger=0, w=1.):
        """move the IK target until the finger tip touches `point`"""
        base = ikobj.location.copy(); P = Vector(point)
        for _ in range(3): s.hand(side, fdir, palm); ikobj.location += P - s.arm.matrix_world @ s.arm.pose.bones[f'f{finger}2.{side}'].tail
        ikobj.location = base.lerp(ikobj.location, w); s.hand(side, fdir, palm, w)
    def ik(s, bone, target, pole=None, chain=2, roll=None):
        pb = s.arm.pose.bones[bone]; e = bpy.data.objects.new(f'{s.name}_ik_{bone}', None); bpy.context.scene.collection.objects.link(e); e.location = target
        c = pb.constraints.new('IK'); c.target = e; c.chain_count = chain
        if pole is not None:
            p = bpy.data.objects.new(f'{s.name}_pole_{bone}', None); bpy.context.scene.collection.objects.link(p); p.location = pole; c.pole_target = p; c.pole_angle = math.radians(-90)
        return e

def build_char(name, spec):
    B = load_base(); C = Char(); C.name = name; C.B = B; co = B.co.copy(); eye = EYE.copy(); eye_r = EYE_R
    # ---- 1. sculpt in source space
    head = infs(B, *HEADFS)
    if spec.get('flat_chest'):
        t = infs(B, 259); w = t * ss(1.0, 1.04, co[:, 2]) * ss(1.27, 1.23, co[:, 2]) * ss(.115, .08, np.abs(co[:, 0])); co = laplace(co, B.edges, 90, .5, w)
    sc = spec.get('sculpt'); 
    if sc: co, eye, eye_r = sc(B, co, eye, eye_r, head)
    D = face_shapes(B, co, eye, eye_r); jw = D.pop('_jaww'); mz = D.pop('_mz'); C.mz = mz
    P = spec['prop']; new = P(co); G = lambda p: P(np.asarray(p, float).reshape(-1, 3))
    hs = float((G([[0, 0, 1.5]]) - G([[0, 0, 1.49]]))[0, 2] / .01); C.hs = hs
    keys = {k: P(co + d) - new for k, d in D.items()}
    # ---- 2. skin mesh
    x, y, z = co.T; ax = np.abs(x)
    lips = (np.exp(-(((z - mz) / .0095) ** 2 + (ax / .034) ** 4)) * ss(-.10, -.122, y) * infs(B, 46, 47, 48, 44)); lips = np.maximum(lips, infs(B, 47, 48) * (y > -.12) * .8 * (ax < .04))
    blush = .55 * np.exp(-(((ax - .064) / .024) ** 2 + ((z - 1.418) / .020) ** 2)) * (y < -.03) + .45 * np.exp(-((np.linalg.norm(co - np.array([0, -.160, 1.417]), axis=1)) / .020) ** 2) + .5 * infs(B, 29) * ss(.10, .13, ax) + .25 * infs(B, 28)
    freck = np.exp(-((z - 1.430) / .020) ** 2 - (ax / .072) ** 4) * (y < -.05) * head
    mask = np.stack([np.clip(blush * spec.get('blush', 1), 0, 1), np.clip(lips * spec.get('lips', .8), 0, 1), np.clip(freck, 0, 1), np.ones(len(co))], 1)
    # hide the body under the clothes: drop faces that are well covered
    cov = spec.get('covered'); keep = [f for f in B.faces if not (cov and all(cov(co[i], B.vfs[i]) for i in f))]
    used = np.unique(np.concatenate([np.array(f) for f in keep])); remap = -np.ones(len(co), int); remap[used] = np.arange(len(used))
    body = new_mesh(name + '_skin', new[used], [[remap[i] for i in f] for f in keep], spec['skin'], co[used])
    a = body.data.color_attributes.new('mask', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', mask[used].astype(np.float32).ravel())
    m2 = np.zeros((len(co), 4)); m2[:, 3] = 1; m2[:, 0] = infs(B, 28) * (z > eye[2] - .002) * spec.get('liner', .8)
    if spec.get('scalp'): m2[:, 1] = infs(B, 44) * spec['scalp'](co)
    a = body.data.color_attributes.new('mask2', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', m2[used].astype(np.float32).ravel())
    C.keyed = []
    def addkeys(o, deltas):
        o.shape_key_add(name='Basis'); base = np.array([v.co for v in o.data.vertices])
        for k, d in deltas.items():
            s = o.shape_key_add(name=k); s.slider_max = 1.5; s.slider_min = -1; s.data.foreach_set('co', (base + d).astype(np.float32).ravel())
        C.keyed.append(o)
    addkeys(body, {k: v[used] for k, v in keys.items()}); C.body = body
    # ---- 3. armature
    def ring(a, b, right=True):
        s = infs(B, a) & infs(B, b) & (B.co[:, 0] > 0); return co[s].mean(0)
    adj = {}
    for vs in B.vfs:
        for q in vs: adj.setdefault(q, set()).update(vs - {q})
    sh = np.array([.128, .012, 1.222]); el = ring(262, 263); wr = ring(262, 359) if 359 in adj[262] else ring(262, 273)
    hipj = np.array([.078, .0, .83]); kn = ring(256, 257); an = ring(257, 288)
    J = dict(hips=((0, .0, .86), (0, .0, .98)), spine=((0, .0, .98), (0, .005, 1.09)), chest=((0, .005, 1.09), (0, .02, 1.255)), neck=((0, .012, 1.265), (0, -.005, 1.355)), head=((0, -.005, 1.355), (0, -.005, 1.60)))
    par = dict(hips=None, spine='hips', chest='spine', neck='chest', head='neck')
    fingers = []
    palm = {273, 359}; seen = set(palm); segs = [s for s in range(272, 287) if s in adj and s not in palm]
    roots = [s for s in segs if adj[273] & {s}]
    for r in roots:
        ch = [r]; cur = r
        while True:
            nx = [s for s in adj[cur] if s in segs and s not in ch and s not in roots]
            if not nx: break
            cur = nx[0]; ch.append(cur)
        fingers.append(ch)
    cen = lambda s: co[infs(B, s) & (B.co[:, 0] > 0)].mean(0)
    fingers.sort(key=lambda c: cen(c[0])[1]); th = [c for c in fingers if len(c) and cen(c[0])[2] == max(cen(q[0])[2] for q in fingers)][0]; fing = [c for c in fingers if c is not th]
    L = {}
    L['shoulder'] = ((.03, .012, 1.235), tuple(sh)); L['upper'] = (tuple(sh), tuple(el)); L['fore'] = (tuple(el), tuple(wr)); knuck = np.mean([cen(c[0]) for c in fing], 0); L['hand'] = (tuple(wr), tuple(wr * .25 + knuck * .75))
    for i, c in enumerate(fing + [th]):
        prev = 273; pts = [co[infs(B, prev if k == 0 else c[k - 1]) & infs(B, c[k]) & (B.co[:, 0] > 0)].mean(0) for k in range(len(c))]; tip = co[infs(B, c[-1]) & (B.co[:, 0] > 0)]; d0 = pts[-1]; tip = tip[np.argmax(np.linalg.norm(tip - d0, axis=1))]; pts.append(tip)
        for k in range(len(c)): L[(f'f{i}{k}' if i < 4 else f'thumb{k}')] = (tuple(pts[k]), tuple(pts[k + 1]))
    L['thigh'] = (tuple(hipj), tuple(kn)); L['shin'] = (tuple(kn), tuple(an)); L['foot'] = (tuple(an), (an[0] + .008, -.10, .018))
    lp = dict(shoulder='chest', upper='shoulder', fore='upper', hand='fore', thigh='hips', shin='thigh', foot='shin')
    ad = bpy.data.armatures.new(name + '_rig'); arm = bpy.data.objects.new(name, ad); bpy.context.scene.collection.objects.link(arm); C.arm = arm
    bpy.context.view_layer.objects.active = arm; bpy.ops.object.select_all(action='DESELECT'); arm.select_set(True); bpy.ops.object.mode_set(mode='EDIT')
    def mk(n, a, b, p):
        e = ad.edit_bones.new(n); e.head = G(a)[0]; e.tail = G(b)[0]
        if p: e.parent = ad.edit_bones[p]
        return e
    for n in ('hips', 'spine', 'chest', 'neck', 'head'): mk(n, *J[n], par[n])
    for sd, s in (('L', 1), ('R', -1)):
        for n, (a, b) in L.items():
            m = lambda p: (p[0] * s, p[1], p[2])
            p = lp.get(n) or ('hand' if n[-1] == '0' else n[:-1] + str(int(n[-1]) - 1)); e = mk(f'{n}.{sd}', m(a), m(b), f'{p}.{sd}' if p not in ('hips', 'chest') else p)
            if n[0] == 'f' and n[1].isdigit(): e.align_roll(Vector((-s, 0, 0)))      # bone X = finger hinge
            elif n.startswith('thumb'): e.align_roll(Vector((0, -1, 0)))
            elif n in ('upper', 'fore'): e.align_roll(Vector((0, -1, 0)))
            elif n in ('thigh', 'shin'): e.align_roll(Vector((0, -1, 0)))
    bpy.ops.object.mode_set(mode='OBJECT'); C.curl_sign = 1
    # ---- 4. weights on the FULL body, computed once, copied to everything
    full = new_mesh(name + '_w', new, B.faces); bpy.ops.object.select_all(action='DESELECT'); full.select_set(True); arm.select_set(True); bpy.context.view_layer.objects.active = arm; bpy.ops.object.parent_set(type='ARMATURE_AUTO')
    bn = [g.name for g in full.vertex_groups]; W = np.zeros((len(co), len(bn)))
    for i, v in enumerate(full.data.vertices):
        for g in v.groups: W[i, g.group] = g.weight
    hi = bn.index('head'); ni = bn.index('neck'); ci = bn.index('chest'); hz = ss(1.335, 1.372, z + .25 * np.maximum(0, -y - .02) + .0); isneck = infs(B, 6, 49) & ~head
    W[head] = 0; W[head, hi] = 1
    s = isneck; t = ss(1.345, 1.385, z[s]); b = ss(1.27, 1.31, z[s]); keepc = W[s].copy(); W[s] = keepc * (1 - b)[:, None]; W[s, hi] += t * b; W[s, ni] += (1 - t) * b
    # seam head/neck: smooth
    nb = laplace(W, B.edges, 6, .5, (ss(1.30, 1.335, z) * ss(1.375, 1.35, z) * (y > -.06)).astype(float)); W = np.maximum(nb, 0); W /= np.maximum(W.sum(1), 1e-9)[:, None]
    bpy.data.objects.remove(full); C.W = W; C.bn = bn
    kd = KDTree(len(co)); [kd.insert(c, i) for i, c in enumerate(co)]; kd.balance(); C.kd = kd
    def skin(o, w):
        for j, n in enumerate(bn):
            idx = np.where(w[:, j] > .002)[0]
            if len(idx):
                g = o.vertex_groups.new(name=n)
                for i in idx: g.add([int(i)], float(w[i, j]), 'REPLACE')
        o.parent = arm; m = o.modifiers.new('arm', 'ARMATURE'); m.object = arm; m.use_deform_preserve_volume = True
    def near_w(src, k=4):
        out = np.zeros((len(src), len(bn)))
        for i, c in enumerate(src):
            for (_, j, d) in kd.find_n(Vector(c), k): out[i] += W[j] / (d + 1e-4)
        return out / out.sum(1)[:, None]
    C.skin = skin; C.near_w = near_w; C.G = G; C.co = co; C.new = new; C.Bn = B
    skin(body, W[used]); sub = body.modifiers.new('sub', 'SUBSURF'); sub.levels = 0; sub.render_levels = 1
    # ---- 5. eyes
    C.eyes = []; hb = arm.data.bones['head']; ri = spec.get('iris_r', .0165); me_, mc = eye_mats(name + '_eye', spec['iris'], ri)
    def par_head(o): o.parent = arm; o.parent_type = 'BONE'; o.parent_bone = 'head'; o.matrix_parent_inverse = (arm.matrix_world @ hb.matrix_local @ Matrix.Translation((0, hb.length, 0))).inverted()
    C.par_head = par_head
    for sx in (1, -1):
        V = []; F = []; V2 = []; nr = 48; ns = 48
        for i in range(nr + 1):
            t = math.pi * (i / nr) ** 1.35; 
            for k in range(ns):
                w = 2 * math.pi * k / ns; rr = math.sin(t) * eye_r; yy = -math.cos(t) * eye_r
                q = rr / ri; dip = (.0055 * (1 - ss(.0, 1.0, q)) + .0012 * (1 - ss(.95, 1.02, q))) if yy < 0 else 0
                V.append((rr * math.cos(w), yy + dip, rr * math.sin(w))); bl = .0034 * (1 - ss(0, 1.25, q)) if yy < 0 else 0
                V2.append((rr * math.cos(w) * 1.006, yy * 1.006 - bl, rr * math.sin(w) * 1.006))
        for i in range(nr):
            for k in range(ns): a = i * ns + k; b_ = i * ns + (k + 1) % ns; F.append((a, a + ns, b_ + ns, b_))
        c = G([eye * np.array([sx, 1, 1])])[0]
        e = new_mesh(f'{name}_eye{sx}', np.array(V) * hs, F, me_, np.array(V)); e.location = c; par_head(e)
        k = new_mesh(f'{name}_cornea{sx}', np.array(V2) * hs, F, mc, np.array(V2)); k.parent = e; k.visible_shadow = False
        C.eyes.append(e)
    # ---- 6. teeth
    jc = B.jco; mid = .034; tm = mat(name + '_teeth', (.86, .82, .74, 1), .25); gm = mat(name + '_gum', (.42, .12, .11, 1), .4)
    tf = 0.80; pos = lambda c: np.stack([-c[:, 0] * tf, (-c[:, 1] + .051) * tf - .1235, (c[:, 2] - mid) * tf + mz + .003], 1)
    up_ = [f for f in B.jf if jc[list(f)][:, 2].mean() > mid]; lo_ = [f for f in B.jf if jc[list(f)][:, 2].mean() <= mid]
    for nm, ff, w in (('up', up_, 0.), ('lo', lo_, 1.)):
        u = np.unique(np.concatenate([np.array(f) for f in ff])); rm = {int(a): i for i, a in enumerate(u)}; c = pos(jc[u]); 
        if w: c[:, 2] -= .001
        o = new_mesh(f'{name}_teeth_{nm}', G(c), [[rm[i] for i in f] for f in ff], tm, c); o.data.materials.append(gm)
        for p_, f in zip(o.data.polygons, ff):
            zc = jc[list(f)][:, 2].mean(); p_.material_index = 1 if (zc > mid + .0135 or zc < mid - .0125) else 0
        a = math.radians(17) * .9; py, pz = -.005, 1.425; dy, dz = c[:, 1] - py, c[:, 2] - pz; d = np.stack([0 * dy, dy * math.cos(a) - dz * math.sin(a) - dy, dy * math.sin(a) + dz * math.cos(a) - dz], 1) * w
        addkeys(o, {'jaw': P(c + d) - G(c)}); par_head(o)
    # ---- 7. brows + lashes (bound to the skin so they follow every expression)
    rng = random.Random(7); hv = []; hf = []; hr = []; bind = []; lash0 = []
    tris = [(f[0], f[1], f[2]) for f in B.faces] + [(f[0], f[2], f[3]) for f in B.faces if len(f) == 4]; bvh = BVHTree.FromPolygons([tuple(c) for c in co], tris); C.bvh = bvh
    def spike(p, d, ln, r, bendv):
        i0 = len(hv); pts = [np.array(p) + np.array(d) * ln * t + np.array(bendv) * ln * t * t for t in (0, .35, .7, 1)]
        for q, t in zip(pts, (1, .9, .55, .08)):
            f = np.array(d); s = np.cross(f, (0, 1, .2)); s /= np.linalg.norm(s) + 1e-9; u = np.cross(s, f)
            for k in range(3): w = 2.094 * k; hv.append(q + r * t * (math.cos(w) * s + math.sin(w) * u)); bind.append(p)
        for a in range(3):
            for k in range(3): hf.append((i0 + a * 3 + k, i0 + a * 3 + (k + 1) % 3, i0 + a * 3 + 3 + (k + 1) % 3, i0 + a * 3 + 3 + k))
    br = spec['brow']; hx, bz = br['x'], eye[2] + br['z']
    for s in (1, -1):
        for _ in range(br['n']):
            t = rng.random(); u = rng.uniform(-1, 1); bx = hx[0] + (hx[1] - hx[0]) * t; arch = br['arch'] * math.sin(math.pi * min(1, t * 1.15) ** 1.3) - br['drop'] * t ** 2.2
            h = br['h'] * (1 - .65 * t ** 1.5) * (0.6 + .4 * min(1, t / .12)); q = (s * bx, -.4, bz + arch + u * h)
            hit = bvh.ray_cast(Vector(q), Vector((0, 1, 0)))
            if hit[0] is None: continue
            p = np.array(hit[0]); nr_ = np.array(hit[1]); ang = (1.15 - 1.05 * min(1, t * 2.2)) - u * .35 + rng.uniform(-.12, .12); d = np.array([s * math.cos(ang), 0, math.sin(ang)]); d -= nr_ * d.dot(nr_); d /= np.linalg.norm(d); d += nr_ * .16
            spike(p, d, br['len'] * rng.uniform(.7, 1.1) * (1 - .3 * t), br.get('r', .00042), (0, 0, -.12))
    # lashes along the upper rim
    rim = infs(B, 28) & (co[:, 0] > 0); R = co[rim]
    for s in (1, -1):
        nl = spec.get('lashes', 46)
        for i in range(nl):
            t = (i + .5) / nl; xx = -.032 + .066 * t; c = R[(np.abs(R[:, 0] - eye[0] - xx) < .004) & (R[:, 2] > eye[2] - .002)]
            if not len(c): continue
            p = c[np.argmin(c[:, 1] * 1. + c[:, 2] * .8)].copy(); p[0] = eye[0] + xx; out = (t - .42) * 1.1
            ln = spec.get('lash_len', .010) * (.55 + .75 * math.sin(math.pi * min(1, .12 + t * .8))) * rng.uniform(.85, 1.1); d = np.array([s * out, -.95, .12]); d /= np.linalg.norm(d); lash0.append(len(hf)); spike((s * p[0], p[1], p[2]), d, ln, .00052, (0, .1, .75))
    hv = np.array(hv); bi = np.array([kd.find(Vector(p))[1] for p in bind]); hm = mat(name + '_brow', spec['brow_col'], .5, spec=.3)
    o = new_mesh(name + '_brows', G(hv), hf, hm, hv); o.data.materials.append(mat(name + '_lash', (.012, .008, .006, 1), .5, spec=.2)); [setattr(p_, 'material_index', 1) for p_ in o.data.polygons[lash0[0]:]]; nb_ = [kd.find_n(Vector(p), 10) for p in bind]; ni_ = np.array([[q[1] for q in n] for n in nb_]); nw_ = np.array([[1 / (q[2] + 2e-3) ** 2 for q in n] for n in nb_]); nw_ /= nw_.sum(1)[:, None]; isl = np.zeros(len(hv), bool); isl[np.unique(np.array(hf[lash0[0]:]))] = True
    addkeys(o, {k: np.where(isl[:, None], d[bi], (d[ni_] * nw_[..., None]).sum(1)) for k, d in keys.items()}); w = np.zeros((len(hv), len(bn))); w[:, hi] = 1; skin(o, w); C.brows = o
    C.P = P; C.eye = eye; C.hi = hi; C.head_n = B; return C

# ---------------------------------------------------------------- clothes
def garment(C, name, pred, off, material, smooth=12, hem=None, thick=.003, press=None, folds=.010):
    """cloth cut out of the body: pred(co, facesets) picks the faces, off(co) = distance in m, hem = [(z, rx, ry, cy), ...] rings that extend the lowest opening"""
    B = C.B; co = C.co; F = [f for f in B.faces if all(pred(co[i], B.vfs[i]) for i in f)]
    u = np.unique(np.concatenate([np.array(f) for f in F])); rm = {int(a): i for i, a in enumerate(u)}; F = [[rm[int(i)] for i in f] for f in F]; c = co[u].copy(); E = edges_of(F); W = C.W[u]
    loops = boundary_loops(F); bd = np.zeros(len(c), bool); [bd.__setitem__(l, True) for l in loops]
    inner = laplace(c, E, smooth, .5, np.where(bd, .25, 1.)); n = normals(inner, F); n = laplace(n, E, 4); n /= np.linalg.norm(n, axis=1)[:, None]
    c = inner + n * np.array([off(p) for p in inner])[:, None]; c = laplace(c, E, 3, .5, np.where(bd, .3, 1.))
    if press: c = press(c)
    for l in loops: print(name, 'opening', len(l), 'z', c[l][:, 2].min().round(3), c[l][:, 2].max().round(3))
    # smooth the openings into clean loops
    for l in loops:
        for _ in range(45): q = c[l]; c[l] = .5 * q + .25 * (np.roll(q, 1, 0) + np.roll(q, -1, 0))
    if hem:
        l = min(loops, key=lambda l: c[l][:, 2].mean() if len(l) > 20 and abs(c[l][:, 0].mean()) < .03 else 9); a = np.array([math.atan2(c[i][1] - hem[0][3], c[i][0]) for i in l]); prev = list(l); z0 = c[l][:, 2].copy(); P0 = c[l].copy(); W = list(W); c = list(c)
        for (z, rx, ry, cy) in hem:
            ring = []
            for k, i in enumerate(l):
                wob = 1 + .035 * math.sin(a[k] * 7 + z * 9) * min(1, (P0[k][2] - z) * 6)
                c.append(np.array([rx * math.cos(a[k]) * wob, cy + ry * math.sin(a[k]) * wob, z])); ring.append(len(c) - 1); W.append(None)
            for k in range(len(l)): F.append([prev[(k + 1) % len(l)], prev[k], ring[k], ring[(k + 1) % len(l)]])
            prev = ring
        c = np.array(c); nn = [i for i, w in enumerate(W) if w is None]; ww = C.near_w(c[nn], 24)
        for i, w in zip(nn, ww): W[i] = w
        W = np.array(W); loops = boundary_loops(F)
    o = new_mesh(name, C.G(c), F, material, c); C.skin(o, W)
    arm = o.modifiers[0]; b = o.modifiers.new('sub', 'SUBSURF'); b.levels = 1; b.render_levels = 2
    if folds:      # real folds: displaced in the rest pose, before the rig bends the cloth
        for k, (sz, st) in enumerate(((.085, folds), (.036, folds * .42))):
            tx = bpy.data.textures.new(f'{name}_f{k}', 'CLOUDS'); tx.noise_scale = sz; tx.noise_depth = 1; tx.noise_basis = 'IMPROVED_PERLIN'; d = o.modifiers.new(f'fold{k}', 'DISPLACE'); d.texture = tx; d.strength = st; d.mid_level = .42; d.texture_coords = 'LOCAL'
    o.modifiers.move(0, len(o.modifiers) - 1); s = o.modifiers.new('solid', 'SOLIDIFY'); s.thickness = thick; s.offset = 1
    o['loops'] = str(len(loops)); C.last = (c, F, loops, W); return o

def trim(C, name, loop_co, r, material, flat=1., seg=10, z=0., wfrom=None):
    p = np.asarray(loop_co, float); 
    for _ in range(4): p = .5 * p + .25 * (np.roll(p, 1, 0) + np.roll(p, -1, 0))
    p[:, 2] += z; V, F = tube(p, r, seg, True, flat); o = new_mesh(name, C.G(V), F, material, V); C.skin(o, C.near_w(V)); return o

def patch(C, name, poly, surf, material, th=.004, res=.006, side=-1, lift=.001, soft=True):
    """a flat 2D shape (x,z polygon) laid onto a garment from the front: pockets, collars, plackets, lapels. surf = C.last of the garment"""
    c, F, _, W = surf; T = [(f[0], f[1], f[2]) for f in F] + [(f[0], f[2], f[3]) for f in F if len(f) == 4]; bvh = BVHTree.FromPolygons([tuple(p) for p in c], T)
    P = np.array(poly, float); lo, hi = P.min(0), P.max(0); nx = max(2, int((hi[0] - lo[0]) / res)); nz = max(2, int((hi[1] - lo[1]) / res))
    def span(z):   # left/right edge of the polygon at height z
        xs = []
        for i in range(len(P)):
            a, b = P[i], P[(i + 1) % len(P)]
            if (a[1] - z) * (b[1] - z) <= 0 and a[1] != b[1]: xs.append(a[0] + (z - a[1]) / (b[1] - a[1]) * (b[0] - a[0]))
        return (min(xs), max(xs)) if xs else None
    V = []; FF = []
    for j in range(nz + 1):
        z = lo[1] + (hi[1] - lo[1]) * j / nz; s = span(min(max(z, lo[1] + 1e-6), hi[1] - 1e-6))
        for i in range(nx + 1):
            x = s[0] + (s[1] - s[0]) * i / nx; h = bvh.ray_cast(Vector((x, side * .5, z)), Vector((0, -side, 0))); y = h[0].y if h[0] else (V[-1][1] if V else 0); V.append((x, y + side * lift, z))
    for j in range(nz):
        for i in range(nx): a = j * (nx + 1) + i; FF.append((a, a + 1, a + nx + 2, a + nx + 1) if side < 0 else (a, a + nx + 1, a + nx + 2, a + 1))
    V = np.array(V); V = np.stack([V[:, 0], laplace(V, edges_of(FF), 3)[:, 1], V[:, 2]], 1)
    o = new_mesh(name, C.G(V), FF, material, V); C.skin(o, C.near_w(V)); s = o.modifiers.new('solid', 'SOLIDIFY'); s.thickness = th; s.offset = 1
    b = o.modifiers.new('bev', 'BEVEL'); b.width = th * .45; b.segments = 2; b.limit_method = 'ANGLE'; return o

def buttons(C, pts, surf, material, r=.006):
    c, F, _, W = surf; T = [(f[0], f[1], f[2]) for f in F] + [(f[0], f[2], f[3]) for f in F if len(f) == 4]; bvh = BVHTree.FromPolygons([tuple(p) for p in c], T); V = []; FF = []
    for (x, z, lift) in pts:
        h = bvh.ray_cast(Vector((x, -.5, z)), Vector((0, 1, 0))); h = h if h[0] else bvh.find_nearest(Vector((x, -.2, z))); p = np.array(h[0]); 
        for (rr, d) in ((0, .0022), (.55, .0020), (.75, .0032), (1, .0026), (1, -.001)):
            i0 = len(V)
            for k in range(16): w = k / 16 * 2 * math.pi; V.append(p + np.array([rr * r * math.cos(w), -lift - d, rr * r * math.sin(w)]))
            if rr: 
                for k in range(16): FF.append((i0 - 16 + k, i0 - 16 + (k + 1) % 16, i0 + (k + 1) % 16, i0 + k))
    V = np.array(V); o = new_mesh(C.name + '_buttons', C.G(V), FF, material, V); C.skin(o, C.near_w(V)); return o

# ---------------------------------------------------------------- hair
def strands(C, name, curves, material, r=.00028):
    """curves: list of (k,3) arrays in SOURCE space -> one Curves object fixed to the head"""
    h = bpy.data.hair_curves.new(name); h.add_curves([len(c) for c in curves]); P = np.concatenate(curves); W = C.G(P); h.attributes['position'].data.foreach_set('vector', W.astype(np.float32).ravel())
    ra = h.attributes.get('radius') or h.attributes.new('radius', 'FLOAT', 'POINT'); ra.data.foreach_set('value', np.concatenate([r * C.hs * np.linspace(1, .25, len(c)) ** .7 for c in curves]).astype(np.float32))
    h.materials.append(material); o = bpy.data.objects.new(name, h); bpy.context.scene.collection.objects.link(o); C.par_head(o); return o
def scalp_points(C, n, inside, seed=1):
    """n random (point, normal) on the scalp where inside(p) is true"""
    B = C.B; rng = np.random.default_rng(seed); F = [f for f, s in zip(B.faces, B.fs) if s in (44,)]; T = []
    for f in F: T.append((f[0], f[1], f[2])); len(f) == 4 and T.append((f[0], f[2], f[3]))
    T = np.array(T); a, b, c = C.co[T[:, 0]], C.co[T[:, 1]], C.co[T[:, 2]]; N = np.cross(b - a, c - a); A = np.linalg.norm(N, axis=1); N /= A[:, None] + 1e-12
    vn = normals(C.co, B.faces); out = []; no = []
    while len(out) < n:
        i = rng.choice(len(T), 20000, p=A / A.sum()); u, v = rng.random((2, 20000)); s = u + v > 1; u[s], v[s] = 1 - u[s], 1 - v[s]
        p = a[i] + u[:, None] * (b - a)[i] + v[:, None] * (c - a)[i]; m = (1 - u - v)[:, None] * vn[T[i, 0]] + u[:, None] * vn[T[i, 1]] + v[:, None] * vn[T[i, 2]]
        k = inside(p); out.extend(p[k]); no.extend(m[k])
    return np.array(out[:n]), np.array(no[:n])
