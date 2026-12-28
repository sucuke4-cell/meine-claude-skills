"""Bakes the acting of cutscenes from recordings of real people into src/CutsceneStudio/Takes.luau (30 pictures a second, same form as MoveKit's Recorded.luau).
  python3 tools/takes.py <folder with the .bvh> [sheet.png]     recordings: bash skills/real-motion/tools/laden.sh <folder> 02_06 82_03 02_09 49_04
In a scene:  acts = { { at = 7.0, take = "land", into = 0.05, out = 0.4 } }   Speed: { ..., pace = 0.8 }.   way = studs forward per picture for takes that travel (one leg = 1)."""
import os, sys, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, os.path.join(ROOT, '../move-kit/tools')); sys.dont_write_bytecode = True
import acting as ac
REAL = {
    # bends down, scoops, stays down (power is gathered): both arms do what the right one does
    'gather': dict(bow=.5, f='02_06', w=[(0, .62), (.5, 1.02), (.9, 1.2), (1.9, 1.34), (2.4, 1.42)], go=.2, aim='Chest', deg=0, stride=.8, both='R', even=.8, lag=.05, open=.34, gaze=.45, hands=('fist', 'fist')),
    # jumps off a ledge, lands deep, kneels, gets up
    'land': dict(bow=.8, f='82_03', w=[(0, 12.2), (.1, 12.36), (.24, 12.52), (.55, 12.86), (1.0, 13.3), (1.55, 13.52), (2.1, 14.05), (2.7, 14.75), (3.0, 15.0)], go=1., aim='Chest', deg=0, stride=1, gaze=.3, hands=('open', 'fist')),
    # low, then a sword drawn upwards from below
    'cut': dict(bow=.85, f='02_09', w=[(0, 5.2), (.45, 5.72), (.95, 6.02), (1.05, 6.12), (1.14, 6.42), (1.22, 6.68), (1.4, 6.9), (2.0, 7.12), (2.6, 7.7)], go=.95, aim='Chest', deg=0, stride=1, gaze=.25, hands=('fist', 'open')),
    # five strides and a wide leap; stands still in place, the way comes on top
    'leap': dict(bow=.85, f='49_04', w=[(0, 0.02), (1.9, 1.92)], go=1., aim='Way', deg=0, stride=1, still=1, gaze=.5, hands=('fist', 'open')),
}
KEYS = {   # t, lean, turn, nod, height, right arm, left arm, right leg, left leg = front, out, bend
    'burst': dict(go=.1, stop=4.6, free=1, gaze=.05, hands=('open', 'open'), k=[
        (0, 44, 0, -26, -.8, (22, 14, 96), (20, 14, 98), (62, 12, 104), (58, 12, 100)), (.07, 20, 0, 6, -.2, (-30, 40, 60), (-32, 42, 60), (26, 10, 50), (22, 10, 48)), (.16, -20, 0, 12, .1, (-34, 92, 10), (-30, 96, 12), (-22, 9, 24), (-28, 9, 36)),
        (.34, -25, 2, 17, .1, (-22, 104, 14), (-18, 108, 12), (-26, 8, 34), (-34, 9, 58)), (.9, -23, -5, 15, .1, (-12, 98, 22), (-20, 100, 18), (-20, 8, 30), (-30, 8, 66)), (1.5, -18, 5, 10, .1, (-4, 86, 30), (-10, 92, 24), (-14, 7, 26), (-16, 8, 70)),
        (2.2, -8, -7, 0, .1, (16, 52, 36), (10, 60, 30), (-6, 6, 22), (22, 7, 66)), (2.9, -9, 6, 1, .1, (10, 58, 30), (16, 50, 38), (-10, 6, 26), (28, 7, 72)), (3.5, -7, -4, -4, .1, (14, 54, 34), (12, 58, 32), (-6, 6, 22), (24, 7, 68)),
        (3.95, 10, 0, -14, .1, (72, 60, 40), (30, 66, 30), (24, 7, 60), (50, 7, 92)), (4.6, 22, 0, -14, .1, (96, 34, 40), (10, 70, 30), (36, 8, 70), (60, 7, 100))]),
}
def still(M):                                              # the hips stay over one spot: the way they went is given back separately
    z = M[:, 2].copy(); x = M[:, 0].copy(); from_ = np.arange(len(z)); s = np.polyval(np.polyfit(from_, x, 1), from_)
    M[:, 0] -= s; M[:, 26] -= s; M[:, 31] -= s; M[:, 2] -= z; M[:, 28] -= z; M[:, 33] -= z; return M, -(z - z[0])
