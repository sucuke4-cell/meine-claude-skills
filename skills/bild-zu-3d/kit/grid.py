"""python grid.py picture.png out_prefix [x0,y0,x1,y1 ...]  -> crops with a labelled grid every 50 px, to read off coordinates"""
import sys
from PIL import Image, ImageDraw
im = Image.open(sys.argv[1]).convert("RGB"); print("size", im.size)
for n, b in enumerate(sys.argv[3:] or ["0,0,%d,%d" % im.size]):
    x0, y0, x1, y1 = map(int, b.split(",")); k = 1300/max(x1-x0, y1-y0); o = im.crop((x0, y0, x1, y1)).resize((round((x1-x0)*k), round((y1-y0)*k)), 3); d = ImageDraw.Draw(o)
    for x in range(-(-x0//50)*50, x1, 50): d.line([((x-x0)*k, 0), ((x-x0)*k, o.height)], fill=(90, 150, 230)); d.text(((x-x0)*k+3, 2), str(x), fill="white")
    for y in range(-(-y0//50)*50, y1, 50): d.line([(0, (y-y0)*k), (o.width, (y-y0)*k)], fill=(90, 150, 230)); d.text((2, (y-y0)*k+2), str(y), fill="white")
    o.save("%s_%d.png" % (sys.argv[2], n))
