#!/usr/bin/env python3
"""aura_shapes.py <out folder>: our own small 3D shapes for auras and slashes (bolt, crystal, feather, halo, leaf, shard, snowflake, star, crescent).
Writes <name>.glb (import in Studio, one mesh each, flat shaded) and shapes.json (points and faces, for preview/play.mjs as MeshData). Nothing is copied: every shape is drawn from numbers."""
import sys, os, json, math, struct, numpy as np
S = {}
def shape(f): S[f.__name__] = f; return f
class M:
    def __init__(s): s.p = []; s.f = []
    def v(s, *a): s.p.append([float(x) for x in a]); return len(s.p) - 1
    def tri(s, *a): s.f += [list(a)]
    def quad(s, a, b, c, d): s.f += [[a, b, c], [a, c, d]]
    def ring(s, pts): return [s.v(*q) for q in pts]
    def loft(s, rings, close=True):
        R = [s.ring(r) for r in rings]; n = len(R[0])
        for A, B in zip(R, R[1:]): [s.quad(A[k], A[(k + 1) % n], B[(k + 1) % n], B[k]) for k in range(n if close else n - 1)]
        return R
    def puff(s, poly, d, mid=(0, 0)):   # flat outline with a raised middle on both sides, sharp rim
        a, b = s.v(*mid, d / 2), s.v(*mid, -d / 2); R = [s.v(x, y, 0) for x, y in poly]; n = len(R); [(s.tri(a, R[i], R[(i + 1) % n]), s.tri(b, R[(i + 1) % n], R[i])) for i in range(n)]
    def slab(s, poly, d, tris):   # flat outline with thickness; tris index the outline
        A = [s.v(x, y, d / 2) for x, y in poly]; B = [s.v(x, y, -d / 2) for x, y in poly]; n = len(A); [(s.tri(A[i], A[j], A[k]), s.tri(B[k], B[j], B[i])) for i, j, k in tris]; [s.quad(B[i], B[(i + 1) % n], A[(i + 1) % n], A[i]) for i in range(n)]
@shape
def bolt():   # two slanted blades with a sharp step, thick in the middle
    m = M(); P = [(.10, .55), (.23, .55), (.06, .10), (.22, .10), (-.12, -.55), (-.03, -.06), (-.22, -.06)]; m.slab(P, .10, [(0, 6, 5), (0, 5, 2), (0, 2, 1), (5, 4, 3), (5, 3, 2)]); return m
@shape
def crystal():   # six sides, uneven top, small foot
    m = M(); a = [k * math.pi / 3 + .2 for k in range(6)]; r = [.30, .27, .31, .28, .30, .26]; h = [.24, .30, .20, .27, .32, .22]
    R = m.loft([[(.55 * r[k] * math.cos(a[k]), -.44, .55 * r[k] * math.sin(a[k])) for k in range(6)], [(r[k] * math.cos(a[k]), -.26 + .05 * (k % 2), r[k] * math.sin(a[k])) for k in range(6)], [(.92 * r[k] * math.cos(a[k]), h[k], .92 * r[k] * math.sin(a[k])) for k in range(6)]])
    t, b = m.v(.04, .55, -.02), m.v(0, -.55, 0); [(m.tri(R[2][k], t, R[2][(k + 1) % 6]), m.tri(R[0][(k + 1) % 6], b, R[0][k])) for k in range(6)]; return m
