"""green light on the floor round the slam: film against ours, median over a ring of floor points. floorlight.py f1,f2 [r0 r1]"""
import sys; FL=sys.argv[:]; sys.argv=['x']
import ringpolar as rp; from ringpolar import *
rp.RR_=np.linspace(*(float(x) for x in FL[2:4]),30) if len(FL)>3 else np.linspace(8.4,9.6,30); p=[-.55,0.,4.35,0,0]
for j in(0,1):
    ref=polar(148,j,p)
    for f in FL[1].split(','):
        f=int(f); o=[]; A=polar(f,j,p); c=cv2.imread(f'out/fxz{j}/{f+244*j:04d}.jpg'); ok=(ref.sum(2)>.4)&(ref[...,1]<.42)
        for Y in(A,None if c is None else c):
            if Y is None: continue
            if Y is c: im=np.zeros((720,1280,3),np.float32); im[60:,200:1100]=c[:,900:]/255.; Y=polar(f,j,p,im); m=ok&(Y.sum(2)>.1)
            else: m=ok&(polar(f,j,p).sum(2)>.1)
            o.append((np.median((Y-ref)[m],0)*255).round(1)[::-1])
        print('side' if j==0 else 'behind',f,'film',o[0],'ours',o[1] if len(o)>1 else '-')
