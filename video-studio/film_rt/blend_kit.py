"""film_rt/blend_kit.py - build set pieces in Blender (bpy), bake the light (Cycles) and export for three.js.
Buf collects geometry per (group, material); every vertex gets UV0 (texture, box mapped in metres) - UV1 (light map) comes later.
Groups: 'lm:<name>' = light baked into a picture, 'vc:<name>' = light baked into the vertices (props with many polygons, leaves)."""
import bpy, math, os, random
import numpy as np
from mathutils import Matrix, Vector
from PIL import Image
WORK = os.environ.get('FILM3D_WORK', '/home/user/p1work'); PH = WORK + '/ph'; OUT = WORK + '/rt'; os.makedirs(OUT + '/tex', exist_ok=True)

MATS = {}
def material(name, tex=None, scale=1., tint=(1, 1, 1), color=None, rough=.7, metal=0., nor=1., emit=None, emit_tex=None, emit_k=1., sat=1., gain=1., alpha=False, res=1024, wet=0.):
    """tex: Poly Haven folder; scale = metres per texture tile; tint/sat/gain are painted into a copy of the picture so three.js gets the same colour"""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; p = N['Principled BSDF']
    p.inputs['Roughness'].default_value = rough; p.inputs['Metallic'].default_value = metal
    def img(path, cs, uv='UVMap'):
        i = N.new('ShaderNodeTexImage'); i.image = bpy.data.images.load(path, check_existing=True); i.image.colorspace_settings.name = cs
        u = N.new('ShaderNodeUVMap'); u.uv_map = uv; L.new(u.outputs[0], i.inputs[0]); return i
    if tex:
        f = f'{OUT}/tex/{name}.jpg'
        if not os.path.exists(f):
            a = np.asarray(Image.open(f'{PH}/{tex}/diff.jpg').convert('RGB').resize((res, res), Image.LANCZOS), float) / 255
            g = a.mean(2, keepdims=True); a = (g + (a - g) * sat) * gain * np.array(tint); Image.fromarray((np.clip(a, 0, 1) * 255).astype('uint8')).save(f, quality=92)
        L.new(img(f, 'sRGB').outputs[0], p.inputs['Base Color'])
        n = f'{OUT}/tex/{tex}_nor.jpg'; r = f'{OUT}/tex/{tex}_rough.jpg'
        for s, d in ((f'{PH}/{tex}/nor.jpg', n), (f'{PH}/{tex}/rough.jpg', r)):
            if os.path.exists(s) and not os.path.exists(d): Image.open(s).convert('RGB').resize((res, res), Image.LANCZOS).save(d, quality=92)
        nm = N.new('ShaderNodeNormalMap'); nm.inputs[0].default_value = nor; L.new(img(n, 'Non-Color').outputs[0], nm.inputs[1]); L.new(nm.outputs[0], p.inputs['Normal'])
        if os.path.exists(r) and not metal:
            s = N.new('ShaderNodeSeparateColor'); L.new(img(r, 'Non-Color').outputs[0], s.inputs[0]); L.new(s.outputs[1], p.inputs['Roughness'])
    else: p.inputs['Base Color'].default_value = (*[((c + .055) / 1.055) ** 2.4 if c > .04045 else c / 12.92 for c in (color or (.5, .5, .5))], 1)
    if emit_tex: e = img(emit_tex, 'sRGB'); L.new(e.outputs[0], p.inputs['Emission Color']); L.new(e.outputs[0], p.inputs['Base Color']); p.inputs['Emission Strength'].default_value = emit_k
    elif emit: p.inputs['Emission Color'].default_value = (*emit, 1); p.inputs['Emission Strength'].default_value = emit_k
    MATS[name] = dict(m=m, scale=scale); return name

class Buf:
    def __init__(s): s.g = {}
    def add(s, grp, mat, V, F, uv=None, M=None, smooth=False):
        """uv: per-face list of per-corner uvs, else box mapping"""
        V = np.asarray(V, float)
        if M is not None: V = V @ np.asarray(M.to_3x3()).T + np.asarray(M.to_translation())
        b = s.g.setdefault(grp, dict(V=[], F=[], m=[], uv=[], sm=[], n=0, mats=[]))
        if mat not in b['mats']: b['mats'].append(mat)
        k = b['mats'].index(mat); sc = MATS[mat]['scale']
        for i, f in enumerate(F):
            P = V[list(f)]
            if uv is not None and uv[i] is not None: b['uv'].extend(uv[i])
            else:
                nn = np.zeros(3)
                for a in range(1, len(P) - 1): nn += np.cross(P[a] - P[0], P[a + 1] - P[0])
                ax = int(np.argmax(np.abs(nn)))
                q = {0: P[:, [1, 2]], 1: P[:, [0, 2]], 2: P[:, [0, 1]]}[ax] / sc; b['uv'].extend(map(tuple, q))
            b['F'].append([j + b['n'] for j in f]); b['m'].append(k); b['sm'].append(smooth)
        b['V'].append(V); b['n'] += len(V)
    def build(s):
        O = {}
        for g, b in s.g.items():
            me = bpy.data.meshes.new(g); me.from_pydata(np.concatenate(b['V']).tolist(), [], b['F']); [me.materials.append(MATS[m]['m']) for m in b['mats']]
            me.polygons.foreach_set('material_index', b['m']); me.polygons.foreach_set('use_smooth', b['sm'])
            u = me.uv_layers.new(name='UVMap'); u.data.foreach_set('uv', np.asarray(b['uv'], np.float32).ravel()); me.update()
            o = bpy.data.objects.new(g, me); bpy.context.scene.collection.objects.link(o); O[g] = o
        return O

