"""film_augen.py - looks at a film the way a person plays: slowly, moment by moment, and close up.
  python3 film_augen.py <out folder> <film.mp4> sheet <name>=<from>-<to> ...   a row of pictures (10 a second) of every moment, each one large enough to see a hand. "@x,y,w,h" (0..1) behind it = only this part, enlarged
  python3 film_augen.py <out folder> <film.mp4> jumps                          where does the picture jump (a thing that pops, slips or flickers for a moment)? Times to look at, the worst first
  python3 film_augen.py <out folder> <film.mp4> blind                          moments in which the picture is nearly one colour, nearly still or much too bright/dark
  python3 film_augen.py <out folder> <film.mp4> pale                           is the figure in the middle washed out (too much light: fur, teeth and colours turn into one white or one pale blue)?
  python3 film_augen.py <out folder> <film.mp4> shown                          the order of a person: overview of the whole film (2 a second) and after that every second enlarged around the figure
Only ffmpeg, numpy and Pillow. FPS, COLS, W, MANY as environment change the sheets; a crop may also be given in pixels of the film."""
import subprocess, sys, os
import numpy as np
from PIL import Image, ImageDraw
def frames(film, a, b, fps, w, crop=None):
    vf = f'fps={fps}' + (f',crop=iw*{crop[2]}:ih*{crop[3]}:iw*{crop[0]}:ih*{crop[1]}' if crop else '') + f',scale={w}:-2'
    info = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'stream=width,height', '-of', 'csv=p=0', film], capture_output=True, text=True).stdout.strip().split(',')
    W, H = int(info[0]), int(info[1])
    if crop: W, H = W * crop[2], H * crop[3]
    import tempfile, glob
    with tempfile.TemporaryDirectory() as d:
        subprocess.run(['ffmpeg', '-loglevel', 'error', '-ss', str(a), '-t', str(b - a), '-i', film, '-vf', vf, '-q:v', '2', d + '/%05d.jpg'], check=True, stdin=subprocess.DEVNULL)
        return [Image.open(f).convert('RGB').copy() for f in sorted(glob.glob(d + '/*.jpg'))]
def length(film): return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', film], capture_output=True, text=True).stdout)
def sheet(out, film, spec):
    name, rest = spec.split('=')
    rest, _, c = rest.partition('@')
    a, b = map(float, rest.split('-'))
    crop = tuple(map(float, c.split(','))) if c else None
    if c and max(crop) > 1: # pixels of the film
        q = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'stream=width,height', '-of', 'csv=p=0', film], capture_output=True, text=True).stdout.strip().split(',')
        crop = (crop[0] / int(q[0]), crop[1] / int(q[1]), crop[2] / int(q[0]), crop[3] / int(q[1]))
    if a >= length(film): sys.exit(f'{name}: the film is only {length(film):.0f} s long (the recorder of Studio stops after 30 s: film every half of a fight on its own)')
    n = int(os.environ.get('FPS', 10)); cols = int(os.environ.get('COLS', 4)); w = int(os.environ.get('W', 480))
    fs = frames(film, a, b, n, w, crop)
    h = fs[0].height
    for page in range(0, len(fs), cols * 5):
        part = fs[page:page + cols * 5]
        im = Image.new('RGB', (cols * w, -(-len(part) // cols) * h))
        d = ImageDraw.Draw(im)
        for i, f in enumerate(part):
            x, y = i % cols * w, i // cols * h
            im.paste(f, (x, y)); d.rectangle((x, y, x + 46, y + 14), fill=(0, 0, 0)); d.text((x + 3, y + 1), f'{a + (page + i) / n:.1f}', fill=(255, 255, 0))
        p = f'{out}/{name}{"_" + str(page // (cols * 5) + 1) if len(fs) > cols * 5 else ""}.jpg'; im.save(p, quality=88); print(p)
def jumps(film):
    fs = np.stack([np.asarray(f.convert('L'), np.float32) for f in frames(film, 0, length(film), 30, 192)])
    # a thing that pops is a LOCAL change that is much larger than the one before and after it at the same place
    diff = np.abs(np.diff(fs, axis=0)); h, w = diff.shape[1] // 12 * 12, diff.shape[2] // 12 * 12
    c = diff[:, :h, :w].reshape(len(diff), h // 12, 12, w // 12, 12).mean((2, 4))
    hits = []
    for t in range(3, len(c) - 3):
        around = np.maximum(c[t - 3:t - 1].max(0), c[t + 2:t + 4].max(0))
        e = c[t] - 2.5 * around - 12
        y, x = np.unravel_index(e.argmax(), e.shape)
        if e[y, x] > 0: hits.append((float(e[y, x]), t / 30, (x + .5) * 12 / w, (y + .5) * 12 / h, int((e > 0).sum())))
    hits.sort(reverse=True); seen = []
    for k, t, x, y, n in hits:
        if all(abs(t - s) > .3 for s in seen):
            seen.append(t); print(f'{t:6.2f} s  strength {k:5.1f}  at {x:.2f},{y:.2f}  {"whole picture (cut or flash)" if n > c.shape[1] * c.shape[2] * .4 else str(n) + " fields"}')
        if len(seen) >= int(os.environ.get('MANY', 15)): break
def blind(film):
    fs = [np.asarray(f.convert('L'), np.float32) for f in frames(film, 0, length(film), 4, 192)]
    run = None
    for i, f in enumerate(fs + [None]):
        bad = None
        if f is not None:
            if f.mean() > 215: bad = 'too bright'
            elif f.mean() < 25: bad = 'too dark'
            elif f.std() < 18: bad = 'nearly one colour'
            elif i and np.abs(f - fs[i - 1]).mean() < 0.4: bad = 'nothing moves'
        if run and run[0] != bad:
            if i / 4 - run[1] >= .5: print(f'{run[1]:5.1f}-{i / 4:.1f} s {run[0]}')
            run = None
        if bad and not run: run = (bad, i / 4)
def pale(film):
    """the middle of the picture (there stands the figure): share of burnt-out pixels, and how much colour and dark is left in it"""
    rows = []
    for i, f in enumerate(frames(film, 0, length(film), 2, 320, (.34, .14, .32, .5))):
        a = np.asarray(f, np.float32); hi, lo = a.max(2), a.min(2)
        rows.append((i / 2, (lo > 205).mean() * 100, (hi < 70).mean() * 100))
    r = np.array(rows); k = r[:, 1]
    print(f'burnt out: middle {np.median(k):.0f} %, worst {k.max():.0f} % at {r[k.argmax(), 0]:.1f} s | dark parts left: {np.median(r[:, 2]):.0f} %', '-> LOOK: washed out?' if np.median(k) > 9 else 'ok')
def shown(out, film):
    e = length(film); b = os.path.splitext(os.path.basename(film))[0]
    keep = dict(os.environ)
    os.environ.update(FPS='2', COLS='6', W='480'); sheet(out, film, f'{b}_all=0-{e}')
    os.environ.update(FPS='5', COLS='5', W='560')
    for a in range(0, int(e), 5): sheet(out, film, f'{b}_close{a:02d}={a}-{min(e, a + 5)}@0.25,0.06,0.5,0.66')
    os.environ.clear(); os.environ.update(keep)
if __name__ == '__main__':
    out, film, what, *rest = sys.argv[1:]
    os.makedirs(out, exist_ok=True)
    if what == 'sheet': [sheet(out, film, s) for s in rest]
    elif what == 'jumps': jumps(film)
    elif what == 'pale': pale(film)
    elif what == 'shown': shown(out, film)
    else: blind(film)