def main(folder, sheet=None):
    data = {}
    for n, o in REAL.items():
        for _ in range(4):
            if o['aim'] == 'Way': o['aim'] = 'Chest'; o['way'] = 1
            T, q = ac.real(folder, n, o); d = q['pos'][-1] - q['pos'][0] if o.get('way') else None
            if d is not None: o['deg'] -= np.degrees(np.arctan2(d[0], -d[2]))
            else: break
        M = ac.finish(n, o, T, q); way = None
        if o.get('still'): M, way = still(M)
        data[n] = (o, o['w'][-1][0], M, way)
    for n, o in KEYS.items(): T, q = ac.keys(n, o); data[n] = (o, o['stop'], ac.finish(n, o, T, q), None)
    L = ['-- Made by tools/takes.py, do not edit. Acting for cutscenes, 30 pictures a second. Real recordings: ' + ', '.join(REAL) + '.', '-- The data used in this project was obtained from mocap.cs.cmu.edu. The database was created with funding from NSF EIA-0196217.', 'local T: { [string]: any } = {']
    for n, (o, stop, M, way) in sorted(data.items()): L.append(f'\t{n} = {{ stop = {stop:g}, count = {len(M)}, hands = {{ "{o["hands"][0]}", "{o["hands"][1]}" }}, ' + (f'way = {{ {", ".join(f"{x:.2f}" for x in way)} }}, ' if way is not None else '') + f'data = "{ac.pack(M)}" }},')
    L += ['}', 'return T', '']; open(ROOT + '/src/CutsceneStudio/Takes.luau', 'w').write('\n'.join(L)); print(len(data), 'takes', sum(map(len, L)) // 1000, 'KB')
    for n, (o, stop, M, way) in sorted(data.items()):
        p = ac.ik(M); a = np.abs(np.diff(M[:, 3:], axis=0)).max(); print(f'{n:7s} {stop:.1f} s, hips {M[:, 1].min():.2f}..{M[:, 1].max():.2f}, lowest hand {min(p[a_][k][:, 1].min() for a_ in ("rarm", "larm") for k in (3, 4)):.2f}, biggest step between pictures {a:.2f}, biggest number {np.abs(M).max():.2f}' + (f', way {way[-1]:.1f} legs' if way is not None else ''))
    if sheet:
        from PIL import Image, ImageDraw
        K = 14; im = Image.new('RGB', (K * 134, len(data) * 200), 'white'); d = ImageDraw.Draw(im)
        for r, (n, (o, stop, M, way)) in enumerate(sorted(data.items())):
            p = ac.ik(M)
            for c, i in enumerate(np.linspace(0, len(M) - 1, K).astype(int)):
                X = lambda v: (c * 134 + 67 + (v[0] * .75 - v[2] * .66) * 54, r * 200 + 178 - v[1] * 54 - (v[0] * .1 + v[2] * .1) * 54)
                for part, col in (('rarm', 'red'), ('larm', 'blue'), ('rleg', 'red'), ('lleg', 'blue')):
                    Q = [X(q[i]) for q in p[part]]; d.line(Q, fill=col, width=4)
                d.line([X(p['hip'][i]), X(p['neck'][i]), X(p['head'][i])], fill='black', width=6); d.text((c * 134 + 4, r * 200 + 3), f'{n} {i / 30:.2f}', fill='black')
        im.save(sheet)
if __name__ == '__main__': main(*sys.argv[1:])
