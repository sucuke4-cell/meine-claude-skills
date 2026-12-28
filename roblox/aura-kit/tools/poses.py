"""Bakes the body language of the aura (30 pictures a second, the form of MoveKit/Recorded.luau).
  python3 tools/poses.py <folder with the .bvh>     recordings: bash skills/real-motion/tools/laden.sh <folder> 35_17 140_06
Writes src/AuraKit/Poses.luau (up1 up2 up3 = the three transformations) and
tools/run.luau: one stride of a real sprint as a loop. Only the film needs it; in the game Roblox runs its own animation."""
import os, re, sys, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); K = os.path.dirname(ROOT); sys.dont_write_bytecode = True
sys.path[:0] = [os.path.join(K, 'move-kit/tools'), os.path.join(K, 'cutscene-studio/tools')]
import acting as ac, takes
CREDIT = '-- The data used in this project was obtained from mocap.cs.cmu.edu. The database was created with funding from NSF EIA-0196217.\n'
# ---- the villain: three transformations, seconds count from the key press. Set by hand (what a menacing body does: slow, low chin, still before it strikes);
# breath and sway on top are a real standing person (140_06). t, lean, turn, nod, height | right arm, left arm, right leg, left leg = front, out, bend
VILLAIN = {
    # 1 wakes up: the head sinks, he looks at the fire in his hand, crushes it, looks up, tears the hand down
    'up1': dict(go=.1, stop=4.4, hands=('open', 'loose'), roll=[(0, 0), (.6, 5), (1.3, -7), (1.95, -4), (2.3, 9), (2.75, 7), (4.4, 0)], palm_r=[(0, 0), (.85, 0), (1.3, 80), (1.9, 70), (2.1, 20), (2.4, 0)], k=[
        (0, 0, 0, 0, 0, (0, 4, 8), (0, 4, 8), (0, 2, 2), (0, 2, 2)), (.55, 9, -8, -24, -.1, (4, 9, 16), (6, 11, 14), (4, 5, 8), (-3, 5, 6)), (.95, 11, -10, -27, -.12, (6, 9, 18), (7, 11, 15), (5, 5, 9), (-3, 5, 7)),
        (1.35, 7, -16, -20, -.12, (52, 2, 82), (2, 13, 20), (6, 6, 10), (-5, 6, 8)), (1.8, 8, -17, -21, -.13, (54, 0, 86), (0, 14, 22), (6, 6, 10), (-5, 6, 8)), (2.02, 15, -20, -16, -.3, (44, -10, 122), (-14, 20, 40), (12, 8, 26), (-8, 9, 18)),
        (2.33, 18, -24, -11, -.36, (40, -14, 128), (-18, 22, 46), (14, 8, 30), (-9, 9, 20)), (2.47, -6, 14, -6, -.34, (-34, 58, 8), (-20, 36, 26), (16, 13, 30), (-16, 13, 14)), (2.62, -11, 18, -7, -.38, (-40, 50, 14), (-24, 40, 30), (17, 13, 33), (-17, 13, 15)),
        (3.1, -5, 11, -11, -.24, (-22, 32, 26), (-16, 30, 32), (12, 11, 22), (-12, 11, 11)), (3.7, -3, 9, -12, -.2, (-15, 27, 30), (-12, 27, 34), (10, 10, 19), (-10, 10, 10)), (4.4, 0, 3, -4, -.05, (-2, 10, 14), (-2, 10, 14), (3, 4, 6), (-3, 4, 4))]),
    # 2 lifts the world: both palms rise slowly, he enjoys it, stands still, crosses the arms and rips everything open
    'up2': dict(go=.1, stop=5.4, hands=('open', 'open'), roll=[(0, 0), (.6, -5), (1.7, 7), (2.1, 10), (2.45, 0), (3.5, -8), (4.4, -6), (5.4, 0)], palm_r=[(0, 0), (.45, 95), (2.1, 95), (2.45, 10), (3.2, 0)], palm_l=[(0, 0), (.5, 95), (2.1, 95), (2.45, 10), (3.2, 0)], k=[
        (0, 0, 0, 0, 0, (0, 4, 8), (0, 4, 8), (0, 2, 2), (0, 2, 2)), (.5, 12, 4, -26, -.26, (16, 20, 14), (14, 22, 12), (9, 9, 19), (-7, 9, 14)), (.8, 11, 4, -25, -.27, (20, 25, 18), (17, 27, 16), (9, 10, 20), (-7, 10, 14)),
        (1.75, -11, -4, 17, -.06, (38, 58, 54), (33, 62, 48), (6, 11, 8), (-6, 11, 6)), (1.95, -10, -4, 13, -.08, (39, 59, 56), (34, 63, 50), (6, 11, 9), (-6, 11, 6)), (2.15, -2, -3, -13, -.12, (40, 57, 58), (35, 61, 52), (7, 11, 11), (-6, 11, 7)), (2.38, 0, -3, -15, -.13, (40, 56, 60), (36, 60, 54), (7, 11, 12), (-6, 11, 7)),
        (2.68, 17, 6, -3, -.72, (36, -34, 108), (40, -30, 102), (31, 11, 62), (-2, 13, 44)), (3.15, 21, 9, -6, -.82, (38, -38, 114), (42, -34, 108), (34, 11, 69), (0, 13, 50)), (3.3, -16, -8, 8, -.3, (-12, 92, 14), (-18, 86, 18), (16, 17, 32), (-12, 17, 16)), (3.46, -22, -5, 13, -.36, (-22, 84, 10), (-28, 78, 14), (18, 18, 36), (-13, 18, 18)),
        (3.95, -3, 7, -13, -.44, (-14, 42, 34), (-20, 38, 40), (21, 15, 42), (-14, 15, 22)), (4.6, -1, 9, -14, -.38, (-10, 36, 38), (-16, 33, 44), (19, 14, 37), (-13, 14, 20)), (5.4, 3, 7, -4, -.08, (-9, 21, 30), (-4, 24, 36), (-5, 9, 8), (7, 8, 12))]),
    # 3 the hand over the face, one eye burns between the fingers; the hand slides off, he rises, folds up, breaks open, and at last closes his fist round whoever looks at him
    'up3': dict(go=.1, stop=9.6, free=1, aloft=(8, 99), hands=('open', 'open'), roll=[(0, 0), (.7, 9), (1.6, 13), (2.2, 5), (2.6, -4), (4.2, 0), (6.5, 0), (7.4, 9), (8.6, 8), (9.6, 0)], palm_r=[(0, 0), (.4, -30), (1.8, -30), (2.4, 0), (3., 90), (4.6, 90), (5., 0), (7.2, 0), (7.6, -70), (8.3, -70), (9., 0)], palm_l=[(0, 0), (2.6, 0), (3.1, 90), (4.6, 90), (5., 0)], k=[
        (0, 0, 0, 0, 0, (0, 4, 8), (0, 4, 8), (0, 2, 2), (0, 2, 2)), (.35, 7, 4, -10, -.1, (46, 0, 60), (2, 9, 12), (4, 5, 9), (-3, 5, 6)), (.7, 11, 6, -13, -.2, (93, -48, 65), (6, 12, 20), (10, 7, 19), (-6, 7, 13)), (1.78, 12, 7, -13, -.23, (94, -50, 66), (7, 13, 22), (11, 7, 21), (-6, 7, 14)),
        (2.2, 6, 2, -11, -.15, (66, -24, 84), (2, 13, 18), (7, 7, 13), (-5, 7, 9)), (2.42, 1, 0, -10, -.08, (20, 12, 40), (0, 14, 18), (4, 6, 8), (-4, 6, 6)), (2.7, -1, 0, -11, -.08, (4, 15, 20), (0, 15, 18), (4, 6, 8), (-4, 6, 6)), (2.95, 5, 0, -8, -.3, (6, 24, 16), (4, 25, 16), (12, 7, 24), (0, 7, 18)),
        (3.4, -6, 0, 2, .9, (4, 52, 14), (0, 56, 12), (-6, 7, 16), (6, 7, 30)), (4.25, -15, -4, 20, 3.0, (8, 86, 16), (2, 91, 12), (-10, 8, 22), (20, 8, 56)), (4.65, -14, -4, 18, 3.15, (9, 87, 18), (3, 92, 14), (-9, 8, 24), (21, 8, 58)),
        (5.05, 17, 3, -5, 3.0, (38, -38, 112), (42, -34, 106), (56, 6, 92), (44, 7, 84)), (5.9, 22, 5, -9, 2.85, (40, -42, 118), (44, -38, 112), (64, 6, 104), (52, 7, 96)), (6.08, -20, 0, 14, 3.3, (-22, 98, 8), (-18, 102, 10), (-20, 12, 14), (-26, 12, 24)), (6.3, -27, 2, 20, 3.5, (-26, 108, 12), (-20, 112, 10), (-24, 12, 22), (-32, 12, 40)),
        (7.0, -16, -3, 7, 2.9, (-12, 82, 24), (-16, 76, 28), (-14, 10, 24), (-10, 10, 46)), (7.35, -4, -12, -10, 2.3, (22, 40, 60), (-20, 44, 36), (-6, 8, 22), (14, 8, 52)), (7.72, 4, 13, -13, 1.95, (82, 6, 14), (-26, 38, 44), (-8, 8, 26), (20, 8, 60)), (8.2, 5, 14, -14, 1.8, (83, 5, 16), (-27, 38, 46), (-8, 8, 26), (20, 8, 60)),
        (8.36, 1, 8, -15, 1.75, (72, 8, 44), (-28, 40, 50), (-9, 8, 28), (21, 8, 62)), (8.75, 0, 7, -14, 1.7, (68, 10, 46), (-26, 40, 46), (-8, 7, 26), (20, 7, 59)), (9.6, -4, 6, -8, 1.7, (16, 40, 32), (8, 46, 26), (-5, 6, 24), (20, 7, 58))]),
}


