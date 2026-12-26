"""python pair_check.py motion.npz   finds what a contact sheet hides in a fight of two R6 block figures, in a few seconds:
bodies inside each other, a blade inside the other one's head or chest, the frame where two blades really touch, a blade under the floor.
npz: '<fighter>/<Part>/R' (n,3,3) and '/p' (n,3), y up; parts Torso, Head, Left/Right Arm, Left/Right Leg, Sword (hand at 0, blade along -z); 'blades' = lengths."""
import sys, numpy as np
Z = dict(np.load(sys.argv[1])); L = Z['blades']; NF = len(Z['0/Torso/p'])
SZ = {'Torso': (1, 1, .5), 'Head': (.6, .6, .6), **{f'{s} {l}': (.5, 1, .5) for s in ('Left', 'Right') for l in ('Arm', 'Leg')}}
def box(i, k, m): return Z[f'{i}/{k}/p'][m], Z[f'{i}/{k}/R'][m], np.array(SZ[k])
def depth(a, b):  # separating axis test: how far two boxes are inside each other
    (ca, A, ea), (cb, B, eb) = a, b; d = cb - ca; best = 9.
    for ax in [*A.T, *B.T, *[np.cross(x, y) for x in A.T for y in B.T]]:
        n = np.linalg.norm(ax)
        if n < 1e-4: continue
        ax = ax / n; g = ea @ abs(A.T @ ax) + eb @ abs(B.T @ ax) - abs(d @ ax)
        if g <= 0: return 0
        best = min(best, g)
    return best
def blade(i, m, n=24): q = np.linspace(.5, L[i], n); return Z[f'{i}/Sword/p'][m] - q[:, None] * Z[f'{i}/Sword/R'][m][:, 2]
over = {}
for m in range(0, NF, 2):
    for a in SZ:
        for b in SZ:
            if np.linalg.norm(Z[f'0/{a}/p'][m] - Z[f'1/{b}/p'][m]) < 3:
                d = depth(box(0, a, m), box(1, b, m))
                if d > .12: over.setdefault((a, b), []).append((m, d))
for (a, b), v in over.items(): print(f'BODY  0 {a} in 1 {b}: frames {v[0][0]}-{v[-1][0]}, {max(x[1] for x in v):.2f} studs' + ('   <- repair' if max(x[1] for x in v) > .6 or 'Torso' in (a, b) else ''))
for i in (0, 1):
    if not L[i]: continue
    for k in ('Torso', 'Head'):
        bad = [m for m in range(NF) if (abs((blade(i, m) - box(1 - i, k, m)[0]) @ box(1 - i, k, m)[1]) < box(1 - i, k, m)[2] * .9).all(1).any()]
        if bad: print(f'BLADE of {i} inside {k} of {1 - i}: frames {bad[0]}-{bad[-1]}   <- repair')
    low = [m for m in range(NF) if blade(i, m)[-1, 1] < -.12]
    if low: print(f'BLADE of {i} under the floor: frames {low[0]}-{low[-1]}')
if L.all():
    g = np.array([np.linalg.norm(blade(0, m)[:, None] - blade(1, m)[None], axis=2).min() for m in range(NF)])
    for m in range(1, NF - 1):
        if g[m] < .25 and g[m] <= g[m - 1] and g[m] < g[m + 1]: print(f'TOUCH blades meet at frame {m} (gap {g[m]:.2f}): freeze, sparks and sound belong HERE')