def T(x=0, y=0, z=0, rz=0, rx=0, ry=0, s=1): return Matrix.Translation((x, y, z)) @ Matrix.Rotation(rz, 4, 'Z') @ Matrix.Rotation(ry, 4, 'Y') @ Matrix.Rotation(rx, 4, 'X') @ Matrix.Scale(s, 4)
def rbox(sx, sy, sz, b=.012):
    """box with bevelled edges, centred"""
    h = np.array([sx, sy, sz]) / 2; b = min(b, *(h * .49)); V = []; idx = {}
    for c in [(i, j, k) for i in (-1, 1) for j in (-1, 1) for k in (-1, 1)]:
        for a in range(3): p = np.array(c) * (h - b); p[a] = c[a] * h[a]; idx[(c, a)] = len(V); V.append(p)
    F = []
    for a in range(3):
        u, w = (a + 1) % 3, (a + 2) % 3
        for sg in (-1, 1):
            q = []
            for (i, j) in ((-1, -1), (1, -1), (1, 1), (-1, 1)): c = [0] * 3; c[a] = sg; c[u] = i; c[w] = j; q.append(idx[(tuple(c), a)])
            F.append(q if sg > 0 else q[::-1])
        for i in (-1, 1):
            for j in (-1, 1):   # edge along a
                c0 = [0] * 3; c1 = [0] * 3; c0[a] = -1; c1[a] = 1; c0[u] = c1[u] = i; c0[w] = c1[w] = j; c0, c1 = tuple(c0), tuple(c1)
                q = [idx[(c0, u)], idx[(c1, u)], idx[(c1, w)], idx[(c0, w)]]; F.append(q if i * j < 0 else q[::-1])
    for c in [(i, j, k) for i in (-1, 1) for j in (-1, 1) for k in (-1, 1)]:
        q = [idx[(c, 0)], idx[(c, 1)], idx[(c, 2)]]; F.append(q if c[0] * c[1] * c[2] > 0 else q[::-1])
    V = np.array(V)
    for i, f in enumerate(F):   # all faces outward
        n = np.cross(V[f[1]] - V[f[0]], V[f[2]] - V[f[0]])
        if n @ V[f].mean(0) < 0: F[i] = f[::-1]
    return V, F
def lathe(prof, seg=24):
    """profile [(r, z)] from bottom to top"""
    V, F = [], []
    for r, z in prof:
        for k in range(seg): a = 2 * math.pi * k / seg; V.append((r * math.cos(a), r * math.sin(a), z))
    for i in range(len(prof) - 1):
        for k in range(seg): a = i * seg + k; b = i * seg + (k + 1) % seg; F.append((a, b, b + seg, a + seg))
    F.append(tuple(range(seg))[::-1]); F.append(tuple((len(prof) - 1) * seg + k for k in range(seg))); return np.array(V), F
def tube(P, r, seg=8, closed=False):
    P = np.asarray(P, float); n = len(P); r = np.broadcast_to(np.asarray(r, float), (n,)); V, F = [], []; u = np.array([0, 0, 1.])
    for i in range(n):
        t = (P[(i + 1) % n] if closed or i < n - 1 else P[i]) - (P[i - 1] if closed or i else P[i]); t /= np.linalg.norm(t) + 1e-9
        if abs(t @ u) > .95: u = np.array([1., 0, 0])
        s = np.cross(t, u); s /= np.linalg.norm(s) + 1e-9; u = np.cross(s, t)
        for k in range(seg): a = 2 * math.pi * k / seg; V.append(P[i] + r[i] * (math.cos(a) * s + math.sin(a) * u))
    for i in range(n if closed else n - 1):
        for k in range(seg): a = i * seg + k; b = i * seg + (k + 1) % seg; j = ((i + 1) % n) * seg; F.append((a, b, j + (k + 1) % seg, j + k))
    if not closed: F.append(tuple(range(seg))[::-1]); F.append(tuple((n - 1) * seg + k for k in range(seg)))
    return np.array(V), F
def grid(x0, x1, y0, y1, nx, ny, z=lambda x, y: 0.):
    xs, ys = np.linspace(x0, x1, nx + 1), np.linspace(y0, y1, ny + 1); V = [(x, y, z(x, y)) for y in ys for x in xs]
    return np.array(V), [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i) for j in range(ny) for i in range(nx)]
def quad(w, h):   # in the xz plane, facing -y, with a full 0..1 picture
    return np.array([(-w / 2, 0, -h / 2), (w / 2, 0, -h / 2), (w / 2, 0, h / 2), (-w / 2, 0, h / 2)]), [(0, 1, 2, 3)], [[(0, 0), (1, 0), (1, 1), (0, 1)]]

_lib = {}
def model(name, objs, M, group, tag=None, decimate=None):
    """copy of a Poly Haven model, own materials kept; returns objects (joined into groups later through 'grp')"""
    R = []
    for on in objs:
        if on not in _lib:
            with bpy.data.libraries.load(f'{PH}/{name}/{name}.blend') as (a, b): b.objects = [on]
            _lib[on] = b.objects[0]
        s = _lib[on]
        dg = None
        if s.modifiers or s.type != 'MESH':
            t = s.copy(); bpy.context.scene.collection.objects.link(t); t.matrix_world = Matrix(); bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(t.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(t)
        else: me = s.data.copy()
        me.transform(s.matrix_basis.to_3x3().to_4x4()); me.transform(M)
        o = bpy.data.objects.new(f'{group}|{on}', me); bpy.context.scene.collection.objects.link(o)
        if decimate: d = o.modifiers.new('d', 'DECIMATE'); d.ratio = decimate
        if me.uv_layers: me.uv_layers[0].name = 'UVMap'
        o['grp'] = group; R.append(o)
    return R
