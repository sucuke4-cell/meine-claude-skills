"""strip.py <out.jpg> <columns> <height>: all pictures of <work>/stills side by side"""
import sys, glob, os; from PIL import Image
W = os.environ.get('FILM3D_WORK', '/home/user/p1work'); f = sorted(glob.glob(W + '/stills/s*.jpg')); c, h = int(sys.argv[2]), int(sys.argv[3]); w = h * 9 // 16; r = -(-len(f) // c); s = Image.new('RGB', (w * c, h * r))
for i, x in enumerate(f): s.paste(Image.open(x).resize((w, h), 1), (i % c * w, i // c * h))
s.save(sys.argv[1], quality=88)
