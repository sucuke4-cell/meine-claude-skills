"""Green-energy effects as a layer over scene.py, driven by the 3D animation (world space, both cameras): slash trails, hit stars, speed lines, shards, rings, ground cracks, stones, hit flash.
E = energy map (0..), D = darkness map. Everything is a pure function of the frame number, so frames can be rendered in any order."""
import numpy as np,cv2; from feet import r as RIG; from scipy.spatial.transform import Rotation as R; import render as rd
def ease(x): x=np.clip(x,0,1); return 1-(1-x)**3
def sole(q,s): W,T=RIG.fk(q[:3],R.from_rotvec(q[3:].reshape(-1,3)).as_matrix()); k=RIG.idx[s+'Foot']; u=RIG.idx[s+'UpperLeg']; return T[k]-W[k]@[0,.1,0],T[u]
SL=[('Right',10.5,16,9,.34,0),('Left',34.5,39,9,.36,0),('Right',56,62,10,.40,0),('Left',80,86,10,.42,0),('Right',103.5,107,9,.36,0),('Left',112.5,116,9,.34,0),('Right',150.5,157,12,.62,1)]
HIT=[(15,(-1.2,2.6,-1.1),1.,'line'),(38,(-.15,3.35,-1.3),1.55,'shard'),(62,(.4,1.25,-1.05),1.1,'shard'),(86,(.04,3.55,-1.3),1.3,'shard'),(106,(-.2,2.3,-1.1),1.25,'shard'),(115,(.4,2.0,-1.5),1.25,'shard'),(156,(-.1,1.6,-1.1),1.7,'none')]
from kworld import TRf
HIT=[(h,(c[0],c[1],c[2]+TRf(h)),a,k) for h,c,a,k in HIT]          # everything stands still in the WORLD (the camera walks along)
IMP=np.array([-.1,0.,-.4+TRf(157)])
def crack_tex(N=1024,ext=10.,seed=3):
    """two top-down webs: black outer cracks, green inner cracks; channel 2 = first-moment floor star"""
    g=np.random.default_rng(seed); y,x=np.mgrid[:N,:N]; X=(x/N-.5)*2*ext; Y=(y/N-.5)*2*ext; rr=np.hypot(X,Y); out=[]
    from scipy.spatial import cKDTree
    wx=.12*np.sin(X*2.1+1.3*np.sin(Y*1.7)); wy=.12*np.sin(Y*2.3+1.1*np.sin(X*1.9))
    for n,rad,ra,wd in((130,8.6,.6,.24),(120,5.4,.5,.1)):
        a=g.uniform(0,2*np.pi,n); q=rad*1.15*g.random(n)**ra; inner=rad<6; an_=np.arctan2(Y+wy,X+wx); f_=lambda q_,a_:np.stack([1.9*np.log(q_+.25),1.75*np.cos(a_),1.75*np.sin(a_)],-1)
        if inner: d,_=cKDTree(f_(q,a)).query(f_(np.hypot(X+wx,Y+wy),an_).reshape(-1,3),k=2); d=d*(.35+.42*rr.reshape(-1,1))
        else: d,_=cKDTree(np.c_[q*np.cos(a),q*np.sin(a)]).query(np.c_[(X+wx).ravel(),(Y+wy).ravel()],k=2)
        e=(d[:,1]-d[:,0]).reshape(N,N); w=wd*(1.25-rr/rad).clip(.1,1.2); ed=np.clip(1.4-e/w,0,1)
        lim=rad*(.82+.18*np.sin(5*np.arctan2(Y,X)+.7)*np.sin(3*np.arctan2(Y,X))); out.append(ed*np.clip((lim-rr)/(.35*rad),0,1))
    a=np.arctan2(Y,X); rays=np.zeros((N,N)); 
    for i in range(15):
        t=2*np.pi*i/15+g.normal(0,.12); L=g.uniform(2.6,6.3); px=X*np.cos(t)+Y*np.sin(t); py=-X*np.sin(t)+Y*np.cos(t)+.05*np.sin(px*2+i)*np.minimum(px,1); w=.17*(1-px/L).clip(0,1)+1e-4; rays=np.maximum(rays,np.clip(1.6-abs(py)/w,0,1)*(px>0)*(px<L))
    out.append(np.maximum(rays,np.exp(-(rr/.9)**2)*1.5)); return np.stack(out,-1).astype(np.float32)
