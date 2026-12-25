"""Stick figures of recordings, 14 moments per row (right = red, left = blue). python3 sheet.py out.png clip.bvh[:start:end] ... (seconds)"""
import sys
import numpy as np, bvh
from PIL import Image, ImageDraw
W=[]
for a in sys.argv[2:]:
    f,*r=a.split(':'); c=bvh.load(f if f.endswith('.bvh') else f + '.bvh'); n=len(c.P); s,e=(int(float(x)*c.fps) for x in r) if r else (0,n-1); K=14
    im=Image.new('RGB',(1960,190),'white'); d=ImageDraw.Draw(im); y0=c.P[:,:,1].min(); H=c.P[:,c.j('Head'),1].max()-y0
    for k,i in enumerate(np.linspace(s,e,K).astype(int)):
        P=c.P[i]; hip=P[c.j('Hips')]; sc=140/H
        q=lambda v:(70+k*140+(v[0]-hip[0])*sc+(v[2]-hip[2])*sc*.5, 175-(v[1]-y0)*sc-(v[2]-hip[2])*sc*.15)
        for j,pa in enumerate(c.parent):
            if pa>=0 and 'Index' not in c.names[j] and 'Thumb' not in c.names[j]:
                nm=c.names[j]; d.line([q(P[pa]),q(P[j])],fill='red' if nm.startswith(('Right','R')) else 'blue' if nm.startswith(('Left','L')) and 'Low' not in nm else 'black',width=3)
        d.text((k*140+5,2),f'{i/c.fps:.2f}',fill='black')
    d.text((5,176),f'{f} {n/c.fps:.1f}s',fill='green'); W.append(im)
o=Image.new('RGB',(1960,190*len(W)))
for i,w in enumerate(W): o.paste(w,(0,190*i))
o.save(sys.argv[1])
