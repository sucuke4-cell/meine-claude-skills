"""Bakes the body language of the aura (30 pictures a second, the form of MoveKit/Recorded.luau).
  python3 tools/poses.py <folder with 35_17.bvh>     recordings: bash skills/real-motion/tools/laden.sh <folder> 35_17
Writes src/AuraKit/Poses.luau (gather = a real recording, burst = set by hand; both baked by cutscene-studio/tools/takes.py) and
tools/run.luau: one stride of a real sprint as a loop. Only the film needs it; in the game Roblox runs its own animation."""
import os, re, sys, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); K = os.path.dirname(ROOT); sys.dont_write_bytecode = True
sys.path[:0] = [os.path.join(K, 'move-kit/tools'), os.path.join(K, 'cutscene-studio/tools')]
import acting as ac, takes
CREDIT = '-- The data used in this project was obtained from mocap.cs.cmu.edu. The database was created with funding from NSF EIA-0196217.\n'
t = open(K + '/cutscene-studio/src/CutsceneStudio/Takes.luau').read()
HOW = dict(gather='go = 0.2, stop = 2.4, free = false, mood = { { 0, "effort" } }', burst='go = 0.1, stop = 4.6, free = true, mood = { { 0, "shout" } }')
out = '-- Made by tools/poses.py, do not edit. gather: a real recording, somebody bends down and scoops. burst: the body is thrown open.\n' + CREDIT + 'local P: { [string]: any } = {\n'
for n, how in HOW.items():
    m = re.search(rf'\t{n} = {{ stop = [\d.]+, count = (\d+), hands = ({{[^}}]+}}), .*?data = (".*?") }},', t); out += f'\t{n} = {{ {how}, count = {m[1]}, hands = {m[2]}, data = {m[3]} }},\n'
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
