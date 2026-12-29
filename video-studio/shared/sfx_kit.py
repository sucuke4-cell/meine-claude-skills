#!/usr/bin/env python3
"""sfx_kit: a whole LIBRARY of own game sounds from short text recipes, on top of sfx_designer.py.

  sfx_kit.py ids                                all recording numbers the kit needs (for: sfx_designer.py missing lib ...)
  sfx_kit.py build <lib> <out> [name ...]       every sound (or only these) -> <out>/<group>/<name>_1.ogg + report.json
  sfx_kit.py report <out>                       what failed, loudness and length per group
  sfx_kit.py luau <out> <file.luau>             one Roblox module: SoundKit.play("slash_light", part)  (ids filled in after the upload)

Recipes are sfx_kit/<group>.txt. One sound:
  == name | length | variants | flags | what it is for
  role file@start[|start2|start3] dSEC atSEC gDB  op op op
Start times of the recordings: `sfx_designer.py scan lib`. With 2|3 starts every variant takes another take of the recording.
gen:noise and gen:70 (sine, Hz) or gen:90>45 (falling sine) are allowed as file.
ops, in the order they are written:
  sp.8 speed   sp1.6>.7 speed bend   st1.5 stretch   pi.7 pitch   rev reverse   to698 tune an instrument to that Hz
  lp3000 hp200 bp900/1 filters   sw300>3000 low-pass that opens (or closes)   dr8 warm drive   hd8 hard drive
  en0:-20,.2:0,.6:-60 volume line   gr.6/40/.07 grains (seconds/number/size)   rs220+330 ring   tr9/.5 tremble   fl flanger
  ec.12/3 echo   ta calm clicks   wd1.4 wider
flags of a layer: H its loudest onset sits on `at`   E it ENDS at `at`   f.01/.3 fades   rm.3 small room   hl.3 big hall
  pn-.4 left/right   pn-.6>.6 moves   x5/.1/.8 five times, every .1 s, each gap *.8   dk steps back for the hit
flags of a sound: loop (joined without a gap)   at.4 a wind-up, the hit is at .4 s (default: the hit is the start)   soft   ui   gun (a shot is wanted)   sharp (glass, metal, ice may be bright)
  air (a swing or gust: swells in 30 ms instead of banging in)
"""
import sys, os, re, json, glob, subprocess, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sfx_designer as D
R = 48000; HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sfx_kit')
TONE = {'2285': 347, '2286': 520.4, '2287': 692.7, '2288': 824.2, '2289': 1039.5, '1867': 523.7, '2553': 474.4, '1484': 559.9, '1485': 558.5, '1110': 1644.5, '1109': 304.9, '0296': 65.6, '2340': 70.7, '2338': 70.7, '2333': 94.3, '1329': 2147.3, '1333': 4654.4}   # measured pitch of the instruments
LOUD = dict(ui=-20, soft=-22, loop=-23)   # goal per group; needles of a few ms are turned down (at most 11 dB) so all takes end equally loud
num = lambda s: [float(v) for v in re.findall(r'-?\d*\.?\d+', s)]

def parse():
    S = {}
    for p in sorted(glob.glob(HERE + '/*.txt')):
        cur = None
        for i, line in enumerate(open(p), 1):
            line = line.split(' #')[0].strip()
            if not line or line[0] == '#': continue
            if line.startswith('=='):
                n, sec, var, fl, what = [v.strip() for v in line[2:].split('|')]; assert n not in S, f'{n} stands twice'
                cur = S[n] = dict(name=n, group=os.path.basename(p)[:-4], sec=float(sec), var=int(var), flags=fl.split(), what=what, lines=[])
            else: cur['lines'].append((f'{os.path.basename(p)}:{i}', line.split()))
    return S

