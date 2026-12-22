"""The house of voice1: hall (front door at y=0, +y = inside), stairs on the right, slatted cupboard under the stairs, porch, street, neighbour house."""
import bpy, math, random, os
import numpy as np
from mathutils import Vector, Matrix
from char_kit import mat, lin, WORK, new_mesh, tube
from film_tools import light, aim

def box(name, a, b, m, bevel=.004, parent=None, uvw=None):
    x0, y0, z0 = a; x1, y1, z1 = b; V = [(x, y, z) for z in (z0, z1) for y in (y0, y1) for x in (x0, x1)]
    o = new_mesh(name, V, [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)], m, smooth=False)
    if bevel: d = o.modifiers.new('b', 'BEVEL'); d.width = bevel; d.segments = 2
    if parent: o.parent = parent
    return o
def model(n, loc=(0, 0, 0), rot=0, scale=1., parent=None):
    """append a Poly Haven model (CC0) as one parent empty"""
    with bpy.data.libraries.load(f'{WORK}/ph/{n}/{n}.blend') as (a, b): b.objects = a.objects
    e = bpy.data.objects.new(n, None); bpy.context.scene.collection.objects.link(e)
    for o in b.objects:
        if o is None: continue
        if o.type in ('MESH', 'EMPTY', 'CURVE'):
            if '_LOD' in o.name and 'LOD0' not in o.name: continue
            bpy.context.scene.collection.objects.link(o)
            if o.parent is None: o.parent = e
    e.location = loc; e.rotation_euler = (0, 0, math.radians(rot)); e.scale = (scale,) * 3
    if parent: e.parent = parent
    return e
def dims(e):
    bpy.context.view_layer.update(); P = [o.matrix_world @ Vector(c) for o in e.children_recursive if o.type == 'MESH' for c in o.bound_box]; return [round(min(p[i] for p in P), 2) for i in range(3)], [round(max(p[i] for p in P), 2) for i in range(3)]

class M: pass
def materials():
    m = M(); O = dict(coord='Object')
    m.floor = mat('floor', tex='wood_floor_worn', scale=.55, nor=.8, **O); m.wall = mat('wall', lin('#7f8f7c'), .8, tex='floral_jacquard', scale=1.6, tint=dict(lo=.15, hi=.7, a=.72, b=1.12), nor=.35, **O)
    m.trim = mat('trim', lin('#d9cfba'), .42, tex='white_plaster_02', scale=.6, tint=dict(lo=.3, hi=.9, a=.85, b=1.05), nor=.25, **O); m.ceil = mat('ceil', lin('#c9c2b2'), .9, **O)
    m.wood = mat('wood', tex='wood_table', scale=.9, nor=.5, **O); m.dark = mat('darkw', tex='dark_wooden_planks', scale=.7, nor=.7, **O)
    m.door = mat('door', lin('#7a2f22'), .38, tex='wood_planks_grey', scale=.35, tint=dict(lo=.1, hi=.7, a=.75, b=1.12), nor=.35, **O)
    m.brass = mat('brass', lin('#b98a3e'), .28); m.brass.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value = 1
    m.steel = mat('steel', lin('#8c8f94'), .32); m.steel.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value = 1
    m.rug = mat('rug', lin('#6e2630'), .95, tex='floral_jacquard', scale=2.4, sheen=.3, tint=dict(lo=.1, hi=.6, a=.45, b=1.4), nor=.8, **O); m.rugb = mat('rugb', lin('#b99a62'), .95, tex='hessian_230', scale=3, tint=dict(lo=.1, hi=.8, a=.6, b=1.2), **O)
    m.siding = mat('siding', lin('#8fa0a6'), .5, tex='weathered_plank_siding', scale=.42, tint=dict(lo=.1, hi=.7, a=.7, b=1.15), nor=.9, **O); m.porch = mat('porch', tex='wood_planks_grey', scale=.6, nor=.8, **O)
    m.roof = mat('roof', tex='grey_roof_01', scale=.35, nor=1., **O); m.mat = mat('doormat', lin('#a8813f'), 1., tex='hessian_230', scale=4, tint=dict(lo=.1, hi=.8, a=.45, b=1.35), nor=2., **O); m.matd = mat('matd', lin('#2c1d12'), 1.)
    m.road = mat('road', tex='worn_asphalt', scale=.3, nor=.7, **O); m.grass = mat('grass', tex='leafy_grass', scale=.4, nor=1., **O); m.path = mat('path', tex='concrete_pavement', scale=.4, nor=.7, **O)
    for q, v in ((m.road, .16), (m.path, .22), (m.grass, .5), (m.roof, .3)):     # soaked by rain
        nt = q.node_tree; p = nt.nodes['Principled BSDF']; [nt.links.remove(l) for l in list(p.inputs['Roughness'].links)]; p.inputs['Roughness'].default_value = v
        l = p.inputs['Base Color'].links[0].from_socket; g = nt.nodes.new('ShaderNodeVectorMath'); g.operation = 'SCALE'; g.inputs['Scale'].default_value = .55; nt.links.new(l, g.inputs[0]); nt.links.new(g.outputs[0], p.inputs['Base Color'])
    g = m.glass = bpy.data.materials.new('glass'); g.use_nodes = True; N = g.node_tree.nodes; N.clear(); a = N.new('ShaderNodeBsdfAnisotropic'); a.inputs['Roughness'].default_value = .04; t = N.new('ShaderNodeBsdfTransparent'); t.inputs[0].default_value = (.86, .9, .92, 1); f = N.new('ShaderNodeFresnel'); x = N.new('ShaderNodeMixShader'); o = N.new('ShaderNodeOutputMaterial'); l = g.node_tree.links.new
    l(f.outputs[0], x.inputs[0]); l(t.outputs[0], x.inputs[1]); l(a.outputs[0], x.inputs[2]); l(x.outputs[0], o.inputs[0])
    m.black = mat('black', (.004, .004, .005, 1), .9)
    return m