@shape
def feather():   # bent quill, vane with two slits, thin edges
    m = M(); n = 14; L = []; C = []; Q = []
    for i in range(n + 1):
        k = i / n; y = -.5 + k; bx = .05 * math.sin(k * 2.6); vane = max(0, (k - .16) / .84); w = .13 * math.sin(math.pi * min(1, vane) ** .62) ** .75 if vane > 0 else 0; slit = .55 if i in (6, 10) else 1; z = .02 * math.sin(k * 3)
        L.append(m.v(bx - w * slit, y - .035 * (w > 0), z - .012)); C.append(m.v(bx, y, z + .012)); Q.append(m.v(bx + w * .72 * (slit if i == 10 else 1), y - .03 * (w > 0), z - .010))
    for i in range(n): m.quad(L[i], C[i], C[i + 1], L[i + 1]); m.quad(C[i], Q[i], Q[i + 1], C[i + 1])
    q = [m.v(.05 * math.sin(k * 2.6) + s * .012 * (1 - k), -.5 + k, .016 * (1 - k) + .015) for k in np.linspace(0, .97, 8) for s in (-1, 1)]; [m.quad(q[2 * i], q[2 * i + 1], q[2 * i + 3], q[2 * i + 2]) for i in range(7)]; return m
@shape
def halo():   # ring with eight sided tube, slightly flat
    m = M(); n = 56; R = [m.ring([((1.0 + .055 * math.cos(b)) * math.cos(a), .055 * math.sin(b), (1.0 + .055 * math.cos(b)) * math.sin(a)) for b in np.linspace(0, 2 * math.pi, 9)[:-1]]) for a in np.linspace(0, 2 * math.pi, n + 1)[:-1]]; [m.quad(R[i][k], R[i][(k + 1) % 8], R[(i + 1) % n][(k + 1) % 8], R[(i + 1) % n][k]) for i in range(n) for k in range(8)]; return m
@shape
def leaf():   # folded along the rib, tip bends down, short stalk
    m = M(); n = 10; A = []; B = []; C = []
    for i in range(n + 1): k = i / n; w = .22 * math.sin(math.pi * k ** .8) ** .85 * (1 + .06 * (i % 2)); y = -.36 + .86 * k; z = .05 * math.sin(math.pi * k) - .05 * k * k; A.append(m.v(-w, y, z + .30 * w)); B.append(m.v(0, y, z)); C.append(m.v(w, y, z + .30 * w))
    for i in range(n): m.quad(A[i], B[i], B[i + 1], A[i + 1]); m.quad(B[i], C[i], C[i + 1], B[i + 1])
    s = [m.v(x, y, z) for y, z in ((-.5, -.02), (-.34, .0)) for x in (-.012, .012)]; m.quad(s[0], s[1], s[3], s[2]); return m
@shape
def shard():   # broken splinter: four uneven sides, long point up
    m = M(); R = m.ring([(.16, -.12, .02), (.02, -.05, .16), (-.15, -.16, .03), (-.01, -.10, -.15)]); t, b = m.v(.03, .425, -.01), m.v(-.02, -.425, .01); [(m.tri(R[k], t, R[(k + 1) % 4]), m.tri(R[(k + 1) % 4], b, R[k])) for k in range(4)]; return m
@shape
def snowflake():   # six arms with two pairs of side needles
    m = M(); d = .06
    def bar(p, q, w): p, q = np.array(p), np.array(q); u = (q - p) / np.linalg.norm(q - p); s = np.array([-u[1], u[0]]) * w; m.slab([tuple(p - s), tuple(p + s), tuple(q + s * .55), tuple(q + u * w * 1.4), tuple(q - s * .55)], d, [(0, 2, 1), (0, 4, 2), (4, 3, 2)])
    for k in range(6):
        a = k * math.pi / 3 + math.pi / 6; c, s = math.cos(a), math.sin(a); pt = lambda r, o=0: (c * r - s * o, s * r + c * o); bar(pt(.05), pt(.48), .034)
        for r, l in ((.24, .15), (.37, .10)): [bar(pt(r), pt(r + l * .72, e * l * .8), .022) for e in (-1, 1)]
    m.puff([(.11 * math.cos(k * math.pi / 3), .11 * math.sin(k * math.pi / 3)) for k in range(6)], .11); return m
