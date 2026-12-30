"""frames -> film: python film_cut.py OUT.mp4 shot,shot,...   plate + animated box (soft edge) -> optical-flow in-betweens (12 -> 24 fps) -> film finish -> slow camera drift -> rain -> captions -> mp4 with sound"""
import sys, os, json, subprocess, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.argv_ = sys.argv
import numpy as np, cv2, ast, re
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import gaussian_filter as G
HERE = os.path.dirname(os.path.abspath(__file__)); EP = HERE + '/../episodes/voice1/'; FR = (os.environ.get('FILM3D_WORK', '/home/user/v1work') + '/frames/'); W, H = 720, 1280; TL = json.load(open(EP + 'timeline.json')); VO = TL['vo']; WD = json.load(open(EP + 'words.json'))
def rgb(p): return cv2.cvtColor(cv2.imread(p, cv2.IMREAD_COLOR), cv2.COLOR_BGR2RGB).astype(np.float32) / 255
class Shot:
    def __init__(s, n):
        d = FR + n + '/'; s.d = d; s.still = not os.path.exists(d + 'meta.json')
        if s.still: s.plate = rgb(d + 'plate.png'); return
        m = json.load(open(d + 'meta.json')); s.d = d; s.F = m['frames']; s.plate = rgb(d + 'plate.png'); h, w = s.plate.shape[:2]; f = rgb(f'{d}f{s.F[0]:04d}.png'); bh, bw = f.shape[:2]; x0 = int(round(m['box'][0] * w)); y1 = int(round((1 - m['box'][1]) * h)); y0 = y1 - bh
        best = None        # exact pixel position of the box: best match with the plate (frame 0 is the same picture)
        for dy in range(-2, 3):
            for dx in range(-2, 3):
                yy, xx = y0 + dy, x0 + dx
                if yy < 0 or xx < 0 or yy + bh > h or xx + bw > w: continue
                e = np.abs(s.plate[yy:yy + bh, xx:xx + bw] - f).mean(); best = min(best or (9,), (e, yy, xx))
        _, s.y, s.x = best; a = np.ones((bh, bw), np.float32); k = 26
        r = np.linspace(0, 1, k, dtype=np.float32) ** 1.; 
        if s.x > 0: a[:, :k] *= r
        if s.x + bw < w: a[:, -k:] *= r[::-1]
        if s.y > 0: a[:k] *= r[:, None]
        if s.y + bh < h: a[-k:] *= r[::-1, None]
        s.a = a[..., None]; s.c = {}; s.bw, s.bh = bw, bh; s.dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); print(n, 'match error', round(float(best[0]), 4))
    def fit(s, f):
        """a later run can round the box one pixel differently: put that frame back on the plate at its best position"""
        h, w = f.shape[:2]
        if (h, w) == (s.bh, s.bw): return f
        P = s.plate; best = min((float(np.median(np.abs(P[y:y + h, x:x + w] - f))), y, x) for y in range(max(0, s.y - 2), s.y + 3) for x in range(max(0, s.x - 2), s.x + 3) if y + h <= P.shape[0] and x + w <= P.shape[1]); o = P.copy(); o[best[1]:best[1] + h, best[2]:best[2] + w] = f; return o[s.y:s.y + s.bh, s.x:s.x + s.bw].copy()
    def box(s, i):
        if i not in s.c: s.c = {k: v for k, v in s.c.items() if abs(k - i) < 5}; s.c[i] = s.fit(rgb(f'{s.d}f{i:04d}.png'))
        return s.c[i]
    def at(s, i):
        if s.still: return s.plate.copy()
        i = min(i, s.F[-1]); 
        if i in s.F: b = s.box(i)
        else:
            j = max(k for k in s.F if k < i); q = min(k for k in s.F if k > i); A, B = s.box(j), s.box(q); g = lambda z: (cv2.cvtColor(z, cv2.COLOR_RGB2GRAY) ** .6 * 255).astype(np.uint8); w = (i - j) / (q - j); f = s.dis.calc(g(A), g(B), None); r = s.dis.calc(g(B), g(A), None); y, x = np.mgrid[0:s.bh, 0:s.bw].astype(np.float32)
            a = cv2.remap(A, x - f[..., 0] * w, y - f[..., 1] * w, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); c = cv2.remap(B, x - r[..., 0] * (1 - w), y - r[..., 1] * (1 - w), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); b = a * (1 - w) + c * w
        o = s.plate.copy(); R = o[s.y:s.y + s.bh, s.x:s.x + s.bw]; R[:] = R * (1 - s.a) + b * s.a; return o