def glow(name, col, st):
    m = bpy.data.materials.new(name); m.use_nodes = True; p = m.node_tree.nodes['Principled BSDF']; p.inputs['Base Color'].default_value = (0, 0, 0, 1); p.inputs['Emission Color'].default_value = (*col[:3], 1); p.inputs['Emission Strength'].default_value = st; return m

DX, DW, DH = -.05, .94, 2.06      # front door centre, width, height
HX0, HX1, HY1, CEIL = -1.10, 1.55, 5.6, 2.62
SX, SY0, SY1, NST = .60, 1.05, 3.75, 14   # stairs

def slat_door(m, x0, x1, z0, z1, y, front=1, gap=None, name='slat', hinge=None):
    """louvred door in the plane y; returns the hinge empty"""
    h = bpy.data.objects.new(name + '_h', None); bpy.context.scene.collection.objects.link(h); h.location = (x1 if hinge == 'R' else x0, y, 0); ox, oy = h.location[:2]
    st = .052; B = lambda n_, a, b, mm=m.trim: box(n_, (a[0] - ox, a[1] - oy, a[2]), (b[0] - ox, b[1] - oy, b[2]), mm, .003, h); t = .016
    B(name + 'a', (x0, y - t, z0), (x0 + st, y + t, z1)); B(name + 'b', (x1 - st, y - t, z0), (x1, y + t, z1)); B(name + 'c', (x0 + st, y - t, z0), (x1 - st, y + t, z0 + .14)); B(name + 'd', (x0 + st, y - t, z1 - .085), (x1 - st, y + t, z1)); zm = z0 + (z1 - z0) * .38; B(name + 'e', (x0 + st, y - t, zm - .04), (x1 - st, y + t, zm + .04))
    pitch = .046; w = .026; th = .0045; a = math.radians(26) * front; c, s = math.cos(a), math.sin(a); V = []; F = []
    for (lo, hi) in ((z0 + .14, zm - .04), (zm + .04, z1 - .085)):
        k = int((hi - lo) / pitch)
        for i in range(k):
            if gap and abs(lo + (hi - lo) * (i + .5) / k - gap) < pitch * .55: continue      # one slat is missing
            zc = lo + (hi - lo) * (i + .5) / k; i0 = len(V)
            for xx in (x0 + st, x1 - st):
                for (u, v) in ((-w, -th), (w, -th), (w, th), (-w, th)): V.append((xx - ox, u * c - v * s, zc - u * s - v * c if False else zc + (-u * s) + v * c))
            F += [(i0, i0 + 1, i0 + 2, i0 + 3), (i0 + 7, i0 + 6, i0 + 5, i0 + 4)] + [(i0 + q, i0 + 4 + q, i0 + 4 + (q + 1) % 4, i0 + (q + 1) % 4) for q in range(4)]
    o = new_mesh(name + '_slats', V, F, m.trim, smooth=False); o.parent = h; o.modifiers.new('b', 'BEVEL').width = .0015
    return h

