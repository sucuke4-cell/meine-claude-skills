#!/usr/bin/env python3
"""vfx_score.py <model.json> [more.json]: how close an effect is to the measured strong ones (references/pro-effects.md). 10 points; every miss says what to change.
It measures the build, not beauty: always look at the pictures too."""
import json, sys, colorsys, statistics as S, collections as C
for f in sys.argv[1:]:
    I = json.load(open(f))['inst']; E = [v['props'] for v in I.values() if v['cls'] == 'ParticleEmitter']; n = len(E)
    if not n: print(f, 'no emitters'); continue
    pc = lambda t: 100 * sum(1 for p in E if t(p)) / n; bri = [p.get('Brightness', 1) for p in E]; alive = sum(min(400, p['Rate']) * p['Lifetime'][1] / (p.get('TimeScale') or 1) for p in E if p.get('Enabled') is not False) + sum((p.get('AttributesSerialize') or {}).get('EmitCount') or 0 for p in E if p.get('Enabled') is False)
    kinds = len({(p.get('Texture'), p.get('Orientation'), round(max(k[1] for k in p['Size'])), round(p.get('Brightness', 1))) for p in E}); hue = C.Counter()
    for p in E:
        for k in p['Color']:
            h, s, v = colorsys.rgb_to_hsv(*[min(1, max(0, x)) for x in k[1:4]])
            if s > .15 and v > .1: hue[round(h * 24) % 24] += 1 / len(p['Color'])
    fam = max((sum(hue[(h + d) % 24] for d in (-1, 0, 1, 2)) for h in range(24)), default=0) / max(1e-6, sum(hue.values())) * 100 if hue else 100
    sz = [max(k[1] for k in p['Size']) for p in E]; dark = any(p.get('LightEmission', 0) < .3 and (max(max(k[1:4]) for k in p['Color']) < .35 or p.get('LightEmission', 0) < 0) for p in E)
    T = [('different layers', kinds, 15, 999, 'add layers that differ in picture, size or brightness'), ('textures', len({p.get('Texture') for p in E}), 8, 99, 'use more of our pictures or draw new ones'), ('one colour family %', fam, 70, 101, 'pull the colours into one hue'), ('soft fade in %', pc(lambda p: p['Transparency'][0][1] > .9 or p['Size'][0][1] == 0 or p.get('Enabled') is False), 60, 101, 'start layers at transparency 1 or size 0'), ('animated % (flipbook, spin or shrink/grow)', pc(lambda p: p.get('FlipbookLayout') or any(p.get('RotSpeed', [0, 0])) or p['Size'][0][1] != p['Size'][-1][1]), 60, 101, 'give still layers a flipbook, spin or size change'), ('brightest / median', max(bri) / max(.1, S.median(bri)), 3, 1e9, 'make 1-3 small accents much brighter'), ('dark layer', int(dark), 1, 1, 'add a dark layer with LightEmission 0 behind the light'), ('biggest / smallest layer', max(sz) / max(.05, min(x for x in sz if x > 0)), 12, 1e9, 'mix very big soft layers with tiny dots'), ('Z order set %', pc(lambda p: p.get('ZOffset')), 30, 101, 'give stacked layers their own ZOffset'), ('particles alive', alive, 60, 3600, 'lower rates (or --mobile)')]
    ok = [a <= x <= b for _, x, a, b, _ in T]; print(f"{f}: {sum(ok)}/10, {n} layers, {round(alive)} particles alive{' (heavy for phones: use --mobile)' if alive > 1200 else ''}")
    for good, (t, x, a, b, tip) in zip(ok, T):
        if not good: print(f'   {t}: {round(x, 1)} (strong ones {a}{"-" + str(b) if b < 5000 else "+"}) -> {tip}')
