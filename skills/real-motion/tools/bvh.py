"""Read a BVH motion file into world positions and rotations (numpy only).
clip = load(path, fps=30) -> .names .parent .P [frame, joint, 3] .R [frame, joint, 3, 3] .fps ; frame 0 of the CMU files (a T-pose) is dropped, .rest keeps it."""
import numpy as np


def euler(ax, deg):
    a = np.radians(deg); c, s = np.cos(a), np.sin(a); o, z = np.ones_like(a), np.zeros_like(a)
    m = {'X': [[o, z, z], [z, c, -s], [z, s, c]], 'Y': [[c, z, s], [z, o, z], [-s, z, c]], 'Z': [[c, -s, z], [s, c, z], [z, z, o]]}[ax]
    return np.stack([np.stack(r, -1) for r in m], -2)


class Clip:
    def j(s, n): return s.names.index(n)
    def p(s, n): return s.P[:, s.j(n)]
    def r(s, n): return s.R[:, s.j(n)]


def load(path, fps=30):
    c = Clip(); L = open(path).read().split('\n'); c.names, c.parent, off, chan, st = [], [], [], [], []; i = 0; end = False
    while not L[i].strip().startswith('MOTION'):
        t = L[i].split(); i += 1
        if not t: continue
        if t[0] in ('ROOT', 'JOINT'): c.names.append(t[1]); c.parent.append(st[-1] if st else -1); off.append(None); chan.append([]); cur = len(c.names) - 1
        elif t[0] == 'End': c.names.append(c.names[st[-1]] + '_end'); c.parent.append(st[-1]); off.append(None); chan.append([]); cur = len(c.names) - 1
        elif t[0] == '{': st.append(cur)
        elif t[0] == '}': st.pop()
        elif t[0] == 'OFFSET': off[st[-1]] = [float(x) for x in t[1:4]]
        elif t[0] == 'CHANNELS': chan[st[-1]] = t[2:]
    dt = float(L[i + 2].split()[-1]); D = np.array([[float(x) for x in l.split()] for l in L[i + 3:] if l.strip()])
    step = max(1, round(1 / dt / fps)); D = np.concatenate([D[:1], D[1::step]]); c.fps = 1 / dt / step
    n, m = len(D), len(c.names); P, R = np.zeros((n, m, 3)), np.zeros((n, m, 3, 3)); k = 0; off = np.array(off, float)
    for q in range(m):
        r = np.tile(np.eye(3), (n, 1, 1)); t = np.tile(off[q], (n, 1))
        for ch in chan[q]:
            v = D[:, k]; k += 1
            if ch.endswith('position'): t[:, 'XYZ'.index(ch[0])] = off[q]['XYZ'.index(ch[0])] + v
            else: r = r @ euler(ch[0], v)
        a = c.parent[q]
        if a < 0: P[:, q], R[:, q] = t, r
        else: P[:, q] = P[:, a] + np.einsum('nij,nj->ni', R[:, a], t); R[:, q] = R[:, a] @ r
    c.rest = (P[0], R[0]); c.P, c.R = P[1:], R[1:]; c.off = off
    return c