def bend(s, sec): a, b = [float(v) for v in s.split('>')]; return [[0, a], [sec, b]]
def one(where, w, v, g):
    """one line of a recipe -> one layer of sfx_designer; v = number of the variant, g = its random numbers"""
    role, src = w[0], w[1]; l = dict(name=role, role=role, at=0., gain=-12., chain=[], fade=[.003, .06]); sec = None
    for t in w[2:]:
        if re.fullmatch(r'd[\d.]+', t): sec = float(t[1:])
    if src.startswith('gen:'):
        k = src[4:]; l['src'] = dict(gen='noise', dur=sec, seed=int(g.integers(1e6))) if k == 'noise' else dict(gen='tone', dur=sec, f=bend(k, sec) if '>' in k else float(k), partials=[[1, 1], [2, .25], [3, .08]])
    else:
        f, _, st = src.partition('@'); st = (st or '0').split('|'); l['src'] = dict(file=f, start=max(0, float(st[v % len(st)]) + (0 if v < len(st) else -.0)))
        if sec: l['src']['dur'] = sec
    c = l['chain']; wob = 1 + g.uniform(-1, 1) * .045 * (v > 0); tuned = False
    for t in w[2:]:
        k = re.match(r'[A-Za-z]+', t).group(); a = t[len(k):]
        if k == 'd' : pass
        elif k == 'at': l['at'] = float(a)
        elif k == 'g': l['gain'] = float(a) + g.uniform(-1, 1) * .9 * (v > 0)
        elif k == 'H': l['hit'] = True
        elif k == 'E': l['ends'] = True
        elif k == 'f': l['fade'] = [float(q) for q in a.split('/')]
        elif k == 'rm': l['room'] = float(a)
        elif k == 'hl': l['hall'] = float(a)
        elif k == 'pn': l['pan'] = bend(a, sec or 1) if '>' in a else float(a)
        elif k == 'dk': l['duck'] = True
        elif k == 'x': q = [float(z) for z in a.split('/')]; l['rep'] = dict(n=int(q[0]), every=q[1], faster=q[2] if len(q) > 2 else 1, jitter=q[1] * .12, seed=int(g.integers(1e6)), bend=.07, level=1.8, pan=.4)
        elif k == 'sp': c.append(dict(op='speed', x=bend(a, sec or 1) if '>' in a else float(a) * wob)); tuned = True
        elif k == 'to': b, _, p = src.partition('@'); c.append(dict(op='speed', x=float(a) / TONE[b])); c.append(dict(op='lp', f=min(6000, max(1500, float(a) * 3.2)))); tuned = True   # the pluck of a small instrument is as shrill as a pin
        elif k == 'st': c.append(dict(op='stretch', x=float(a)))
        elif k == 'pi': c.append(dict(op='pitch', x=float(a)))
        elif k == 'rev': c.append(dict(op='reverse'))
        elif k in ('lp', 'hp'): c.append(dict(op=k, f=float(a)))
        elif k == 'bp': q = a.split('/'); c.append(dict(op='band', f=float(q[0]), oct=float(q[1]) if len(q) > 1 else 1))
        elif k == 'sw': c.append(dict(op='sweep', f=bend(a, sec or 1)))
        elif k in ('dr', 'hd'): c.append(dict(op='distort', drive=float(a), mode='hard' if k == 'hd' else 'soft', mix=.65))
        elif k == 'en': c.append(dict(op='env', points=[[float(z) for z in q.split(':')] for q in a.split(',')]))
        elif k == 'gr': q = [float(z) for z in a.split('/')]; c.append(dict(op='grains', dur=q[0], n=int(q[1]), size=q[2] if len(q) > 2 else .08, speed=[.88, 1.12], seed=int(g.integers(1e6)), density=[[0, q[3]], [q[0], q[4]]] if len(q) > 4 else None))
        elif k == 'rs': c.append(dict(op='resonate', notes=[float(q) for q in a.split('+')], q=45))
        elif k == 'tr': q = a.split('/'); c.append(dict(op='trem', f=bend(q[0], sec or 1) if '>' in q[0] else float(q[0]), depth=float(q[1]) if len(q) > 1 else .5))
        elif k == 'fl': c.append(dict(op='flange'))
        elif k == 'ec': q = a.split('/'); c.append(dict(op='echo', s=float(q[0]), n=int(q[1]) if len(q) > 1 else 3))
        elif k == 'ta': c.append(dict(op='tame'))
        elif k == 'wd': c.append(dict(op='width', x=float(a)))
        else: raise SystemExit(f'{where}: I do not know "{t}"')
    if not tuned and not src.startswith('gen:'): c.insert(0, dict(op='speed', x=wob if v else .97))
    for o in c: o.get('density', 1) is None and o.pop('density')
    return l