def hall(m, S):
    b = box
    b('floor', (HX0 - .1, 0, -.05), (HX1 + .1, HY1, 0), m.floor, 0)
    # walls (front wall with the door + transom opening)
    tz = 2.44
    for a, c in (((HX0 - .12, -.14, 0), (DX - DW / 2 - .05, 0, 3.0)), ((DX + DW / 2 + .05, -.14, 0), (HX1 + .12, 0, 5.4)), ((DX - DW / 2 - .05, -.14, tz), (DX + DW / 2 + .05, 0, 3.0))): b('w_front', a, c, m.wall, 0)
    b('w_left', (HX0 - .12, 0, 0), (HX0, HY1, 3.0), m.wall, 0); b('w_right', (HX1, 0, 0), (HX1 + .12, HY1 + 1.2, 5.4), m.wall, 0); b('w_back', (HX0, HY1, 0), (HX1, HY1 + .12, CEIL), m.wall, 0)
    b('ceil', (HX0, 0, CEIL), (SX, HY1, CEIL + .24), m.ceil, 0); b('ceil2', (SX, 0, CEIL), (HX1, SY0 - .15, CEIL + .24), m.ceil, 0); b('landing', (SX, SY1, CEIL - .0), (HX1, HY1 + 1.2, CEIL + .24), m.floor, 0)
    # upper floor: dark corridor
    b('up_l', (SX - .12, 0, CEIL + .24), (SX, SY1, 5.4), m.wall, 0); b('up_c', (SX - 1.5, 0, 5.2), (HX1, HY1 + 1.2, 5.4), m.ceil, 0)
    # door frame, transom
    x0, x1 = DX - DW / 2, DX + DW / 2
    for a, c in (((x0 - .05, -.14, 0), (x0, .02, tz)), ((x1, -.14, 0), (x1 + .05, .02, tz)), ((x0, -.14, DH + .01), (x1, .02, DH + .07)), ((x0 - .14, 0, 0), (x0 - .03, .028, tz + .03)), ((x1 + .03, 0, 0), (x1 + .14, .028, tz + .03)), ((x0 - .17, 0, tz - .02), (x1 + .17, .04, tz + .11)), ((DX - .012, -.08, DH + .07), (DX + .012, -.05, tz)), ((x0, -.14, tz - .03), (x1, .02, tz))): b('frame', a, c, m.trim, .005)
    b('transom', (x0, -.07, DH + .07), (x1, -.064, tz), m.glass, 0)
    # front door on a hinge (left side), closed = 0
    h = S.door = bpy.data.objects.new('door_hinge', None); bpy.context.scene.collection.objects.link(h); h.location = (x0 + .004, -.05, 0); W = DW - .008
    b('leaf', (0, -.022, .008), (W, .022, DH), m.door, .003, h)
    for (px0, px1, pz0, pz1) in ((.11, .42, .20, .84), (W - .42, W - .11, .20, .84), (.11, .42, 1.0, 1.86), (W - .42, W - .11, 1.0, 1.86)):
        for sy in (1, -1):
            fr = .022
            for a, c in (((px0, pz0), (px1, pz0 + fr)), ((px0, pz1 - fr), (px1, pz1)), ((px0, pz0 + fr), (px0 + fr, pz1 - fr)), ((px1 - fr, pz0 + fr), (px1, pz1 - fr))): b('mold', (a[0], min(.018 * sy, .034 * sy), a[1]), (c[0], max(.018 * sy, .034 * sy), c[1]), m.door, .006, h)
            b('panel', (px0 + .05, min(.018 * sy, .030 * sy), pz0 + .05), (px1 - .05, max(.018 * sy, .030 * sy), pz1 - .05), m.door, .010, h)
    # handle: plate, lever, cylinder, chain, peephole
    hx = W - .062
    for sy in (1, -1):
        b('plate', (hx - .024, min(.022 * sy, .028 * sy), .90), (hx + .024, max(.022 * sy, .028 * sy), 1.13), m.brass, .004, h)
        V, F = tube([(hx, .024 * sy, 1.05), (hx, .058 * sy, 1.05)], .0095, 16); o = new_mesh('hs', V, F, m.brass); o.parent = h
        lv = bpy.data.objects.new('lever', None); bpy.context.scene.collection.objects.link(lv); lv.parent = h; lv.location = (hx, .060 * sy, 1.05)
        V, F = tube([(.012, 0, 0), (0, 0, 0), (-.04, .004 * sy, .001), (-.09, .006 * sy, -.002), (-.125, .001 * sy, -.004)], [.009, .0115, .0100, .0090, .0085], 16); o = new_mesh('lev', V, F, m.brass); o.parent = lv; o.modifiers.new('s', 'SUBSURF').render_levels = 2
        if sy == 1: S.lever = lv
        else: S.lever_out = lv
        V, F = tube([(hx, .027 * sy, .955), (hx, .036 * sy, .955)], .0135, 24); o = new_mesh('cyl', V, F, m.steel); o.parent = h; b('slot', (hx - .0015, min(.0355 * sy, .0366 * sy), .947), (hx + .0015, max(.0355 * sy, .0366 * sy), .963), m.black, 0, h)
        V, F = tube([(W / 2, .020 * sy, 1.30), (W / 2, .030 * sy, 1.30)], .0125, 28); o = new_mesh('peep', V, F, m.brass); o.parent = h; V, F = tube([(W / 2, .0302 * sy, 1.30), (W / 2, .0306 * sy, 1.30)], .008, 24); o = new_mesh('peepg', V, F, m.black); o.parent = h
    # thumb-turn of the lock (inside)
    k = S.turn = bpy.data.objects.new('turn', None); bpy.context.scene.collection.objects.link(k); k.parent = h; k.location = (hx, .040, .955); b('tt', (-.004, 0, -.019), (.004, .012, .019), m.brass, .003, k)
    # chain: rail on the door, holder on the frame, links hanging in between
    b('rail', (W - .15, .022, 1.46), (W - .02, .030, 1.486), m.brass, .003, h); b('hold', (x1 + .012, .02, 1.445), (x1 + .045, .034, 1.50), m.brass, .004); S.chain = []
    a, c = Vector((x1 + .02, .040, 1.472)), Vector((x0 + .004 + W - .11, -.05 + .040, 1.473)); n = 15
    for i in range(n):
        t = i / (n - 1); p = a.lerp(c, t) + Vector((0, 0, -.045 * 4 * t * (1 - t))); q = np.linspace(0, 2 * math.pi, 14, endpoint=False); V, F = tube(np.stack([.0085 * np.cos(q), 0 * q, .0055 * np.sin(q)], 1), .0014, 6, True, up=(0, 1, 0)); o = new_mesh('link', V, F, m.brass); o.location = p; o.rotation_euler = (math.radians(90) * (i % 2), math.atan2(.18 * (1 - 2 * t), .11), 0); S.chain.append(o)
    # skirting, wainscot, picture rail
    def dado(fn):
        fn(0, .13, .022); fn(.13, .15, .012); fn(.86, .92, .034); fn(.0, .86, .006)
    dado(lambda z0, z1, d: b('dadoL', (HX0, .03, z0), (HX0 + d, HY1, z1), m.trim, .004 if d > .01 else 0)); dado(lambda z0, z1, d: b('dadoB', (HX0, HY1 - d, z0), (HX1, HY1, z1), m.trim, .004 if d > .01 else 0))
    dado(lambda z0, z1, d: b('dadoF', (HX0, 0, z0), (x0 - .14, d, z1), m.trim, 0)); dado(lambda z0, z1, d: b('dadoF2', (x1 + .14, 0, z0), (HX1, d, z1), m.trim, 0))
    for y in np.arange(.35, HY1, .42): b('stile', (HX0, y, .15), (HX0 + .016, y + .07, .86), m.trim, .004)
    # stairs (climb away from the door) + stringer + banister
    rise = (CEIL + .24) / NST; run = (SY1 - SY0) / NST
    for i in range(NST):
        y = SY0 + i * run; b('riser', (SX + .02, y, 0 if i == 0 else rise * (i - .2)), (HX1, y + .02, rise * (i + 1) - .03), m.trim, 0); b('tread', (SX - .02, y - .025, rise * (i + 1) - .032), (HX1, y + run + .02, rise * (i + 1)), m.wood, .006)
        b('runner', (SX + .20, y - .028, rise * (i + 1)), (HX1 - .20, y + run, rise * (i + 1) + .007), m.rug, .003); b('runner2', (SX + .20, y - .032, rise * i + .0), (HX1 - .20, y - .001, rise * (i + 1) + .006), m.rug, .003)
        for q in (.25, .75):
            V, F = tube([(SX + .035, y + run * q, rise * (i + 1)), (SX + .035, y + run * q, rise * (i + 1) + .30), (SX + .035, y + run * q, rise * (i + 1) + .74 + rise * q)], [.013, .017, .011], 10)
            if rise * (i + 1) + .74 + rise * q < 3.3: new_mesh('bal', V, F, m.trim)
    # side panel under the stairs
    V = [(SX, SY0, 0), (SX, SY1, 0), (SX, SY1, CEIL + .20), (SX, SY0, rise - .02)]; new_mesh('stairside', V, [(0, 1, 2, 3)], m.trim, smooth=False); new_mesh('stairside2', [(v[0] + .02, *v[1:]) for v in V], [(3, 2, 1, 0)], m.trim, smooth=False)
    new_mesh('stairunder', [(SX, SY0 + .3, 0.15), (HX1, SY0 + .3, 0.15), (HX1, SY1, CEIL + .0), (SX, SY1, CEIL + .0)], [(0, 1, 2, 3)], m.dark, smooth=False)
    for i in range(6):
        y = SY0 + .35 + i * .40; zt = (y - SY0) / run * rise * .96 - .10; zt > .3 and b('sp', (SX - .014, y, .13), (SX, y + .06, max(.2, zt)), m.trim, .003)
    b('sp0', (SX - .018, SY0, 0), (SX, SY1, .13), m.trim, .003)
    sl = math.atan2(rise, run); P = [(SX + .035, SY0 - .02 + (SY1 - SY0) * t, rise + .80 + (CEIL + .24 - rise) * t) for t in (0, .33, .66, 1)]; V, F = tube(P, .030, 16, flat=.85); new_mesh('rail', V, F, m.wood)
    b('newel', (SX - .015, SY0 - .10, 0), (SX + .085, SY0, 1.12), m.wood, .008); b('newelc', (SX - .03, SY0 - .115, 1.12), (SX + .10, SY0 + .015, 1.16), m.wood, .008)
    # cupboard under the stairs: end face looks to +y
    cx0, cx1, cz = SX + .10, HX1 - .10, 1.86
    for a, c in (((SX, SY1 - .06, 0), (cx0, SY1, CEIL)), ((cx1, SY1 - .06, 0), (HX1, SY1, CEIL)), ((cx0, SY1 - .06, cz), (cx1, SY1, CEIL))): b('cupf', a, c, m.wall, 0)
    for a, c in (((cx0 - .08, SY1, 0), (cx0, SY1 + .022, cz + .08)), ((cx1, SY1, 0), (cx1 + .08, SY1 + .022, cz + .08)), ((cx0, SY1, cz), (cx1, SY1 + .022, cz + .08))): b('cupt', a, c, m.trim, .005)
    S.slat = slat_door(m, cx0 + .003, cx1 - .003, .012, cz - .003, SY1 - .022, 1, gap=1.262, hinge='R')
    V, F = tube([(cx0 + .035, SY1 - .004, .95), (cx0 + .035, SY1 + .03, .95)], [.008, .016], 16); new_mesh('knob', V, F, m.brass)
    # rug
    b('rug', (-.62, .55, 0), (.38, 4.9, .010), m.rug, .004); [b('rugb', (x, .55, 0), (x + .05, 4.9, .012), m.rugb, .003) for x in (-.62, .33)]; [b('rugb2', (-.62, y, 0), (.38, y + .05, .012), m.rugb, .003) for y in (.55, 4.85)]

