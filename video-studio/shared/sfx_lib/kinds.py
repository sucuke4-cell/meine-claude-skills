"""Lightning of different kinds, times fit VfxKit/Bolts.luau (0 s = start of the effect; the cuts are in cuts.py). Each kind has its own material, so each sounds different with closed eyes:
sky = one hard thunder | arc = current that crawls | black = low growl, tearing, reversed air"""
from .base import *
P = lambda *i: [note(j) for j in i]          # P(0)=440 A, 1=C, 2=D, 3=E, 4=G, 5=A ...
def swish(v, s=1, f=5200, n=.22, at=.07, q=1.1): w = va(v); return air(n, at, [[0, f * .32 * w], [at * .8, f * 1.5 * w], [at, f * .75 * w], [n * .75, f * w], [n, f * .5]], q, 3 + v, wd=.4, d=7)      # pitch dips and comes back: a blade
wet = lambda sec, seed, f=1900, a=.05: st(sat(svf(pink(sec, seed) * np.clip(1 + flt(white(sec, seed + 7), 34, 'lp') / .03 * .5, .15, 2.2), cv([[0, f * 1.9], [.12, f], [sec, f * .32]], sec), .8, 'bp') * ad(sec, a, sec * .9), 6), 13, .6)
def brush(sec, seed, t0=2600): n = N(sec); br = np.clip(flt(white(sec, seed + 3), 170, 'lp') / .06 * .8 + .5, 0, 2.2); return st(sat(svf(white(sec, seed) * br, cv([[0, t0 * .7], [sec * .35, t0 * 1.7], [sec, t0]], sec), 1., 'bp') * cv([[0, .02], [sec * .22, 1], [sec * .6, .7], [sec, .002]], sec), 6), 8, .4)      # bristles that rattle over paper