def recipe(s, v=0):
    g = np.random.default_rng([v, *s['name'].encode()]); loop = 'loop' in s['flags']; hit = next((float(f[2:]) for f in s['flags'] if re.fullmatch(r'at[\d.]+', f)), None); L = [one(w, l, v, g) for w, l in s['lines']]
    names = {}
    for l in L: names[l['name']] = names.get(l['name'], 0) + 1; l['name'] += '' if names[l['name']] == 1 else str(names[l['name']])
    sec = max(s['sec'] + (.8 if loop else 0), .75)   # the loudness meter needs .4 s at least
    r = dict(title=s['name'], length=sec, layers=L, lufs=-34, ceiling=-1.3, fade_out=.02 if loop else min(.3, s['sec'] * .3), phone=.4)
    if hit is not None: r['beats'] = [dict(name='hit', t=hit, jump=6, duck=5 if hit > .15 else 0, breath=.03 if hit > .3 else 0)]
    return r

_layer = D.layer
def layer(l, lib):   # a hit layer whose take starts too early is simply cut open closer to the hit, with a short fade instead of a click
    x, i = _layer(l, lib)
    if i < 0 and (l.get('hit') or l.get('ends')) and len(x) + i > 96: x = x[-i:].copy(); n = min(len(x), 72 if l.get('hit') else 960); x[:n] *= np.linspace(0, 1, n)[:, None]; i = 0
    return x, i
D.layer = layer

def balance(y, sharp):   # a phone plays nothing below 200 Hz, an ear gets tired between 2.5 and 6 kHz: turn those parts down until the whole fits
    F = lambda: (lambda P, f: lambda a, b: 100 * P[(f >= a) & (f < b)].sum() / P.sum())(np.abs(np.fft.rfft(y.mean(1))) ** 2, np.fft.rfftfreq(len(y), 1 / R)); pad = np.zeros((2400, 2)); done = [0, 0, 0]
    for k, (a, b, lim, most) in enumerate(((0, 200, 58, 9), (2500, 6000, sharp[0], 6), (6000, 20000, sharp[1], 8))):
        while F()(a, b) > lim and done[k] < most: y = tilt(np.vstack([pad, y, pad]), a, b, 1)[2400:-2400]; done[k] += 1
    return y, done
def tilt(y, a, b, db):
    n = len(y); f = np.fft.rfftfreq(n, 1 / R); x = np.log2(np.maximum(f, 1)); ed = lambda c: 1 / (1 + np.exp(-(x - np.log2(c)) * 6)); w = (ed(a) if a else 1) * (1 - ed(b))
    return np.fft.irfft(np.fft.rfft(y, axis=0) * (10 ** (-db * w / 20))[:, None], n, axis=0)

def limit(y, top=.79):
    q = np.abs(y).max(1); g = np.minimum(1, top / (q + 1e-9)); w = 72; g = np.lib.stride_tricks.sliding_window_view(np.pad(g, w, constant_values=1), 2 * w + 1).min(1); k = np.exp(-np.arange(1440) / 480); k /= k.sum()   # 1.5 ms ahead, 10 ms back
    return y * np.minimum(g, 1 - np.convolve(1 - g, k)[:len(g)])[:, None]