@shape
def star():   # five points, thick heart
    m = M(); m.puff([((.5 if k % 2 == 0 else .215) * math.sin(k * math.pi / 5), (.5 if k % 2 == 0 else .215) * math.cos(k * math.pi / 5)) for k in range(10)], .448); return m
@shape
def crescent():   # sword wave: x = forward, y = along the cut, needle ends, thick belly in front
    m = M(); n = 48; t = np.linspace(-1, 1, n + 1); ox = .5 - np.abs(t) ** 2.0; ix = np.minimum(.5 - .40 * (1 - np.abs(t) ** 1.7) - .62 * np.abs(t) ** 1.55 - .38 * np.abs(t) ** 2.6, ox - .002); R = []
    for i in range(n + 1): y = .5 * t[i]; w = ox[i] - ix[i]; c = ix[i] + w * .42; h = .5 * min(1, w / .36) ** .8; R.append(m.ring([(ox[i], y, 0), (c, y, h), (ix[i], y, 0), (c, y, -h)]))
    [m.quad(R[i][k], R[i + 1][k], R[i + 1][(k + 1) % 4], R[i][(k + 1) % 4]) for i in range(n) for k in range(4)]; return m
def glb(m, path):   # flat shading: every face gets its own points
    P = np.array(m.p, np.float32); F = np.array(m.f); T = P[F]; N = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); L = np.linalg.norm(N, axis=1, keepdims=True); ok = L[:, 0] > 1e-9; T = T[ok]; N = np.repeat((N[ok] / L[ok])[:, None], 3, 1).astype(np.float32); V = T.reshape(-1, 3); N = N.reshape(-1, 3); I = np.arange(len(V), dtype=np.uint32); uv = ((V[:, :2] - V[:, :2].min(0)) / np.maximum(np.ptp(V[:, :2], axis=0), 1e-6)).astype(np.float32)
    B = [V.tobytes(), N.tobytes(), uv.tobytes(), I.tobytes()]; o = np.cumsum([0] + [len(b) for b in B]); n = len(V); name = os.path.basename(path)[:-4]
    j = dict(asset=dict(version='2.0', generator='aura_shapes.py'), scene=0, scenes=[dict(nodes=[0])], nodes=[dict(mesh=0, name=name)], meshes=[dict(name=name, primitives=[dict(attributes=dict(POSITION=0, NORMAL=1, TEXCOORD_0=2), indices=3, material=0)])], materials=[dict(name='white', doubleSided=True, pbrMetallicRoughness=dict(baseColorFactor=[1, 1, 1, 1], metallicFactor=0, roughnessFactor=.6))],
             buffers=[dict(byteLength=int(o[-1]))], bufferViews=[dict(buffer=0, byteOffset=int(o[i]), byteLength=len(B[i])) for i in range(4)], accessors=[dict(bufferView=0, componentType=5126, count=n, type='VEC3', min=V.min(0).tolist(), max=V.max(0).tolist()), dict(bufferView=1, componentType=5126, count=n, type='VEC3'), dict(bufferView=2, componentType=5126, count=n, type='VEC2'), dict(bufferView=3, componentType=5125, count=n, type='SCALAR')])
    js = json.dumps(j).encode(); js += b' ' * (-len(js) % 4); bn = b''.join(B); open(path, 'wb').write(struct.pack('<III', 0x46546C67, 2, 28 + len(js) + len(bn)) + struct.pack('<II', len(js), 0x4E4F534A) + js + struct.pack('<II', len(bn), 0x004E4942) + bn); return len(T)
if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True); J = {}
    for k, f in S.items(): m = f(); t = glb(m, f'{out}/{k}.glb'); P = np.array(m.p); J[k] = dict(p=P.round(4).ravel().tolist(), f=np.array(m.f).ravel().tolist()); print(f'{k:10s} {t:4d} triangles  size {np.ptp(P, axis=0).round(2)}')
    json.dump(J, open(f'{out}/shapes.json', 'w'))