def dress_hall(m, S, lamp=26):
    """console table with the warm lamp, clock, pictures, coats, boots"""
    box('ct', (HX0 + .02, 1.55, .80), (HX0 + .36, 2.65, .835), m.wood, .006); box('ct2', (HX0 + .04, 1.58, .70), (HX0 + .34, 2.62, .80), m.wood, .004)
    for x in (HX0 + .05, HX0 + .29):
        for y in (1.60, 2.56): V, F = tube([(x + .02, y + .02, .70), (x + .02, y + .02, .3), (x + .02, y + .02, 0)], [.026, .021, .014], 12); new_mesh('leg', V, F, m.wood)
    # lamp: ceramic foot, fabric shade that really glows
    lx, ly = HX0 + .20, 2.30; prof = [(0, 0), (.055, 0), (.060, .010), (.045, .03), (.072, .09), (.078, .14), (.055, .20), (.022, .245), (.014, .27), (.010, .33)]; n = 32; V = []; F = []
    for i, (r, z) in enumerate(prof):
        for k in range(n): V.append((lx + r * math.cos(k / n * 6.2832), ly + r * math.sin(k / n * 6.2832), .835 + z))
    for i in range(len(prof) - 1):
        for k in range(n): F.append((i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k))
    new_mesh('lampfoot', V, F, mat('ceram', lin('#3d6a72'), .18)); V = []; F = []
    for (r, z) in ((.150, .25), (.100, .47)):
        for k in range(n): V.append((lx + r * math.cos(k / n * 6.2832), ly + r * math.sin(k / n * 6.2832), .835 + z))
    for k in range(n): F.append((k, (k + 1) % n, n + (k + 1) % n, n + k))
    sh = bpy.data.materials.new('shade'); sh.use_nodes = True; N = sh.node_tree.nodes; N.clear(); d = N.new('ShaderNodeBsdfDiffuse'); t = N.new('ShaderNodeBsdfTranslucent'); d.inputs[0].default_value = lin('#e8d3a8'); t.inputs[0].default_value = lin('#f0c88a'); x = N.new('ShaderNodeMixShader'); o = N.new('ShaderNodeOutputMaterial'); x.inputs[0].default_value = .55; [sh.node_tree.links.new(a, c) for a, c in ((d.outputs[0], x.inputs[1]), (t.outputs[0], x.inputs[2]), (x.outputs[0], o.inputs[0]))]
    new_mesh('shade', V, F, sh); S.lamp = light('POINT', (lx, ly, 1.20), energy=lamp, color=(1, .66, .34), size=.035, name='lamp')
    S.clock = model('wall_clock', (-.885, .02, 1.84), 180, .9)
    for i, (n_, y, z, s) in enumerate((('hanging_picture_frame_01', 1.75, 1.62, 1.), ('hanging_picture_frame_02', 2.70, 1.70, 1.), ('hanging_picture_frame_03', 2.18, 1.86, .8))): model(n_, (HX0 + .015, y, z), 90, s)
    model('rubber_boots', (HX0 + .30, .55, 0), 70, .9); model('potted_plant_04', (HX0 + .22, 4.9, 0), 0, 1.)
    # coat hooks + a small yellow raincoat shape is left out on purpose: nothing person-shaped in the hall
    box('hooks', (HX0, .42, 1.62), (HX0 + .022, 1.22, 1.71), m.wood, .004)
    for y in (.52, .82, 1.12): V, F = tube([(HX0 + .02, y, 1.67), (HX0 + .07, y, 1.655), (HX0 + .085, y, 1.69)], [.007, .006, .008], 10); new_mesh('hook', V, F, m.brass)
    # umbrella leaning in the corner
    V, F = tube([(HX0 + .12, .16, .02), (HX0 + .07, .10, .72)], [.012, .035], 12); new_mesh('umb', V, F, mat('umbm', lin('#1f3a4a'), .6))

