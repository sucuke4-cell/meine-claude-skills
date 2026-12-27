"""how dark / how green is the broken floor: film against ours, share of floor points. floordark.py f1,f2 [side dir, behind dir]"""
import sys; FD=sys.argv[:]; sys.argv=['x']
import ringpolar as rp; from ringpolar import *
dd=FD[2].split(',') if len(FD)>2 else ('out/fxz0','out/fxz1')
for j in(0,1):
    ref={}
    for f in FD[1].split(','):
        f=int(f); c=cv2.imread(f'{dd[j]}/{f+244*j:04d}.jpg')
        if c is None: continue
        fi=np.zeros((720,1280,3),np.float32); fi[60:,200:1100]=c[:,:900]/255.; ou=np.zeros((720,1280,3),np.float32); ou[60:,200:1100]=c[:,900:]/255.; out=[]
        for r0,r1 in((1.,2.),(2.,3.),(3.,4.2),(4.2,5.5),(5.5,7),(7,8.5)):
            rp.RR_=np.linspace(r0,r1,40); A=polar(f,j,[-.55,.04,4.35,0,0],fi); B=polar(f,j,[-.55,.04,4.35,0,0],ou); ok=(A.sum(2)>.02)&(B.sum(2)>.02)
            def st(Y): b,g,r=Y[...,0],Y[...,1],Y[...,2]; fl=ok&(r<.40)&~((b>.45)&(g<.35)); d=(np.maximum(np.maximum(b,g),r)<.20)&fl; gr=(g>1.5*np.maximum(b,r)+.06)&fl; mi=(g>.8)&(b>.4)&ok; n=ok.sum(); return 100*d.sum()/n,100*gr.sum()/n,100*mi.sum()/n
            a,b=st(A),st(B); out.append(f'r{r0:.0f}: '+' '.join(f'{x:3.0f}/{y:3.0f}' for x,y in zip(a,b)))
        print('side' if j==0 else 'behind',f,' (dark, green, mint: film/ours %)  ','  '.join(out))
