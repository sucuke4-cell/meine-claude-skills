#!/usr/bin/env python3
"""sfx_anime: anime style game sounds = our free recordings (material) + sfx_synth (tick, falling tone, resonant sweep, glass and steel).

  sfx_anime.py list
  sfx_anime.py build <lib> <out> [name ...]     -> <out>/<name>_1.wav + .ogg, report.json (seconds, loudness, where the hit is)
<lib> = folder with the recordings (sfx_kit.py ids -> sfx_designer.py missing lists what the user has to download). Rules: skills/sfx-designer/references/anime-toene.md
Order of a hit: way in -> hole -> tick (2-5 ms, 3-9 kHz) -> body (loud for under .1 s) -> quiet tail in key. Two or three jobs, not five layers at once.
"""
import sys, os, json, subprocess, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sfx_designer as D, sfx_kit as K
from sfx_synth import *
LIB = None; REC = {}
LEVEL = dict(bed=-25, soft=-21, quiet=-19, ui=-18, light=-15.5, normal=-13, heavy=-11, final=-9)      # loudest .4 s; a last blow must be bigger than a jab
def sound(sec, level, hit=0., clip=3, var=1, what='', name=None, group='anime', flags=()): return lambda f: REC.setdefault(name or f.__name__, dict(name=name or f.__name__, sec=sec, level=level, hit=hit, clip=clip, var=var, what=what, group=group, flags=list(flags), f=f)) and f
def real(line, v=0):                         # one recording, in the short text of sfx_kit: '1795@.1 d.4 sp1.2 lp6000'
    w = line.split(); l = K.one('anime', ['x'] + w, v, G(v + 7)); l['at'] = 0; l.pop('hit', None); x, _ = D.layer(l, LIB); return x
def tick(seed=1, f=4200, ms=3): return flt(white(.02, seed), f, 'hp') * ad(.02, .0001, ms / 1000 * 3) + .5 * modal(.02, [f * 1.31, f * 1.9], [.012, .008], [1, .7], seed)     # tiny and metal-like, whatever is hit
def crack(seed=1, f=2300, ms=50, d=12): return sat(svf(white(ms / 1000 * 1.6, seed), f, .8, 'bp') * ad(ms / 1000 * 1.6, .0002, ms / 1000), d, 'hard')
def body(f0, f1, tau=.028, t60=.3, d=14, sec=.5): return sat(sine(drop(f0, f1, tau, sec), p0=.25) * ad(sec, .0004, t60), d)
def sub(f0=110, f1=42, t60=.6, d=8): return flt(sat(sine(drop(f0, f1, .06, t60 * 1.4), p0=.25) * ad(t60 * 1.4, .002, t60), d), 260, 'lp')
def suck(sec, f0=500, f1=7000, seed=2, q=2.2, tone=0):      # swells and is cut dead
    e = cv([[0, .02], [sec * .6, .2], [sec - .004, 1], [sec, .02]], sec); x = svf(pink(sec, seed), cv([[0, f0], [sec, f1]], sec), q, 'bp') * e
    return x + (sine(cv([[0, tone * .5], [sec, tone]], sec)) * e * .25 if tone else 0)
def steps(x, every, n, k=.45, cut=.8):       # echo in clear steps: each copy ends dead when the next begins
    x = x if x.ndim == 2 else st(x); d = N(every); o = np.zeros((len(x) + d * n, 2)); g = np.minimum(1, np.maximum(0, (N(every * cut) - np.arange(len(x))) / 240 + 1))[:, None]
    for i in range(n + 1): y = (x if i == n else x * g) * k ** i; y = y[:, ::-1] if i % 2 else y; o[i * d:i * d + len(x)] += y
    return o
def gate(y, sec=.5, hold=.13, mix=.3, lp=5000): w = rev(y, sec, 0, lp, 250, mix=1); w[:len(y)] -= y; n = len(w); return y + (w * np.interp(np.arange(n) / R, [0, hold, hold + .05], [1, 1, 0])[:, None])[:len(y)] * mix
def pad(y, sec): return np.vstack([y, np.zeros((max(0, N(sec) - len(y)), 2))])[:N(sec)]
def echo(y, s, n=3, k=.4, band=(500, 7000)):
    o = y.copy()
    for i in range(1, n + 1):
        d = N(s * i); z = y[:max(0, len(y) - d)]; z = np.stack([flt(z[:, c], band, 'bp') for c in ((1, 0) if i % 2 else (0, 1))], 1); o[d:d + len(z)] += z * k ** i
    return o
def pulse(sec, rate, depth=.6, duty=.25):     # rate = number or curve; sharp rise, soft fall = reads as "vu-vu-vu"
    p = np.cumsum(np.full(N(sec), float(rate)) if np.isscalar(rate) else rate) / R % 1; return 1 - depth + depth * np.minimum(p / .08, 1) * np.exp(-p / duty)