_tx=None
def tex():
    global _tx
    if _tx is None: _tx=crack_tex()
    return _tx
class Layer:
    def __init__(s,v,z): s.v=v; s.h,s.w=z.shape; s.k=s.h/720; s.z=np.where(z<=0,1e6,z) if (z<=0).any() else z; s.E=np.zeros((s.h,s.w),np.float32); s.D=np.zeros((s.h,s.w),np.float32)
    def p(s,X): c=(np.atleast_2d(X)-s.v.C)@s.v.R.T; zz=np.maximum(c[:,2],.05); return np.c_[(s.v.f*c[:,0]/zz+s.v.cx-640)*s.k+s.w/2,(s.v.f*c[:,1]/zz+s.v.cy)*s.k],zz
    def poly(s,pts,val,depth=None,dark=False,bias=.6,mx=False):
        pts=np.asarray(pts,float)
        if not np.isfinite(pts).all() or abs(pts).max()>9000: return
        x0,y0=np.floor(pts.min(0)).astype(int)-2; x1,y1=np.ceil(pts.max(0)).astype(int)+3; x0,y0=max(x0,0),max(y0,0); x1,y1=min(x1,s.w),min(y1,s.h)
        if x1<=x0 or y1<=y0: return
        m=np.zeros((y1-y0,x1-x0),np.uint8); cv2.fillPoly(m,[np.round((pts-[x0,y0])*16).astype(np.int32)],255,cv2.LINE_AA,4); m=m.astype(np.float32)*(val/255)
        if depth is not None: m*=np.clip((s.z[y0:y1,x0:x1]-depth+bias)/.25,0,1)
        t=s.D if dark else s.E; c=t[y0:y1,x0:x1]; np.maximum(c,m,out=c) if (dark or mx) else np.add(c,m,out=c)
    def spike(s,c,d,L,w,val,depth=None,dark=False,back=.0):
        d=np.asarray(d,float); d/=np.linalg.norm(d)+1e-9; n=np.array([-d[1],d[0]]); s.poly([c-d*L*back,c+n*w+d*L*.12,c+d*L,c-n*w+d*L*.12],val,depth,dark)
    def line3(s,a,b,w,val,dark=False,depth=True):
        P,zz=s.p([a,b]); d=P[1]-P[0]; n=np.linalg.norm(d)
        if n<1: return
        n_=np.array([-d[1],d[0]])/n; m=(P[0]+P[1])/2; pw=max(.6,w*s.v.f*s.k/zz.mean()); s.poly([P[0],m+n_*pw/2,P[1],m-n_*pw/2],val*min(1,w*s.v.f*s.k/zz.mean()/.6+.4),zz.mean() if depth else None,dark)
    def ring(s,c,rad,w,val,nrm=(0,1,0),n=90,seed=0,arc=1.,dark=False,rough=.6):
        nrm=np.asarray(nrm,float); nrm/=np.linalg.norm(nrm); a=np.cross(nrm,[.3,.2,.9]); a/=np.linalg.norm(a); b=np.cross(nrm,a); t=np.linspace(0,2*np.pi*arc,n+1)+seed; prof=1-rough+rough*np.sin(1.5*(t-seed)+seed)**2
        if arc<1: prof=prof*np.sin(np.linspace(0,np.pi,n+1))**.7
        o=c+np.outer(np.cos(t),a)*rad+np.outer(np.sin(t),b)*rad; i=c+(o-c)*(1-(w*prof/rad))[:,None]; Po,z1=s.p(o); Pi,_=s.p(i)
        for j in range(n):
            if min(z1[j],z1[j+1])<.6: continue
            s.poly([Po[j],Po[j+1],Pi[j+1],Pi[j]],val*(.35+.65*prof[j]),z1[j],dark,mx=True)
    def floor(s,t):
        gy,gx=np.mgrid[:s.h,:s.w].astype(np.float32); d=np.stack([((gx-s.w/2)/s.k+640-s.v.cx)/s.v.f,(gy/s.k-s.v.cy)/s.v.f,np.ones_like(gx)],-1)@s.v.R; P=s.v.C+d*s.z[...,None]; m=np.clip(1-abs(P[...,1])/.05,0,1); m[P[...,2]>1e5]=0
        X,Z=P[...,0]-IMP[0],P[...,2]-IMP[2]; return X.astype(np.float32),Z.astype(np.float32),(m>0).astype(np.float32),P
