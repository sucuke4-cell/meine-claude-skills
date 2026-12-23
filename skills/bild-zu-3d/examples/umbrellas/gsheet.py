import sys,os
from PIL import Image
N=sys.argv[2:]; o=Image.new('RGB',(2100,420*len(N)))
for j,n in enumerate(N):
  for i,f in enumerate(('p0','p1','p2','color')):
    p='game/%s_%s.png'%(n,f)
    if os.path.exists(p): o.paste(Image.open(p).convert('RGB').resize((420,420)),(i*420,j*420))
  p='Lava_Umbrella.png' if n=='lava' else 'f_%s.png'%n
  if os.path.exists(p): im=Image.open(p).convert('RGB'); im.thumbnail((420,420)); o.paste(im,(1680,j*420))
o.save(sys.argv[1],quality=88)