def hole(y, a, b): y = y.copy(); i, j = N(a), N(b) - 48; y[:i + 480] *= np.minimum(1, np.maximum(0, (i + 480 - np.arange(i + 480)) / 480))[:, None]; y[i + 480:j] = 0; return y      # real silence before the blow: no room, no tail
PENTA = [0, 3, 5, 7, 10]; note = lambda i, root=440: root * 2 ** ((PENTA[i % 5] + 12 * (i // 5)) / 12)      # everything that glows is in A minor pentatonic

@sound(.8, 'light', .07, 4, 4, 'blade cuts the air: a hit with a pitch swing, not only wind')
def slash(v):
    g = G(v); w = 2 ** (g.uniform(-1, 1) * .1); s = .16
    core = svf(white(s, 3 + v), w * cv([[0, 6400], [.03, 2400], [.075, 7600], [s, 2600]], s), 1.7, 'bp') * cv([[0, .02], [.035, .9], [.07, 1], [s, .01]], s)
    dip = sine(w * cv([[0, 560], [.035, 230], [.08, 620], [s, 190]], s)) * cv([[0, .5], [.05, 1], [s, .01]], s)
    air = flt(white(.5, 11 + v), 4800, 'hp') * cv([[0, .01], [.03, .25], [.075, 1], [.16, .55], [.5, .003]], .5)
    ring = modal(.6, w * np.array([5270, 7480, 9410]), [.45, .3, .2], [1, .7, .5], v) * np.minimum(np.arange(N(.6)) / N(.05), 1)
    y = put([[.03, -1, st(sat(core, 9))], [.03, -17, sat(dip, 12)], [.0, -1, st(air, 9, .5)], [0, -3, real('1795@.1 d.4 sp1.3>1.9 hp200 f.04/.2', v)], [0, -7, real('0128@.0 d.4 sp1.3 hp600 f.04/.2', v)], [.02, -5, st(sat(svf(pink(.4, 17 + v), cv([[0, 3800], [.1, 1500], [.4, 420]], .4), .9, 'bp') * cv([[0, .1], [.05, 1], [.4, .004]], .4), 8), 11, .4)], [.05, -18, st(ring, 7, .6)], [.04, -14, body(150, 74, .04, .12, 8, .2)]], .8)
    return pad(rev(echo(y, .085, 2, .2, (1500, 9000)), .5, .01, 8000, 500, mix=.1), .8)

@sound(1.1, 'heavy', .13, 5, 3, 'big blade goes through: way in, cut, second rip')
def slash_big(v):
    g = G(v); w = 2 ** (g.uniform(-1, 1) * .08); p = .13; s = .3
    rip = svf(white(s, 5 + v), w * cv([[0, 7000], [.03, 2100], [.12, 5200], [.15, 1900], [s, 1200]], s), 1.2, 'bp') * cv([[0, 1], [.06, .5], [.1, .22], [.115, .8], [.17, .4], [s, .01]], s)     # two bursts 115 ms apart
    ring = modal(.9, w * np.array([2960, 4410, 6230, 8870]), [.8, .6, .4, .25], [.6, 1, .8, .5], v)
    y = put([[0, -5, st(suck(p - .012, 700, 8200, v + 2))], [0, -8, real('1800@.12 d.3 sp1>1.7 f.05/.1', v)], [p, -4, tick(v, 4300, 4)], [p, 0, st(sat(rip, 13), 9, .4)], [p, -9, body(260 * w, 84, .035, .24)], [p, -4, st(sat(svf(pink(.55, 8 + v), cv([[0, 3000], [.12, 900], [.55, 260]], .55), .9, 'bp') * ad(.55, .001, .5), 10), 11, .4)], [p, -5, real('0127@.05 d.25 sp1 dr6 f.001/.15')], [p, -4, real('0018@.12|2.74|3.7 d.3 sp1.3 hp700 f.002/.15', v)], [p, -8, sub(130, 48, .35)], [p + .005, -15, st(ring, 7, .5)]], 1.1)
    return pad(rev(gate(y, .4, .11, .3), .8, .02, 7000, 500, mix=.12), 1.1)

@sound(1.8, 'heavy', 0, 2, 3, 'blade on blade: tick, bright clang, long tail')
def clash(v):
    g = G(4 + v); w = 2 ** (g.uniform(-1, 1) * .12); f = np.sort(g.uniform(1500, 9500, 22)); m = modal(1.6, w * np.r_[2217, 3322, 4435, f], np.r_[1.7, 1.3, 1., np.interp(f, [1500, 9500], [.5, .12])], np.r_[1, .9, .7, g.uniform(.2, .6, 22)], v, .003)
    m *= 1 + .35 * np.sin(T * 13 * np.arange(len(m)) / R); sw = fm(w * cv([[0, 1900], [.05, 4400], [1, 4400]], 1.), 1.41, cv([[0, 3], [.2, .3], [1, .01]], 1.)) * ad(1., .001, .8)      # tone jumps up: "chiin"
    spk = grains(.5, np.sort(g.random(30)) ** 2 * .45, lambda q: flt(white(.015, int(q.integers(1e6))), 5500, 'hp') * ad(.015, .0002, .01))
    y = put([[0, -1, tick(v, 3800, 4)], [0, -2, crack(v, 3000, 30)], [0, 0, st(sat(m, 6), 7, .5)], [0, -7, st(sw)], [0, -6, real('3589@.1|1.31|2.39 d.3 sp1.4 hp500 f.001/.2', v)], [0, -9, body(520, 160, .018, .12, 10, .2)], [.015, -15, spk]], 1.8)
    return pad(rev(y, 1.3, .015, 9000, 700, mix=.16), 1.8)

@sound(1.6, 'light', .3, 2, 1, 'blade leaves the sheath and flashes: shaa-KIIN')
def draw(v):
    p = .3; sc = svf(white(p, 3), cv([[0, 2600], [p, 9500]], p), 1.4, 'bp') * cv([[0, .05], [.2, .45], [p - .01, 1], [p, .1]], p) * (.7 + .3 * np.abs(sine(cv([[0, 60], [p, 170]], p))))     # ridges of the sheath
    g = G(5); fr = np.sort(np.r_[4210, 5870, 7340, 9120, g.uniform(4800, 13500, 26)]); r = modal(1.3, fr, np.interp(fr, [4200, 13500], [.95, .3]) * g.uniform(.5, 1, len(fr)), g.uniform(.35, 1, len(fr)), 3, .006) * np.minimum(np.arange(N(1.3)) / N(.012), 1); hs = svf(white(.8, 9), cv([[0, 9500], [.8, 6200]], .8), 1.1, 'bp') * ad(.8, .008, .6)
    z = fm(cv([[0, 4300], [.05, 6900], [.9, 7050]], .9), 1.37, cv([[0, 3.2], [.2, 1.2], [.9, .1]], .9)) * ad(.9, .01, .55)
    y = put([[0, -4, st(sc, 9, .5)], [0, -9, real('0129@.1 d.35 sp1.5 hp900 f.08/.03')], [0, -17, svf(brown(p, 4), 260, .9) * np.hanning(N(p))], [p, -1, tick(3, 5200, 4)], [p - .01, 0, st(r, 7, .5)], [p - .01, -2, st(hs, 9, .6)], [p - .01, -11, st(z)]], 1.6)
    return pad(rev(echo(y, .11, 2, .2, (2500, 11000)), 1.2, .02, 11000, 1200, mix=.18), 1.6)

@sound(.9, 'normal', 0, 5, 4, 'hard fist: tick, crack, short falling body')
def punch(v):
    g = G(v); w = 2 ** (g.uniform(-1, 1) * .1); n = sat(svf(white(.2, 5 + v), w * cv([[0, 5200], [.04, 1500], [.2, 420]], .2), .9, 'bp') * ad(.2, .0003, .13), 11)
    y = put([[0, -3, tick(v, 3600, 4)], [0, 0, crack(v, 2700 * w, 45, 14)], [.001, -2, st(n)], [.0005, -5, body(210 * w, 72, .03, .2, 16) * .6], [0, -1, st(sat(svf(white(.34, 15 + v), w * cv([[0, 4600], [.03, 2700], [.34, 1500]], .34), .8, 'bp') * ad(.34, .0004, .3), 9), 9, .4)], [.002, -8, sub(115, 44, .4)], [0, -5, real('2465@.07 d.16 sp.95 dr6 hp300 f.001/.1', v)], [0, -4, real('0105@.76 d.3 sp.95 hp90 f.001/.2', v)]], .9)
    return gate(y, .5, .16, .4, 6000)

@sound(2.8, 'final', .45, 6, 1, 'last blow: pull, silence, giant hit, aftershock')
def finisher(v):
    p = .45; a = .34; rb = ssaw(drop(220, 73.4, .05, .7), n=5, cents=22) * ad(.7, .001, .7); rb = mbsat(svf(rb, cv([[0, 7000], [.12, 1600], [.7, 260]], .7), 2.2), (6, 14, 10), (-8, 0, 0))
    bl = sat(svf(white(1.2, 2), cv([[0, 12000], [.05, 4200], [.3, 900], [1.2, 200]], 1.2), .8) * ad(1.2, .0005, .95), 14, 'hard'); m = modal(1.6, [1760, 2637, 3520, 5274, 7040], [1.4, 1.2, .9, .6, .3], [.7, 1, .8, .6, .4])
    t = np.arange(N(1.9)) / R; roll = flt(brown(1.9, 3), 500, 'lp') * np.clip(.6 + flt(white(1.9, 31), 12, 'lp') / .015 * .35, .1, 1.6) * ad(1.9, .06, 1.7)
    y = put([[0, -7, st(suck(a, 300, 8000, 4, 2, 1760), 9, .5)], [0, -10, real('1801@.05 d.5 sp.8>1.6 rev f.2/.002')[-N(a):]], [p, 0, tick(2, 3400, 5)], [p, 0, st(bl, 9, .5)], [p, -4, body(260, 62, .045, .5, 18, .8)], [p, -4, st(rb)], [p, -2, sub(140, 36, .9, 10)], [p, -5, real('1808@.0 d.3 sp.6 dr8 hp90 f.001/.2')], [p + .002, -12, st(m, 7, .6)],
             [p + .15, -9, crack(9, 1700, 60, 12)], [p + .15, -8, body(300, 62, .03, .3)], [p + .1, -7, st(mbsat(roll, (2, 14, 6), (-9, 2, 0)))]], 2.8)
    return hole(pad(rev(y, 1.6, .03, 4500, 260, mix=.16), 2.8), a, p)

@sound(2.8, 'heavy', 0, 6, 2, 'explosion: tick, blast, second bubble, long quiet roll')
def explosion(v):
    g = G(8 + v); w = 2 ** (g.uniform(-1, 1) * .1); s = 2.6; bl = sat(svf(white(1.4, 2 + v), w * cv([[0, 13000], [.05, 4000], [.3, 900], [1.4, 260]], 1.4), .8) * ad(1.4, .0005, 1.25), 16, 'hard')
    rough = np.clip(.6 + flt(white(s, 31 + v), 14, 'lp') / .015 * .35, .1, 1.6); roll = flt(brown(s, 3 + v), 700, 'lp') * rough * ad(s, .08, 2.4)
    y = put([[0, -1, tick(v, 3200, 5)], [0, 0, st(bl, 9, .5)], [0, -6, body(230 * w, 55, .05, .6, 18, .9)], [.004, -4, sub(105, 32, 1.3, 10)], [0, -5, real('1138@.02 d.3 sp.8 dr10 hp100 f.001/.2')], [0, -6, real('1807@.0 d.2 sp.4 dr8 hp90 f.001/.2')],
             [.13, -7, sat(svf(white(.5, 9 + v), cv([[0, 4200], [.5, 300]], .5), .8) * ad(.5, .002, .35), 12)], [.13, -9, body(210, 52, .05, .4)], [.04, -5, st(mbsat(roll, (3, 15, 6), (-7, 2, 0)))], [.25, -19, real('1022@16.5|10.05 d1.4 sp1 f.1/.9', v)], [.05, -9, real('1342@.35 d2 sp.9 dr4 f.05/1.4')]], 2.8)
    return pad(rev(y, 1.9, .03, 3500, 220, mix=.16), 2.8)

@sound(3.4, 'heavy', 2.1, 4, 1, 'power gathers, silence, release')
def charge(v):
    s = 2.0; t = np.arange(N(s)) / R; rate = cv([[0, 5], [s, 19]], s); up = cv([[0, .22], [s * .6, .6], [s, 1]], s); pu = pulse(s, rate, .7, .3)
    f = cv([[0, 110], [s, 440]], s); a = svf(ssaw(f, n=5, cents=16) + .6 * ssaw(f * 1.5, n=5, cents=14, seed=3), cv([[0, 420], [s, 7000]], s), cv([[0, 1.2], [s, 3]], s), 'lp'); wob = fm(cv([[0, 440], [s, 1760]], s) * (1 + .5 * np.maximum(0, np.sin(T * np.cumsum(rate) / R)) ** 2), 1., .8)
    n = svf(white(s, 3), cv([[0, 900], [s, 8500]], s), 2, 'bp'); g = G(6); swp = svf(white(s, 13), 900 + 7000 * (np.cumsum(rate) / R % 1 - 1) ** 2, 1.6, 'bp') * up; lowp = sat(np.sin(T * np.cumsum(58 + 60 * np.exp(-(np.cumsum(rate) / R % 1) / .15)) / R) * pu, 12) * up; tw = grains(s, np.sort(g.random(80)) ** .55 * (s - .06), lambda q: bell(note(int(q.integers(6, 14))), .09, .1, 2.76, 1.5) * np.linspace(0, 1, N(.1)) ** 2)
    c = put([[0, 0, st(sat(a * pu, 7) * up, 9, .5)], [0, -7, st(wob * pu * up, 7, .4)], [0, -5, st(n * pu * up, 11, .6)], [0, -3, st(swp, 13, .6)], [0, -7, lowp], [0, -12, tw * up[:, None]], [0, -11, st(flt(white(s, 8), 6000, 'hp') * up * pu)]], s); c[-120:] *= np.linspace(1, 0, 120)[:, None]
    p = 2.1; b = 1.3; bw = svf(ssaw(cv([[0, 220], [.08, 110], [b, 82]], b), n=7, cents=20), cv([[0, 400], [.05, 7500], [.35, 1500], [b, 300]], b), cv([[0, 1.5], [.06, 3.5], [b, 1]], b)) * ad(b, .001, .9)
    y = put([[0, -2, c], [p, -2, tick(4, 3600, 5)], [p, 0, st(mbsat(sat(bw, 10), (4, 12, 8), (-6, 1, 2)))], [p, 0, st(sat(svf(white(b, 5), cv([[0, 11000], [.06, 5000], [b, 500]], b), .9) * ad(b, .0005, .6), 12))], [p, -6, body(260, 62, .05, .4, 16, .8)], [p, -5, sub(130, 40, .7)], [p, -12, st(modal(1.2, [880, 1319, 1760, 2637, 3520], [1, .9, .8, .6, .4], [.8, 1, .9, .7, .5]), 7, .5)]], 3.4)
    return hole(pad(rev(y, 1.2, .02, 7000, 350, mix=.14), 3.4), s, p)

def bell(f, t60=.9, sec=1.2, r=3.5, i=1.6): return fm(f, r, i * ad(sec, .0005, t60 * .35), sec) * ad(sec, .002, t60) + .35 * sine(f * 2.001, sec) * ad(sec, .002, t60 * .5)
def aura_bed(s, seed=0):                     # quick inner pulse 10/s, slow breath 1.25/s like a heartbeat; every rate fits whole into the loop
    t = np.arange(N(s)) / R; pu = pulse(s, 10, .62, .3); br = .72 + .28 * np.sin(T * 1.25 * t - 1.2); turb = np.clip(.75 + flt(white(s, 21 + seed), 9, 'lp') / .012 * .2, .35, 1.4)
    fl = svf(pink(s, 2 + seed), 900 * turb * (1 + .6 * br), 1.1, 'bp') * turb; hi = comb(svf(white(s, 4 + seed), 5200 + 1800 * np.sin(T * 1.25 * t), 1.1, 'bp'), 1.6 + .9 * np.sin(T * .5 * t), .65)
    hum = svf(ssaw(110, s, 5, 14) + .7 * ssaw(164.8, s, 5, 14, 2), 1500 + 900 * br, 2.6); sg = fm(np.full(N(s), 880.) * (1 + .012 * np.sin(T * 5 * t)), 1.5, .9 + .5 * np.sin(T * 1.25 * t))
    return put([[0, 0, st(sat(fl * pu, 8) * br)], [0, -4, st(hi * pu * br, 11, .7)], [0, -7, st(sat(hum, 9) * pu, 7, .4)], [0, -17, st(sg * pu * br, 9, .6)], [0, -11, real(f'1341@.24 d1.2 sp.9 hp200 gr{s}/{int(s * 26)}/.12 f.02/.02')[:N(s)]]], s)
@sound(3., 'quiet', 0, 3, 1, 'aura stays on (loop)', flags=['loop'])
def aura_loop(v): return loopable(aura_bed, 3., .4)
@sound(4.4, 'normal', .1, 4, 1, 'aura: ignites, burns, flares up once, goes out')
def aura(v):
    p = .1; s = 4.4; b = 1.2; bw = svf(ssaw(cv([[0, 330], [.1, 110], [b, 104]], b), n=7, cents=20), cv([[0, 300], [.06, 6500], [.4, 1500], [b, 500]], b), cv([[0, 2], [.06, 3.5], [b, 1.2]], b)) * ad(b, .003, 1.1); bed = aura_bed(3.6, 5); n = len(bed); bed = bed * np.interp(np.arange(n) / R, [0, .25, 1.9, 1.96, 2.4, 3.1, 3.6], [0, 1, 1, 2, 1.1, .8, 0])[:, None]
    wh = sat(svf(white(b, 3), cv([[0, 1500], [.05, 9500], [b, 900]], b), .9) * ad(b, .004, .9), 7)
    y = put([[0, -7, st(suck(p - .02, 800, 7000, 3))], [p, -4, tick(2, 3800, 4)], [p, 0, st(mbsat(sat(bw, 11), (4, 12, 8), (-7, 1, 3)))], [p, -2, st(wh, 9, .6)], [p, -9, body(230, 78, .05, .35)], [p, -10, real('1342@.35 d.9 sp1.1 dr4 hp150 f.002/.6')], [p + .1, -2, bed], [p + 2.05, -5, st(wh[:N(.6)] * np.linspace(1, 0, N(.6)), 9, .6)], [p + 2.05, -9, body(300, 90, .04, .25)]], s)
    return pad(rev(y, .9, .015, 7000, 400, mix=.1), s)

@sound(2.4, 'heavy', 0, 4, 1, 'ray: burst, tone falls from very high, body hums, ends')
def beam(v):
    s = 2.0; t = np.arange(N(s)) / R; f = cv([[0, 5200], [.05, 3100], [.22, 900], [.5, 330], [s, 220]], s); z = fm(f, .5, cv([[0, 5], [.2, 2.4], [s, .9]], s)) * cv([[0, 1], [.3, .5], [.7, .16], [1.5, .1], [s, .005]], s)
    am = .72 + .28 * np.sin(T * 34 * t); e = cv([[0, .9], [.1, 1], [1.45, .8], [s, .005]], s); re = svf(saw(110, s) + saw(111.2, s, .3) + .8 * saw(219, s, .6), 2600 + 1200 * np.sin(T * 2.5 * t), 2); co = comb(mbsat(re, (4, 14, 10), (-9, 2, 5)), 1.5 + .8 * np.sin(T * .6 * t), .7)
    n = svf(white(s, 5), cv([[0, 9000], [.3, 5200], [s, 3000]], s), 1.1, 'bp')
    y = put([[0, -2, tick(3, 4200, 4)], [0, -2, crack(4, 3200, 70)], [0, 0, st(sat(z, 7), 7, .4)], [0, -8, body(260, 70, .05, .4, 14, .7)], [0, -7, st(co * am * e, 9, .4)], [0, -11, st(fshift(co, 87) * am * e, 13, .7)], [0, 0, st(sat(n, 6) * am * e, 11, .7)], [0, -5, st(sat(svf(pink(s, 15), 420, 1, 'bp') * am, 10) * e, 9, .4)], [0, -12, st(fm(cv([[0, 7800], [s, 2100]], s), 1.01, .5) * e, 7, .6)], [0, -14, real('0722@12 d1.8 sp.9 dr6 hp400 f.01/.5')]], 2.4)
    return pad(rev(echo(y, .12, 2, .22, (900, 7000)), 1., .02, 7000, 400, mix=.12), 2.4)

@sound(2.4, 'heavy', 0, 5, 2, 'lightning: metal crack, crackling chain, thunder last and quieter')
def lightning(v):
    g = G(9 + v); s = .95; snap = lambda q: (sine(9000 * (1 - np.linspace(0, 1, N(.01))) ** 2 + 60) + .6 * white(.01, int(q.integers(1e6)))) * np.linspace(1, 0, N(.01)); t0 = np.sort(np.r_[0, .006, g.random(52) ** 1.5 * s * .95]); ch = grains(s, t0, snap, 5 + v)
    hold = np.repeat(g.uniform(1500, 9000, N(s) // 360 + 1), 360)[:N(s)]; gt = np.repeat((g.random(N(s) // 960 + 1) > .36) * 1., 960)[:N(s)]; gt = np.clip(flt(gt, 260, 'lp', 1), 0, 1); e = cv([[0, 1], [.12, .75], [.5, .5], [s, .01]], s)
    bz = svf(saw(np.clip(116 * (1 + .05 * flt(white(s, 5 + v), 40, 'lp') / .02), 60, 240)) + 1.3 * white(s, 6 + v), hold, 3, 'bp') * gt * e; fz = flt(white(s, 12 + v), 5500, 'hp') * gt * e
    thu = flt(brown(1.8, 7 + v), 420, 'lp') * np.clip(.5 + flt(white(1.8, 33 + v), 9, 'lp') / .012 * .4, .05, 1.6) * ad(1.8, .1, 1.7)
    y = put([[0, 0, tick(v, 3000, 5)], [0, 0, crack(v, 3400, 60, 16)], [0, -1, st(sat(bz, 13, 'hard'), 7, .5)], [0, -3, ch], [0, -8, st(fz, 9, .7)], [0, -10, body(260, 66, .04, .25)], [0, -4, st(mbsat(svf(saw(np.full(N(1.3), 61.) * (1 + .03 * np.sin(T * 23 * np.arange(N(1.3)) / R))) * (1 + 2 * white(1.3, 41 + v)), 520, 1.5) * pulse(1.3, 27, .6, .3) * cv([[0, 1], [.5, .8], [1.3, .01]], 1.3), (6, 15, 8)), 9, .4)], [0, -6, real('0952@2.93|2.74 d.35 sp1.2 hp500 f.001/.2', v)], [.02, -9, real('0134@18.6|2.33 d.8 sp1.1 hp500 f.002/.5', v)], [.1, -6, st(mbsat(thu, (3, 14, 6), (-6, 2, 0)))]], 2.4)
    return pad(rev(y, 1.3, .02, 7000, 300, mix=.13), 2.4)

@sound(1.15, 'normal', .26, 3, 2, 'gone and there again: swell cut dead, hole, zip with echo steps')
def flash_step(v):
    p = .22; h = .26; z = .3; w = 1 + .06 * v; zp = sat(svf(white(z, 3 + v), w * cv([[0, 11000], [.05, 4200], [.12, 7000], [z, 1300]], z), 1.3, 'bp') * cv([[0, 1], [.13, .6], [z, .02]], z), 9); tn = fm(w * cv([[0, 6200], [.06, 1500], [z, 700]], z), .5, 1.6) * cv([[0, 1], [.1, .3], [z, .003]], z)
    a = put([[0, 0, st(zp, 9, .5)], [0, -19, tn], [0, -3, st(sat(svf(pink(z, 23 + v), cv([[0, 2400], [z, 380]], z), 1, 'bp') * cv([[0, 1], [.13, .5], [z, .01]], z), 8), 11, .5)], [0, -10, body(150, 74, .03, .12, 10, .2)], [0, -6, tick(v, 5000, 3)]], z)
    return put([[0, -1, st(suck(p, 500, 9500, 2 + v, 1., 0), 9, .6)], [0, -9, real('1801@.02 d.4 sp1.4 rev hp300 f.1/.002')[-N(p):]], [h, 0, steps(a, .15, 4, .42)]], 1.15)

@sound(1.5, 'quiet', .05, 0, 1, 'eye or blade glints: kyu-PIIIN')
def glint(v):
    s = 1.3; sh = .62 + .38 * np.maximum(0, np.sin(T * 12.5 * np.arange(N(s)) / R)); up = cv([[0, .84], [.018, 1], [.35, 1], [.9, 1.05], [s, 1.05]], s); z = lambda f, r, i, t: fm(f * up, r, cv([[0, i * 2], [.12, i], [s, .1]], s)) * ad(s, .0015, t)
    y = put([[0, 0, st(z(2637, 2.0, 1.7, 1.2) * sh, 7, .4)], [.03, -5, st(z(3951, 1.5, 1.2, 1.) * sh, 11, .6)], [.03, -9, modal(1.2, [5274, 7902, 10548], [.8, .5, .3], [1, .8, .5])], [0, -14, tick(2, 7000, 2)], [0, -7, st(svf(white(.8, 4), 7200, .9, 'bp') * sh[:N(.8)] * ad(.8, .02, .7), 11, .6)]], 1.5)
    return pad(rev(echo(y, .13, 3, .25, (3200, 12000)), 1.6, .02, 11000, 1200, mix=.2), 1.5)

@sound(3., 'normal', 0, 4, 1, 'menace: go go go go', flags=['loop'])
def gogogo(v):
    def f(s):
        t = np.arange(N(s)) / R; p = t * 4 % 1; e = np.minimum(p / .05, 1) * np.exp(-p * 2.6); to = sat(np.sin(T * np.cumsum(66 + 75 * np.exp(-p / .1)) / R) * e, 18); gr = sat(svf(pink(s, 5), 420 + 700 * e, 1.6, 'bp') * (.12 + e) * np.clip(.6 + flt(white(s, 6), 42, 'lp') / .027 * .5, 0, 2), 14)
        grl = svf(ssaw(73.4, s, 5, 25), 260 + 900 * e, 3.5) * (.15 + e); return put([[0, -4, mbsat(to, (4, 18, 6), (-8, 3, 0))], [0, 0, st(gr, 9, .4)], [0, -3, st(sat(grl, 12))], [0, -14, real(f'3113@2.18 d3.6 sp1 hp120 f.05/.05')[:N(s)]]], s)
    return loopable(f, 3., .4)

@sound(2.6, 'normal', 1.55, 3, 1, 'magic circle: rings turn and lock, each tone higher, then it stands')
def magic_circle(v):
    s = 1.6; L = []; t = .0; i = 0
    while t < 1.42:                          # quick upward chirps, ever closer, climbing the scale
        d = .15; a = note(i // 2 + 2, 220); c = fm(cv([[0, a * 1.5], [d, a * 4]], d), 1., .9) * cv([[0, .05], [.012, 1], [d, .02]], d); k = min(1, .45 + t * .5); L += [[t, -7 + 6 * k - 3, st(sat(c, 4), 7, .4), (-1) ** i * .35], [t, -15 + 3 * k, tick(i, 3000, 4)]]; t += .16 * .955 ** i; i += 1
    ai = svf(white(s, 3), cv([[0, 900], [s, 7500]], s), 1.6, 'bp') * cv([[0, .03], [s - .05, 1], [s, .02]], s); pn = .8 * np.sin(T * np.cumsum(cv([[0, 1.2], [s, 5]], s)) / R); ai = np.stack([ai * (1 - pn), ai * (1 + pn)], 1); p = 1.55
    ch = [440, 659.3, 880, 1318.5, 1760, 2637]; cr = sum(bell(f, 1.1, 1., 2., 1.1) * a for f, a in zip(ch, (.8, 1, .9, .7, .5, .35)))
    y = put(L + [[0, -9, ai], [p, -4, tick(5, 3600, 4)], [p, -1, st(cr, 7, .5)], [p, -7, body(200, 82, .04, .3, 12, .5)], [p, -7, st(sat(svf(white(.5, 6), cv([[0, 9000], [.5, 1200]], .5), 1) * ad(.5, .001, .4), 6))]], 2.6)
    return pad(rev(echo(y, .16, 3, .36, (900, 9000)), 1.5, .02, 9000, 500, mix=.18), 2.6)

def lufsm(y): z = np.vstack([y, np.zeros((R // 2, 2))]); return D.loud(z)[0]
def momentary(y):                            # loudest .4 s, the way players feel a hit
    from scipy.signal import lfilter
    k = lfilter([1, -2, 1], [1, -1.99004745483398, .99007225036621], lfilter([1.53512485958697, -2.69169618940638, 1.19839281085285], [1, -1.69065929318241, .73248077421585], np.vstack([y, np.zeros((N(.4), 2))]), axis=0), axis=0); w = N(.4); c = np.cumsum(np.vstack([np.zeros((1, 2)), k ** 2]), 0); return -.691 + 10 * np.log10(((c[w:] - c[:-w]) / w).sum(1).max() + 1e-12)
def make(a):
    n, v, lib, out = a; global LIB; LIB = lib; r = REC[n]; loop = 'loop' in r['flags']; y = r['f'](v)[:N(r['sec'])]; y = pad(y, r['sec']); goal = LEVEL[r['level']] + min(0, 7 * np.log10(r['sec'] / .4)); c = r['clip']      # a sound of .1 s cannot fill the .4 s window
    y = _m2(y) if loop else master(y, c)
    for _ in range(8):                       # a phone adds left and right: what is opposite would vanish
        if np.corrcoef(y[:, 0], y[:, 1])[0, 1] > .4: break
        m = y.mean(1, keepdims=True); y = m + (y - m) * .75
    for _ in range(7):                       # up to the level of its class; what does not fit is clipped softly, never more than 7 dB
        m = momentary(y); need = goal - m
        if need < .3: y = y * db(need); break
        if _ > 5: break
        y = K.limit(y * db(min(need, 3)), .87) if loop else np.stack([over(y[:, k] * db(min(need, 2)), np.tanh) for k in (0, 1)], 1); y = y / max(1, np.abs(y).max() / .87)
    q = np.abs(y).max(1); os.makedirs(out, exist_ok=True); o = f'{out}/' + (f"{r['group']}/" if r['group'] != 'anime' else '') + n + (f'_{v + 1}' if r['var'] > 1 else ''); os.makedirs(os.path.dirname(o), exist_ok=True); raw = y.astype('<f4').tobytes()
    for e, k in (('.wav', ['-c:a', 'pcm_s16le']), ('.ogg', ['-c:a', 'libvorbis', '-q:a', '6'])): subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(R), '-ac', '2', '-i', '-', *k, o + e], input=raw, check=True)
    F = np.abs(np.fft.rfft(y.mean(1))) ** 2; f = np.fft.rfftfreq(len(y), 1 / R); b = [round(100 * F[(f >= a) & (f < z)].sum() / F.sum()) for a, z in ((0, 120), (120, 500), (500, 2000), (2000, 6000), (6000, 24000))]
    return dict(name=n, v=v + 1, file=o + '.wav', sec=round(len(y) / R, 2), momentary=round(float(momentary(y)), 1), peak=round(20 * np.log10(float(q.max())), 1), hit=r['hit'], bands=b, goal=round(goal, 1), group=r['group'], flags=r['flags'], level=r['level'], mono=round(float(np.corrcoef(y[:, 0], y[:, 1])[0, 1]), 2), seam=round(float(np.abs(y[0] - y[-1]).max()), 3), what=r['what'])
def loopable(fn, s, x=.5): y = fn(s + x); h = N(x); w = np.sqrt(np.linspace(0, 1, h))[:, None]; n = N(s); o = y[:n].copy(); o[:h] = o[:h] * w + y[n:n + h] * w[::-1]; return o
def _m2(y): n = len(y); z = np.vstack([y] * 3); z = z / np.abs(z).max() * db(3); z = np.stack([over(z[:, c], np.tanh) for c in (0, 1)], 1); z = sosfilt(butter(2, 28, 'hp', fs=R, output='sos'), z, axis=0)[n:2 * n]; return z / np.abs(z).max() * .84
def main():
    c, a = (sys.argv[1:2] or [''])[0], sys.argv[2:]
    if c == 'list': [print(f"{n:14} {r['sec']:4} s {r['level']:7} {r['var']} takes  {r['what']}") for n, r in REC.items()]
    elif c == 'build':
        from multiprocessing import Pool
        J = [(n, v, a[0], a[1]) for n, r in REC.items() if not a[2:] or n in a[2:] for v in range(r['var'])]; assert J, 'no such sound'
        with Pool(os.cpu_count()) as P: L = P.map(make, J, chunksize=1)
        p = f'{a[1]}/report.json'; old = json.load(open(p)) if os.path.exists(p) else []; k = {(r['name'], r['v']) for r in L}; json.dump([r for r in old if (r['name'], r['v']) not in k] + L, open(p, 'w'), indent=0)
        for r in L: print(f"{r['name']:13}{r['v']} {r['sec']:5} s  loud {r['momentary']:6}  peak {r['peak']:5}  <120/500/2k/6k/> {r['bands']}  mono {r['mono']}" + (f"  seam {r['seam']}" if 'loop' in r['flags'] else ''))
    else: print(__doc__)
if __name__ == '__main__': main()