def porch(m, S):
    b = box; y0 = -2.05
    b('porchfl', (-2.6, y0, -.10), (2.6, -.14, -.02), m.porch, .004)
    for i in range(3): b('step', (-.75, y0 - .30 * (i + 1), -.10 - .17 * (i + 1)), (.65, y0 - .30 * i, -.02 - .17 * (i + 1)), m.porch, .006)
    S.mat = b('doormat', (DX - .40, -1.16, -.02), (DX + .40, -.60, .010), m.mat, .006)
    for a, c in (((DX - .37, -1.13), (DX + .37, -1.115)), ((DX - .37, -.645), (DX + .37, -.63)), ((DX - .37, -1.13), (DX - .355, -.63)), ((DX + .355, -1.13), (DX + .37, -.63))): b('matl', (*a, .009), (*c, .0115), m.matd, 0)
    for x in (-2.45, -1.0, .90, 2.45):
        b('post', (x - .06, y0 + .04, -.02), (x + .06, y0 + .16, 2.45), m.trim, .008); b('postb', (x - .085, y0 + .015, -.02), (x + .085, y0 + .185, .16), m.trim, .008); b('postt', (x - .085, y0 + .015, 2.33), (x + .085, y0 + .185, 2.45), m.trim, .008)
    for (x0, x1) in ((-2.39, -1.06), (.96, 2.39)):
        b('hr', (x0, y0 + .07, .84), (x1, y0 + .13, .90), m.trim, .008); b('hr2', (x0, y0 + .08, .08), (x1, y0 + .12, .13), m.trim, .004)
        for x in np.arange(x0 + .08, x1, .125): b('bal', (x - .014, y0 + .086, .13), (x + .014, y0 + .114, .84), m.trim, .003)
    b('beam', (-2.55, y0 + .03, 2.45), (2.55, y0 + .17, 2.62), m.trim, .006); b('pceil', (-2.6, y0, 2.62), (2.6, -.14, 2.66), m.trim, 0)
    new_mesh('proof', [(-2.8, y0 - .25, 2.60), (2.8, y0 - .25, 2.60), (2.8, -.14, 3.25), (-2.8, -.14, 3.25)], [(0, 1, 2, 3)], m.roof, smooth=False).modifiers.new('s', 'SOLIDIFY').thickness = .06