def stones(t):
    g=np.random.default_rng(5); W=[];T=[];S=[]
    if t<158 or t>205: return None
    for i in range(13):
        a=g.uniform(0,2*np.pi); v=np.array([np.cos(a)*g.uniform(2,8),g.uniform(12,30),np.sin(a)*g.uniform(2,8)]); s=g.uniform(.16,.5); w=g.normal(0,6,3); p0=IMP+np.array([np.cos(a),.2,np.sin(a)])*g.uniform(.4,1.6); tt=(t-157)/60; p=p0+v*tt-np.array([0,26*tt*tt,0]); rot=w*tt; tl=(v[1]+np.sqrt(v[1]**2+104*.3))/52
        if tt>tl: p=p0+v*tl; p[1]=s*.3; rot=w*tl
        s*=np.clip((194-t)/14,0,1); 
        if s<.02: continue
        for e in(np.zeros(3),np.array([.7,.5,.6])): W.append(R.from_rotvec(rot+e).as_matrix()); T.append(p); S.append([s,s*.8,s*.9])
    return (np.array(W),np.array(T),np.array(S),np.full(len(W),10)) if W else None
def flash(t):   # hit flash of the opponent 0..1
    return max([0]+[np.clip((t-h[0])/1.,0,1)*np.clip(1-(t-h[0]-5)/3,0,1)*.8 for h in HIT if h[0]<t<h[0]+8]+([.35*np.clip((172-t)/10,0,1)] if 157<t<172 else []))
