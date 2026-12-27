"""green light on the floor per hit, distance and time: film | ours (change against the frame before the hit, RGB). hitlight.py view [ourdir]"""
import sys; HL=sys.argv[:]; sys.argv=['x']
import ringpolar as rp; from ringpolar import *
from vfx3 import HIT
j=int(HL[1]); d=HL[2] if len(HL)>2 else None
def own(f):
    c=cv2.imread(f'{d}/{f+244*j:04d}.jpg') if d else None
    if c is None: return None
    im=np.zeros((720,1280,3),np.float32); im[60:,200:1100]=c[:,900:]/255.; return im
for h,c,*_ in HIT:
    b=int(np.floor(h))-1; b=b-1 if h>150 else b; p=[c[0],0,c[2],0,0]; print('hit',h)
    for r0 in(1.5,2.5,3.5,5,7,9,12):
        rp.RR_=np.linspace(r0,r0+.8,16); ref=polar(b,j,p); ok=(ref[...,1]<.42)&(ref.sum(2)>.4)&(ref[...,0]>ref[...,2]); l=[]
        for f in(b+2,b+3,b+5,b+8,b+11,b+15):
            q=lambda Y,R_: '%4d%4d%4d'%tuple((np.median((Y-R_)[ok&(Y.sum(2)>.1)],0)*255).round()[::-1].astype(int)) if (ok&(Y.sum(2)>.1)).sum()>50 else ' -  '
            o=own(f); ob=own(b); l.append(f'{f}:'+q(polar(f,j,p),ref)+' |'+(q(polar(f,j,p,o),polar(b,j,p,ob)) if o is not None and ob is not None else ''))
        print('  r',r0,'  '.join(l))