def house_shell(m, S, x0=-2.7, x1=2.9, depth=7., lit=True, name='h', door_open=False):
    """outside walls, windows and gable roof. Built around the hall; used from outside only."""
    b = box; wins = [(-2.35, -1.25, .75, 2.05), (1.25, 2.35, .75, 2.05), (-2.2, -1.2, 3.55, 4.85), (.30 - .85, .30 + .55, 3.55, 4.85), (1.5, 2.5, 3.55, 4.85)]
    dx0, dx1 = DX - DW / 2 - .05, DX + DW / 2 + .05; ops = wins + [(dx0, dx1, -.1, 2.44)]
    xs = sorted({x0, x1, *[v for o in ops for v in o[:2]]}); zs = sorted({-.1, 5.4, *[v for o in ops for v in o[2:]]})
    for i in range(len(xs) - 1):
        for j in range(len(zs) - 1):
            cx, cz = (xs[i] + xs[i + 1]) / 2, (zs[j] + zs[j + 1]) / 2
            if not any(o[0] < cx < o[1] and o[2] < cz < o[3] for o in ops): b(name + 'wall', (xs[i], -.20, zs[j]), (xs[i + 1], -.145, zs[j + 1]), m.siding, 0)
    b(name + 'sl', (x0, -.2, -.1), (x0 + .06, depth, 5.4), m.siding, 0); b(name + 'sr', (x1 - .06, -.2, -.1), (x1, depth, 5.4), m.siding, 0); b(name + 'c1', (x0 - .03, -.24, -.1), (x0 + .10, -.10, 5.4), m.trim, .004); b(name + 'c2', (x1 - .10, -.24, -.1), (x1 + .03, -.10, 5.4), m.trim, .004)
    mx = (x0 + x1) / 2; top = 5.4 + 2.5; new_mesh(name + 'gab', [(x0, -.17, 5.4), (x1, -.17, 5.4), (mx, -.17, top)], [(0, 1, 2)], m.siding, smooth=False)
    ov = .45; sl = 2.5 / (mx - x0)
    for s in (-1, 1):
        ex = mx + s * (mx - x0 + ov); ez = 5.4 - ov * sl; o = new_mesh(name + 'roof', [(ex, -.75, ez), (mx, -.75, top + .02), (mx, depth, top + .02), (ex, depth, ez)], [(0, 1, 2, 3)], m.roof, smooth=False); q = o.modifiers.new('s', 'SOLIDIFY'); q.thickness = .12; q.offset = 0
        V = [(ex, -.78, ez - .16), (mx, -.78, top - .16), (mx, -.78, top + .05), (ex, -.78, ez + .05)]; o = new_mesh(name + 'barge', V, [(0, 1, 2, 3)], m.trim, smooth=False); o.modifiers.new('s', 'SOLIDIFY').thickness = .05
    # attic round window
    V, F = tube([(mx + .30 * math.cos(a), -.19, 6.35 + .30 * math.sin(a)) for a in np.linspace(0, 6.2832, 32, endpoint=False)], .045, 8, True); new_mesh(name + 'rw', V, F, m.trim); new_mesh(name + 'rwg', [(mx + .3 * math.cos(a), -.185, 6.35 + .3 * math.sin(a)) for a in np.linspace(0, 6.2832, 32, endpoint=False)], [tuple(range(32))], mat(name + 'dg', (.01, .014, .02, 1), .05), smooth=False)
    S_l = []
    for k, (a, c, z0, z1) in enumerate(wins):
        for p, q in (((a - .10, z0 - .10), (a, z1 + .12)), ((c, z0 - .10), (c + .10, z1 + .12)), ((a, z1), (c, z1 + .12)), ((a - .14, z0 - .12), (c + .14, z0)), (((a + c) / 2 - .018, z0), ((a + c) / 2 + .018, z1)), ((a, (z0 + z1) / 2 - .02), (c, (z0 + z1) / 2 + .02))): b(name + 'wf', (p[0], -.235, p[1]), (q[0], -.17, q[1]), m.trim, .004)
        on = lit and k == 3; 
        g = b(name + 'wg', (a, -.185, z0), (c, -.18, z1), m.glass if on else mat(f'{name}wd{k}', (.012, .016, .022, 1), .04), 0)
        if on:       # Eli's bedroom: lamp light on a pale wall, curtains
            b(name + 'room', (a - .5, 1.6, z0 - .6), (c + .5, 1.65, z1 + .4), mat('bedwall', lin('#c99a5a'), .9), 0); cm = mat('curt', lin('#c7b28a'), .9)
            for s0, s1 in ((a, a + .30), (c - .30, c)):
                q = np.linspace(s0, s1, 40); V = [(x, -.12 + .025 * math.sin(x * 80), z) for z in (z0, z1) for x in q]; new_mesh('curt', V, [(i, i + 1, i + 41, i + 40) for i in range(39)], cm)
            light('POINT', ((a + c) / 2 + .3, .9, z0 + .7), energy=60, color=(1, .62, .30), size=.12, name='bedlamp')
    return S_l

