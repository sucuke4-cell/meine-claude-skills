"""scene_kit/breach.py - glass that cracks in steps, bursts and gets sucked in; a black hole with a painted disc. For Blender (bpy), driven by clock.py.
Only geometry and pictures as functions of time, nothing is simulated. World: z up, 1 unit = 1 metre."""
import bpy, math, os, sys, numpy as np
from mathutils import Vector as V, Matrix
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import clock as C


def lin(h, a=1.): return tuple(x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))) + (a,)
def link(o): bpy.context.scene.collection.objects.link(o); return o
def mesh(name, v, f, mat=None, smooth=False):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(p) for p in v], [], f); me.update(); o = link(bpy.data.objects.new(name, me))
    if mat: me.materials.append(mat)
    if smooth: me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    return o
def glow(name, col, strength, seen_only=False):
    """light source. seen_only = visible in the picture, but lights nothing (cheap and without noise)"""
    m = bpy.data.materials.new(name); m.use_nodes = True; n = m.node_tree; n.nodes.clear(); e, o = n.nodes.new("ShaderNodeEmission"), n.nodes.new("ShaderNodeOutputMaterial"); e.inputs[0].default_value = lin(col); e.inputs[1].default_value = strength; n.links.new(e.outputs[0], o.inputs[0]); return m
def glass(name="glass", tint="EAF6F4", rough=0., bump=0., lit=0.):
    """clear glass that lets light through its shadow: no dark spot, no caustic noise"""
    m = bpy.data.materials.new(name); m.use_nodes = True; n = m.node_tree; n.nodes.clear(); N, L = n.nodes.new, n.links.new; g, tr, mx, lp, mt, o = N("ShaderNodeBsdfGlass"), N("ShaderNodeBsdfTransparent"), N("ShaderNodeMixShader"), N("ShaderNodeLightPath"), N("ShaderNodeMath"), N("ShaderNodeOutputMaterial")
    g.inputs["Color"].default_value = lin(tint); g.inputs["Roughness"].default_value = rough; g.inputs["IOR"].default_value = 1.45; tr.inputs[0].default_value = lin(tint); mt.operation = "MAXIMUM"; L(lp.outputs["Is Shadow Ray"], mt.inputs[0]); L(lp.outputs["Is Diffuse Ray"], mt.inputs[1]); L(mt.outputs[0], mx.inputs[0]); L(g.outputs[0], mx.inputs[1]); L(tr.outputs[0], mx.inputs[2]); L(mx.outputs[0], o.inputs[0])
    if lit: ad, em = N("ShaderNodeAddShader"), N("ShaderNodeEmission"); em.inputs[0].default_value = lin("FFD9A8"); em.inputs[1].default_value = lit; L(mx.outputs[0], ad.inputs[0]); L(em.outputs[0], ad.inputs[1]); L(ad.outputs[0], o.inputs[0])   # splinters that must be seen in the dark
    if bump: t, b = N("ShaderNodeTexNoise"), N("ShaderNodeBump"); t.inputs["Scale"].default_value = 14; b.inputs["Strength"].default_value = bump; b.inputs["Distance"].default_value = .004; L(t.outputs[0], b.inputs["Height"]); L(b.outputs[0], g.inputs["Normal"])
    return m


def web(seed, rays=11, size=1., rings=5):
    """a crack web round (0, 0): list of (points [(x, y)], start distance, thickness). Rays bend and branch, rings are broken."""
    r = np.random.RandomState(seed); out, tips = [], []
    for i in range(rays):
        a = 6.283 * (i + .7 * r.rand()) / rays; L = size * (.45 + .55 * r.rand()); p, q, d = [(0., 0.)], 0., a
        while q < L: s = size * (.06 + .07 * r.rand()); q += s; d = a + r.normal() * .32; p.append((p[-1][0] + math.cos(d) * s, p[-1][1] + math.sin(d) * s))
        out.append((p, 0., 1.)); tips.append((a, p))
        for k in range(2, len(p) - 1):
            if r.rand() < .34:
                b = a + (.5 + .5 * r.rand()) * (1 if r.rand() < .5 else -1); c = [p[k]]
                for _ in range(r.randint(2, 5)): s = size * .06; c.append((c[-1][0] + math.cos(b) * s, c[-1][1] + math.sin(b) * s)); b += r.normal() * .3
                out.append((c, math.hypot(*p[k]), .55))
    tips.sort(key=lambda x: x[0] % 6.283)
    for k in range(1, rings + 1):
        for (_, a), (_, b) in zip(tips, tips[1:] + tips[:1]):
            if k < min(len(a), len(b)) and r.rand() < .72: m = [(a[k][j] + b[k][j]) / 2 * .93 for j in (0, 1)]; out.append(([a[k], tuple(m), b[k]], math.hypot(*a[k]), .5))
    return out


