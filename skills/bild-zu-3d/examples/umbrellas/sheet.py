import sys
from PIL import Image, ImageDraw
N=sys.argv[2].split(); V=sys.argv[3].split(','); c=int(sys.argv[4]); o=Image.new('RGB',(c*len(N),c*len(V)))
for i,n in enumerate(N):
    for j,v in enumerate(V):
        try: o.paste(Image.open('f_%s.png'%n if v=='f' else 'o_%s_%s.png'%(n,v)).convert('RGB').resize((c,c),1),(i*c,j*c))
        except Exception as e: print(e)
o.save(sys.argv[1],quality=90)
