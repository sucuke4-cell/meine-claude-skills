#!/usr/bin/env python3
"""contact_sheet.py <episode> <out.jpg> <t1,t2,...> [--hud] [--norender] — renders stills at those seconds (no captions unless --hud)
and puts them on one labelled contact sheet (6 per row). Uses PIL: ffmpeg's hstack/vstack with 12+ inputs crashed (malloc) here (meme1).
Look at the sheet before every --preview / full render (story-video-studio step 5)."""
import os, subprocess, sys
from PIL import Image, ImageDraw
ep, out, ts = sys.argv[1], sys.argv[2], sys.argv[3]; hud = '--hud' in sys.argv; root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if '--norender' not in sys.argv:
    if subprocess.run(['python3', 'shared/code_guard.py', ep], cwd=root).returncode: sys.exit('fix scene.js first (code_guard) — meme3: two edits had put code behind a // comment and the sheet still looked fine')
    env = dict(os.environ); env.pop('NOHUD', None)
    if not hud: env['NOHUD'] = '1'
    subprocess.run(['rm', '-rf', os.path.join(ep, 'stills')], cwd=root); subprocess.run(['node', 'shared/render.mjs', ep, '30', ts], cwd=root, env=env)
nm = lambda t: ('%g' % float(t)).replace('.', '_')
ts = [t for t in ts.split(',') if os.path.exists(os.path.join(root, ep, 'stills', f'still_{nm(t)}.jpg'))]
cols = min(6, len(ts)); rows = (len(ts) + cols - 1) // cols; W, H = 240, 427
sheet = Image.new('RGB', (cols * W, rows * H)); d = ImageDraw.Draw(sheet)
for i, t in enumerate(ts):
    im = Image.open(os.path.join(root, ep, 'stills', f'still_{nm(t)}.jpg')).convert('RGB').resize((W, H)); x, y = (i % cols) * W, (i // cols) * H; sheet.paste(im, (x, y))
    d.rectangle([x, y, x + 52, y + 18], fill=(0, 0, 0)); d.text((x + 4, y + 3), t, fill=(255, 230, 0))
sheet.save(out, quality=88); print('sheet:', out, len(ts), 'stills')