def crack_mesh(name, webs, place, grown, width, mat):
    """draws webs up to the size `grown` (0..1). place(x, y) -> (point, normal) puts them on any surface: wall, jar, screen, ice, sky"""
    v, f = [], []
    for w in webs:
        for pts, start, th in w:
            line = []
            for i, (x, y) in enumerate(pts):
                d = math.hypot(x, y) if start == 0 else start + .06 * i
                if d > grown: break
                h = place(x, y)
                if h is None: break
                line.append((V(h[0]), V(h[1]), width * th * max(.12, (1 - d / max(grown, 1e-6)) ** .6)))
            for (a, n, wa), (b, m, wb) in zip(line, line[1:]):
                s = (b - a).cross(n)
                if s.length < 1e-9: continue
                s.normalize(); k = len(v); v += [a - s * wa, a + s * wa, b + s * wb, b - s * wb, (a - n * wa), (b - n * wb)]; f += [(k, k + 1, k + 2, k + 3), (k + 1, k + 4, k + 5, k + 2), (k + 4, k, k + 3, k + 5)]
    return mesh(name, v or [(0, 0, -99)], f, mat)


def shards(name, surface, nu, nv, centre, age, mat, seed=1, speed=(1.2, 4.2), thick=.003, g=9.8, floor=0., swirl=0.):
    """a surface(u, v) -> point that bursts: jagged pieces fly away from `centre`. age = seconds since the burst"""
    r = np.random.RandomState(seed); U = np.linspace(0, 1, nu + 1); W = np.linspace(0, 1, nv + 1); grid = {}
    for i in range(nu + 1):
        for j in range(nv + 1): grid[i, j] = V(surface((U[i] + ((r.rand() - .5) * .8 / nu if 0 < i < nu else 0)) % 1.0000001, float(np.clip(W[j] + ((r.rand() - .5) * .8 / nv if 0 < j < nv else 0), 0, 1))))
    v, f = [], []
    for i in range(nu):
        for j in range(nv):
            q = [grid[i, j], grid[i + 1, j], grid[i + 1, j + 1], grid[i, j + 1]]
            for tri in ((q[:3], (q[0], q[2], q[3])) if r.rand() < .5 else ((q[0], q[1], q[3]), q[1:])) if r.rand() < .75 else (q,):
                c = sum(tri, V()) / len(tri); d = (c - V(centre)).normalized(); sp = speed[0] + (speed[1] - speed[0]) * r.rand() ** 1.6; vel = d * sp + V(r.normal(size=3)) * .3 * sp
                if swirl: vel += V((0, 0, 1)).cross(d) * swirl * sp
                p = V(C.thrown(tuple(c), tuple(vel), age, g, floor)); R = Matrix.Rotation(age * (3 + 11 * r.rand()), 3, V(r.normal(size=3)).normalized()); n = (tri[1] - tri[0]).cross(tri[2] - tri[0]).normalized() * thick; k, m = len(v), len(tri)
                v += [p + R @ (x - c) for x in tri] + [p + R @ (x - c + n) for x in tri]; f += [tuple(range(k, k + m)), tuple(range(k + 2 * m - 1, k + m - 1, -1))] + [(k + a, k + m + a, k + m + (a + 1) % m, k + (a + 1) % m) for a in range(m)]
    return mesh(name, v, f, mat)


def streaks(name, L, mat):
    """tiny flying points and lines: L = [(from, to, radius)]. One mesh, thousands are cheap"""
    v, f = [], []
    for a, b, r in L:
        a, b = V(a), V(b); d = b - a
        if d.length < r: d = V((0, 0, r * 2)); a = b - d
        x = d.orthogonal().normalized() * r; y = d.normalized().cross(x); k = len(v); v += [a, b + x, b + y, b - x, b - y, b + d.normalized() * r]; f += [(k, k + 1 + i, k + 1 + (i + 1) % 4) for i in range(4)] + [(k + 5, k + 1 + (i + 1) % 4, k + 1 + i) for i in range(4)]
    return mesh(name, v or [(0, 0, -99)], f, mat)


