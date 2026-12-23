# strip.py OUT shot n : n composited moments of a shot with caption, small, side by side
import sys; sys.path.insert(0,'/home/user/meine-claude-skills/video-studio/film3d')
import bpy, film_cut as FC, film_voice1 as FV, numpy as np
from PIL import Image
rows=[]
for q in sys.argv[2].split(','):
    _,a,b,kw=FV.SHOTS[q]; S=FC.Shot(q); r=[]; N=int(sys.argv[3])
    for i in range(N):
        t=a+(b-a)*(i+.5)/N; im=FC.finish(S.at(int((t-a)*24)),1); im=FC.caption(im,t); r.append((np.clip(im,0,1)*255).astype('uint8')[::3,::3])
    rows.append(np.hstack(r))
Image.fromarray(np.vstack(rows)).save(sys.argv[1])