def finish(y, s):
    if 'loop' in s['flags']:   # end melts into the start: no gap, no click
        h = int(.8 * R); w = np.sqrt(np.linspace(0, 1, h))[:, None]; n = len(y) - h; y = y.copy(); y[:h] = y[:h] * w + y[n:n + h] * w[::-1]; return y[:n]
    e = np.sqrt(np.convolve((y ** 2).mean(1), np.ones(480) / 480, 'same')); on = np.where(e > e.max() * 10 ** (-52 / 20))[0]; a = 0 if any(re.fullmatch(r'at[\d.]+', f) for f in s['flags']) else max(0, on[0] - 48); b = min(len(y), on[-1] + 480)
    if not any(f == 'late' or re.fullmatch(r'at[\d.]+', f) for f in s['flags']): q = np.abs(y).max(1); t = int(np.argmax(q > (.03 if 'air' in s['flags'] else .1) * q.max())); a = max(a, t - 768)   # the player pressed the button: sound now, not in 60 ms
    y = y[a:min(b, a + int(s['sec'] * R))].copy(); n = min(1400 if 'air' in s['flags'] else 240, len(y) // 6); y[:n] *= np.linspace(0, 1, n)[:, None] if a else 1; f = min(int(.3 * R), len(y) // 3); y[-f:] *= np.linspace(1, 0, f)[:, None] ** 1.2; return y

def make(a):
    s, v, lib, out = a; import io, contextlib; buf = io.StringIO()
    try:
        with contextlib.redirect_stdout(buf): rec = recipe(s, v); y, info, _ = D.render(rec, lib)
    except (Exception, SystemExit) as e: return dict(name=s['name'], v=v + 1, group=s['group'], fail=[f'BROKEN {type(e).__name__}: {e}'])
    for _ in range(6):   # a phone speaker adds left and right: what is opposite would vanish
        if np.corrcoef(y[:, 0], y[:, 1])[0, 1] > .3: break
        m = y.mean(1, keepdims=True); y = m + (y - m) * .75
    fl = s['flags']; lim = (45, 40) if 'sharp' in fl else (34, 18) if 'ui' in fl else (24, 13); y, eq = balance(finish(y, s), lim); goal = min([LOUD[f] for f in fl if f in LOUD] or [-15]); pad = lambda x: np.vstack([x, np.zeros((max(0, R * 3 // 4 - len(x)), 2))])
    for k in range(6):   # needles of 3 ms go down (at most 11 dB), the body comes up: all takes of a sound end equally loud
        l, p = D.loud(pad(y)); up = min(goal - l, -2 - p + (11 if s['group'] in ('combat', 'weapons', 'magic', 'move') else 4))
        if up < .4 and p <= -1.5 and k > 3: break
        if k in (2, 3): y, more = balance(y, lim); eq = [a + b for a, b in zip(eq, more)]   # with the needles down the balance is a new one
        y = limit(y * 10 ** (up / 20))
    l, p = D.loud(pad(y))
    F = np.abs(np.fft.rfft(y.mean(1))) ** 2; f = np.fft.rfftfreq(len(y), 1 / R); part = lambda a, b: 100 * F[(f >= a) & (f < b)].sum() / F.sum(); e = D.rms(y, 240); bad = []; ph = 100 * F[f > 200].sum() / F.sum()
    t10 = int(np.argmax(np.abs(y).max(1) > .1 * np.abs(y).max())) / R * 1000; files = sorted({i['file'] for i in info} - {'tone', 'noise'}); hit = next((float(x[2:]) for x in fl if re.fullmatch(r'at[\d.]+', x)), None)
    if p > -.8: bad.append(f'too high {p:.1f} dB')
    if part(2500, 6000) > lim[0] + 1 or part(6000, 20000) > lim[1] + 1: bad.append(f'sharp {part(2500, 6000):.0f}% hiss {part(6000, 20000):.0f}%')
    if ph < 35: bad.append(f'only {ph:.0f}% reaches a phone')
    if hit is None and 'loop' not in fl and 'late' not in fl and t10 > (70 if 'air' in fl else 25): bad.append(f'starts {t10:.0f} ms late')
    if len(files) < (2 if 'ui' in fl else 3): bad.append(f'only {len(files)} recordings')
    if hit is not None:
        i = int(hit * R); w = e[max(0, i - R // 8):i + R // 6]; off = (int(np.argmax(np.diff(20 * np.log10(e[max(0, i - R // 8):i + R // 6:48] + 1e-4), n=1))) * 48 - min(i, R // 8)) / R * 1000; before = np.median(e[max(0, i - R // 2):max(1, i - R // 12)])
        if hit > .15 and 20 * np.log10(w.max() / (before + 1e-6)) < 6: bad.append('the hit does not stand out')
    c = np.corrcoef(y[:, 0], y[:, 1])[0, 1]
    if c < .2: bad.append(f'not mono safe {c:.2f}')
    if abs(y.mean()) > .01: bad.append('offset')
    if 'loop' in fl:
        j = np.abs(y[0] - y[-1]).max(); z = 20 * np.log10(e.max() / (np.median(e) + 1e-9)); j > .12 and bad.append(f'seam {j:.2f}'); z > 16 and bad.append(f'peaks {z:.0f} dB over the bed')
    bad += [t for t in buf.getvalue().splitlines() if 'silent' in t or 'cut off' in t and float(re.search(r'starts ([\d.]+)', t).group(1)) > .03]
    d = f"{out}/{s['group']}"; os.makedirs(d, exist_ok=True); o = f"{d}/{s['name']}" + (f'_{v + 1}' if s['var'] > 1 else '') + '.ogg'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(R), '-ac', '2', '-i', '-', '-c:a', 'libvorbis', '-q:a', '5', o], input=y.astype('<f4').tobytes(), check=True)
    return dict(name=s['name'], v=v + 1, group=s['group'], file=o, sec=round(len(y) / R, 2), lufs=l, peak=p, phone=round(ph), turned_down=eq, sharp=round(part(2500, 6000)), hiss=round(part(6000, 20000)), layers=len(info), recordings=files, what=s['what'], flags=fl, fail=bad)

LUA = '''--!strict
-- %s: our own sounds. Built with sfx_kit.py from free recordings (BigSoundBank, CC0).
-- 1) upload the .ogg files  2) write each id into Ids  3) SoundKit.play("slash_light", part)
local SoundService = game:GetService("SoundService")
local Debris = game:GetService("Debris")
type Entry = { group: string, volume: number, bend: number, looped: boolean, hit: number, files: { string } }
local SoundKit = {}
SoundKit.Ids = {} :: { [string]: string } -- ["slash_light_1"] = "rbxassetid://..."
SoundKit.List = {
%s
} :: { [string]: Entry }
local last: { [string]: number } = {}
local dice = Random.new()

-- parent: a BasePart or Attachment = heard from there, nothing = heard everywhere (menus)
-- fromHit = true skips the wind-up of a sound (hit = seconds until its blow), so the blow falls on the picture
function SoundKit.play(name: string, parent: Instance?, volume: number?, fromHit: boolean?): Sound?
	local e = SoundKit.List[name]
	if not e then
		warn("SoundKit: no sound called " .. name)
		return nil
	end
	local n = dice:NextInteger(1, #e.files)
	if #e.files > 1 and n == last[name] then
		n = n %% #e.files + 1 -- never the same take twice in a row
	end
	last[name] = n
	local id = SoundKit.Ids[e.files[n]]
	if not id then
		return nil -- not uploaded yet
	end
	local s = Instance.new("Sound")
	s.Name = name
	s.SoundId = id
	s.Volume = e.volume * (volume or 1)
	s.PlaybackSpeed = 1 + dice:NextNumber(-e.bend, e.bend)
	s.Looped = e.looped
	s.RollOffMaxDistance = 160
	s.RollOffMinDistance = 12
	s.RollOffMode = Enum.RollOffMode.InverseTapered
	s.Parent = parent or SoundService
	if fromHit and e.hit > 0.05 then
		s.TimePosition = e.hit - 0.02
	end
	s:Play()
	if not e.looped then
		s.Ended:Once(function()
			s:Destroy()
		end)
		Debris:AddItem(s, 20)
	end
	return s
end

function SoundKit.stop(sound: Sound?, fade: number?)
	if not sound then
		return
	end
	local t = fade or 0.25
	game:GetService("TweenService"):Create(sound, TweenInfo.new(t), { Volume = 0 }):Play()
	Debris:AddItem(sound, t + 0.1)
end

return SoundKit
'''

def luau(L, path):
    G = {}
    for r in L: G.setdefault(r['name'], []).append(r)
    rows = [f'\t{n} = {{ group = "{q[0]["group"]}", volume = {.5 if "loop" in q[0]["flags"] else .6 if "ui" in q[0]["flags"] else .8}, bend = {0 if "loop" in q[0]["flags"] or q[0]["group"] == "music" else .02 if "ui" in q[0]["flags"] else .05}, looped = {str("loop" in q[0]["flags"]).lower()}, hit = {next((float(f[2:]) for f in q[0]["flags"] if re.fullmatch(r"at[0-9.]+", f)), 0):g}, files = {{ ' + ', '.join(f'"{os.path.basename(r["file"])[:-4]}"' for r in sorted(q, key=lambda r: r['v'])) + f' }} }}, -- {q[0]["what"]}' for n, q in sorted(G.items(), key=lambda x: (x[1][0]['group'], x[0]))]
    open(path, 'w').write(LUA % ('SoundKit', '\n'.join(rows))); print(path, len(rows), 'sounds')

def main():
    c, a = sys.argv[1], sys.argv[2:]
    if c == 'ids': print(' '.join(sorted({w[1].split('@')[0] for s in parse().values() for _, w in s['lines'] if not w[1].startswith('gen:')})))
    elif c == 'build':
        from multiprocessing import Pool
        S = parse(); pick = [s for s in S.values() if not a[2:] or s['name'] in a[2:] or s['group'] in a[2:]]; assert pick, 'no such sound'; J = [(s, v, a[0], a[1]) for s in pick for v in range(s['var'])]; os.makedirs(a[1], exist_ok=True)
        with Pool(os.cpu_count()) as P: new = P.map(make, J, chunksize=1)
        p = f'{a[1]}/report.json'; old = json.load(open(p)) if os.path.exists(p) else []; k = {(r['name'], r['v']) for r in new}; old = [r for r in old if (r['name'], r['v']) not in k and r['name'] in S]; json.dump(old + new, open(p, 'w'), indent=0)
        for r in new: r['fail'] and print(f"{r['group']}/{r['name']}_{r['v']}:", '; '.join(r['fail']))
        print(f"{len(new)} files, {sum(not r['fail'] for r in new)} without a complaint")
    elif c == 'report':
        L = json.load(open(f'{a[0]}/report.json'))
        for g in sorted({r['group'] for r in L}): q = [r for r in L if r['group'] == g]; ok = [r for r in q if 'lufs' in r]; print(f"{g:10} {len({r['name'] for r in q}):3} sounds {len(q):3} files {sum(bool(r['fail']) for r in q)} complaints | median {np.median([r['sec'] for r in ok]):.2f} s, {np.median([r['lufs'] for r in ok]):.0f} LUFS, peak {np.max([r['peak'] for r in ok]):.1f} dB, phone {np.median([r['phone'] for r in ok]):.0f}%, {len({f for r in ok for f in r['recordings']})} recordings, {np.mean([r['layers'] for r in ok]):.1f} layers")
    elif c == 'luau': luau(json.load(open(f'{a[0]}/report.json')), a[1])
    else: print(__doc__)
if __name__ == '__main__': main()