def disc_picture(size=1024, seed=4, inner=.36):
    """the glowing disc round a black hole, painted by numbers: thin streaks that wind inward, hot at the inside, torn at the outside. RGBA, colour = heat"""
    y, x = np.mgrid[-1:1:size * 1j, -1:1:size * 1j]; r = np.hypot(x, y); a = np.arctan2(y, x); s = (r - inner) / (1 - inner); tw = a + 2.6 * np.log(np.maximum(r, .05)); rs = np.random.RandomState(seed); n = np.zeros_like(r)
    for k in range(70): f = rs.randint(1, 9); n += rs.rand() * np.sin(f * tw + rs.rand() * 6.28 + 3 * np.sin(r * (3 + 9 * rs.rand()) + rs.rand() * 6)) * np.exp(-((s - rs.rand() ** 1.4) / (.03 + .10 * rs.rand())) ** 2)
    fine = sum(np.sin(r * q + 1.7 * np.sin(tw * w + q) + q) for q, w in ((61, 1), (97, 2), (151, 3), (223, 2))) / 4; heat = np.clip(1.05 - s, 0, 1) ** 1.5 * (.62 + .30 * n + .28 * fine); heat = np.clip(heat, 0, 1) * np.clip(s / .02, 0, 1) * np.clip((1 - r) / .12, 0, 1)
    side = 1 + .45 * np.cos(a - .6); heat = np.clip(heat * side, 0, 1.4)                                        # the side that turns towards us is brighter
    ring = np.exp(-((r - inner * 1.03) / .010) ** 2); alpha = np.clip(heat * 1.7 + ring, 0, 1); t = np.clip(heat + ring, 0, 1.2)[..., None]
    return np.concatenate([np.clip(t * np.array([1.9, 1.05, .55]) - np.array([0, .12, .16]) * (1 - t) ** 2, 0, 1), alpha[..., None]], -1).astype("f4")


class Hole:
    """a black hole: black ball, disc in its own plane, thin halo that always faces the camera, real light"""
    def __init__(s, strength=1.8, inner=.36, cols=("FFFFFF", "FFB765", "C2410C")):
        im = bpy.data.images.new("disc", 1024, 1024, alpha=True, float_buffer=True); im.pixels.foreach_set(disc_picture(1024, inner=inner).ravel()); im.pack(); s.inner = inner
        m = bpy.data.materials.new("disc"); m.use_nodes = True; n = m.node_tree; n.nodes.clear(); N, L = n.nodes.new, n.links.new; t, e, tr, mx, o = N("ShaderNodeTexImage"), N("ShaderNodeEmission"), N("ShaderNodeBsdfTransparent"), N("ShaderNodeMixShader"), N("ShaderNodeOutputMaterial"); t.image = im
        L(t.outputs[0], e.inputs[0]); e.inputs[1].default_value = strength; L(t.outputs[1], mx.inputs[0]); L(tr.outputs[0], mx.inputs[1]); L(e.outputs[0], mx.inputs[2]); L(mx.outputs[0], o.inputs[0])
        q = [(-1, -1, 0), (1, -1, 0), (1, 1, 0), (-1, 1, 0)]; s.disc, s.halo = mesh("disc", q, [(0, 1, 2, 3)], m), mesh("halo", q, [(0, 1, 2, 3)], m)
        for d in (s.disc, s.halo):
            uv = d.data.uv_layers.new(name="UV"); uv.data.foreach_set("uv", [0, 0, 1, 0, 1, 1, 0, 1]); d.visible_shadow = False
        bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32); s.ball = bpy.context.object; s.ball.data.polygons.foreach_set("use_smooth", [True] * len(s.ball.data.polygons)); s.ball.data.materials.append(glow("void", "000000", 0)); s.ball.visible_shadow = False
        l = bpy.data.lights.new("hole", "POINT"); l.color = lin("FFB067")[:3]; s.light = link(bpy.data.objects.new("hole", l)); s.light.visible_camera = s.light.visible_transmission = s.light.visible_glossy = False   # else a white ball stands in the picture, or on the glass
    def set(s, pos, radius, eye, t, tilt=(.35, .2), power=1., halo=1.12, size=1.2):
        p = V(pos); d = (V(eye) - p).normalized(); s.ball.location = p; s.ball.scale = (radius,) * 3; k = radius / s.inner
        s.disc.matrix_world = Matrix.Translation(p) @ Matrix.Rotation(tilt[0], 4, "X") @ Matrix.Rotation(tilt[1], 4, "Y") @ Matrix.Rotation(-2.4 * t, 4, "Z") @ Matrix.Scale(k * size, 4)
        s.halo.matrix_world = Matrix.Translation(p + d * radius * .02) @ d.to_track_quat("Z", "Y").to_matrix().to_4x4() @ Matrix.Rotation(-1.6 * t, 4, "Z") @ Matrix.Scale(k * halo * .82, 4)
        s.light.location = p + d * radius * 1.4 + V((0, 0, radius)); s.light.data.energy = power; s.light.data.shadow_soft_size = radius * 1.2
