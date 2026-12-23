import sys; sys.path.insert(0,'/home/user/meine-claude-skills/video-studio/film3d')
import bpy, film_cut as FC, film_voice1 as FV, post, numpy as np
from PIL import Image
rain=FC.Rain()
for n in sys.argv[1].split(','):
    _,a,b,kw=FV.SHOTS[n]; u=float(sys.argv[2]) if len(sys.argv)>2 else .5; t=a+(b-a)*u; S=FC.Shot(kw.get('src',n)); im=FC.finish(S.at(int((t-a)*24+.01)),1,kw.get('bloom',.35)); z=kw.get('zoom',(1,1)); im=FC.zoom(im,z[0]+(z[1]-z[0])*u,*kw.get('focus',(.5,.45)))
    r=kw.get('rain')
    if isinstance(r,list): m=FC.region(r); im=im*(1-m)+rain.draw(im.copy(),t)*m
    elif r: im=rain.draw(im,t,n=='b3')
    if kw.get('peep'): im=post.peephole(im,FC.YX[1],FC.YX[0])
    im=FC.caption(im,t); Image.fromarray((np.clip(im,0,1)*255).astype('uint8')).save(f'rv/k_{n}.png')
