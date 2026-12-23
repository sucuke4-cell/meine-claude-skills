"""Pictures for cinematic scenes (streak bands, cracks, planet, billowing fire, sea, moon, scales). python3 cine_textures.py <out folder> [name ...]
All drawn from filtered noise, tileable where it matters. White ones are tinted later; fire/planet/sea/scales carry colour."""
import numpy as np, sys, os
from PIL import Image, ImageDraw, ImageFilter
out = sys.argv[1]; want = sys.argv[2:]; os.makedirs(out, exist_ok=True)
def noise(h, w, beta=1.6, ax=1, ay=1, seed=0, lo=0):    # tileable; ax > 1 stretches along x; lo removes blobs bigger than 1/lo
    r = np.random.default_rng(seed); fy = np.fft.fftfreq(h)[:, None] * h * ay; fx = np.fft.rfftfreq(w)[None] * w * ax
    f = np.sqrt(fx ** 2 + fy ** 2); f[0, 0] = 1e9; n = np.fft.irfft2(np.fft.rfft2(r.standard_normal((h, w))) / np.maximum(f, 1) ** beta * (f >= lo), s=(h, w)); n -= n.mean(); return n / n.std()
sm = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def save(n, a, rgb=None):
    a = np.clip(a, 0, 1); c = np.ones(a.shape + (3,)) if rgb is None else np.clip(rgb, 0, 1)
    Image.fromarray((np.dstack([c, a]) * 255).astype('uint8')).save(f'{out}/{n}.png', optimize=True)
def warp(n, dx, dy): h, w = n.shape; Y, X = np.mgrid[0:h, 0:w]; return n[(Y + dy).astype(int) % h, (X + dx).astype(int) % w]
def grad(x, stops): x = np.clip(x, 0, 1); return np.dstack([np.interp(x, [s[0] for s in stops], [s[1][i] for s in stops]) for i in range(3)])
def lines(draw, S):                                        # anti-aliased drawing at 2x
    im = Image.new('L', (S * 2, S * 2)); draw(ImageDraw.Draw(im), S * 2); return np.asarray(im.resize((S, S), 3)) / 255.
def streaks():
    v = np.linspace(-1, 1, 256)[:, None]; a = noise(256, 1024, 1.15, 14, 1, 1); b = noise(256, 1024, .9, 26, 1, 2); e = np.clip(1.15 - np.abs(v) ** 2.2 * 1.2, 0, 1)
    save('band_streaks', (sm(-.1, 1.5, a) * .75 + sm(.7, 1.9, b) * .8) * e)
    save('band_silk', sm(-.9, 1.6, noise(256, 1024, 1.5, 9, 1, 3, 4)) * np.clip(1.1 - np.abs(v) ** 3, 0, 1) ** 1.2)
    save('band_core', np.exp(-(v * 3.2) ** 2) * np.ones((1, 64)) * .9 + np.exp(-(v * 9) ** 2))
def cracks():
    r = np.random.default_rng(5)
    def d(g, S):
        def go(x, y, an, L, w, dep):
            pts = [(x, y)]; n = max(3, int(L * 14))
            for i in range(n):
                an += r.normal(0, .33); st = L / n * S; x += np.cos(an) * st; y += np.sin(an) * st; q = w * (1 - i / n * .8); g.line([pts[-1], (x, y)], fill=int(255 * min(1, .35 + .65 * (1 - i / n))), width=max(1, int(q))); pts.append((x, y))
                if dep and r.random() < .3: go(x, y, an + r.choice([-1, 1]) * r.uniform(.5, 1.1), L * (1 - i / n) * .6, q * .7, dep - 1)
        for k in range(15): go(S / 2, S / 2, k / 15 * 6.283 + r.normal(0, .12), r.uniform(.33, .48), S / 170, 2)
    a = lines(d, 1024); gl = np.asarray(Image.fromarray((a * 255).astype('uint8')).filter(ImageFilter.GaussianBlur(7))) / 255.; Y, X = np.mgrid[-1:1:1024j, -1:1:1024j]; R = np.hypot(X, Y); save('floor_cracks', (a + gl * .9 + np.exp(-(R * 7) ** 2)) * sm(1, .75, R))