def street(m, S, rng=random.Random(3)):
    b = box; b('grass', (-22, -9.0, -.72), (22, 14, -.62), m.grass, 0); b('path', (-.75, -9.0, -.63), (.65, -2.9, -.605), m.path, .01); b('walk', (-30, -10.4, -.66), (30, -9.0, -.585), m.path, .01); b('road', (-40, -17.5, -.80), (40, -10.4, -.72), m.road, 0); b('walk2', (-30, -18.9, -.66), (30, -17.5, -.585), m.path, .01); b('grass2', (-40, -60, -.72), (40, -18.9, -.62), m.grass, 0)
    # clipped hedge + bushes: leafy clumps
    leaf = mat('leaf', lin('#2c4a2a'), .45); 
    def bush(c, r, n):
        V = []; F = []
        for i in range(n):
            d = np.array([rng.gauss(0, 1), rng.gauss(0, 1), abs(rng.gauss(0, 1)) - .25]); d /= np.linalg.norm(d); p = np.array(c) + d * np.array(r) * rng.uniform(.8, 1.05); t = np.array([rng.gauss(0, 1) for _ in range(3)]); t -= d * t.dot(d) * .6; t /= np.linalg.norm(t); u = np.cross(d, t); i0 = len(V); s = rng.uniform(.03, .055); V += [p - t * s, p + u * s * .5, p + t * s, p - u * s * .5]; F.append((i0, i0 + 1, i0 + 2, i0 + 3))
        new_mesh('bush', V, F, leaf); 
        o = new_mesh('bushcore', *ico(c, [q * .82 for q in r]), mat('core', (.006, .012, .006, 1), 1))
    for c, r in (((-1.75, -2.75, -.45), (.62, .42, .62)), ((1.75, -2.8, -.45), (.70, .45, .58)), ((-2.9, -2.6, -.4), (.5, .5, .9)), ((2.95, -2.6, -.4), (.55, .5, .8))): bush(c, r, 2600)
def ico(c, r, n=16):
    V = []; F = []
    for i in range(n + 1):
        for k in range(2 * n): t = math.pi * i / n; p = math.pi * k / n; V.append((c[0] + r[0] * math.sin(t) * math.cos(p), c[1] + r[1] * math.sin(t) * math.sin(p), c[2] + r[2] * math.cos(t)))
    for i in range(n):
        for k in range(2 * n): F.append((i * 2 * n + k, (i + 1) * 2 * n + k, (i + 1) * 2 * n + (k + 1) % (2 * n), i * 2 * n + (k + 1) % (2 * n)))
    return V, F

def street_lamp(m, x, y, energy=900):
    V, F = tube([(x, y, -.6), (x, y, 1.0), (x, y, 3.6), (x + .10, y, 3.95), (x + .5, y, 4.12), (x + .85, y, 4.08)], [.075, .05, .04, .035, .03, .03], 14); new_mesh('sl', V, F, m.black); V, F = tube([(x + .85, y, 4.10), (x + .85, y, 4.02), (x + .85, y, 3.94)], [.05, .17, .19], 24); new_mesh('slh', V, F, m.black)
    new_mesh('slg', *ico((x + .85, y, 3.93), (.12, .12, .06)), glow('slgl', (1, .72, .42), 30)); return light('SPOT', (x + .85, y, 3.86), (x + .85, y, 0), energy, (1, .70, .40), .12, 'street', spot_size=2.5, spot_blend=.6)

def neighbour(m, S, open_door=True):
    """dark house across the street, front door wide open"""
    e = bpy.data.objects.new('nb', None); bpy.context.scene.collection.objects.link(e); before = set(bpy.data.objects); T = M(); house_shell(m, T, lit=False, name='n', depth=6)
    b = box; b('nstep', (DX - .8, -1.1, -.5), (DX + .8, -.2, -.1), m.path, .01); b('nin', (DX - .6, 1.6, -.1), (DX + .6, 1.65, 2.5), m.black, 0); b('ninf', (DX - .6, -.2, -.12), (DX + .6, 1.6, -.1), m.floor, 0); [b('nins', (x, -.14, -.1), (x + .02, 1.6, 2.5), m.black, 0) for x in (DX - .56, DX + .54)]
    for x in (DX - DW / 2 - .14, DX + DW / 2 + .03): b('nfr', (x, -.24, -.1), (x + .11, -.13, 2.5), m.trim, .004)
    h = bpy.data.objects.new('ndoor', None); bpy.context.scene.collection.objects.link(h); h.location = (DX - DW / 2, -.12, -.08); b('nleaf', (0, -.022, 0), (DW, .022, 2.3), mat('ndoorm', lin('#c8c2b0'), .4), .004, h); h.rotation_euler = (0, 0, math.radians(105) if open_door else 0)
    for o in set(bpy.data.objects) - before:
        if o.parent is None and o is not e: o.parent = e
    e.rotation_euler = (0, 0, math.pi); e.location = (.6, -24.5, -.45); return e

