#!/usr/bin/env python3
"""picture_check.py <picture.png ...> [--out sheet.jpg] [--tint ff8a1e]: is a particle picture fit for a crowd? Written 2026-12-28.
Warns: size, anything that touches the border of its frame (shows as a straight cut in the game), grey pixels that turn colours to mud, first or last frame too full (pops),
a loop that jumps. The sheet shows each picture alone, tinted, and 24 of them on top of each other added the way Studio adds them. LOOK at the last one: one mass is good, a pile of stickers is bad."""
import sys, os, numpy as np
from PIL import Image
A = sys.argv[1:]; opt = lambda k, d: A[A.index(k) + 1] if k in A else d; out = opt('--out', ''); tint = np.array([int(opt('--tint', 'ff8a1e')[i:i + 2], 16) / 255 for i in (0, 2, 4)]); files = [a for i, a in enumerate(A) if a.endswith('.png') and A[i - 1] != '--out']; rows = []; bad = 0
for f in files:
    im = np.asarray(Image.open(f).convert('RGBA')) / 255.; h, w = im.shape[:2]; g = 4 if '4x4' in f else 8 if '8x8' in f else 1; c = w // g; F = [im[j * c:(j + 1) * c, i * c:(i + 1) * c] for j in range(g) for i in range(g)] if g > 1 else [im]; W = []
    if max(h, w) > 1024: W.append(f'{w}x{h}: Roblox shows 1024 at most')
    ring = [max(q[:3, :, 3].max(), q[-3:, :, 3].max(), q[:, :3, 3].max(), q[:, -3:, 3].max()) for q in F]; cut = [k + 1 for k, r in enumerate(ring) if r > .06]
    if cut and 'strip' not in f and 'river' not in f and 'noise' not in f: W.append(f'touches the border in picture {cut[:6]}: straight cuts in the game, draw it smaller')
    lit = im[..., 3] > .3; grey = float((im[..., :3].max(-1)[lit] < .45).mean()) if lit.any() else 0
    if grey > .25: W.append(f'{grey * 100:.0f} % of it is darker than mid grey: colours look muddy (fine for earth and smoke)')
    if g > 1:
        s = [q[..., 3].sum() for q in F]; top = max(s); step = [np.abs(F[k][..., 3] - F[k - 1][..., 3]).mean() for k in range(1, len(F))]; jump = np.abs(F[0][..., 3] - F[-1][..., 3]).mean(); loop = jump < 1.6 * np.median(step)
        if s[-1] / top > .15 and not loop: W.append(f'last picture still {s[-1] / top * 100:.0f} % full and it is no loop: it pops, fade it with Transparency')
        kind = 'loop' if loop and s[-1] / top > .15 else 'one shot'
    else: kind = 'single'
    bad += bool(W); print(f'{os.path.basename(f)}: {kind}; ' + ('; '.join(W) if W else 'ok'))
    if out:
        S = 256; rng = np.random.default_rng(1); th = lambda q, n: np.asarray(Image.fromarray((np.clip(q, 0, 1) * 255).astype(np.uint8), 'RGBA').resize((n, n), Image.LANCZOS)) / 255.; bg = np.array([.07, .09, .14]); one = th(im, S); a1 = np.ones((S, S, 3)) * bg * (1 - one[..., 3:]) + one[..., :3] * one[..., 3:]; mid = th(F[len(F) // 3], S); a2 = np.ones((S, S, 3)) * bg * (1 - .5 * mid[..., 3:]) + mid[..., :3] * tint * mid[..., 3:]
        a3 = np.ones((S, S * 2, 3)) * bg
        for k in range(24):
            q = F[int(rng.integers(0, len(F)))]; n = int(rng.integers(70, 120)); q = (np.clip(q, 0, 1) * 255).astype(np.uint8); q = np.asarray(Image.fromarray(q, 'RGBA').rotate(rng.uniform(0, 360)).resize((n, n), Image.BILINEAR)) / 255.; x = int(rng.normal(S, 62) - n / 2); y = int(rng.normal(S / 2 + 10, 34) - n / 2); x = min(max(x, 0), 2 * S - n); y = min(max(y, 0), S - n); t = a3[y:y + n, x:x + n]; a3[y:y + n, x:x + n] = t * (1 - .5 * q[..., 3:]) + q[..., :3] * tint * q[..., 3:]
        rows.append(np.concatenate([a1, a2, np.clip(a3, 0, 1)], 1))
if out: Image.fromarray((np.clip(np.concatenate(rows), 0, 1) * 255).astype(np.uint8)).save(out, quality=92)
print(f'{len(files)} pictures, {bad} with a warning')