def apply(im,z,v,t,Q):
    """im float BGR 0..1 (rendered), z depth, view v, frame t (float), Q body track"""
    L=Layer(v,z); X,Z,fm,P=L.floor(t); fE=np.zeros_like(X); fD=np.zeros_like(X)
    for h,c,s,kd in HIT:
        a=t-h; 
        if -1<=a<12: fE+=.085*s*np.exp(-((P[...,0]-c[0])**2+(P[...,2]-c[2]+.4)**2)/(2*3.8**2))*np.clip((12-a)/8,0,1)*np.clip(a+2,0,1)
    if t>=156:
        N=tex().shape[0]; mx=((X/20+.5)*N).astype(np.float32); my=((Z/20+.5)*N).astype(np.float32); C=cv2.remap(tex(),mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT); rr=np.hypot(X,Z); a=t-156; gr=np.clip((ease((a+1)/4)*9.5-rr)/1.,0,1)
        fE+=2.2*C[...,2]*np.clip((ease((a+1)/3)*7-rr)/1.,0,1)*np.clip((5-a)/3,0,1); fD=np.maximum(fD,.96*np.minimum(1,C[...,0]*gr*1.25*np.clip((228-t)/28,0,1))); fE+=1.05*C[...,1]*gr*np.clip(a/3,0,1)*np.clip((208-t)/34,0,1)**1.3*(1+1.6*np.clip((12-a)/12,0,1)); fE+=.2*np.exp(-(rr/2.6)**2)*np.clip((186-t)/26,0,1); fD=np.maximum(fD,.6*np.exp(-(rr/2.6)**2)*np.clip((215-t)/20,0,1)*(a>4))
    L.E+=fE*fm; L.D=np.maximum(L.D,fD*fm)
    for s,a,b,life,w,dk in SL:   # slash trails
        if not a<t<b+life+1: continue
        e=min(t,b); n=40; ts=np.linspace(a,e,n); sm=[sole(Q[int(x)]*(1-x%1)+0*Q[0],s) if x%1<1e-6 else None for x in ts]; pt=np.empty((n,3));hp=np.empty((n,3))
        for i,x in enumerate(ts): j=int(x); f=x-j; p0,h0=sole(Q[j],s); p1,h1=sole(Q[min(j+1,len(Q)-1)],s); hd0,hd1=p0-h0,p1-h1; l=np.linalg.norm(hd0)*(1-f)+np.linalg.norm(hd1)*f; d=hd0*(1-f)+hd1*f; d/=np.linalg.norm(d)+1e-9; hp[i]=h0*(1-f)+h1*f; pt[i]=hp[i]+d*l
        fd=np.clip((b+life+1-t)/life,0,1); u=np.linspace(0,1,n); pf=np.sin(np.pi*np.clip(u,0,1)**.8)**.75 if t>b else np.clip(u*1.6,0,1)**.8; o=pt-hp; o/=np.linalg.norm(o,axis=1)[:,None]; out=pt+o*.14
        for g_,val,ww in((0,.75,1.9),(0,1.9,.8)):
            k=w*ww*pf*(.25+.75*fd); A,zz=L.p(out); B,_=L.p(out-o*k[:,None])
            for i in range(n-1): L.poly([A[i],A[i+1],B[i+1],B[i]],val*fd**.7,zz[i],bias=1.1,mx=True)
        if dk:
            A,zz=L.p(out+o*(.35+.45*pf*fd)[:,None]); B,_=L.p(out+o*.3)
            for i in range(n-1): L.poly([A[i],A[i+1],B[i+1],B[i]],.85*fd,zz[i],True,bias=1.1)
    for hi,(h,c,s,kd) in enumerate(HIT):
        a=t-h; g=np.random.default_rng(100+hi); c=np.array(c); (pc,),zz=L.p(c); px=v.f*L.k/zz[0]; rot=g.uniform(0,np.pi)
        if 0<=a<9:
            sc=s*(1.35 if a<2 else 1.35*(1-(a-1)/9)); th=np.clip(1-a/9,0,1)
            for j in range(4): d=np.array([np.cos(rot+j*np.pi/2),np.sin(rot+j*np.pi/2)]); L.spike(pc,d,px*sc*(1.75 if j%2 else 1.2)*(1 if a<3 else .7),px*.13*s*th,2.6)
            for j in range(16): b=g.uniform(0,2*np.pi); L.spike(pc,[np.cos(b),np.sin(b)],px*sc*g.uniform(.35,.85),px*.05*s,1.7*th)
            yy,xx=np.ogrid[:L.h,:L.w]; q=(xx-pc[0])**2+(yy-pc[1])**2; L.E+=(3.4*th**1.5*np.exp(-q/(2*(px*.23*sc)**2))+0.28*th*np.exp(-q/(2*(px*.75*sc)**2))).astype(np.float32)
        if kd=='line' and 1<=a<16:
            for j in range(22): o=c+g.normal(0,.55,3)*[1,.8,.4]; sp=g.uniform(16,34); d=np.array([.12,-.13,1.])+g.normal(0,.03,3); q=ease(a/14)*sp*.32; L.line3(o+d*(q-g.uniform(1.6,4.5)*np.clip((15-a)/10,0,1)-.6),o+d*q,.045,[1.6,1.,2.][j%3]*np.clip((16-a)/6,0,1) if j%4 else .85*np.clip((14-a)/6,0,1),dark=j%4==0)
        if kd!='none' and 1<=a<34:
            for j in range(20 if kd=='shard' else 12):
                d=g.normal(0,1,3)*[1,.9,.8]; d/=np.linalg.norm(d); q=ease(a/26)*g.uniform(.7,2.6)*s; p=c+d*q+np.array([0,.25*a/20,0]); (pp,),zp=L.p(p); u=L.p(p+d*.3)[0][0]-pp; l=g.uniform(.10,.30)*s*np.clip((34-a)/22,0,1)*v.f*L.k/zp[0]; st=1+1.6*np.clip((9-a)/9,0,1); L.spike(pp,u,l*st,l*.24,1.25,zp[0],back=.8)
        if kd!='none' and 5<=a<17 and hi in(0,1,3): L.ring(c+np.array([0,0,-.2]),.35+.75*ease((a-4)/12),.05,.45*np.clip((17-a)/9,0,1),nrm=(.15,.1,1),seed=hi)
    if 61<t<80:
        a=t-61
        for j,(rr,vv) in enumerate(((1.1,1.2),(1.9,.9),(2.6,.6))): L.ring(np.array([.25,.12+.1*j,-1.+TRf(62)]),rr*(.5+.6*ease(a/12)),.16*np.clip((19-a)/13,0,1)+.01,vv*np.clip((19-a)/10,0,1),seed=j*2.+a*.16,arc=.8)
    if t>=156:
        a=t-156; g=np.random.default_rng(9)
        for j,(r0,r1,w,l,vv) in enumerate(((1.2,8.2,.85,28,1.4),(.8,6.0,.4,20,1.),(.6,3.4,.2,14,.9))):
            if a<l: L.ring(IMP+[0,.04+.02*j,0],r0+(r1-r0)*ease(a/(l*.75)),w*np.clip((l-a)/(l*.6),0,1)+.02,vv*np.clip((l-a)/(l*.45),0,1),seed=j*1.7+a*.03,rough=.9)
        if a<22:
            for j in range(4): L.ring(IMP+[.1,1.6+.1*j,.9],.7+(.8+.25*j)*ease((a+1)/12),.10,1.1*np.clip((20-a)/14,0,1),nrm=g.normal(0,1,3)+[0,0,1],seed=j+a*.12,arc=.7)
            for j in range(16):
                o=IMP+[g.normal(0,.75),0,g.normal(0,.7)]; hh=g.uniform(2.5,8)*ease((a+1)/6); L.line3(o+[0,.1+hh*.35*ease(a/18),0],o+[g.normal(0,.3),hh,g.normal(0,.3)],.06,(.9 if j%2 else .7)*np.clip((21-a)/12,0,1),dark=j%2==1)
        for j in range(26):   # black shards with green heart
            if a>60 or a<1: break
            d=np.array([g.normal(0,1),g.uniform(.3,1.6),g.normal(0,1)]); q=ease(a/34)*g.uniform(1.2,3.4); p=IMP+[0,.6,.6]+d*q; (pp,),zp=L.p(p); an=g.uniform(0,np.pi)+a*.01; l=g.uniform(.12,.42)*np.clip((58-a)/34,0,1)*v.f*L.k/zp[0]; u=np.array([np.cos(an),np.sin(an)]); n=np.array([-u[1],u[0]])
            for val,k,dk in((.92,1,True),(1.1,.42,False)): L.poly([pp+u*l*k,pp+n*l*.33*k,pp-u*l*k,pp-n*l*.33*k],val,zp[0],dk)
    E=L.E; E=E+.42*cv2.GaussianBlur(E,(0,0),4*L.k)+.22*cv2.GaussianBlur(E,(0,0),13*L.k)+.09*cv2.GaussianBlur(cv2.resize(E,None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA),(0,0),9*L.k).repeat(4,0).repeat(4,1)[:L.h,:L.w]
    o=im*(1-L.D[...,None]*np.clip(1-.6*L.E[...,None],0,1)); G=np.array([.36,1.,.10],np.float32); a=1-np.exp(-1.15*E); hot=1-np.exp(-1.0*np.maximum(E-.55,0)); col=G*(1-hot[...,None])+np.array([.95,1,.93],np.float32)*hot[...,None]; return o*(1-a[...,None]*.88)+col*a[...,None]