def need(n, thr=.10):
    """in-betweens the optical flow cannot do cleanly (fast hands, blinks): both warps disagree -> list them for a real render (extra.json)"""
    S = Shot(n); X = []
    for j, q in zip(S.F, S.F[1:]):
        if q - j < 2: continue
        A, B = S.box(j), S.box(q); g = lambda z: (cv2.cvtColor(z, cv2.COLOR_RGB2GRAY) ** .6 * 255).astype(np.uint8); f = S.dis.calc(g(A), g(B), None); r = S.dis.calc(g(B), g(A), None); y, x = np.mgrid[0:S.bh, 0:S.bw].astype(np.float32); W2 = lambda I, F: cv2.remap(I, x - F[..., 0] * .5, y - F[..., 1] * .5, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        e = float(cv2.GaussianBlur(np.abs(W2(A, f) - W2(B, r)).mean(-1), (0, 0), 8).max())
        if e > thr: X.append((j + q) // 2)
    p = S.d + 'extra.json'; old = json.load(open(p)) if os.path.exists(p) else []; json.dump(sorted({*old, *X}), open(p, 'w')); print(n, 'extra', len(X), 'of', len(S.F) - 1, X)
yy, xx = np.mgrid[0:H, 0:W]; RR = np.hypot((xx - W / 2) / (W * .72), (yy - H / 2) / (H * .62)); VIG = (1 - .36 * np.clip(RR, 0, 1.4) ** 2.6)[..., None].astype(np.float32)
def finish(a, seed, bloom=.35, grain=.011, gain=1.3):
    l = np.clip(a, 0, 1) ** 2.2 * gain; l = np.where(l > .8, .8 + (1 - np.exp(-(l - .8) * 5)) * .2, l); s = cv2.resize(np.clip(l - .68, 0, None), (W // 4, H // 4), interpolation=cv2.INTER_AREA); b = sum(cv2.GaussianBlur(s, (0, 0), q) * g for q, g in ((1.5, .5), (5.5, .35), (17, .3))); b = cv2.resize(b, (W, H), interpolation=cv2.INTER_LINEAR); l = 1 - (1 - l) * (1 - np.clip(b * bloom * 2.2, 0, 1)); a = l ** (1 / 2.2) * VIG
    n = np.random.default_rng(seed).normal(0, grain, (H, W)).astype(np.float32); return a + cv2.GaussianBlur(n, (0, 0), .6)[..., None] * 1.6
def zoom(a, z, cx, cy): M = np.float32([[z, 0, cx * W * (1 - z)], [0, z, cy * H * (1 - z)]]); return cv2.warpAffine(a, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
class Rain:
    def __init__(s, seed=2):
        r = np.random.default_rng(seed); s.L = [(r.random((n, 3)), ln, sp, wd, al) for n, ln, sp, wd, al in ((900, 26, 1500, 1, .10), (380, 58, 2300, 1, .17), (70, 130, 3600, 2, .16))]; s.rip = r.random((90, 4))
    def draw(s, a, t, rings=False):
        lum = cv2.GaussianBlur(cv2.cvtColor(np.clip(a, 0, 1).astype(np.float32), cv2.COLOR_RGB2GRAY), (0, 0), 24); m = np.zeros((H * 2, W * 2), np.float32)
        for P, ln, sp, wd, al in s.L:
            q = np.zeros_like(m); p = (P[:, 1] + t * sp / (H + 300) * (.9 + .2 * P[:, 2])) % 1; X = (P[:, 0] * (W + 120) - 60 + .05 * p * H) * 2; Y = (p * (H + 300) - 150) * 2
            for x, y in zip(X, Y): cv2.line(q, (int(x), int(y)), (int(x + .05 * ln * 2), int(y + ln * 2)), 1., wd * 2, cv2.LINE_AA)
            m += q * al
        m = cv2.resize(m, (W, H), interpolation=cv2.INTER_AREA); a = a + (m * (.10 + 1.9 * lum))[..., None] * np.array([.80, .90, 1.05], np.float32)
        q = np.zeros((H, W), np.float32)
        for x, y, ph, sz in (s.rip if rings else []):      # rings on the wet road
            u = (t * 1.7 + ph) % 1; k = int(t * 1.7 + ph); y_ = .80 + .19 * ((y + k * .37) % 1); x_ = (x + k * .61) % 1; r_ = (4 + 26 * u) * (.5 + 2.5 * (y_ - .79) / .2 * .5); cv2.ellipse(q, (int(x_ * W), int(y_ * H)), (int(r_), max(1, int(r_ * .26))), 0, 0, 360, float((1 - u) ** 1.5 * .30), 1, cv2.LINE_AA)
        return a + (q * (.25 + 1.5 * lum))[..., None]
def region(P, soft=14):
    """rain only inside this outline (door opening, yard seen through the peephole)"""
    m = np.zeros((H, W), np.float32); cv2.fillPoly(m, [np.int32([(x * W, y * H) for x, y in P])], 1.); return cv2.GaussianBlur(m, (0, 0), soft)[..., None]
import post
YX = np.mgrid[0:H, 0:W]
FONT = ImageFont.truetype((os.environ.get('FILM3D_WORK', '/home/user/v1work') + '/lilita.ttf'), 62); COL = dict(N=(255, 236, 170), M=(255, 255, 255), E=(190, 232, 255), X=(255, 84, 72))
FORCE = {'open': 'X'}        # the very first line is the voice at the door as well
def caps():
    o = []
    for k, v in VO.items():
        w = WD[v['file'][6:-4]]; i = 0; ch = []
        while i < len(w):
            j = i + 1
            while j < len(w) and j - i < 3 and len(' '.join(q[0] for q in w[i:j + 1])) <= 15 and w[j - 1][0][-1] not in '.,!?': j += 1
            ch.append((v['start'] + w[i][1], v['start'] + w[j - 1][2], ' '.join(q[0] for q in w[i:j]))); i = j
        for q, (a, b, t) in enumerate(ch): e = ch[q + 1][0] if q + 1 < len(ch) else v['start'] + v['dur'] + .35; o.append((a, max(e, a + .25), t.replace('...', ''), FORCE.get(k, v['spk'])))
    return o
CP = caps(); CC = {}
def caption(a, t, y=.765):
    c = next((c for c in CP if c[0] <= t < c[1]), None)
    if not c: return a
    if c not in CC:
        im = Image.new('RGBA', (W, 160)); d = ImageDraw.Draw(im); d.text((W / 2 + 0, 84), c[2], font=FONT, anchor='mm', fill=(0, 0, 0, 150), stroke_width=9, stroke_fill=(0, 0, 0, 150)); im = Image.fromarray(cv2.GaussianBlur(np.asarray(im), (0, 0), 3)); d = ImageDraw.Draw(im); d.text((W / 2, 80), c[2], font=FONT, anchor='mm', fill=(*COL[c[3]], 255), stroke_width=5, stroke_fill=(12, 10, 14, 255)); CC[c] = np.asarray(im).astype(np.float32) / 255
    im = CC[c]; u = min(1, (t - c[0]) / .10); z = .86 + .14 * u + .05 * math.sin(math.pi * u); M = np.float32([[z, 0, W / 2 * (1 - z)], [0, z, 80 * (1 - z)]]); im = cv2.warpAffine(im, M, (W, 160)); y0 = int(H * y) - 80; al = im[..., 3:] * min(1, .35 + u); a[y0:y0 + 160] = a[y0:y0 + 160] * (1 - al) + im[..., :3] * al; return a
def main(out, names, t_end=None, png=None):
    import bpy  # noqa  (film_voice1 needs it)
    import film_voice1 as FV
    a0 = FV.SHOTS[names[0]][1]; t_end = FV.SHOTS[names[-1]][2]; N = int(round((t_end - a0) * 24)); ff = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '24', '-i', '-', '-ss', str(a0), '-t', str(N / 24), '-i', EP + 'audio/final.wav', '-c:v', 'libx264', '-crf', '17', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', '-shortest', out], stdin=subprocess.PIPE)
    cur = None; rain = Rain()
    for f in range(N):
        t = a0 + (f + .001) / 24; n = next((q for q in names if FV.SHOTS[q][1] <= t < FV.SHOTS[q][2]), names[-1]); _, a, b, kw = FV.SHOTS[n]
        if n != cur: S = Shot(kw.get('src', n)); cur = n; mk = region(kw['rain']) if isinstance(kw.get('rain'), list) else None; vk = FV.SHOTS[kw['src']][3] if 'src' in kw else {}
        im = finish(S.at(int((t - a) * 24 + .01)), f, kw.get('bloom', .35)); u = (t - a) / (b - a); z0, z1 = kw.get('zoom', (1, 1)); im = zoom(im, z0 + (z1 - z0) * u, *kw.get('focus', (.5, .45)))
        if mk is not None: im = im * (1 - mk) + rain.draw(im.copy(), t) * mk
        elif kw.get('rain'): im = rain.draw(im, t, n == 'b3')
        if kw.get('peep'): im = post.peephole(im, YX[1], YX[0])
        if kw.get('flash'): im = im * (1 + 1.6 * math.exp(-(t - a) / .05))
        if kw.get('dip'): im = im * (.12 + .88 * min(1, (t - a) / .16))
        im = caption(im, t); ff.stdin.write((np.clip(im, 0, 1) * 255 + .5).astype(np.uint8).tobytes())
    ff.stdin.close(); ff.wait(); print(out, N, 'frames')
if __name__ == '__main__' and sys.argv[1] == 'need': [need(n) for n in sys.argv[2].split(',')]
elif __name__ == '__main__': main(sys.argv[1], sys.argv[2].split(','))