def villain(folder):
    from scipy.spatial.transform import Rotation as Q
    from scipy.interpolate import PchipInterpolator as PI
    _, b = ac.real(folder, 'stand', dict(bow=1, f='140_06', w=[(0, 1.), (9.7, 10.7)], go=.5, aim='Chest', deg=0, stride=1)); out = {}
    for n, o in VILLAIN.items():
        o = dict(o, gaze=0); T, q = ac.keys(n, o); m = len(T)
        for c in ('waist', 'neck', 'ra', 'la'):  # the life of a real body on top of the poses
            r = Q.from_matrix(b[c][:m]); q[c] = q[c] @ Q.from_rotvec((r.mean().inv() * r).as_rotvec() * (1.1 if c != 'neck' else .8)).as_matrix()
        if 'roll' in o: q['neck'] = q['neck'] @ ac.turn('Z', np.radians(PI(*zip(*o['roll']))(np.clip(T, 0, o['roll'][-1][0]))))
        M = ac.finish(n, o, T, q)
        for s, c, sg in (('r', 18, -1), ('l', 21, 1)):
            w = o.get('palm_' + s)
            if w: M[:, c:c + 3] = (Q.from_matrix(ac.turn('Y', sg * np.radians(PI(*zip(*w))(np.clip(T, 0, w[-1][0]))))) * Q.from_rotvec(M[:, c:c + 3])).as_rotvec()
        out[n] = (o, M); p = ac.ik(M); st = [np.linalg.norm(np.diff(M[:, [f, f + 2]], axis=0), axis=1)[(M[1:, f + 1] < .02) & (M[:-1, f + 1] < .02)].sum() for f in (26, 31)]
        print(f'{n}: {m / 30:.1f} s, hips {M[:, 1].min():.2f}..{M[:, 1].max():.2f}, standing feet slide {st[0]:.2f} {st[1]:.2f} legs, biggest turn between two pictures {np.abs(np.diff(M[:, 3:26], axis=0)).max():.2f}, biggest number {np.abs(M).max():.2f}')
    return out


