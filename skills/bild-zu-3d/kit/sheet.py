"""python sheet.py <prefix> <out.jpg> [reference.png]  -> all 8 views on one picture (reference first)"""
import sys, os
from PIL import Image
p, out = sys.argv[1:3]; L = ([sys.argv[3]] if len(sys.argv) > 3 else [])+["%s_%d.png" % (p, i) for i in range(8) if os.path.exists("%s_%d.png" % (p, i))]
n = 480; c = 3 if len(L) == 9 else 4; r = -(-len(L)//c); o = Image.new("RGB", (c*n, r*n))
for i, f in enumerate(L): o.paste(Image.open(f).convert("RGB").resize((n, n)), (i % c*n, i//c*n))
o.save(out, quality=90)
