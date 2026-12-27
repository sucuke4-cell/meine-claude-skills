"""size of the letters on the R6 figure of the moveset film (they are bigger than on the kick figure): fit of font weight, width, height, place on the face photos (facephoto.py)"""
import numpy as np,cv2,render as rd; from PIL import Image,ImageDraw,ImageFont
z=np.load('fit/facephoto_R6.npz'); A,M=z['A'],z['M']; n=128
def ink(p,k):
    I=A[p,k].astype(np.float32); m=M[p,k]; w=(m>=max(3,.4*m.max())).astype(np.float32); g=I.mean(-1) if rd.FCOL[k] in(3,6) else I.min(-1)   # white on colour: smallest channel; black on yellow/white: brightness
    lo,hi=np.percentile(g[w>0],[8,96]); a=np.clip((g-lo)/(hi-lo+1e-6),0,1); return (1-a if rd.FCOL[k] in(3,6) else a),w
def let(t,wt,W,H,dx=0,dy=0):
    f=ImageFont.truetype(f'fonts/m{wt}.ttf',400); im=Image.new('L',(900,700),0); d=ImageDraw.Draw(im); d.text((100,60),t,font=f,fill=255); a=np.array(im); ys,xs=np.nonzero(a>127); a=a[ys.min():ys.max()+1,xs.min():xs.max()+1]; w,h=max(2,round(W*n)),max(2,round(H*n)); s=cv2.resize(a,(w,h),interpolation=cv2.INTER_AREA).astype(np.float32)/255; o=np.zeros((n,n),np.float32); x=(n-w)//2; y=(n-h)//2; X,Y=max(0,x),max(0,y); o[Y:Y+min(h,n),X:X+min(w,n)]=s[:min(h,n),:min(w,n)]; return cv2.warpAffine(o,np.float32([[1,0,dx],[0,1,dy]]),(n,n))
def fit(a,w,t):
    best=(-9,)
    def sc(p):
        b=cv2.GaussianBlur(let(t,int(p[0]),p[1],p[2],p[3],p[4]),(0,0),max(.5,p[5])); ma,mb=(a*w).sum()/w.sum(),(b*w).sum()/w.sum(); return ((a-ma)*(b-mb)*w).sum()/np.sqrt(((a-ma)**2*w).sum()*((b-mb)**2*w).sum()+1e-9)
    for wt in(600,700,800,900):
        p=np.array([wt,.6,.5,0,0,4.]); c=sc(p); s=np.array([0,.12,.12,6,6,2.])
        while s[1]>.008:
            ok=False
            for j in range(1,6):
                for g in(1,-1):
                    q=p.copy(); q[j]+=g*s[j]
                    if .2<q[1]<1.3 and .15<q[2]<1.2:
                        v=sc(q)
                        if v>c+1e-5: c,p,ok=v,q,True
            if not ok: s=s*.5
        if c>best[0]: best=(c,p)
    return best
if __name__=='__main__':
    nm=['Torso','Head','Right Arm','Right Leg','Left Arm','Left Leg']
    for p in(0,2,3,4,5):
        for k in range(6):
            if M[p,k].max()<4 or (M[p,k]>=max(3,.4*M[p,k].max())).mean()<.7: continue
            a,w=ink(p,k); c,q=fit(a,w,rd.LET[k]); print(nm[p],rd.LET[k],int(M[p,k].max()),'corr %.3f weight %d width %.3f height %.3f shift %.1f %.1f blur %.1f'%(c,*q))