def rain(name, a, b, n, seed=1, ln=.22, r=.0009, slant=(.05, .02), st=.35, keep=None, col=(.62, .74, .95)):
    """falling streaks (already motion blurred): thin tubes with a bit of glow so they read in the dark"""
    rng = np.random.default_rng(seed); P = rng.uniform(a, b, (n, 3)); V = []; F = []
    if keep: P = np.array([p for p in P if keep(p)])
    for p in P:
        L = ln * rng.uniform(.5, 1.2); d = np.array([slant[0], slant[1], -1]) * L; i0 = len(V)
        for q in (p, p + d):
            for k in range(3): V.append(q + r * np.array([math.cos(k * 2.09), math.sin(k * 2.09), 0]))
        F += [(i0 + k, i0 + (k + 1) % 3, i0 + 3 + (k + 1) % 3, i0 + 3 + k) for k in range(3)]
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; N.clear(); t = N.new('ShaderNodeBsdfTransparent'); d = N.new('ShaderNodeBsdfTranslucent'); d.inputs[0].default_value = (.9, .95, 1, 1); e = N.new('ShaderNodeEmission'); e.inputs[0].default_value = (*col, 1); e.inputs[1].default_value = st * .16; ad = N.new('ShaderNodeAddShader'); x = N.new('ShaderNodeMixShader'); x.inputs[0].default_value = .55; o = N.new('ShaderNodeOutputMaterial'); l = m.node_tree.links.new
    l(d.outputs[0], ad.inputs[0]); l(e.outputs[0], ad.inputs[1]); l(t.outputs[0], x.inputs[1]); l(ad.outputs[0], x.inputs[2]); l(x.outputs[0], o.inputs[0]); q = new_mesh(name, V, F, m, smooth=False); q.visible_shadow = False; return q

def night(strength=1., moon=(-.35, -.8, .5)):
    """moonlit rain clouds: dark blue, brighter torn edges near the moon, soft glow at the horizon"""
    w = bpy.context.scene.world.node_tree; N = w.nodes; L = w.links.new; bg = N['Background']; tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1.3, 1.3, 3.4); L(tc.outputs['Generated'], mp.inputs[0])
    n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 1.7; n.inputs['Detail'].default_value = 9; n.inputs['Roughness'].default_value = .56; n.inputs['Distortion'].default_value = .5; L(mp.outputs[0], n.inputs[0])
    r = N.new('ShaderNodeValToRGB'); e = r.color_ramp.elements; e[0].position = .38; e[0].color = (.006, .011, .024, 1); e[1].position = .72; e[1].color = (.085, .135, .23, 1); L(n.outputs[0], r.inputs[0])
    m = Vector(moon).normalized(); d = N.new('ShaderNodeVectorMath'); d.operation = 'DOT_PRODUCT'; d.inputs[1].default_value = m; L(tc.outputs['Generated'], d.inputs[0]); k = N.new('ShaderNodeMapRange'); L(d.outputs['Value'], k.inputs[0]); k.inputs[1].default_value = .55; k.inputs[3].default_value = .55; k.inputs[4].default_value = 3.2; k.interpolation_type = 'SMOOTHERSTEP'
    x = N.new('ShaderNodeVectorMath'); x.operation = 'SCALE'; L(r.outputs[0], x.inputs[0]); L(k.outputs[0], x.inputs['Scale']); L(x.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = strength
def wet(m, dark=.35):
    """standing puddles: noise mask -> mirror smooth + darker"""
    nt = m.node_tree; N = nt.nodes; L = nt.links.new; p = N['Principled BSDF']; tc = N.new('ShaderNodeTexCoord'); n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = .9; n.inputs['Detail'].default_value = 4; L(tc.outputs['Object'], n.inputs[0]); k = N.new('ShaderNodeMapRange'); L(n.outputs[0], k.inputs[0]); k.inputs[1].default_value = .50; k.inputs[2].default_value = .58; k.inputs[3].default_value = .30; k.inputs[4].default_value = .03; L(k.outputs[0], p.inputs['Roughness'])
    q = N.new('ShaderNodeMapRange'); L(n.outputs[0], q.inputs[0]); q.inputs[1].default_value = .50; q.inputs[2].default_value = .58; q.inputs[3].default_value = .8; q.inputs[4].default_value = 0
    for l in list(p.inputs['Normal'].links): nm = l.from_node; nm.type == 'NORMAL_MAP' and L(q.outputs[0], nm.inputs[0])
def grass_blades(m, a, b, n, seed=5):
    rng = np.random.default_rng(seed); P = rng.uniform(a, b, (n, 2)); H = rng.uniform(.03, .085, n); A = rng.uniform(0, 6.28, n); V = []; F = []
    for (x, y), h, t in zip(P, H, A):
        if -.8 < x < .7: continue
        c, s_ = math.cos(t) * .004, math.sin(t) * .004; l = rng.normal(0, .025, 2); i0 = len(V); V += [(x - c, y - s_, -.63), (x + c, y + s_, -.63), (x + l[0], y + l[1], -.63 + h)]; F.append((i0, i0 + 1, i0 + 2))
    return new_mesh('blades', V, F, mat('blade', lin('#3f5a34'), .35), smooth=False)
def bare_tree(m, x, y, h=6.5, seed=2):
    rng = random.Random(seed); bark = m.dark
    def br(p, d, L_, r, k):
        pts = [Vector(p)]; q = Vector(d).normalized()
        for i in range(5): q = (q + Vector((rng.gauss(0, .16), rng.gauss(0, .16), rng.gauss(.05, .10)))).normalized(); pts.append(pts[-1] + q * L_ / 5)
        V, F = tube(pts, np.linspace(r, r * .55, 6), 6 if k else 10); new_mesh('br', V, F, bark)
        if k < 4:
            for _ in range(3 if k < 3 else 2): i = rng.randint(2, 5); br(pts[i], q + Vector((rng.gauss(0, .75), rng.gauss(0, .75), rng.gauss(.15, .4))), L_ * rng.uniform(.52, .72), r * .5, k + 1)
    br((x, y, -.7), (0, 0, 1), h * .42, .16, 0)