def planet():
    H, W = 1024, 2048; n = noise(H, W, 1.9, 1.6, 1, 7); f = noise(H, W, 1.0, 1, 1, 8); r = np.random.default_rng(9); hgt = n * .6 + f * .12; Y, X = np.mgrid[0:H, 0:W]
    for _ in range(110):
        cx, cy, R = r.uniform(0, W), r.uniform(60, H - 60), 8 + 60 * r.random() ** 4; dx = (X - cx + W / 2) % W - W / 2; d = np.hypot(dx, Y - cy) / R; hgt += np.where(d < 1.35, -1.0 * np.exp(-(d / .75) ** 6) + .75 * np.exp(-((d - 1) / .16) ** 2), 0)
    s = (np.roll(hgt, 2, 1) - np.roll(hgt, -2, 1)) * .8 + (np.roll(hgt, 2, 0) - np.roll(hgt, -2, 0)) * .8; st = noise(H, W, 2.0, 3.6, 1, 13, 6) + f * .12; v = np.clip(.62 + n * .10 - .5 * sm(.0, 1.1, st) + s * .55, 0, 1); save('planet_red', np.ones((H, W)), grad(v, [(0, (.03, 0, 0)), (.35, (.24, 0, .01)), (.6, (.62, .01, .02)), (1, (1, .22, .16))]))
    n = noise(1024, 1024, 1.7, 1, 2.2, 11); f = noise(1024, 1024, 1.1, 1, 2, 12); y, x = np.mgrid[-1:1:1024j, -1:1:1024j]; R = np.hypot(x, y); v = .38 + n * .13 + f * .07 + sm(.93, 1, R + n * .02) * .45 - .05; save('planet_inner', np.ones((1024, 1024)), grad(v, [(0, (.10, 0, .02)), (.4, (.55, .01, .1)), (.62, (.95, .1, .3)), (.8, (1, .45, .75)), (1, (1, .9, 1))]))
    a = np.zeros((1024, 2048)); im = Image.new('L', (2048, 1024)); g = ImageDraw.Draw(im); r = np.random.default_rng(3)
    def go(x, y, an, L, w, dep):
        for i in range(L):
            an += r.normal(0, .5); nx, ny = x + np.cos(an) * 14, y + np.sin(an) * 14; g.line([(x, y), (nx, ny)], fill=255, width=max(1, int(w * (1 - i / L * .7)))); x, y = nx, ny
            if dep and r.random() < .14: go(x, y, an + r.choice([-1, 1]) * .9, L // 2, w * .7, dep - 1)
    for _ in range(34): go(r.uniform(0, 2048), r.uniform(100, 924), r.uniform(0, 6.28), 18, 3, 1)
    a = np.asarray(im) / 255.; save('planet_veins', a + np.asarray(im.filter(ImageFilter.GaussianBlur(6))) / 255. * .6)
def billow():                                             # 4x4 fire cloud: heat eats itself away, colours baked in (white -> yellow -> orange -> dark red)
    for nm, st in (('fire', [(0, (.12, .0, .0)), (.25, (.6, .05, 0)), (.5, (1, .33, .02)), (.72, (1, .72, .12)), (1, (1, .97, .7))]), ('smoke', [(0, (.35, .35, .35)), (1, (1, 1, 1))])):
        A = np.zeros((1024, 1024)); C = np.zeros((1024, 1024, 3)); y, x = np.mgrid[-1:1:256j, -1:1:256j]; n1 = noise(512, 512, 1.55, 1, 1, 21); n2 = noise(512, 512, 1.15, 1, 1, 22); w = noise(512, 512, 2.0, 1, 1, 23)
        for i in range(16):
            k = i / 15; q = 16 + 10 * k; a = warp(n1, w * q, np.roll(w, 99, 1) * q + i * 7)[128:384, 128:384]; b = warp(n2, w * q * .8, np.roll(w, 55, 0) * q + i * 11)[128:384, 128:384]
            R = np.hypot(x, y * 1.03); den = 1.05 - R * 1.55 + a * .20 + b * .07; den = den * (.55 + .6 * sm(0, .25, k)) - sm(.35, 1, k) * .55; al = sm(.02, .2, den) * sm(1, .86, R); heat = np.clip(den * 1.15 + .12 * a + .1 * b + .15 - k * .4, 0, 1)
            r0, c0 = i // 4 * 256, i % 4 * 256; A[r0:r0 + 256, c0:c0 + 256] = al * (1 - sm(.85, 1.05, k)); C[r0:r0 + 256, c0:c0 + 256] = grad(heat, st)
        save(f'flip_billow_{nm}_4x4', A, C)
def sea():
    n = noise(1024, 1024, 1.75, 1, .5, 31, 6); m = noise(1024, 1024, 1.5, 1, .6, 32, 5); rid = 1 - np.abs(warp(n, m * 14, m * 6)); l = sm(.86, .99, rid) * sm(-.2, 1.2, m); d = sm(-1.5, 1.8, n)
    save('sea_lines', np.ones((1024, 1024)), grad(d, [(0, (.004, .012, .07)), (.55, (.01, .05, .2)), (1, (.03, .15, .42))]) + l[..., None] * np.array([.35, .75, 1]) * .95)
    f = noise(256, 1024, 1.2, 1.5, 1, 33); v = np.linspace(0, 1, 256)[:, None]; e = v * 1.7 - .55 + f * .18; save('sea_foam', sm(-.02, .06, e) * sm(1, .8, v + .0) * .9 + sm(0, .5, e) * .3 * 0, np.dstack([sm(.1, .5, np.abs(f)) * .5 + .45, np.full_like(f, .93), np.ones_like(f)]))
    n = noise(1024, 2048, 1.75, 1, 2, 35, 7); f = noise(1024, 2048, 1.2, 1.3, 1, 36); d = n + f * .25; v = sm(-.1, .15, d) * .5 + sm(.55, .7, d) * .5; save('night_clouds', sm(-.15, .1, d) * .95, grad(v, [(0, (.02, .05, .2)), (.5, (.012, .02, .075)), (1, (.09, .13, .3))]))
    y, x = np.mgrid[-1:1:512j, -1:1:512j]; R = np.hypot(x, y); n = noise(512, 512, 1.9, 1, 1, 37); f = noise(512, 512, 1.2, 1, 1, 38); save('moon', sm(.93, .90, R) + np.clip(1 - R, 0, 1) * 0, grad(.75 + n * .13 + f * .05 - R ** 4 * .15, [(0, (.2, .26, .8)), (.6, (.5, .6, 1)), (1, (1, 1, 1))]))
    im = Image.new('RGB', (1024, 1024), (9, 12, 58)); g = ImageDraw.Draw(im); r = np.random.default_rng(4)      # dragon scales, tileable
    for j in range(17, -2, -1):
        for i in range(-1, 9):
            x, y, w, h = i * 128 + (j % 2) * 64, j * 64, 128, 118; k = r.uniform(.75, 1.25); pts = [(x, y), (x + w * .5, y - 10), (x + w, y), (x + w * .9, y + h * .6), (x + w / 2, y + h), (x + w * .1, y + h * .6)]; g.polygon(pts, fill=tuple(int(c * k) for c in (22, 28, 102))); g.polygon([(x + w * .5, y), (x + w, y), (x + w * .9, y + h * .6), (x + w / 2, y + h)], fill=tuple(int(c * k) for c in (13, 16, 66))); g.line([pts[5], pts[4], pts[3]], fill=(78, 110, 235), width=3)
    im.save(f'{out}/scales.png')
def cloth():
    n = noise(512, 1024, 2.0, 1.6, 1, 41, 3); m = noise(512, 1024, 1.6, 3, 1, 42); w = warp(n, m * 40, m * 20); rid = 1 - np.abs(np.sin(w * 3.1)); f = noise(512, 1024, 1.0, 3, 1, 43); g = sm(1.9, 2.6, noise(512, 1024, .9, 1, 1, 44)); hol = sm(-1.75, -1.55, noise(512, 1024, 2.4, 1.3, 1, 45)); v = .3 + w * .1 + rid * .2 + f * .05
    c = grad(v, [(0, (.02, .02, .2)), (.4, (.1, .1, .62)), (.62, (.2, .3, .95)), (.8, (.15, .7, .85)), (1, (.8, .95, 1))]) + sm(.9, 1, rid)[..., None] * np.array([.7, .6, 1]) * .8; c = c * (1 - g[..., None]) + g[..., None] * np.array([1, .75, .2]); save('cloth_flow', hol * .92, c)
    fl = noise(512, 512, 1.6, 2, 1, 47, 4); ff = noise(512, 512, 1.2, 2, 1, 48, 4); save('fire_flow', sm(-.7, .6, fl), grad(.5 + fl * .22 + ff * .08, [(0, (.35, .02, 0)), (.4, (.95, .2, 0)), (.7, (1, .6, .08)), (1, (1, .95, .6))]))
def puff():                                               # 4x4 cartoon billow: soft balls melted together, hot yellow in the folds, dark at the outer rim; breaks up into smaller balls
    y, x = np.mgrid[-1:1:256j, -1:1:256j]; w1 = noise(256, 256, 2.4, 1, 1, 61, 2); w2 = noise(256, 256, 2.4, 1, 1, 62, 2); f = noise(256, 256, 2.0, 1, 1, 63, 5); r = np.random.default_rng(64); B = [(r.uniform(0, 6.283), r.uniform(0, 1) ** .6, r.uniform(.6, 1.15), r.uniform(0, 1)) for _ in range(30)]
    sets = dict(fire=[(0, (.20, .01, 0)), (.25, (.62, .07, 0)), (.5, (.98, .28, .01)), (.72, (1, .52, .04)), (.88, (1, .78, .20)), (1, (1, .95, .60))], smoke=[(0, (.10, .10, .10)), (.5, (.48, .48, .48)), (1, (1, 1, 1))]); A = np.zeros((1024, 1024)); C = {k: np.zeros((1024, 1024, 3)) for k in sets}
    for i in range(16):
        k = i / 15; X = x + np.roll(w1, i * 3, 0) * .05; Y = y + np.roll(w2, i * 3, 0) * .05; H = np.zeros((256, 256)); S = H.copy(); L = H.copy(); e = 1 - (1 - k) ** 2
        for an, q, sz, z in B:
            q2 = q * (.42 + .22 * e); R = .30 * sz * (.62 + .55 * sm(0, .3, k)) * (1 - sm(.35 + .4 * z, 1.08, k)); cx, cy = np.cos(an) * q2, np.sin(an) * q2 - .06 * e; d2 = ((X - cx) ** 2 + (Y - cy) ** 2) / max(R, .01) ** 2; h = np.clip(1 - d2, 0, 1) ** .5; wgt = np.exp(5 * (h + z * .8)) * (h > 0); S += wgt; L += wgt * (.5 + .34 * ((X - cx) * -.45 + (cy - Y) * .9) / max(R, .01) + .16 * h); H = np.maximum(H, h)
        lum = L / np.maximum(S, 1e-6); lum = lum + .10 * (1 - np.hypot(x, y)) + .05 * f + .16 - .34 * k; al = sm(.10, .34, H); r0, c0 = i // 4 * 256, i % 4 * 256; T = np.s_[r0:r0 + 256, c0:c0 + 256]; A[T] = al * sm(1, .95, np.hypot(x, y))
        for n, st in sets.items(): C[n][T] = grad(lum - .18 * (1 - sm(.1, .7, H)), st)
    for n in sets: save(f'flip_puff_{n}_4x4', A, C[n])
def tongue():                                             # 4x4 torn tongue, tip up: fire, and water with white edges. Use it with stretch (points along the flight)
    y, x = np.mgrid[1:-1:256j, -1:1:256j]; n1 = noise(512, 512, 1.9, 1, 2.6, 71, 3); n2 = noise(512, 512, 1.5, 1, 3.2, 72, 6); w = noise(512, 512, 2.3, 1, 1.4, 73); n3 = noise(512, 512, 2.7, 1, 2.2, 74, 3); n4 = noise(512, 512, 2.6, 1, 2.6, 75, 6); F1 = np.zeros((1024, 1024)); CF = np.zeros((1024, 1024, 3)); F2 = F1.copy(); CW = CF.copy()
    for i in range(16):
        k = i / 15; q = 12; a = warp(n1, w * q, np.roll(w, 99, 1) * q + i * 13)[128:384, 128:384]; b = warp(n2, w * q, np.roll(w, 55, 0) * q + i * 19)[128:384, 128:384]; u = (y + 1) / 2; wd = .78 * np.sin(np.clip(u * .86 + .12, 0, 1) * np.pi) ** .8 * (1 - u * .45); d = (1 - np.abs(x + .12 * np.sin(u * 5 + i * .5) * u) / np.maximum(wd, .02)) * .75 + a * .30 + b * .14 - u ** 2 * .35 - sm(.3, 1, k) * (.55 + u * .4); edge = sm(1, .88, np.abs(x)) * sm(0, .1, u) * sm(1, .92, u)
        r0, c0 = i // 4 * 256, i % 4 * 256; S = np.s_[r0:r0 + 256, c0:c0 + 256]; F1[S] = sm(.02, .28, d) * edge; CF[S] = grad(np.clip(d * .95 - u * .25 + .22 - k * .28 + b * .07, 0, 1), [(0, (.10, .01, .02)), (.25, (.50, .06, 0)), (.5, (1, .34, .02)), (.75, (1, .72, .10)), (1, (1, .97, .62))])
        a = .5 * a + .7 * warp(n3, w * q, np.roll(w, 99, 1) * q + i * 13)[128:384, 128:384]; b = .55 * b + .6 * warp(n4, w * q, np.roll(w, 55, 0) * q + i * 19)[128:384, 128:384]; d = (1 - np.abs(x + .12 * np.sin(u * 5 + i * .5) * u) / np.maximum(wd, .02)) * .8 + a * .34 + b * .2 - u ** 2 * .35 - sm(.3, 1, k) * (.55 + u * .4); F2[S] = sm(.02, .08, d) * edge; l = sm(.13, .03, np.abs(d - .08)) * .8 * sm(.30, .75, u) + sm(.90, 1, 1 - np.abs(a)) * .3; CW[S] = np.clip(grad(np.clip(.12 + u * .62 + a * .15 + b * .1, 0, 1), [(0, (.01, .06, .20)), (.45, (.02, .34, .50)), (.8, (.20, .78, .86)), (1, (.75, 1, 1))]) + l[..., None] * np.array([.75, .95, 1]), 0, 1)
    save('flip_tongue_fire_4x4', F1, CF); save('flip_tongue_water_4x4', F2, CW)
def paint():                                              # painted sea (long flowing strokes), day clouds, dark thunder clouds, silk with fine seams and holes
    m = noise(1024, 1024, 2.4, 1, 1, 81, 2); o = noise(1024, 1024, 2.0, 2.2, .8, 82, 3); f = noise(1024, 1024, 1.7, 2.6, 1, 83, 5); a = warp(o, m * 26, m * 44); b = warp(f, m * 20, m * 60); r1 = 1 - np.abs(a); r2 = 1 - np.abs(b); mask = sm(-.5, 1.3, noise(1024, 1024, 2.0, 1.5, 1, 84, 2)); L = sm(.90, 1, r1) * mask + sm(.90, 1, r2) * .55 * mask ** 1.5; T = sm(.45, 1, r1) * mask
    save('sea_paint', np.ones((1024, 1024)), grad(sm(-1.6, 2, a + b * .4), [(0, (.004, .012, .05)), (.5, (.010, .035, .12)), (1, (.02, .09, .24))]) + T[..., None] * np.array([.015, .13, .27]) + L[..., None] * np.array([.42, .80, 1]) * .95)
    n = noise(1024, 2048, 2.1, 1, 1.5, 85, 5); g = noise(1024, 2048, 1.6, 1, 1.4, 86, 9); d = n + g * .35; save('day_clouds', sm(.45, 1.7, d) * .92, grad(sm(.3, 2.4, d), [(0, (.80, .93, 1)), (1, (1, 1, 1))]))
    n = noise(1024, 2048, 1.9, 1, 1.7, 87, 6); g = noise(1024, 2048, 1.35, 1, 1.4, 88, 9); d = n + g * .34; l = sm(.02, .16, d) * (1 - sm(.2, .9, d)); save('night_clouds2', sm(-.02, .10, d) * .97, grad(np.clip(.22 + l * .55 + g * .10 + sm(.6, 1.6, d) * .2, 0, 1), [(0, (.012, .018, .05)), (.4, (.04, .055, .14)), (1, (.22, .27, .46))]))
    n = noise(512, 1024, 2.2, 1.5, 1, 91, 3); m = noise(512, 1024, 1.9, 2.6, 1, 92, 2); w = warp(n, m * 34, m * 16); r = np.abs(np.sin(w * 4.2)); s1 = sm(.93, 1, 1 - r); f = noise(512, 1024, 1.3, 4, 1, 93); c2 = noise(512, 1024, 2.4, 1.2, 1, 94, 2); hol = sm(-1.15, -1.05, c2 + f * .06); rim = sm(-.78, -1.05, c2 + f * .06) * hol; glit = sm(2.1, 2.7, noise(512, 1024, .8, 1, 1, 95)) * sm(.2, 1, m)
    v = np.clip(.34 + w * .13 + f * .07, 0, 1); c = grad(v, [(0, (.015, .01, .10)), (.35, (.05, .04, .36)), (.6, (.11, .12, .66)), (.82, (.10, .45, .72)), (1, (.55, .90, 1))]) + (s1 * (.35 + .65 * sm(-.5, 1.2, m)) + rim * .9)[..., None] * np.array([.82, .78, 1]); c = c * (1 - glit[..., None]) + glit[..., None] * np.array([1, .8, .3]); save('silk', hol * np.clip(.62 + s1 * .4 + rim + w * .1, 0, 1), c)
F = dict(streaks=streaks, cracks=cracks, planet=planet, billow=billow, sea=sea, cloth=cloth, puff=puff, tongue=tongue, paint=paint)
if __name__ == '__main__': [F[k]() for k in (want or F)]
