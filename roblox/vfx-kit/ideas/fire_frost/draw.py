# new pictures for fire and frost, drawn from numbers
import sys; sys.argv=['x','tex']; sys.path.insert(0,'../../tools'); sys.dont_write_bytecode=True
import numpy as np, cv2, math
from multiprocessing import Pool
import aura_textures as A
from aura_textures import st, xy, fbm, book, save
def tongue(n,t,seed,soft=.03,bend=.16):
    """one lick of fire: wide low belly, moving neck, needle tip, the tip tears off. t 0..1"""
    N=n*2; x,y=xy(N); r=np.random.default_rng(seed); ph=r.uniform(0,6.28); nz=fbm(N,seed,5,3)
    h=.92*min(1,.25+t/.3) ; u=(.86-y)/(1.72*h)                      # 0 foot .. 1 tip
    cx=bend*np.clip(u,0,1.3)**1.3*np.sin(4.6*u-9*t+ph)+.05*np.sin(11*u-17*t+ph*2)*np.clip(u,0,1); X=x-cx+.018*nz*np.clip(u*2,0,1)
    w=.33*np.clip(u/.2,0,1)**.55*np.clip(1-u,0,1)**1.15*1.25
    neck=(.35+1.1*t)%1.0; w*=1-.62*np.exp(-((u-neck)/.07)**2)*st(.3,.55,np.full_like(u,neck)) # pinches off while it travels up
    a=st(soft,-soft,np.abs(X)-w)*(u>0)
    for k,(s,ax) in enumerate(((-1,.55),(1,.72))):                   # a small side lick that curls out
        q=(t*1.3+.37*k+.2)%1; v=(u-.12-.35*q)/(.34*ax); side=X-s*(.16+.22*np.clip(v,0,1)**1.6); ww=.085*np.clip(v/.25,0,1)**.6*np.clip(1-v,0,1); a=np.maximum(a,st(soft,-soft,np.abs(side)-ww)*(v>0)*st(0,.12,np.full_like(u,q))*st(1,.8,np.full_like(u,q)))
    d=st(.62,1,np.float32(t)); nn=fbm(N,seed+50,4,3); a=a*st(-2.2+4.6*d-.3,-2.2+4.6*d+.3,nn+1.3*(1-u)) if d>0 else a   # torn apart from the top
    return A.down(a)
def job(q): return tongue(256,*q)
def spikes(n,seed,cnt):
    N=n*2; im=np.zeros((N,N),np.float32); va=np.zeros((N,N),np.float32); r=np.random.default_rng(seed); L=[]
    for k in range(cnt):
        a=(k/(cnt-1)-.5)*1.5+r.uniform(-.1,.1); l=(.95-.62*abs(a)**1.1)*r.uniform(.82,1)*1.75; L.append((l,a,r.uniform(.055,.09)*(.75+l*.4)))
    for l,a,w in sorted(L,key=lambda q:-abs(q[1])):
        f=np.array([N/2+a*N*.07,N*.95]); d=np.array([math.sin(a),-math.cos(a)]); s=np.array([-d[1],d[0]]); P=lambda u,v: f+d*u*l*N/2+s*v*w*N/2
        k=r.uniform(-.25,.25); tip=P(1,.15*k)
        for poly,v in (((P(0,-.75),P(.62,-1),tip,P(.58,k),P(0,k*.6)),r.uniform(.82,1)),((P(0,k*.6),P(.58,k),tip,P(.66,1),P(0,.75)),r.uniform(.38,.55)),((P(.58,k),P(.62,-1),tip),1.)):
            q=(np.array(poly)*16).astype(np.int32); cv2.fillPoly(va,[q],float(v),cv2.LINE_AA,4); cv2.fillPoly(im,[q],1.,cv2.LINE_AA,4)
        cv2.line(va,*[tuple(int(c) for c in p) for p in (P(.58,k),tip)],1.,3,cv2.LINE_AA)
    x,y=xy(N); foot=st(.93,.55,y); return A.down(im*foot*(.96)),A.down(va)
def feather(n,t,seed):
    """hoar frost: a stem with side needles at 60 degrees, grows from the foot, then breaks into crumbs"""
    N=n*2; im=np.zeros((N,N),np.float32); r=np.random.default_rng(seed); g=min(1,t/.45)**.7; F=np.array([N/2,N*.95]); H=N*.86
    def needle(p,ang,l,w):
        d=np.array([math.sin(ang),-math.cos(ang)]); s=np.array([-d[1],d[0]]); e=p+d*l; m=p+d*l*.35; q=(np.array([p-s*w*.6,m-s*w,e,m+s*w,p+s*w*.6])*16).astype(np.int32); cv2.fillPoly(im,[q],1.,cv2.LINE_AA,4); return d
    d=needle(F,0,H*g,N*.012)
    for k in range(21):
        u=(k+1)/22.5; 
        if u>g: continue
        for s in (-1,1):
            l=H*.235*math.sin(math.pi*min(1,u*.80+.20))**.75*r.uniform(.62,1.12)*(1 if k%3 else 1.3)*min(1,(g-u)/.3)*r.uniform(.72,1); p=F+np.array([0,-H*u]); a=s*(math.pi/3+r.uniform(-.05,.05)); dd=needle(p,a,l,N*.0078)
            for j in range(1,3):
                v=j/3.2; needle(p+dd*l*v,a-s*math.pi/3,l*.34*(1-v*.5),N*.005); None
    q=st(.68,1,np.float32(t)); nn=fbm(N,seed+9,14,2); im=im*st(-2.4+4.9*q-.2,-2.4+4.9*q+.2,nn) if q>0 else im
    return A.down(np.clip(im+cv2.GaussianBlur(im,(0,0),N*.012)*.35,0,1))
def fj(q): return feather(256,*q)
if __name__=='__main__':
    with Pool(4) as W: save('new_flip_feather_4x4',book(W.map(fj,[((i+1)/16,5) for i in range(16)]),4))
    for name,s,c in (('new_spikes_a',2,7),('new_spikes_b',11,5)): a,v=spikes(512,s,c); save(name,a,v)