out = '-- Made by tools/poses.py, do not edit. The three transformations of the villain: poses set by hand, breath and sway from a recording of a standing person.\n' + CREDIT + 'local P: { [string]: any } = {\n'
for n, (o, M) in villain(sys.argv[1]).items(): out += f'\t{n} = {{ go = {o["go"]:g}, stop = {o["stop"]:g}, free = {"true" if o.get("free") else "false"}, mood = {{ {{ 0, "cold" }} }}, count = {len(M)}, hands = {{ "{o["hands"][0]}", "{o["hands"][1]}" }}, data = "{ac.pack(M)}" }},\n'
open(ROOT + '/src/AuraKit/Poses.luau', 'w').write(out + '}\nreturn P\n')
o = dict(bow=.9, f='35_17', w=[(0, .03), (1.3, 1.33)], go=.5, aim='Chest', deg=0, stride=1, gaze=.5, hands=('fist', 'fist'))
for _ in range(5):
    T, q = ac.real(sys.argv[1], 'run', o); d = q['pos'][-1] - q['pos'][0]; o['deg'] -= np.degrees(np.arctan2(d[0], -d[2]))
M, way = takes.still(ac.finish('run', o, T, q)); n = len(M); D = 5
for c in (29, 34): M[:, c] = (M[:, c] + np.pi) % (2 * np.pi) - np.pi
E = [(np.abs(M[s:s + D] - M[s + k:s + k + D])[:, 3:].mean(), s, k) for k in range(17, 26) for s in range(0, n - k - D)]; e, s, k = min(E); L = M[s:s + k].copy()
for j in range(D): u = (j + .5) / D; L[j] = M[s + k + j] * (1 - u) + M[s + j] * u  # the beginning grows out of the end
L = np.vstack([L, L[:1]]); speed = (way[s + k] - way[s]) / (k / 30)
print(f'run: one stride {k / 30:.2f} s from picture {s} of {n}, fits {e:.3f}, {speed:.2f} legs a second = {speed * 1.75:.1f} studs/s, seam {np.abs(L[-1] - L[-2]).max():.2f}, usual step {np.abs(np.diff(L[:-1], axis=0)).max():.2f}')
open(HERE + '/run.luau', 'w').write('-- Made by tools/poses.py, do not edit. One stride of a real sprint, for films only.\n' + CREDIT + f'return {{ go = 0, stop = 99, count = {len(L)}, free = false, hands = {{ "fist", "fist" }}, mood = {{ {{ 0, "effort" }} }}, speed = {speed:.3f}, data = "{ac.pack(L)}" }}\n')
