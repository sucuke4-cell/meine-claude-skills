"""Green-energy effects, third version. Every event is placed in REAL time (both recordings of the original merged on one clock, see jointtime.py): light on -> star .9 frame later -> opponent white.
Every layer rebuilt from what the original shows (side and behind view).
Layers: D = darkness, K = solid green (W = how white it is), E = glowing energy. Everything stands in the WORLD, pure function of the frame number."""
import numpy as np,cv2; from scipy.spatial.transform import Rotation as R
from feet import r as RIG; from kworld import TRf
from vfx import Layer as L0,tex as tex0,sole
def ease(x): x=np.clip(x,0,1); return 1-(1-x)**3
def cl(x,a=0.,b=1.): return float(np.clip(x,a,b))
def bump(t,a,b,c,d): return cl((t-a)/(b-a+1e-9))*cl((d-t)/(d-c+1e-9))     # fade in a-b, fade out c-d
_t=None
def _noise(N,cells,seed,lo=0.,hi=1.): return np.clip(cv2.resize(np.random.default_rng(seed).uniform(lo,hi,(cells,cells)).astype(np.float32),(N,N),interpolation=cv2.INTER_CUBIC),lo,hi)
def make_tex():
    """floor pictures (20 x 20 studs): 0 black crack net, 1 green broken glass (lines), 2 first flash star with jagged bolts, 3 dark ground + 4 green smoke inside the glass"""
    from scipy.spatial import cKDTree
    N=2048; k=N/20; g=np.random.default_rng(12); C=N/2; P=lambda a,r:(int((C+np.cos(a)*r*k)*16),int((C+np.sin(a)*r*k)*16)); y,x=((np.mgrid[:N,:N]/N-.5)*20).astype(np.float32); rr=np.hypot(x,y); th=np.arctan2(y,x)
    # black net: borders between random cells, small near the middle, thick and thin parts, fading outwards in tongues
    wx=x+.34*(_noise(N,40,1)-.5)+.10*(_noise(N,110,2)-.5); wy=y+.34*(_noise(N,40,3)-.5)+.10*(_noise(N,110,4)-.5); tongue=5.3+3.3*(_noise(720,23,5)**1.3)[0][(np.round((th+np.pi)/(2*np.pi)*719)).astype(int)]; fall=np.clip((tongue-rr)/2.6,0,1)
    def cells(num,R0,pw_,sq,q3=9.):
        pt=[]                      # evenly spread cells, bigger outwards
        while len(pt)<num:
            c_=g.uniform(-R0,R0,(40,2)); c_=c_[np.hypot(*c_.T)<R0]; best=c_[np.argmax([min([np.hypot(*(p-q_))/(.35+np.hypot(*p)**pw_*sq) for q_ in pt] or [9]) for p in c_])]; pt.append(best)
        pt=np.array(pt); d,i_=cKDTree(pt).query(np.stack([wx,wy],-1).reshape(-1,2),k=4); b_=[(d[:,k_]**2-d[:,0]**2)/(2*np.hypot(*(pt[i_[:,0]]-pt[i_[:,k_]]).T)) for k_ in(1,2,3)]; return (-np.log(sum(np.exp(-q3*b) for b in b_))/q3).reshape(N,N).astype(np.float32)      # soft minimum: the joints grow thick and round
    e1=cells(128,8.4,.45,.14,16.); e2=cells(52,4.4,.5,.3,20.); w1=(.02+.115*_noise(N,34,6)**1.5)*np.clip(fall*1.5,0,1)**.8; w2=(.01+.09*_noise(N,34,7)**1.5)*np.clip((4.2-rr)/2.,0,1)
    net=np.maximum(np.clip((w1-e1)/.045+.3,0,1)*np.clip(fall*2.6-.10,0,1),np.clip((w2-e2)/.06+.2,0,1)*np.clip((4.9-rr)/1.5,0,1)); net=cv2.GaussianBlur(net,(0,0),1.5)
    # green glass: rays, every wedge closed by its own rim, a few cross pieces and hatches
    web=np.zeros((N,N),np.uint8); fil=np.zeros((N,N),np.uint8); n=25; an=np.sort(np.linspace(0,2*np.pi,n+1)[:-1]+g.normal(0,.075,n)); rim=np.clip(4.05+g.normal(0,.5,n),3.,5.)
    L=lambda p,q_,w,v=255: cv2.line(web,p,q_,int(v),max(1,int(round(k*w))),cv2.LINE_AA,4)
    def ray(a0,r0,r1,w0,bend):
        rs=np.linspace(r0,r1,14); aa=a0+bend*np.sin(np.linspace(0,3.1,14))+np.r_[0,g.normal(0,.006,13)]
        for j in range(13): L(P(aa[j],rs[j]),P(aa[j+1],rs[j+1]),w0*(.55+.9*np.sin(np.pi*min(1,.12+.88*j/12))**.8)*(1-.55*(j/12)**3))
    for i in range(26): a0=g.uniform(0,2*np.pi); r0=g.uniform(.15,.9); ray(a0,r0,r0+g.uniform(.6,1.5),.05,g.normal(0,.05)); L(P(a0,r0*1.1+.2),P(a0+g.uniform(.3,.7),r0*1.1+.2+g.normal(0,.08)),.035)      # tight small pieces in the middle
    for i in range(n):
        j=(i+1)%n; a1=an[i]; a2=an[j]+2*np.pi*(an[j]<a1); gap=.05*(a2-a1); m1,m2=rim[i]*g.uniform(.93,1.05),rim[i]*g.uniform(.93,1.05); on=g.random()
        ray(a1,.55,max(rim[i],rim[i-1])+g.uniform(.1,.7),.058,g.normal(0,.02)); L(P(a1,m1),P(a2,m2),.052)
        if on<.6: ray(a1+3*gap,1.1+g.uniform(0,.7),m1*.97,.026,0)              # double line of the glass edge
        for r0 in ([g.uniform(1.0,1.7)] if on<.45 else [g.uniform(.95,1.35),g.uniform(1.75,2.5)]): L(P(a1,r0*g.uniform(.95,1.05)),P(a2,r0*g.uniform(.92,1.08)),g.uniform(.03,.05))
        lo=g.uniform(.8,1.9); cv2.fillPoly(fil,[np.array([P(a1+gap,lo),P(a2-gap,lo),P(a2-gap,m2*.98),P(a1+gap,m1*.98)],np.int32)],int(g.choice([25,60,110,170])),cv2.LINE_AA,4)
        if g.random()<.16:
            r0=g.uniform(1.8,2.6)
            for h in range(3): L(P(a1+(a2-a1)*.2,r0+.11*h),P(a1+(a2-a1)*g.uniform(.45,.8),r0+.11*h-.03),.026,200)
    dx=(.09*(_noise(N,26,21)-.5)+.018*(_noise(N,90,22)-.5))*k*2; dy=(.09*(_noise(N,26,23)-.5)+.018*(_noise(N,90,24)-.5))*k*2; gy,gx=np.mgrid[:N,:N].astype(np.float32); web=cv2.remap(web,gx+dx,gy+dy,cv2.INTER_LINEAR); fil=cv2.remap(fil,gx+dx,gy+dy,cv2.INTER_LINEAR)
    fad=np.clip(-.05+2.1*_noise(N,15,8),.12,1.2); ln=cv2.GaussianBlur((web/255.).astype(np.float32),(0,0),1.3)*fad; smo=(cv2.GaussianBlur((fil/255.).astype(np.float32),(0,0),3)*(.16+1.7*_noise(N,60,9)**2.2)+.85*np.exp(-(rr/3.1)**2)*_noise(N,34,10)**2.6)*fad
    hole=np.clip((rr-.25-.5*_noise(N,30,13))/.35,0,1); ln*=.55+.45*hole; dark=np.clip(1.3-rr/(3.4+1.8*_noise(N,14,11)),0,1)**.8*(.35+.9*_noise(N,20,14))
    # flash star
    st=np.zeros((N,N),np.uint8)
    for i in range(9):
        a=2*np.pi*i/9+g.normal(0,.2); Ln=g.uniform(3.0,8.6) if i%3 else g.uniform(6.4,8.8); q=np.linspace(0,1,17); off=np.r_[0,g.normal(0,.05,15),0]*np.minimum(1,q*4); w=(.15*(1-q)**.7)*np.r_[1,g.uniform(.55,1.35,16)]; d=np.array([np.cos(a),np.sin(a)]); m_=np.array([-d[1],d[0]]); c=np.outer(q*Ln,d)+np.outer(off,m_); poly=np.r_[c+m_*w[:,None],(c-m_*w[:,None])[::-1]]; cv2.fillPoly(st,[np.round((C+poly*k)*16).astype(np.int32)],255,cv2.LINE_AA,4)
        for _ in range(3): b_=g.uniform(.2,.9); p0=d*Ln*b_; a2=a+g.choice([-1,1])*g.uniform(.25,.6); p1=p0+np.array([np.cos(a2),np.sin(a2)])*g.uniform(.2,.6); cv2.line(st,tuple(int((C+v_*k)*16) for v_ in p0),tuple(int((C+v_*k)*16) for v_ in p1),220,int(k*.045),cv2.LINE_AA,4)
        for _ in range(4): b_=g.uniform(.4,1.05); p0=d*Ln*b_+m_*g.normal(0,.28); cv2.ellipse(st,tuple(int((C+v_*k)) for v_ in p0),(int(k*g.uniform(.05,.16)),int(k*.035)),float(np.degrees(a)),0,360,230,-1,cv2.LINE_AA)
    stf=(st/255.).astype(np.float32); star=.60*cv2.GaussianBlur(stf,(0,0),2.4)+.60*cv2.GaussianBlur(stf,(0,0),8.)+np.exp(-(rr/.7)**2)*1.2
    return np.stack([net,ln,star,dark,smo],-1).astype(np.float32)
def thicken(a):
    """black net wider with a soft rim and strong far out, glass lines a little wider (shares measured with floordark.py)"""
    g=np.linspace(-10,10,a.shape[0]); r=np.hypot(*np.meshgrid(g,g)).astype(np.float32); e=lambda n:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(n,n)); o=a.copy(); b=cv2.dilate(a[...,0],e(9)); b=(.55*b+.45*cv2.GaussianBlur(b,(0,0),3.5))*(1+.75*np.clip((r-4.3)/2,0,1)); w=cv2.dilate(a[...,1],e(5)); w=.6*w+.4*cv2.GaussianBlur(w,(0,0),2.)
    o[...,0]=np.clip(np.maximum(a[...,0],b),0,1); o[...,1]=np.clip(np.maximum(a[...,1],w),0,1); return o
def cracks(N=2048,seed=11):
    """broken floor drawn new (own random pattern, style read from the film seen from above): angular plates of .8 to 1.8 studs up to r = 4.6, lines thick at the corners and thin in the middle, long branches that run out to points at r = 6 to 8. returns (lines, dark plates)"""
    from scipy.spatial import Voronoi
    g=np.random.default_rng(seed); k=N/20.; ss=2; A=np.zeros((N*ss,N*ss),np.uint8); D=np.zeros((N,N),np.float32); P=lambda p:(np.asarray(p,float)*k+N/2)
    def strip(pts,ws):      # tapered line through points (studs), full widths ws
        pts=np.asarray(pts,float); t=np.gradient(pts,axis=0); n=np.c_[-t[:,1],t[:,0]]/(np.linalg.norm(t,axis=1)[:,None]+1e-9); w=np.asarray(ws)[:,None]*.5; q=np.r_[pts+n*w,(pts-n*w)[::-1]]; cv2.fillPoly(A,[np.round(P(q)*ss*16).astype(np.int32)],255,cv2.LINE_AA,4)
    def jag(a,b,m,j): u=np.linspace(0,1,m)[:,None]; d=b-a; n=np.array([-d[1],d[0]]); o=g.normal(0,j,(m,1)); o[0]=o[-1]=0; return a+u*d+o*n
    S=[]      # plate centres: small plates inside, larger ones outside
    for _ in range(6000):
        r=6.4*np.sqrt(g.random()); w=g.uniform(0,2*np.pi); p=np.array([r*np.cos(w),r*np.sin(w)]); m=(.70+.12*r)*g.uniform(.65,1.25)
        if all(np.hypot(*(p-q))>m for q in S): S.append(p)
    V=Voronoi(np.array(S)); W=np.clip(g.lognormal(np.log(.20),.45,len(V.vertices)),.08,.42); R0=np.hypot(*V.vertices.T); lim=lambda p:5.0+.55*np.sin(3*np.arctan2(p[1],p[0])+1.)+.35*np.sin(7*np.arctan2(p[1],p[0]))
    ends=[]
    for a,b in V.ridge_vertices:
        if a<0 or b<0: continue
        pa,pb=V.vertices[a],V.vertices[b]; ia,ib=R0[a]<lim(pa),R0[b]<lim(pb)
        if not(ia or ib): continue
        if ia and ib:
            m=5; q=jag(pa,pb,m,.035); f=g.uniform(.22,.75); u=np.linspace(0,1,m); w=(W[a]*(1-u)+W[b]*u)*(f+(1-f)*np.abs(2*u-1)**1.3)
            if g.random()<.10: q,w=q[:3],w[:3]*np.array([1,.6,0])
            strip(q,w)
        else: c,d=(a,b) if ia else (b,a); ends.append((V.vertices[c],V.vertices[d],W[c]))
    def branch(p,ang,l,w,lev=0):
        m=max(3,int(l/.42)); q=[p]; an=ang; rad=np.arctan2(p[1],p[0])
        for i in range(m): an+=g.normal(0,.26); an+=.25*((rad-an+np.pi)%(2*np.pi)-np.pi)*(lev==0); q.append(q[-1]+l/m*np.array([np.cos(an),np.sin(an)]))
        u=np.linspace(0,1,m+1); strip(q,w*(1-u)**.8*(.75+.5*g.random(m+1)))
        if lev<2:
            for i in range(1,m):
                if g.random()<(.62 if lev==0 else .16): branch(q[i],np.arctan2(*(q[i]-q[i-1])[::-1])+g.choice([-1,1])*g.uniform(.45,1.05),l*(1-i/m)*g.uniform(.35,.8)+.25,w*(1-i/m)*.62,lev+1)
    for p,d,w in ends: v=d-p; branch(p,np.arctan2(v[1],v[0]),g.choice([.5,1.1,2.1,3.0],p=[.15,.25,.35,.25])*g.uniform(.8,1.2),min(.30,w*1.25))
    for _ in range(46): r=4.6*np.sqrt(g.random()); w=g.uniform(0,2*np.pi); branch(r*np.array([np.cos(w),np.sin(w)]),g.uniform(0,2*np.pi),g.uniform(.3,.9),g.uniform(.05,.10),1)      # fine hair cracks inside the plates
    L_=cv2.resize(A,(N,N),interpolation=cv2.INTER_AREA).astype(np.float32)/255; L_=np.maximum(cv2.GaussianBlur(L_,(0,0),1.3),.55*cv2.GaussianBlur(L_,(0,0),5.))
    for i,ri in enumerate(V.point_region):
        c=V.regions[ri]
        if -1 in c or not len(c) or np.hypot(*S[i])>4.9: continue
        cv2.fillPoly(D,[np.round(P(V.vertices[c])*16).astype(np.int32)],float(g.choice([.05,.18,.34,.52],p=[.3,.3,.25,.15])*np.clip((5.4-np.hypot(*S[i]))/1.6,0,1)),cv2.LINE_AA,4)
    return L_,cv2.GaussianBlur(D,(0,0),2.)
def tex():
    global _t
    if _t is None:
        import os
        f='fit/fxfloor8.npy'
        if not os.path.exists(f): T_=np.load('fit/fxfloor6.npy') if os.path.exists('fit/fxfloor6.npy') else thicken(make_tex()); l_,d_=cracks(T_.shape[0]); T_[...,0]=l_; T_[...,3]=np.maximum(T_[...,3]*.8,d_); from glass import glass; T_[...,1],T_[...,4],bl=glass(T_.shape[0]); T_[...,3]=np.maximum(T_[...,3],bl); np.save(f'{f[:-4]}_{os.getpid()}.npy',T_); os.replace(f'{f[:-4]}_{os.getpid()}.npy',f)      # own file first: several workers may start together
        _t=np.load(f)
    return _t
def nz(u,v,seed):   # smooth random field, periodic
    G_=_NZ[seed%4]; return cv2.remap(G_,(np.mod(u,1)*255).astype(np.float32),(np.mod(v,1)*255).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)
_NZ=[cv2.GaussianBlur(np.tile(np.random.default_rng(40+i).uniform(0,1,(256,256)).astype(np.float32),(3,3)),(0,0),1.6)[256:512,256:512] for i in range(4)]; _NZ=[(q-q.min())/(q.max()-q.min()) for q in _NZ]
def brush(X,Z,r0,w,ph,arc,seed,soft=.34,pw=.8):
    """one wind stroke lying on the floor: soft edges, thick middle, thin ends, streaks along the arc (r0 = outer radius, ph = start angle, arc = part of the circle)"""
    r=np.hypot(X,Z); u=np.mod(np.arctan2(Z,X)-ph,2*np.pi)/(2*np.pi*arc); on=u<1; u=np.minimum(u,1); prof=np.maximum(0,np.sin(np.pi*u))**pw; W=w*(.16+.84*prof); s_=(r0-r)/W; stre=nz(np.clip(s_,-1,2)*.33+.5,u*.10+seed*.37,seed)
    v=np.clip((s_+soft*.6)/(soft*1.6),0,1)*np.clip((1.02-s_)/.75,0,1)**1.2; return (v*(.55+.75*stre)*np.minimum(1,prof*1.7)*on).astype(np.float32)
def stroke(X,Z,rt,rh,w,tail,head,seed,fray=.13):
    """one brushed wind stroke: thin tail, grows to a broad head with a torn end (angles in degrees, rt/rh = outer radius at tail/head)"""
    sp=np.radians(max(head-tail,1.)); r=np.hypot(X,Z); u=np.mod(np.arctan2(Z,X)-np.radians(tail),2*np.pi)/sp; u=np.where(u*sp>2*np.pi-.02,0,u); q=np.clip(u,0,1); W=w*(.16+.84*np.minimum(1,q*1.4)**.9); s_=(rt+(rh-rt)*q-r)/W; k=np.clip(s_,-1,2)
    fine=nz(k*.13+seed*.21,q*.03+seed*.37,seed); wide=nz(k*.05+.4+seed*.13,q*.04+seed*.11,seed+1); end=1-fray*(.10+1.1*fine); v=np.clip((s_+.12)/.30,0,1)*np.clip((1.10-s_)/.48,0,1)*np.clip((end-u)/.05,0,1)*np.clip(q/.10,0,1)
    return (v*np.clip(.78+.38*wide-.60*np.clip((q-.6)/.4,0,1)*(1-fine)**2-.45*np.clip((.35-q)/.35,0,1)*(1-fine),0,1.1)).astype(np.float32)
IMP=np.array([-.1,0.,-.4+TRf(157)])
#      star starts at (light = .9 earlier) centre (world)  size  kind    star arms (deg, length) in the picture; centres triangulated from both views (blob.py)
HIT=[(15.1, (-.50,2.48,-.93), 1.0,'line',  ((38,1.0),(135,1.05),(218,1.0),(318,.95))),
     (37.7, (-.12,3.35,-.08), 1.5,'shard', ((74,1.55),(-15,1.45),(163,1.5),(254,1.35))),
     (61.3, (.50,1.20,.50),   1.1,'shard', ((68,1.5),(-24,1.45),(156,1.45),(250,1.3))),
     (85.2, (.20,3.38,.78),   1.2,'side',  ((78,1.5),(-10,1.6),(167,1.55),(259,1.45))),
     (105.6,(-.37,2.40,1.50), 1.4,'shard', ((78,1.7),(-14,1.7),(166,1.6),(262,1.5))),
     (115.1,(.45,3.20,1.90),  1.2,'cross', ((90,2.1),(0,2.0),(180,2.0),(270,2.0))),
     (155.8,(-.44,2.10,3.00), 1.35,'none',  ((97,.62),(4,.7),(187,.72),(272,.6)))]
HIT=[(h,np.array(c,float),s,k,st) for h,c,s,k,st in HIT]
ARM2={0:((34,1.1),(112,.95),(224,1.),(286,.95)),1:((56,1.6),(147,1.7),(233,1.75),(323,1.5)),2:((78,1.45),(167,1.35),(258,1.3),(-14,1.4)),3:((115,1.2),(14,1.3),(272,1.45),(196,1.2)),4:((100,1.35),(10,1.15),(190,1.1),(280,1.35))}      # roll of the star in the behind recording
def light(a): return cl((a+.95)/.35)*cl(1-(a+.9)/8.1)      # green light: on in one frame, then straight down in 8 frames (measured on the floor)
#     foot   from   to   life width dark
SL=[('Right',11.8,15.1,3.8,.42,0),('Left',30.8,37.2,11,.34,1),('Right',54.6,61.3,9.,.42,1),('Left',78.2,85.0,10.5,.34,2),('Right',102.3,107.4,5.2,.42,4),('Left',111.8,117.2,6.2,.52,4),('Right',149.4,157.9,6.4,.70,5)]
class Layer(L0):
    def __init__(s,v,z): super().__init__(v,z); s.K=np.zeros_like(s.E); s.W=np.zeros_like(s.E); s.H=np.zeros_like(s.E); s.S=np.zeros_like(s.E); s.M=np.zeros_like(s.E); s.G=np.zeros_like(s.E); s.GW=np.zeros_like(s.E)      # G = green spark with soft edge and glow, GW = its light heart; M = opaque mint wind strokes (over 1: whiter); H = pure white light, S = pale grey air (wind rings, puffs)
    def poly(s,pts,val,depth=None,dark=False,bias=.6,mx=False,lay=None,white=0.):
        pts=np.asarray(pts,float)
        if not np.isfinite(pts).all() or abs(pts).max()>9000 or val<=.004: return
        x0,y0=np.floor(pts.min(0)).astype(int)-2; x1,y1=np.ceil(pts.max(0)).astype(int)+3; x0,y0=max(x0,0),max(y0,0); x1,y1=min(x1,s.w),min(y1,s.h)
        if x1<=x0 or y1<=y0: return
        m=np.zeros((y1-y0,x1-x0),np.uint8); cv2.fillPoly(m,[np.round((pts-[x0,y0])*16).astype(np.int32)],255,cv2.LINE_AA,4); m=m.astype(np.float32)*(val/255)
        if depth is not None: m*=np.clip((s.z[y0:y1,x0:x1]-depth+bias)/.25,0,1)
        lay=lay or ('D' if dark else 'E'); c=getattr(s,lay)[y0:y1,x0:x1]
        if lay=='K': np.maximum(s.W[y0:y1,x0:x1],m*white,out=s.W[y0:y1,x0:x1])
        np.maximum(c,m,out=c) if (lay not in 'EH' or mx) else np.add(c,m,out=c)
    def arm(s,c,d,L,w,val,p=2.3,n=9,**k):
        """concave tapered spike: broad at the centre, needle at the tip"""
        d=np.asarray(d,float); d=d/(np.linalg.norm(d)+1e-9); q=np.array([-d[1],d[0]]); u=np.linspace(0,1,n); h=w*(1-u)**p; a=c+np.outer(u*L,d); s.poly(np.r_[a+q*h[:,None],(a-q*h[:,None])[::-1]],val,**k)
    def star4(s,c,u,l,asp,val,pw=3.,**k):
        """four-pointed concave shard; u = long direction"""
        u=np.asarray(u,float); u=u/(np.linalg.norm(u)+1e-9); q=np.array([-u[1],u[0]]); th=np.linspace(0,2*np.pi,25)[:-1]; r=np.abs(np.cos(th))**pw; b=np.abs(np.sin(th))**pw; s.poly(c+np.outer(np.sign(np.cos(th))*r*l,u)+np.outer(np.sign(np.sin(th))*b*l*asp,q),val,**k)
    def lens(s,c,u,l,hw,val,**k):
        """slim smooth lens, half length l and half width hw in pixels"""
        u=np.asarray(u,float); u=u/(np.linalg.norm(u)+1e-9); q=np.array([-u[1],u[0]]); x=np.linspace(-1,1,13); h=max(hw,.5)*(1-x*x)**1.3; val=val*min(1.,hw/.5); s.poly(np.r_[c+np.outer(x*l,u)+np.outer(h,q),(c+np.outer(x*l,u)-np.outer(h,q))[::-1]],val,**k)
    def ring2(s,c,rad,w,val,nrm=(0,1,0),n=72,ph=0.,arc=1.,lay='E',white=0.,pw=1.):
        """brushed ring: width and strength fade along the arc like a wind stroke"""
        nrm=np.asarray(nrm,float); nrm/=np.linalg.norm(nrm); a=np.cross(nrm,[.3,.2,.9]); a/=np.linalg.norm(a); b=np.cross(nrm,a); u=np.linspace(0,1,n+1); t=ph+2*np.pi*arc*u; prof=np.sin(np.pi*u)**pw if arc<1 else .35+.65*np.sin(np.pi*u*2+ph)**2
        o=c+np.outer(np.cos(t),a)*rad+np.outer(np.sin(t),b)*rad; i=c+(o-c)*(1-np.minimum(.9,w*prof/rad))[:,None]; Po,z1=s.p(o); Pi,_=s.p(i)
        for j in range(n):
            if min(z1[j],z1[j+1])>.6: s.poly([Po[j],Po[j+1],Pi[j+1],Pi[j]],val*(.3+.7*prof[j]),z1[j],mx=True,lay=lay,white=white)
def _soft_ring(L,c,rad,w,val,nrm,ph,arc,n=72,lay=None):
    """thin wind loop in the air with soft edges: three nested bands"""
    nrm=np.asarray(nrm,float); nrm/=np.linalg.norm(nrm); a=np.cross(nrm,[.3,.2,.9]); a/=np.linalg.norm(a); b=np.cross(nrm,a); u=np.linspace(0,1,n+1); t=ph+2*np.pi*arc*u; pf=np.sin(np.pi*u)**.8; d=np.outer(np.cos(t),a)+np.outer(np.sin(t),b)
    for lo,hi,v_ in((-1.5,1.5,.14),(-1.,1.,.32),(-.55,.55,1.)):
        A,z=L.p(c+d*(rad+lo*w*.5*pf)[:,None]); B,_=L.p(c+d*(rad+hi*w*.5*pf)[:,None])
        for j in range(n):
            if min(z[j],z[j+1])>.6: L.poly([A[j],A[j+1],B[j+1],B[j]],val*v_*(.25+.75*pf[j]),z[j],mx=True,lay=lay)
Layer.soft_ring=_soft_ring
def stones(t): return None   # (v1: three crossed boxes, looked like crumpled stars) -> rocks()
def _rock(g,s,flat=1.):
    """convex, faceted stone: hull of a few points on a bumpy ball"""
    from scipy.spatial import ConvexHull
    p=g.normal(0,1,(17,3)); p/=np.linalg.norm(p,axis=1)[:,None]; p=p*g.uniform(.86,1.10,(17,1))*[1.,.88*flat,.94]*s*.66; h=ConvexHull(p); F=[]
    for f,e in zip(h.simplices,h.equations): F.append((p[f],e[:3]))
    return p,F
_R=None
#   positions (studs, world) at frames 157, 163, 168, 174, 205; size; dark. The first seven are triangulated from the two recordings, the rest is estimated
RT=[([(.2,.6,4.0),(.86,4.6,2.57),(.6,6.4,1.5),(.4,7.4,.4),(.2,9.2,-1.6)],.78,0),([(.3,.8,4.6),(2.1,5.1,5.9),(3.55,6.45,7.6),(4.85,7.34,9.1),(8.,8.6,12.4)],.62,0),([(.4,.6,5.),(3.15,3.86,7.55),(5.3,4.64,9.9),(7.6,5.,12.5),(12.,5.3,17.5)],.55,0),
    ([(-.3,.5,5.),(-1.05,1.97,6.94),(-1.72,1.3,10.),(-2.3,.75,12.6),(-3.4,.3,16.)],.85,0),([(.4,.8,4.6),(3.1,5.6,5.9),(5.25,7.8,7.35),(7.,9.2,8.6),(10.5,11.6,11.)],.62,0),([(.6,.6,3.6),(5.75,3.27,1.47),(8.9,3.5,.6),(11.4,3.4,0.),(16.,2.9,-1.2)],.7,0),([(.3,.5,3.4),(2.0,3.95,2.26),(3.1,4.6,1.2),(4.1,4.75,.3),(6.4,4.6,-1.6)],.62,0),
    ([(.1,.5,3.6),(.8,2.4,1.4),(.85,3.3,-1.2),(-.28,4.71,-5.4),(-3.2,5.9,-12.)],.90,0),([(.1,.3,5.),(.9,1.7,7.),(1.2,2.3,7.9),(1.5,2.4,8.6),(1.9,.2,9.8)],.34,1),([(.1,.3,5.),(1.6,1.2,7.6),(1.9,1.9,8.3),(2.1,2.2,8.8),(2.5,.6,9.9)],.26,1),([(0.,.3,4.4),(.6,2.6,7.4),(.8,3.2,8.4),(.95,3.4,9.),(1.3,2.6,10.4)],.22,1),([(0.,.3,4.),(2.4,.9,4.5),(3.2,.3,4.9),(3.2,.2,4.9),(3.2,.1,4.9)],.4,1)]
SLAB=[((-1.43,.22,4.23),(.17,.22,.40),.25),((-1.91,.12,2.67),(.30,.17,.34),.6),((1.81,.12,4.02),(.24,.15,.22),1.2),((1.35,.10,3.1),(.30,.14,.24),2.),((-.75,.12,2.05),(.40,.20,.30),.9)]      # dark pieces of floor that stay lying at the crater (first three measured)
GLAS=[((-2.05,.42,4.25),.62),((.10,.46,4.72),.52)]      # two clear grey boulders in the crater, they come and go softly (measured in the side view)
def rocks():
    """light stones fly out, slow down in the air and shrink (as in the film); small dark ones fall back"""
    global _R
    if _R is None:
        from scipy.interpolate import PchipInterpolator
        g=np.random.default_rng(23); _R=[(PchipInterpolator([157,163,168,174,205],np.array(p)),s,_rock(g,s),g.normal(0,.10,3),dk) for p,s,dk in RT]
        for (c,s,r) in SLAB: p,F=_rock(g,1.); m=np.array(s)*1.25; M=R.from_euler('yxz',[r,.35,.2]).as_matrix(); Q=lambda q:(q*m)@M.T; _R.append((np.array(c),0,(Q(p),[(Q(f),(n/m)@M.T/np.linalg.norm((n/m))) for f,n in F]),None,2))
        for c,r_ in GLAS: _R.append((np.array(c),0,_rock(g,r_*1.55),None,3))
    return _R
SUND=np.array([-.92,1.,-.62])/np.linalg.norm([-.92,1.,-.62])
NEAR=0.      # > 0: leave out flying stones that come closer than this to the camera (three-sides film only, the film cameras keep all)
def draw_rocks(o,L,t,amb=0.,crater=False):
    if not 157<t<206: return
    X=[]
    for tr,s,(p,F),w,dk in rocks():
        if (dk>1)!=crater or (NEAR and dk<2 and min(np.linalg.norm(tr(q)-L.v.C) for q in np.arange(157,195,2.))<NEAR): continue
        if dk>1: k_=cl((t-157.2)/1.2)*cl((196-t)/16) if dk==2 else 1.*(163<t<193); rot=np.eye(3); x=tr
        else: k_=cl((t-157)/1.5)*(cl((204-t)/30)**.8 if not dk else cl((192-t)/12)); rot=R.from_rotvec(w*((t-157) if t<175 else 18+(t-175)*.5)).as_matrix(); x=tr(t)
        if k_<.05: continue
        X.append((float(((x-L.v.C)@L.v.R.T)[2]),x,p*k_@rot.T,[(f*k_@rot.T,n@rot.T) for f,n in F],dk,s))
    for z,x,p,F,dk,s in sorted(X,key=lambda k:-k[0]):
        if z<1.2: continue
        P,_=L.p(x+p); h=cv2.convexHull(np.round(P*16).astype(np.int32)); x0,y0=np.floor(P.min(0)).astype(int)-2; x1,y1=np.ceil(P.max(0)).astype(int)+3; x0,y0=max(x0,0),max(y0,0); x1,y1=min(x1,L.w),min(y1,L.h)
        if x1-x0<2 or y1-y0<2: continue
        al=1. if dk<3 else   .60*cl((t-163)/6)*cl((193-t)/12)
        m=np.zeros((y1-y0,x1-x0),np.uint8); cv2.fillPoly(m,[h-np.array([x0,y0])*16],255,cv2.LINE_AA,4); base=np.array([.497,.564,.627] if not dk else [.155,.17,.20] if dk<3 else [.38,.45,.40]); c=np.zeros((y1-y0,x1-x0,3),np.float32); c[:]=base*.55
        for f,n in F:
            if (x+f.mean(0)-L.v.C)@n>=0: continue
            q,_=L.p(x+f); li=.17+.86*max(0.,float(n@SUND))+.10*max(0.,float(n[1])); cv2.fillPoly(c,[np.round((q-[x0,y0])*16).astype(np.int32)],tuple(float(v_) for v_ in base*li),cv2.LINE_8,4); cv2.polylines(c,[np.round((q-[x0,y0])*16).astype(np.int32)],True,tuple(float(v_) for v_ in base*li*1.04),1,cv2.LINE_8,4)
        A=(m/255.*np.clip((L.z[y0:y1,x0:x1]-z+.12)/.12,0,1)).astype(np.float32)[...,None]*al; o[y0:y1,x0:x1]=o[y0:y1,x0:x1]*(1-A)+c*A
        if x[1]<2.2 and dk<3:   # shadow on the floor, only close to it
            g_=x+p; g_=g_-SUND*(g_[:,1:2]/SUND[1]); q,zq=L.p(g_)
            if zq.min()>1: hh=cv2.convexHull(q.astype(np.float32))[:,0]; L.poly(hh,.42*cl(1.2-x[1]/9),zq.mean(),lay='D',bias=.35)
def flash(t):   # opponent turns white after a hit (0..1), curve measured on the head
    return max([0]+[cl((t-h+.2)/1.7)*cl(1-(t-h-1.8)/12.5) for h,*_ in HIT if h-1<t<h+15])
EXT={78.2:(np.array([[1.4,3.5,1.0],[2.6,3.4,.45],[3.4,3.2,-.5]]),np.array([.2,3.3,-1.2])),54.6:(np.array([[1.5,1.05,.95],[2.8,.85,.65],[3.9,.6,-.5]]),np.array([.6,.6,-1.4])),30.8:(np.array([[-1.5,3.75,-.1],[-2.5,3.35,-.5],[-3.0,2.7,-1.1]]),np.array([.3,2.9,-1.6]))}
def trail(L,Q,t,s,a,b,life,w,dk):
    if not a<t<b+life+1: return
    e=min(t,b); n=44; ts=np.linspace(a,e,n); pt=np.empty((n,3)); hp=np.empty((n,3))
    for i,x in enumerate(ts):
        j=int(x); f=x-j; p0,h0=sole(Q[j],s); p1,h1=sole(Q[min(j+1,len(Q)-1)],s); d0,d1=p0-h0,p1-h1; l=np.linalg.norm(d0)*(1-f)+np.linalg.norm(d1)*f; d=d0*(1-f)+d1*f; d/=np.linalg.norm(d)+1e-9; hp[i]=h0*(1-f)+h1*f; pt[i]=hp[i]+d*l
    for _ in range(3): pt[1:-1]=.25*pt[:-2]+.5*pt[1:-1]+.25*pt[2:]
    o=pt-hp; o/=np.linalg.norm(o,axis=1)[:,None]
    ring=a in RING
    if not ring and a in EXT and t>b-.6:      # the arc runs on past the foot after the hit
        from scipy.interpolate import CubicSpline
        E_=np.r_[pt[-1:],EXT[a][0]]; q=np.linspace(0,cl((t-b+.6)/1.4),16)[1:]*(len(E_)-1); X_=CubicSpline(np.arange(len(E_)),E_)(q); O_=X_-EXT[a][1]; O_/=np.linalg.norm(O_,axis=1)[:,None]; w_=np.linspace(0,1,15)[:,None]; O_=O_*w_+o[-1]*(1-w_); O_/=np.linalg.norm(O_,axis=1)[:,None]; pt=np.r_[pt,X_]; o=np.r_[o,O_]; n+=15
    z2=dk==2; vb=1.
    if z2: w*=1.45; vb=1.5; pt=pt+o*.16; tg=np.gradient(pt,axis=0); o2=np.cross(tg,pt-L.v.C); o2/=np.linalg.norm(o2,axis=1)[:,None]+1e-9; sg=np.cumprod(np.r_[1.,np.where((o2[1:]*o2[:-1]).sum(1)<0,-1.,1.)]); o2*=sg[:,None]; o2*=-1. if (o2[len(o2)//3:,1]).mean()>0 else 1.; o2=cv2.blur(o2,(1,7),borderType=cv2.BORDER_REPLICATE); o=o2*.8+o*.35; dk=0      # high round kick: ribbon stands upright, seen flat from the side
    n=len(pt); u=np.linspace(0,1,n); fd=cl((b+life+1-t)/life); young=cl((b+.8-t)/.8) if a in RING else cl((b+2.2-t)/1.5); pf=np.sin(np.pi*u**.75)**.8*np.clip(u*2.6,0,1)**.5 if t>b+.5 else np.clip(u*1.35,0,1)**.8*np.clip((1-u)*9+.55,0,1)
    if a==54.6 and t>b-.2: k_=cl((t-b+.2)/1.8); uc=.27*k_; q_=np.sin(np.pi*np.clip((u-uc)/(1-uc),0,1)**1.8)**.9; pf=pf*(1-k_)+k_*q_*1.05*(1-.62*cl((t-b-2.)/6.))
    if dk>3 and t>b-.5: k_=cl((t-b+.5)/2); pf=pf*(1-k_)+k_*np.clip(u,0,1)**1.15*np.clip((1-u)*11+.62,0,1)*1.3
    st=np.floor(u*9)/9; blk=(.55+.45*np.sin(st*19.3)**2)*np.clip(u*3,0,1)     # stepped green band of the original
    def band(lo,hi,val,**k):
        A,zz=L.p(pt+o*np.asarray(lo)[:,None]); B,_=L.p(pt+o*np.asarray(hi)[:,None]); vv=np.broadcast_to(val,n)
        for i in range(n-1): L.poly([A[i],A[i+1],B[i+1],B[i]],float(vv[i]),zz[i],bias=1.3,mx=True,**k)
    if young>0 and dk not in(3,4,5): band(-w*1.0*blk,w*1.2*blk,.66*young,lay='K',white=.12)
    w=w*(1-.80*cl((t-b+.6)/6.)) if dk==5 else w; pf=pf*np.clip((u-.02-.9*cl((t-b-2.)/5.)*.6)*2.6,.05,1)**.8 if dk==5 and t>b+2 else pf
    u0=(.95*cl((t-b-.3)/(life-1.2))**(1. if dk==4 else 1.9) if dk>3 else .62*cl((t-b-.8)/life)**.9); ed=np.clip(np.minimum((u-u0)*5,(1-u)*7+.35),0,1)          # both ends run out thin and faint
    for lo,hi,vl in((-1.15,.50,.10),(-1.0,.40,.22),(-.86,.30,.5),(-.74,.22,1.3),(-.62,.14,2.6),(-.50,.06,4.2)): band(.06+w*lo*pf*(.2+.8*fd),.08+w*hi*pf*fd,vb*vl*fd**(.45 if z2 else .75)*(.35*(u>u0)+.65*ed)*ed**.3*(((.10+.90*np.clip((u-.32)*2.2,0,1)**1.2)*(u>uc))**cl((t-b)/1.5) if a==54.6 and t>b-.2 else 1.)*(cl((b+.7-t)/.7) if ring else cl((b+(6.5 if a==30.8 else 3.6)-t)/3.2) if dk==1 and a!=54.6 else cl((b+9.5-t)/6.) if dk==1 else 1))
    if dk>3 and t>b-(3.4 if dk==4 else 6.5):      # thick black feather that lies directly outside the light: many strokes along the arc
        g=np.random.default_rng(int(a)); m=26; f4=cl((b+5.3-t)/3.4)**.8*(cl((t-b+3.4)/1.2) if dk==4 else 1.); wide=.62*cl((t-b+3.6)/2.2) if dk==4 else .80*cl((t-a)/3)
        if dk==5:
            for off,wj,vl,s8 in((.60,.030,.95,.0),(.655,.030,.85,.05),(.71,.022,.65,.11),(.775,.016,.48,.03),(.85,.012,.34,.16),(.95,.009,.22,.08),(.54,.014,.5,.13)):      # one clear black line with a few fainter ones beside it; it meets the light at the foot
                e=np.clip(np.minimum((u-max(0,u0-.12)-s8)*3.,(1-u)*7),0,1); c0=w*.34+off*(np.clip(1-u,0,1)**.55*.85+.12)*cl((t-a)/3); band(c0-wj*e,c0+wj*e,vl*f4*e**1.1,lay='D')
            m=0
        for j in range(m):
            x_=j/m; q0=w*.40+wide*(x_+.02*g.normal()); s0=max(u0-.1,.22+.20*x_*g.uniform(.4,1.4)); s1=1.-g.uniform(0,.05)-.10*x_*g.random(); e=np.clip(np.minimum((u-s0)*4.5,(s1-u)*22),0,1); wj=g.uniform(.022,.05); c0=(q0 if dk==4 else w*.32+(q0-w*.32)*np.clip(u*1.7-.35,.04,1))*((.25+.75*np.clip(np.sin(np.pi*np.clip(u,0,1)**1.35)*1.25,0,1)) if t>b else np.clip(u*1.5,0,1)); band(c0-wj*e**.5,c0+wj*e**.5,.98*(1-.45*x_**2.2)*(1 if j%4 else .72)*f4*e,lay='D')
    if dk and dk<4 and (dk==3 or t>b-1.2) and not ring:      # dark feather above the light: many fine strokes, together one soft shape
        g=np.random.default_rng(int(a)); m=16
        for j in range(m):
            if a==54.6 and t>b+.6 or a==30.8 and t>b+2.2: break
            q0=.10+.62*(j/m)**1.1+.012*g.normal(); s0,s1=g.uniform(0,.16)+.10*j/m,1-g.uniform(0,.22)-.12*j/m; e=np.clip(np.minimum((u-s0)*6,(s1-u)*5),0,1); wj=g.uniform(.02,.055); c0=(w*.45+q0*(.30+.85*pf)); c0=w*.18+(c0-w*.18)*.42 if a==54.6 else w*.30+(c0-w*.30)*(1-.55*cl((t-b)/2.)) if a==30.8 else c0; band(c0-wj*e,c0+wj*e,.86*(1-.72*j/m)*fd**.8*e*g.uniform(.6,1.),lay='D')
        if a==54.6: uc=.27*cl((t-b+.2)/1.8); e=np.clip(np.minimum((u-uc)*11,(uc+.30-u)*7),0,1)*cl((t-b-.4)/1.2); band(w*(.05-.10*e),w*(.05+.16*e),.95*fd**.5*e,lay='D')
        if a==30.8 and t>b+1.2: e=np.clip(np.minimum((u-.45)*3.2,(1-u)*5),0,1); q_=cl((t-b-1.2)/1.)*cl((b+12.-t)/4.); band(w*.22-.055*e,w*.22+.075*e,1.05*q_*e**.6,lay='D'); band(w*.42-.02*e,w*.42+.02*e,.6*q_*e,lay='D')
        elif a!=54.6: band(w*.3+.05*pf,w*.45+.42*pf,.30*fd*ed,lay='D')
#      centre, tilt, tilt direction, radius, first and last angle, width, life: flat circles fitted to both recordings (ringfit.py, 0.8 / 2.4 / 1.8 pixels off)
RING={30.8:((-.663,1.016,-1.561),1.049,4.608,3.032,197,371,.24,12.),54.6:((.260,.418,-2.080),.091,4.189,2.738,168,382,.30,12.5),78.2:((.934,2.521,-1.847),.304,4.496,2.867,138,334,.38,11.6)}
def arc3(L,c,th,ph,rad,q0,q1,w,val,lay='E',pw=.6):
    """soft arc on a flat circle in the room (same angles as ringfit.py)"""
    if val<=.02: return
    n=60; s=np.linspace(0,1,n); q=np.radians(q0+(q1-q0)*s); nr=np.array([np.sin(th)*np.cos(ph),np.cos(th),np.sin(th)*np.sin(ph)]); A=np.cross(nr,[.1,0,1.]); A/=np.linalg.norm(A); B=np.cross(nr,A); o=np.outer(np.cos(q),A)+np.outer(np.sin(q),B); P=np.sin(np.pi*s)**pw
    for k,v_ in((1.35,.18),(1.,.45),(.70,1.)):
        U,zz=L.p(np.array(c)+o*(rad-k*w*.5*P)[:,None]); V_,_=L.p(np.array(c)+o*(rad+k*w*.5*P)[:,None])
        for i in range(n-1): L.poly([U[i],U[i+1],V_[i+1],V_[i]],float(val*v_*(.35+.65*P[i])),zz[i],bias=.6,mx=True,lay=lay)
def slash(L,t,a,b):
    """thin light arc that stands in the room after a round kick: white green in the middle, dark thin tips, gets thinner until it is gone"""
    c,th,ph,rad,q0,q1,w0,life=RING[a]; x=t-b
    if not -.3<x<life: return
    n=72; s=np.linspace(0,1,n); q=np.radians(q0+(q1-q0)*s); nr=np.array([np.sin(th)*np.cos(ph),np.cos(th),np.sin(th)*np.sin(ph)]); A=np.cross(nr,[.1,0,1.]); A/=np.linalg.norm(A); B=np.cross(nr,A); o=np.outer(np.cos(q),A)+np.outer(np.sin(q),B); pt=np.array(c)+rad*o
    w=w0*cl((x+.3)/.8)*(1-cl((x-3.)/(life-3.)))**.9; P=np.sin(np.pi*s)**.85; hb=np.clip(np.sin(np.pi*s)*1.55-.38,0,1)*cl((life-1.-x)/4.); sd=(.86+.14*np.sin(s*37+a))
    def band(lo,hi,val,**k):
        U,zz=L.p(pt+o*(lo*w*P)[:,None]); V_,_=L.p(pt+o*(hi*w*P)[:,None]); val=np.broadcast_to(val,n)
        for i in range(n-1):
            if val[i]>.01: L.poly([U[i],U[i+1],V_[i+1],V_[i]],float(val[i]),zz[i],bias=-.10 if a==30.8 else .45,mx=True,**k)
    if a==30.8: hb=hb*cl((7.5-x)/4.5)
    tip=np.clip(np.minimum(s,1-s)*9,0,1); f=cl((life-x)/2.5)
    band(-.46,.62,.95*f*tip*(1-.75*hb),lay='D'); band(.66,.80,.50*f*tip,lay='D')                       # dark body, seen at both tips
    band(-.55,.60,.80*f*hb,lay='K',white=.02); band(-.50,.30,.95*f*np.clip(hb*1.5,0,1)*sd,lay='K',white=.45)
    for lo,hi,v_ in((-.55,.42,.35),(-.46,.28,.8),(-.38,.16,1.6),(-.30,.06,2.6)): band(lo,hi,v_*hb**1.2*(.35+.65*cl((9.-x)/6.)))
    band(-.13,.02,.9*f*np.clip(np.sin(np.pi*s)*2.6-.35,0,1)*(1-hb)*cl((life-2.-x)/3.)*(cl((3.5-x)/2.5) if a==30.8 else 1.))                    # fine green core that runs on into the dark tips
def sweep(L,P,hub,w,u0,u1,val,dark=0.,seed=1):
    """free ribbon through world points P (smooth), bright from u0 to u1: soft green light, dark feather strokes outside"""
    from scipy.interpolate import CubicSpline
    P=np.asarray(P,float); n=48; q=np.linspace(cl(u0),cl(u1),n); pt=CubicSpline(np.arange(len(P)),P)(q*(len(P)-1)); o=pt-hub; o/=np.linalg.norm(o,axis=1)[:,None]; u=np.linspace(0,1,n); pf=np.clip(np.minimum(u*3.2,(1-u)*3.2),0,1)**.7
    def band(lo,hi,vv,**k):
        A,zz=L.p(pt+o*np.asarray(lo)[:,None]); B,_=L.p(pt+o*np.asarray(hi)[:,None])
        for i in range(n-1): L.poly([A[i],A[i+1],B[i+1],B[i]],float(vv[i]),zz[i],bias=1.3,mx=True,**k)
    if dark>0:
        g=np.random.default_rng(seed)
        for j in range(22): q0=w*(.25+1.9*(j/22)); s0,s1=g.uniform(0,.25),1-g.uniform(0,.3); e=np.clip(np.minimum((u-s0)*5,(s1-u)*4),0,1); wj=g.uniform(.03,.06); band((q0-wj)*pf,(q0+wj)*pf,dark*(1-.6*j/22)*e*g.uniform(.6,1.),lay='D')
    for lo,hi,vk,ve in((-1.,.9,.38,.0),(-.75,.7,.62,.12),(-.45,.45,.86,.35),(-.18,.22,.92,.55)):
        band(w*lo*pf,w*hi*pf,vk*val*pf,lay='K',white=.05); 
        if ve: band(w*lo*pf,w*hi*pf,ve*val*pf)
def bil(L,c,a,b): return c+L.v.R[0]*a-L.v.R[1]*b            # point beside c in the picture plane (a right, b up, studs)
def _dir(q): return np.array([np.cos(np.radians(q)),-np.sin(np.radians(q))])
def needle(L,A,B,w,val,dark=False,white=0.,lay=None,pk=.45):   # lay='H' = white
    """thin tapered line between two world points (w = full width in studs); thinner than a pixel -> fainter, not thicker"""
    (p,q),z=L.p(np.stack([A,B])); 
    if min(z)<.6: return
    d=q-p; l=np.linalg.norm(d)
    if l<.5: return
    d/=l; n=np.array([-d[1],d[0]]); W=w*.5*L.v.f*L.k/z.mean(); f=min(1.,W/.55); W=max(W,.55); m=p+d*l*pk; L.poly([p,m-n*W*.8-d*l*.12,m-n*W,m-n*W*.8+d*l*.12,q,m+n*W*.8+d*l*.12,m+n*W,m+n*W*.8-d*l*.12],val*f,z.mean(),dark=dark,lay=lay,white=white)
def burst(L,p,rad,val,g,n=18,core=.22,depth=True,lay=None,white=1.,w=.075):
    """ball of needles: white hot middle"""
    if val<=.02: return
    (pp,),z=L.p(p); px=L.v.f*L.k/z[0]; yy,xx=np.ogrid[:L.h,:L.w]; L.H+=(2.4*val*np.exp(-((xx-pp[0])**2+(yy-pp[1])**2)/(2*(px*rad*core)**2))*((L.z>z[0]-.6) if depth else 1.)).astype(np.float32)
    for j in range(n): w_=2*np.pi*(j+g.uniform(-.4,.4))/n; L.arm(pp,[np.cos(w_),np.sin(w_)],px*rad*g.uniform(.45,1.),px*rad*w,2.4*val,p=1.7,lay='H',**(dict(depth=z[0]) if depth else {}))
def star(L,p,r1,r2,val,rot=0.,green=0.,dark=False,depth=True,fat=1.):
    """lens star with 4 needle arms (r1 up/down, r2 left/right); green 0..1 = coloured"""
    if val<=.02: return
    (pp,),z=L.p(p); px=L.v.f*L.k/z[0]; k=dict(depth=z[0]) if depth else {}
    k['lay']='H'
    if green>.5: k['lay']='K'; k['white']=.05
    if dark: k['lay']='D'
    for q,l in((90+rot,r1),(270+rot,r1),(rot,r2),(180+rot,r2)): L.arm(pp,_dir(q),px*l,px*.17*fat*min(r1,r2)**.5*max(r1,r2)**.5,val if (green>.5 or dark) else 2.6*val,p=3.0,n=12,**k)
    if not dark:
        yy,xx=np.ogrid[:L.h,:L.w]; q2=((xx-pp[0])**2+(yy-pp[1])**2)/(px*.13*fat**1.6*(r1+r2)*.5)**2; T_=L.E if green>.5 else L.H; T_+=((.9 if green>.5 else 1.5)*val*np.exp(-q2/2)*((L.z>z[0]-.6) if depth else 1.)).astype(np.float32)
def leaf(L,p,d,l,val,yg=0.,asp=.22,black=True):
    """green leaf / diamond with a thin black rim, long side along d (world)"""
    (pp,qq),z=L.p(np.stack([p,p+np.asarray(d)*.2])); u=qq-pp; px=L.v.f*L.k/z[0]
    if z[0]<.6 or l*px<.8: return
    if black: L.star4(pp,u,l*px*1.95+1.,asp*.50,.92*val,depth=z[0],lay='D',pw=3.2); L.star4(pp,u,l*px*1.22+1.2,asp*1.25,.75*val,depth=z[0],lay='D',pw=2.4)
    L.star4(pp,u,l*px*1.06,asp*1.25,1.1*val,depth=z[0],lay='G',pw=2.3); L.star4(pp,u,l*px*(.50+.42*yg),asp*1.3,(.30+.75*yg)*val,depth=z[0],lay='GW',pw=2.1)
    if yg>.35: L.lens(pp,u,l*px*.72,max(l*px*asp*.30,.7),1.15*cl((yg-.35)/.4)*val,depth=z[0])      # young leaves: hot mint core
def loops(L,c,rad,w,val,nrm,ph,arc,lay='E',white=0.):
    """brushed thin ring in the air; nrm None = faces the camera"""
    if val<=.02: return
    n_=L.v.C-c if nrm is None else nrm; L.soft_ring(c,np.full(73,rad),w,val,n_,ph,arc,lay=lay) if lay in 'EHS' else L.ring2(c,rad,w,val,nrm=n_,ph=ph,arc=arc,lay=lay,white=white)
def drift(L,c,a,g,n,s,z0,z1,life=(16,46),spread=(1.,.85,.75),fwd=.7,big=1.):
    """diamonds that shoot out as leaves, slow down and hang in the air"""
    for j in range(n):
        lf=g.uniform(*life); d=g.normal(0,1,3)*spread+[0,.1,fwd]; d/=np.linalg.norm(d); far=g.uniform(z0,z1)*s; e0=g.normal(0,.62,3)*spread; ln=g.uniform(.10,.27)*big; sp=g.uniform(-.4,.4,3); hot=g.random()
        if a<.6 or a>lf: continue
        q=far*(1-np.exp(-a/3.6))+.006*a; r_=d*.7+e0*.8; r_*=max(1.,.62/(np.linalg.norm(r_)+1e-6)); p=c+r_*q+[0,-.0005*a*a,0]; yg=cl((7-a)/6.5); f=cl((lf-a)/(lf*.45))**.7; e=d+sp*(1-yg)*cl(a/14)+[0,.55*cl((a-7)/8),0]; leaf(L,p,e,ln*(.75+1.5*yg)*(.4+.6*f)*cl((a-.4)/1.2),1.,yg if yg>.05 else (.35 if hot>.75 else 0.),.10+.24*(1-yg)**2,black=a>5 and hot<.5)
def feathers(L,c,a,g,n,s,t0=0.,t1=10.,r1=1.15,l0=.62,back=False,aim=False):
    """long green needles that shoot out in all directions, slow down, shrink"""
    for j in range(n):
        d=g.normal(0,1,3)
        if aim: y_=1-2*(j+.5)/n; w_=j*2.39996+.6; d=np.array([np.sqrt(1-y_*y_)*np.cos(w_),y_*.95,np.sqrt(1-y_*y_)*np.sin(w_)])+.16*d; d[2]=abs(d[2])*.6 if d[2]<-.25 else d[2]
        d/=np.linalg.norm(d); far=g.uniform(.55,1.)*r1*s; l=l0*g.uniform(.45,1.)*s; lf=g.uniform(.6,1.)*t1; w=g.uniform(.07,.135); wt=g.uniform(.15,.75)
        u=(a-t0)/lf
        if not 0<u<1: continue
        q=.30*s+far*(1-(1-u)**4.); l*=(1-.55*u)*cl(u*8+.35); f=cl((1-u)*3); (pp,qq),z=L.p(np.stack([c+d*q,c+d*(q+.2)])); dd=qq-pp; k=np.linalg.norm(dd)/(.2*L.v.f*L.k/z[0]+1e-6); px=L.v.f*L.k/z[0]
        if z[0]<.6: continue
        if aim: leaf(L,c+d*q,d,l*.80,f*(1.-.25*u),cl(1.5*wt+.45-.45*u),min(.17,w*1.25),black=u>.22); continue
        L.lens(pp,dd,l*px*max(k,.25),l*px*w*1.15,.97*f,depth=z[0]-.35,lay='K',white=wt*(1-.6*u)); L.lens(pp,dd,l*px*.8*max(k,.25),l*px*w*.75,(1.7*wt+.50)*(1-.6*u)*f,depth=z[0]-.35)
def plane(L,c):
    """horizontal plane through c: world x,z of every pixel relative to c, and where it is not hidden"""
    if not hasattr(L,'_d'):
        gy,gx=np.mgrid[:L.h,:L.w].astype(np.float32); L._d=(np.stack([((gx-L.w/2)/L.k+640-L.v.cx)/L.v.f,(gy/L.k-L.v.cy)/L.v.f,np.ones_like(gx)],-1)@L.v.R).astype(np.float32)
    C=np.ravel(L.v.C); d=L._d; t_=(c[1]-C[1])/np.minimum(d[...,1],-1e-4); m=((d[...,1]<-1e-3)&(t_<L.z+.12)).astype(np.float32); return (C[0]+d[...,0]*t_-c[0]).astype(np.float32),(C[2]+d[...,2]*t_-c[2]).astype(np.float32),m
def ringto(L,c,r0,r1w,w,val,nrm,to,arc,lay):
    """soft ring whose thick middle points to the world direction 'to'"""
    n_=np.asarray(nrm,float); n_/=np.linalg.norm(n_); a=np.cross(n_,[.3,.2,.9]); a/=np.linalg.norm(a); b=np.cross(n_,a); L.soft_ring(c,r0,w,val,nrm,np.arctan2(b@np.asarray(to),a@np.asarray(to))-np.pi*arc,arc,lay=lay)
def smoke(L,c,a,rad,t0,t1,val,nrm=(.25,.05,1.),w=.42,grow=.35):
    """dark soft smoke ring that stands in the air (axis = kick direction): seen from the side a dark smudge, from behind a ring"""
    f=bump(a,t0,t0+3.,t0+(t1-t0)*.45,t1)*val
    if f<=.01: return
    keep=L.D; L.D=np.zeros_like(keep); e=1+grow*ease((a-t0)/12)
    for j,(k,q,ph,arc) in enumerate(((1.,1.,.4,.80),(.88,.80,2.2,.62),(1.12,.60,4.1,.55),(.70,.55,5.4,.5),(1.03,.7,3.2,.45))): L.soft_ring(c+np.array([0,0,.10*j-.12]),rad*k*e,w*(1-.12*j),f*q,nrm,ph+.03*a,arc,lay='D')
    yy,xx=np.ogrid[:L.h,:L.w]; L.D=np.maximum(keep,cv2.GaussianBlur(L.D,(0,0),1.9*L.k)*(.78+.30*nz(xx/(210*L.k)+np.zeros((L.h,1)),yy/(210*L.k)+np.zeros((1,L.w)),1)).astype(np.float32))
def wisps2(L,c,a,g,n,h,sp,t0,t1,val):
    """soft black brush strokes that stand upright in the air like smoke threads"""
    f=bump(a,t0,t0+2.5,t0+(t1-t0)*.45,t1)*val
    if f<=.01: return
    keep=L.D; L.D=np.zeros_like(keep)
    for j in range(n):
        o=c+g.normal(0,1,3)*sp; H_=h*g.uniform(.6,1.1); b=g.uniform(-.22,.22); w=g.uniform(.05,.12); q=g.uniform(.55,1.); m=14; u=np.linspace(0,1,m); P=np.stack([o[0]+b*np.sin(np.pi*u)*.7,o[1]+H_*u,o[2]+b*np.sin(np.pi*u)],1); U,zz=L.p(P); W=w*np.sin(np.pi*u)**.8*L.v.f*L.k/zz
        for i in range(m-1): L.poly([U[i]-[W[i],0],U[i+1]-[W[i+1],0],U[i+1]+[W[i+1],0],U[i]+[W[i],0]],f*q,zz[i],lay='D',mx=True)
    L.D=np.maximum(keep,cv2.GaussianBlur(L.D,(0,0),1.5*L.k))
def tstar(L,p,l,f):
    """tall mint star with a long black spike and a soft green glow"""
    if f<=.02: return
    (pp,),z=L.p(p); px=L.v.f*L.k/z[0]; k=dict(depth=z[0]); L.star4(pp,(0,1),l*px*1.75,.30,.95*f,lay='D',pw=3.4,**k); L.star4(pp,(0,1),l*px*.62,.80,.70*f,lay='D',pw=2.2,**k)
    L.star4(pp,(0,1),l*px*1.10,.40,.75*f,lay='G',pw=3.2,**k); L.star4(pp,(0,1),l*px*.95,.42,1.2*f,lay='GW',pw=2.7,**k); star(L,p,l*.75,l*.30,.75*f,fat=1.15)
    yy,xx=np.ogrid[:L.h,:L.w]; L.E+=(.20*f*np.exp(-((xx-pp[0])**2+(yy-pp[1])**2)/(2*(px*l*.42)**2))*(L.z>z[0]-.6)).astype(np.float32)
def dust(L,c,a,g,n,t0,t1,sx=(.8,.4,.8)):
    """tiny green points that glitter around the hit"""
    for j in range(n):
        o=c+g.normal(0,1,3)*sx; b0=g.uniform(t0,t0+(t1-t0)*.4); lf=g.uniform(.4,1.)*(t1-t0)*.7; r_=g.uniform(.012,.030); v_=g.uniform(-.012,.02); f=bump(a,b0,b0+1,b0+lf*.4,b0+lf)
        if f<=0: continue
        (p_,),z=L.p(o+[0,v_*(a-b0),0]); px=L.v.f*L.k/z[0]; L.star4(p_,(0,1),max(r_*px*1.5,.9),.9,1.6*f*(.6+.4*np.sin(j+a*1.3)),depth=z[0])
def bigstar(L,a,pc,px,arms,s,p=2.6,wd=.36,life=2.7,heart=0.):
    big=cl((a+.15)/.2)*cl(1-max(0.,a-.35)/life)**1.05
    if a<-.1 or big<=.02: return
    for q,l in arms: L.arm(pc,_dir(q),px*l*s*1.62*big**.75,px*wd*s*big,3.2*min(1,big*1.6),p=p,lay='H'); L.arm(pc,_dir(q),px*l*s*1.45*big**.75,px*wd*1.9*s*big,.75*min(1,big*1.6),p=1.9); L.arm(pc,_dir(q),px*l*s*1.5*big**.75,px*wd*1.35*s*big,.9*min(1,big*1.6),p=2.2)
    if heart: yy,xx=np.ogrid[:L.h,:L.w]; L.H+=(heart*big*np.exp(-((xx-pc[0])**2+(yy-pc[1])**2)/(2*(px*.30*s*big)**2))).astype(np.float32)
def hit_fx(L,a,hi,c,s,kd,arms,v,xx,yy):
    if not -1.2<a<60: return
    g=np.random.default_rng(100+hi); (pc,),zz=L.p(c); px=v.f*L.k/zz[0]; arms=ARM2.get(hi,arms) if abs(v.R[2,2])>.72 else arms; Z=np.array([0,0,1.]); Y=np.array([0,1.,0]); X=np.array([1.,0,0])
    if hi==0:
        bigstar(L,a,pc,px,arms,s*1.48,wd=.30,life=2.1)
        # speed lines: long needles through the opponent, they run on and break into short dashes
        d=np.array([.10,-.33,1.]); d/=np.linalg.norm(d)
        if .9<a<15:
            for j in range(30):      # each line runs on its own; long at first (some reach back to the player's head), short dashes at the end
                k7=j%5; o=c+np.array([g.normal(-.45,.55),g.normal(.06,.46),0]); v0=g.uniform(.30,.62); L0=g.uniform(.9,2.5); lf=g.uniform(9.5,15.5); wd=g.uniform(.026,.055); br=g.uniform(.55,1.); s0=g.uniform(.2,1.7)
                if j<4: o=c+np.array([g.uniform(-.2,.2),[.78,.62,-.55,.70][j],0]); L0=[3.0,2.7,2.6,2.2][j]; s0=[.55,.9,.9,.3][j]
                if a>lf: continue
                u=max(0,a-2.); ce=s0+v0*u*(1+.05*u); hf=L0*(1-.84*cl((a-4.2)/6.5)**.8)*cl((a-.6)/1.); f=cl((lf-a)/3.5)*br
                if k7==1 or j==2: needle(L,o+d*(ce-hf*1.1),o+d*(ce+hf*1.1),wd*1.7,.97*f,dark=True)
                elif k7 in(2,4) and j>3: needle(L,o+d*(ce-hf*.75),o+d*(ce+hf*.75),wd*1.1,2.6*f,lay='H')
                else: needle(L,o+d*(ce-hf),o+d*(ce+hf),wd,1.6*f)
        burst(L,c+[0,-.10,-.05],.50,bump(a,.6,1.2,1.8,3.0)*.8,g,14,.26)
        for x_,y_,z_,r1,r2,t0,t1,t2,t3 in((-.2,-.12,.02,.55,.60,.9,1.6,2.6,3.6),(-.2,-.30,.38,.55,.45,1.4,2.0,2.8,3.8),(-.1,-.02,-.10,.75,.95,2.5,3.3,5.2,6.6),(-.2,-.38,-.12,.70,.90,2.8,3.6,5.4,6.8),(-.2,.22,.78,.80,1.05,2.8,3.7,5.6,7.2),(-.3,-.35,.90,.85,.80,3.0,3.9,5.4,6.6),(-.2,.02,.42,.5,.7,3.2,4.0,5.2,6.4)):      # overlapping white lens stars
            q=bump(a,t0,t1,t2,t3); star(L,c+[x_,y_,z_],r1,r2,q,g.uniform(-4,4),depth=False)
            if q>0: (p_,),z__=L.p(c+[x_,y_,z_]); w_=v.f*L.k/z__[0]*.165*(r1+r2); L.H+=(.8*q*np.exp(-((xx-p_[0])**2+((yy-p_[1])*1.15)**2)/(2*w_*w_))).astype(np.float32)
        star(L,c+[-.3,.66,.12],1.0,.55,bump(a,.5,1.4,2.8,3.9),green=1,depth=False); star(L,c+[-.95,-.86,-.10],1.15,1.05,bump(a,2.0,3.4,5.8,7.4),green=1,depth=False)
        star(L,c+[-.45,.72,.60],.80,.80,bump(a,2.6,3.4,4.6,6.2)*.95,dark=True,depth=False); star(L,c+[-.45,-.98,.05],.95,1.0,bump(a,1.8,3.2,5.4,7.0)*.95,dark=True,depth=False)
        star(L,c+[.1,.45,-.35],.42,.30,bump(a,4.4,5.4,6.6,8.4)); star(L,c+[.1,.05,1.25],.30,.24,bump(a,5.6,6.4,7.6,9.4))
        drift(L,c+[-.50,.10,1.15],a-2.2,g,26,1.0,.7,2.2,(14,42),(1.0,1.0,.80),.30,big=1.12); smoke(L,c+[-.05,.05,.05],a,.60,4.,18.,.80,w=.20); dust(L,c+[0,0,.3],a,g,14,4.,20.,(.7,.5,.8))
        for k in range(3): loops(L,c+[0,.06+.05*k,.16+.05*k],(.80+.40*ease((a-4)/11))*(1+.05*k),.05,[1.,.5,.35][k]*bump(a,5.5,7.5,13,21),(.30,.04,1.),k*2.1+a*.05,[.95,.6,.4][k],lay='S')
    elif hi in(1,2,4):
        S={1:1.,2:.72,4:1.05}[hi]; bigstar(L,a,pc,px,arms,s*{1:1.12,2:1.02,4:1.14}[hi],life={1:2.5,2:2.6,4:3.4}[hi],heart={1:2.2,2:.8,4:1.6}[hi])
        if hi!=2:
            burst(L,c+[0,0,-.05],.80*S,bump(a,.5,1.2,2.8 if hi==1 else 2.2,6.0 if hi==1 else 4.2),g,12 if hi==1 else 20,.24 if hi==1 else .20,depth=False,w=.085 if hi==1 else .06); feathers(L,c,a,g,27 if hi==1 else 17,S,.2 if hi==1 else .4,8.5 if hi==1 else 8.,1.62 if hi==1 else 1.55,.80 if hi==1 else .62,aim=hi==1); drift(L,c+([.05,.45,1.15] if hi==1 else [-.05,.12,.8]),a-2.5,g,15 if hi==1 else 13,1.05,.9,3.0,(13,33),(1.1,.85,.95),.45,big=1.38 if hi==1 else 1.1)
        else:
            burst(L,c+[0,.05,0],.62,bump(a,.8,1.5,2.6,5.6)*.9,g,12,.2,depth=False); drift(L,c+[.15,.10,.45],a-.8,g,14,.8,.6,2.8,(14,32),(1.1,.85,1.),.45,big=.95); feathers(L,c,a,g,14,.8,.5,9.,1.1,.6)
            (p_,),z__=L.p(c+[0,.05,.1]); w_=v.f*L.k/z__[0]*(.35+.05*max(a,0)); L.S[:]=np.maximum(L.S,(.55*bump(a,1.,2.5,4.5,8.5)*np.exp(-((xx-p_[0])**2+(yy-p_[1])**2)/(2*w_*w_))*(L.z>z__[0]-.5)).astype(np.float32))
        if hi==1:
            [(star(L,c+o_,r1,r2,f_,fat=1.35),star(L,c+o_,r1*1.7,r2*1.5,.85*f_,dark=True)) for o_,r1,r2,f_ in(([.1,.62,.62],.46,.36,bump(a,3.0,4.2,5.2,6.8)),([.1,.55,-.1],.34,.26,bump(a,5.2,6.2,7.4,9.6)))]; [tstar(L,c+[x_,y_,z_],r1,bump(a,t0,t0+1.4,t0+4.5,t0+9.)) for x_,y_,z_,r1,t0 in((1.19,.27,-.95,.40,6.2),(.52,.84,-.24,.40,7.),(.04,.06,.88,.36,6.6),(1.25,-.59,-.75,.26,6.4),(-.43,.40,-.45,.34,5.2),(-.40,-.15,-.35,.22,6.))]; wisps2(L,c+[.05,-.05,.22],a,g,9,1.25,(.30,.12,.22),5.,19.,.62); smoke(L,c+[-.02,.10,-.10],a,.74,4.5,22.,.95,w=.24); dust(L,c+[0,-.10,0],a,g,46,5.,25.,(.75,.34,.75))
            for k in range(4):
                q_=(.62+.23*k)*(.80+.24*ease((a-5)/9)); o_=c+[.20,.00+.05*k,-.05]; w_=k*1.9+a*.10; n_=(.05,1.,.10)
                L.soft_ring(o_,np.full(73,q_*1.02),.13+.05*k,[.35,.55,.75,.85][k]*bump(a,5.8,9.,14,24),n_,w_+.35,[.75,.6,.55,.42][k],lay='D'); L.soft_ring(o_,np.full(73,q_),.10+.03*k,[.9,.8,.7,.6][k]*bump(a,5.5,8.5,12,21),n_,w_,[.75,.6,.52,.40][k],lay='E')
                loops(L,o_,q_,.045,[1.6,1.3,1.1,1.0][k]*bump(a,5.5,8.5,12,21),n_,w_,[.8,.62,.55,.42][k]); loops(L,o_,q_*.985,.035,[1.5,1.2,1.0,.8][k]*bump(a,6.,8.5,11,17),n_,w_+.5,[.45,.35,.3,.3][k],lay='H')
        if hi==2: star(L,c+[-.2,.35,-.42],.42,.30,bump(a,1.0,2.0,3.4,5.0)); star(L,c+[-.1,.42,-.30],.50,.34,bump(a,3.4,4.4,5.2,7.6)); star(L,c+[.3,.5,-.8],.36,.12,bump(a,6,7.5,9.5,13)); star(L,c+[-.3,.2,.1],.42,.13,bump(a,7,8.5,11,15)); star(L,c+[.2,.3,-.5],.30,.10,bump(a,9,10.5,12,16))
        if hi==4:
            q_=a+1.6; sweep(L,[(-.25,4.15,.95),(-.25,4.75,.72),(-.25,5.16,.25),(-.25,5.42,-.40),(-.25,5.32,-1.02),(-.25,4.95,-1.32)],np.array([-.25,4.3,-.35]),.22,.02+.10*max(0,a-2.5),.35+.22*q_,bump(a,-.4,.6,2.6,5.4),0.,3)
            for j,(x_,y_,z_,r_) in enumerate(((0,.05,.02,.58),(.1,-.26,-.46,.42),(-.1,-.66,.02,.50),(.1,.32,.42,.40),(0,-.42,.50,.38),(.2,-.85,-.30,.26))): star(L,c+[x_,y_,z_],r_*1.15,r_,bump(a,2.6+.30*j,3.5+.30*j,4.9+.20*j,6.3+.22*j),fat=1.6)
            for x_,y_,z_,r_,t0 in((0,-.55,-.62,.24,8.6),(.1,-.95,-.30,.20,9.4),(-.1,-1.30,-.38,.16,10.6),(.1,-.20,-.80,.15,9.8)): star(L,c+[x_,y_,z_],r_*1.25,r_*.8,bump(a,t0,t0+1.2,t0+3.4,t0+6.4)*.95,fat=1.5)
            y_=c+[0,1.45+.02*a,.42]; (pp_,q_),z_=L.p(np.stack([y_,y_+[0,.2,0]])); f=bump(a,1.8,2.8,5.5,10.); L.lens(pp_,q_-pp_,px*.40*(.6+.4*f),px*.075,.97*f,lay='K',white=.45,depth=z_[0]) if f>0 else 0; L.lens(pp_,q_-pp_,px*.36*(.6+.4*f),px*.05,1.1*f,depth=z_[0]) if f>0 else 0
            needle(L,c+[0,.05,.55],c+[0,.07,1.75],.13,2.2*bump(a,1.6,2.6,6,9),lay='H'); f=bump(a,4.4,6.4,13,25)*.62
            for k in range(3): loops(L,c+[0,.16+.03*k,-.02],(.72+.05*k)*(.42+1.25*ease((a-4.5)/11)),(.17-.03*k)*(.75+.25*cl((a-8)/4)),f*(1.+.45*cl((11-a)/3))*[1.,.7,.6][k],(.10,.03,1.),k*2+a*.03,[.97,.6,.5][k],lay='D')
            smoke(L,c+[0,.1,.05],a,.55,3.5,17.,.95,w=.20); feathers(L,c+[0,.02,.05],a,np.random.default_rng(141),15,.85,4.6,5.2,1.0,.72)
            for j in range(12): w_=2*np.pi*(j+g.uniform(-.3,.3))/12; d_=np.array([.1,np.sin(w_),np.cos(w_)]); needle(L,c+[0,.12,0]+d_*.06,c+[0,.12,0]+d_*g.uniform(.20,.44),.016,.75*bump(a,5.4,6.6,8.,9.6),dark=True)
            dust(L,c+[0,0,.2],a,g,16,4.,16.,(.6,.6,.7))
    elif hi==3:
        bigstar(L,a,pc,px,arms,s*1.10,life=2.0,heart=1.2); star(L,c+[0,.12,.05],.95,.50,bump(a,.7,1.2,1.9,3.0)*.8)
        cc=c+[-.05,.14,-.02]; f=bump(a,.3,1.1,3.2,6.4); gr=.80+.34*ease(a/6)       # ball of thin wind loops with white mist inside, thick white arcs over it
        (p_,),z__=L.p(cc); w_=v.f*L.k/z__[0]*.62*gr; q2=((xx-p_[0])**2+(yy-p_[1])**2)/(2*w_*w_); L.E+=(.24*bump(a,.5,1.6,3.8,6.6)*np.exp(-q2/1.5)*(L.z>z__[0]-.7)).astype(np.float32); L.S[:]=np.maximum(L.S,(.60*bump(a,.5,1.4,2.2,4.2)*np.exp(-q2**1.3)*(L.z>z__[0]-.7)).astype(np.float32))
        w1=(.799,2.656,.443); wv=bump(a,-.1,.5,2.6,7.); arc3(L,w1,1.902,2.026,2.22,398,262,.30,.95*wv,'S'); arc3(L,w1,1.902,2.026,2.22,396,264,.24,2.3*bump(a,-.1,.5,2.4,4.4),'H')      # thick white arc over the hit
        g1=(.739,3.285,.321); arc3(L,g1,1.673,.518,1.555,112,232,.085,.95*bump(a,.4,1.2,4.6,7.2)); arc3(L,g1,1.673,.518,1.555,322,400,.07,.75*bump(a,.8,1.6,4.4,7.))
        for k in range(6): w_=k*.55+.2; loops(L,cc+[.05*np.cos(9*k),.10*np.sin(5*k)+.05*a,.05],(1.05+.12*(k%3))*(.8+.25*ease(a/5)),.30-.03*k,.30*bump(a,.6,1.8,3.8,7.),(np.cos(w_),.05,np.sin(w_)),k*1.3,.62,lay='E')
        for x_,y_,z_,r1,t0 in((.11,4.07,.34,.52,1.6),(.55,3.78,.95,.74,2.2),(.34,3.05,.63,.66,2.0),(.30,3.82,.70,.40,1.4)):
            q=bump(a,t0,t0+1.2,t0+3.0,t0+4.6); star(L,np.array([x_,y_,z_]),r1,r1,.96*q,dark=True,fat=1.5); star(L,np.array([x_,y_,z_]),r1*.62,r1*.62,.75*q*cl((5.2-a)/3.),green=1.,fat=1.1)
        for k in range(7): nr=g.normal(0,1,3); loops(L,cc+[0,.04*k-.2,0],g.uniform(.45,1.05)*gr,g.uniform(.03,.06),g.uniform(.4,1.0)*f,nr,k*1.7+a*(.14 if k%2 else -.12),g.uniform(.45,.9),lay='E' if k%3 else 'S')
        star(L,bil(L,cc,-.02,.42),.55,.16,bump(a,.8,1.6,2.6,4.0)*.9)
        p2=c+[-.15,-.02,1.62+.10*a]; f2=bump(a,-.2,.4,2.6,7.4); (q2_,),z2=L.p(p2); p3=v.f*L.k/z2[0]                # the force leaves on the far side
        for j in range(17):
            w1=np.radians((48,8,-42,-68,80)[j%5]+g.normal(0,10)); l=(.38+.62*g.random())*(.65+.45*ease(a/5))*(1. if j%5<3 else .55)*(1-.35*cl((a-2.5)/4)); uu=np.array([np.cos(w1),-np.sin(w1)]); r0=(.12+.34*ease(a/6))*p3; k=f2**.5
            if f2>.03: L.star4(q2_+uu*(r0+p3*l*.52),uu,p3*l*.72,.10,.92*k,depth=z2[0]-.2,lay='D',pw=2.6); L.star4(q2_+uu*(r0+p3*l*.42),uu,p3*l*.42,.24,1.05*k,depth=z2[0]-.2,lay='G',pw=2.3); L.star4(q2_+uu*(r0+p3*l*.38),uu,p3*l*.26,.24,(.35+.6*cl((3.5-a)/3.))*k,depth=z2[0]-.2,lay='GW',pw=2.1)
        needle(L,c+[-.5,-.10,.80],c+[-.5,-1.15,1.65],.17,2.0*bump(a,.9,1.6,3.6,6.6),pk=.3); needle(L,c+[-.55,.62,.80],c+[-.55,.02,.95],.13,2.*bump(a,.5,1.1,2.2,4.2),lay='H'); drift(L,c+[0,-.5,1.5],a-3,g,7,1.,.7,2.2,(9,24),(1.1,1.,.6),.4,big=.95)
    else:   # 5 cross: green spike star first, then a thin white cross with a dark rim, torn black ring, white shards
        f=bump(a,-1.0,-.55,.25,.75); p0=pc+px*np.array([-.10,-.02])
        if f>0:
            for q,l in((74,2.9),(118,1.0),(148,1.9),(212,2.0),(250,1.3),(34,1.2),(4,.7)): L.arm(p0,_dir(q),px*l,px*.42,.62*f,p=1.9,n=14,lay='K',white=.45,depth=zz[0]-.8); L.arm(p0,_dir(q),px*l*.8,px*.30,.8*f,p=2.0,n=14,depth=zz[0]-.8)
            L.E+=(1.1*f*np.exp(-((xx-p0[0])**2+(yy-p0[1])**2)/(2*(px*.30)**2))*(L.z>zz[0]-.9)).astype(np.float32)
        big=cl((a+.05)/.3)*(1. if a<1.2 else cl(1-(a-1.2)/3.6)); ln=3.5 if a<1.2 else 2.1*big**.6
        if a>-.05 and big>.02:
            for q in(90,0,180,270):
                L.arm(pc,_dir(q),px*ln*1.02,px*.20*big**.6,.92*min(1,big*1.4),p=3.0,n=18,lay='D',depth=zz[0]-.8)
                L.arm(pc,_dir(q),px*ln,px*.12*big,3.4*min(1,big*1.5),p=3.4,n=18,lay='H',depth=zz[0]-.8); L.arm(pc,_dir(q),px*ln*.42,px*.34*big,2.4*min(1,big*1.4),p=3.,n=12,lay='H',depth=zz[0]-.8)
            b_=cl((2.4-a)/1.3)*cl((a+.05)/.3); L.H+=(1.5*b_*np.exp(-((xx-pc[0])**2+(yy-pc[1])**2)/(2*(px*.36)**2))*(L.z>zz[0]-1.4)).astype(np.float32)
            q=np.linspace(0,2*np.pi,49); r_=.60*big**.5        # hollow four-point outline
            for i in range(48): L.poly([pc+px*r_*np.array([np.cos(q[k])*abs(np.cos(q[k]))**1.2,np.sin(q[k])*abs(np.sin(q[k]))**1.2])*w for k,w in((i,1.),(i+1,1.),(i+1,.88),(i,.88))],.55*big,mx=True,lay='D',depth=zz[0]-.8)
        f=cl((a-.7)/.7)*cl((8.2-a)/4.0)          # white torn leaves thrown forward and up, green puffs behind
        if f>0:
            c1=pc+px*np.array([.42,-.34]); L.H+=(1.6*bump(a,.8,1.6,2.6,5.)*np.exp(-((xx-c1[0])**2+(yy-c1[1])**2)/(2*(px*.26)**2))*(L.z>zz[0]-.6)).astype(np.float32)
            for j in range(30): w_=g.uniform(-.55,1.75); r_=(.22+1.25*ease(a/7))*g.uniform(.3,1.05); l=(.10+.42*g.random()**2)*cl((8.6-a)/4.5); t1_=w_+g.uniform(-.55,.55); (p_,),z_=L.p(bil(L,c+[0,.10,.25],np.cos(w_)*r_,np.sin(w_)*r_+.05)); L.star4(p_,(np.cos(t1_),-np.sin(t1_)),l*px,g.uniform(.25,.5),2.7*f**.7,depth=z_[0]-.5,lay='H')
            for j in range(12): w_=g.uniform(1.4,3.9); r_=(.15+.65*ease(a/6))*g.uniform(.4,1.1); (p_,),z_=L.p(bil(L,c+[0,.1,0],np.cos(w_)*r_,np.sin(w_)*r_)); L.star4(p_,(np.cos(w_),-np.sin(w_)),g.uniform(.2,.5)*px*cl((8-a)/5),.45,.75*f,depth=z_[0]-.4,lay='K' if j%3 else 'D',white=.25)
            f7=bump(a,3.,5.,6.5,10.); (p_,),z_=L.p(bil(L,c,.35,.35)); u_=_dir(48); q1=(xx-p_[0])*u_[0]+(yy-p_[1])*u_[1]; q2=(xx-p_[0])*u_[1]-(yy-p_[1])*u_[0]; L.E+=(1.1*f7*np.exp(-q1**2/(2*(px*.42)**2)-q2**2/(2*(px*.13)**2))*(L.z>z_[0]-.5)).astype(np.float32)      # last green smear along the kick
        f=cl((a-.2)/.45)*cl((6.9-a)/3.2)          # big torn black ring, faces the camera, breaks into flakes
        if f>0:
            rr=(1.25+1.05*ease((a-.2)/3.2)+.02*a)*(1. if abs(v.R[2,2])>.72 else .92); m=260; (pr,),zr=L.p(c+[.45,-.10,.6]); q=np.linspace(0,2*np.pi,m,endpoint=False); ns=lambda k,lo: np.interp(np.arange(m)*k/m,np.arange(k+1),np.r_[(r0_:=g.uniform(lo,1,k)),r0_[:1]])
            th=.62*ns(19,-.5)*ns(61,.1)*(.45+.75*np.clip(np.sin(q+(-2.1 if abs(v.R[2,2])>.72 else 1.1)),-.3,1))*(1.35 if abs(v.R[2,2])>.72 else 1.)+.10*ns(130,-.6)-.020*max(0,a-1.4)*(1+2*ns(40,-.5)); ou=rr+th*(.35+.9*ns(90,.0)**2); inn=rr-th*(.25+.6*ns(75,.0)**2)+.05*ns(33,-1.); bh=abs(v.R[2,2])>.72; th=np.maximum(th*(.55 if bh else 1.),(.075*(.35+1.3*np.abs(ns(70,-1.)))*cl((6.2-a)/3.)-.02*np.clip(ns(9,-1.),0,1)*a) if bh else 0) ; ok=th>.022; k=0
            while k<m:
                if not ok[k]: k+=1; continue
                e=k
                while e<m and ok[e]: e+=1
                ii=np.arange(max(k-1,0),min(e+1,m)); U=np.c_[np.cos(q[ii]),-np.sin(q[ii])]; o_=ou[ii].copy(); i_=inn[ii].copy(); mid=(o_[[0,-1]]+i_[[0,-1]])/2; o_[[0,-1]]=mid; i_[[0,-1]]=mid; L.poly(pr+px*np.r_[U*o_[:,None],(U*i_[:,None])[::-1]],.98*cl(f*1.6),zr[0],lay='D',bias=.3); k=e
            for j in range(16): w_=g.uniform(-.7,2.4); r_=rr*g.uniform(.9,1.12)+.05*a*g.random(); t1_=w_+g.normal(0,.7)+1.5; L.star4(pr+px*r_*np.array([np.cos(w_),-np.sin(w_)]),(np.cos(t1_),-np.sin(t1_)),px*g.uniform(.05,.2),.35,.95*f*cl((a-.8)/.8),depth=zr[0]-.3,lay='D')
        star(L,c+[.05,-.75,.05],.27,.21,bump(a,2.0,3.2,5.4,8.6),fat=1.5)
        for j in range(6):         # green lens stars that hang below and sink slowly
            t0=g.uniform(-3.,2.); lf=g.uniform(9,34); p=c+[g.normal(0,.4),-1.15-1.5*(j+g.random())/6,g.normal(-.45,.30) if j%3 else g.normal(1.9,.3)]; f=bump(a,t0,t0+1.5,t0+lf*.5,t0+lf)
            if f>.02: u1=L.p(np.stack([p-[0,.010*max(a,0),0],p-[0,.010*max(a,0)+.2,0]])); l=g.uniform(.20,.44)*(.5+.5*f)*px; L.star4(u1[0][0],u1[0][1]-u1[0][0],l*.92,.42 if j%3 else .20,1.05*f,depth=u1[1][0],lay='G',pw=2.4); L.star4(u1[0][0],u1[0][1]-u1[0][0],l*.5,.42,.45*f,depth=u1[1][0],lay='GW',pw=2.2)
BOLT=((-165,5.0,.8),(-134,5.4,.9),(-88,6.9,1.),(-38,7.9,1.),(-2,6.7,.9),(22,6.0,.85),(54,6.6,1.),(84,7.,1.),(108,5.6,.8),(145,7.5,1.),(176,4.6,.7))      # angle, length (studs), thickness: unrolled film frame 156, both recordings
def bolts(L,a):
    """thick green wedges on the floor at the moment of the slam: full length at once, shorter from frame to frame, gone after 3 frames"""
    f=float(np.interp(a,[-.75,-.6,1.2,2.5,3.3],[0,1,1,.6,0])); k=float(np.interp(a,[-.7,.4,2.,2.6,3.2],[1.,.95,.70,.60,.45])); o=0.
    if f<=0: return o
    X,Z,m=plane(L,np.array([-.47,.04,4.15]))
    for j,(w_,ln,th) in enumerate(BOLT):
        c,s=np.cos(np.radians(w_)),np.sin(np.radians(w_)); u=X*c+Z*s; q=np.clip(u/(ln*k),0,1); y=-X*s+Z*c+.055*(nz(u*.045+j*.17,u*0+j*.31,j)-.5)*np.clip(u,0,3)+.03*(nz(u*.21+j*.07,u*0+j*.13,j+1)-.5)
        W=.47*th*(1-q)**.85*np.clip(u/.7,.35,1)*(.75+.5*nz(u*.13+j*.3,u*0+j*.7,j+2)); v=np.clip(1.25-np.abs(y)/np.maximum(W,.012),0,1)*(u>0)*(u<ln*k); o=np.maximum(o,(1.9*v**1.4+.6*np.exp(-(y/np.maximum(W*2.4,.05))**2)*(u>0)*(1-q)**.5))
    return (o*f*m).astype(np.float32)
EDGE=np.array([3.06, 3.31, 3.55, 3.73, 3.83, 3.87, 3.88, 3.88, 3.87, 3.86, 3.85, 3.85, 3.88, 3.93, 3.95, 3.92, 3.83, 3.69, 3.55, 3.44, 3.36, 3.32, 3.28, 3.24, 3.21, 3.2, 3.25, 3.36, 3.52, 3.67, 3.78, 3.85, 3.88, 3.87, 3.8, 3.67, 3.47, 3.25, 3.04, 2.91, 2.87, 2.94, 3.07, 3.24, 3.38, 3.46, 3.46, 3.4, 3.31, 3.25, 3.23, 3.23, 3.23, 3.21, 3.18, 3.16, 3.17, 3.21, 3.29, 3.39, 3.49, 3.56, 3.59, 3.59, 3.54, 3.44, 3.29, 3.08, 2.88, 2.75, 2.73, 2.84])      # outer edge of the drawn web every 5 degrees; used to make it round like the film
def slam_core(L,a,c,s,arms,v,xx,yy):
    if not -.8<a<5: return
    g=np.random.default_rng(106); (pc,),zz=L.p(c); px=v.f*L.k/zz[0]; b=bump(a,-.5,.05,1.4,3.4); bh=abs(v.R[2,2])>.72; zb=4.2 if bh else 2.6
    if b>0:
        q2=(xx-pc[0])**2+(yy-pc[1])**2; L.H+=(3.2*b*np.exp(-q2/(2*(px*(.24 if bh else .30)*s*b**.5)**2))*(L.z>zz[0]-zb)).astype(np.float32); L.E+=(.55*b*np.exp(-q2/(2*(px*.42*s)**2))*(L.z>zz[0]-zb)).astype(np.float32)
        for j in range(16): w_=2*np.pi*(j+g.uniform(-.25,.25))/16; ln=g.uniform(1.0,1.45) if j%4==0 else g.uniform(.6,1.0); L.arm(pc,[np.cos(w_),np.sin(w_)],px*s*ln*(.35+.65*b),px*(.13 if j%4==0 else .09)*s,3.*b,p=1.5,n=12,depth=zz[0]-zb,lay='H')
    f=bump(a,.2,.8,1.6,3.4); (p3,),z3=L.p(np.array([-.45,.75,4.35])); q3=(xx-p3[0])**2/(2*(px*.62)**2)+(yy-p3[1])**2/(2*(px*.48)**2); L.H+=(2.6*f*np.exp(-q3)*np.clip((L.z-z3[0]+.9)/.9,0,1)).astype(np.float32)      # flash on the floor at the feet of the opponent
    f=bump(a,1.9,2.9,3.7,4.95); L.E+=(.62*f*np.exp(-((xx-pc[0])**2+(yy-pc[1]-px*.25)**2)/(2*(px*.52*s)**2))*(L.z>zz[0]-zb)).astype(np.float32)      # last glow at the foot
    f=bump(a,.35,1.,1.7,3.6)*(0 if bh else 1)
    if f>0: (p2,),z2=L.p(c+[0,-.95,.65]); q2=(xx-p2[0])**2/(2*(px*(.42 if a<1.8 else .24))**2)+(yy-p2[1])**2/(2*(px*.55)**2); L.H+=(2.2*f*np.exp(-q2)*np.clip((L.z-z2[0]+zb)/.8,0,1)).astype(np.float32)
def apply(im,z,v,t,Q):
    """im float BGR 0..1, z depth, v world camera, t frame, Q body track in the world"""
    L=Layer(v,z); X,Z,fm,P=L.floor(t); fE=np.zeros_like(X); fD=np.zeros_like(X); fK=np.zeros_like(X); spec=np.zeros_like(X); amb=np.zeros_like(X)
    for h,c,s,kd,_ in HIT:      # green light of the hit: soft on everything, mirror spot on the floor
        a=t-h; q=light(a-(.4 if h>150 else 0)); d_=np.sqrt(((P-c)**2).sum(2)); qs=cl((a+.55)/.12)*cl(1-(a-.5)/18.)*(h>150)      # measured with hitlight.py: green channel only, reach 8 studs (hits) / 22 studs (slam)
        if max(q,qs)<=0: continue
        amb+=.185*qs*np.clip(1-d_/22.,0,1)**1.7 if h>150 else .33*q*np.clip(1-d_/8.,0,1)**1.35
        if h>150: q=max(q,.55*qs)
        Lv=c-P; Vv=v.C-P; H=Lv/np.linalg.norm(Lv,axis=2,keepdims=True)+Vv/np.linalg.norm(Vv,axis=2,keepdims=True); ny=H[...,1]/np.linalg.norm(H,axis=2); spec+=.40*q*np.clip(ny,0,1)**48
    if t>=155.35:
        X,Z,_=plane(L,np.array([-.55,.35,4.35])); N=tex().shape[0]; k_=4.3/np.interp(t-156,[1.5,2.5,3.9,4.5,5.9,7.4,9.5,15,20],[1.7,2.35,2.75,2.9,3.5,3.75,3.95,4.2,4.3]); mx=((X*k_/20+.5)*N).astype(np.float32); my=((Z*k_/20+.5)*N).astype(np.float32); T_=tex()      # the web grows as read from the unrolled film
        X2,Z2,_=plane(L,np.array([.25,.04,4.15])); m2x=((X2/20+.5)*N).astype(np.float32); m2y=((Z2/20+.5)*N).astype(np.float32); C=np.stack([cv2.remap(T_[...,q],*((m2x,m2y) if q in(0,2,3) else (mx,my)),cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT) for q in range(5)],-1); rr=np.hypot(X,Z); a=t-156; gr=np.clip((3.1*(a-.35)-rr)/1.3,0,1); g2=cl((a-1.5)/1.1)
        fE+=.4*C[...,2]*np.clip((min(ease((a+1.05)/1.)*10,10.-3.*max(0,a-.1))-rr)/1.5,0,1)*cl((3.4-a)/2)+bolts(L,a); out=float(np.interp(t,[199,203,207,211],[1,.75,.32,0]))      # fading of net and glass as measured with floordark.py
        fD=1-(1-fD)*(1-.93*np.minimum(1,C[...,0]*1.1)*gr*out); fD=1-(1-fD)*(1-.85*C[...,3]*gr*cl((a-1)/3)*out)
        ho=cl((184-t)/24); lf_=float(np.interp(t,[178,186,190,194,198,202],[1,.90,.78,.47,.18,0]))*g2; pit=np.exp(-(rr/(.75+.5*cl((a-6)/8)))**4)*cl((a-4)/5)*out; fD=np.maximum(fD,.55*pit); lf_=lf_*(1-.6*pit); fK=np.maximum(fK,np.minimum(1,1.25*C[...,1])*lf_); fK=np.maximum(fK,.75*C[...,4]*lf_*(.35+.65*ho)); fE+=(1.6*C[...,1]+.35*C[...,4]+.9*np.exp(-(rr/1.35)**2)*(.4+C[...,4])*cl((178-t)/12))*g2*cl((191-t)/25)
    L.E+=fE*fm; L.D=np.maximum(L.D,fD*fm); L.K=np.maximum(L.K,fK*fm); L.W=np.maximum(L.W,fK*fm*.12*cl((176-t)/18))
    for s in SL:
        trail(L,Q,t,*s)
        if s[1] in RING: slash(L,t,s[1],s[2])
    yy,xx=np.ogrid[:L.h,:L.w]
    for hi,(h,c,s,kd,arms) in enumerate(HIT):
        if kd=='none': slam_core(L,t-h,c,s,arms,v,xx,yy)
        else: hit_fx(L,t-h,hi,c,s,kd,arms,v,xx,yy)
    if 61.8<t<82:                            # brushed wind rings on the floor after the sweep
        a=t-61.8; cc=np.array([.45,.10,.50]); gc=np.random.default_rng(5) 
        #   layer start end  r0   r1  width value phase arc turn seed height        (M = mint brush, K = dark green, D = black, S = pale)
        for ly,b0,l1,r0,r1,w,vv,ph,arc,tu,sd,h in(('S',.3,14,1.4,2.85,.80,.55,3.6,.50,.10,1,.0),('S',1.,15,1.7,3.05,.42,.40,.6,.36,.09,2,.0),
              ('D',5.,18.5,2.0,2.98,.78,1.25,3.95,.55,.13,3,.0),('D',4.,16.5,1.5,2.40,.50,.95,1.1,.50,.13,1,.0),('D',2.,15.5,.5,1.35,.42,.8,5.0,.60,.16,2,.0),
              ('K',.3,14.,1.1,2.62,.60,1.5,5.6,.60,.13,3,.02),('K',4.6,15.5,1.7,2.92,.84,1.7,3.95,.50,.13,0,.02),('K',.5,13.5,.7,1.5,.36,1.2,1.0,.8,.15,2,.04),
              ('M',.2,13.2,1.0,2.42,.74,2.3,5.2,.55,.14,1,.05),('M',.6,14.,.9,2.12,.62,2.1,1.9,.62,.15,3,.05),('M',.8,13.2,.5,1.52,.34,1.8,3.4,.70,.18,0,.08),('M',1.4,13.,.35,1.06,.21,1.6,.4,.75,.20,2,.12),('M',2.,12.4,.2,.72,.14,1.5,4.2,.8,.24,1,.16),
              ('E',.6,10.,1.0,2.30,.30,.9,5.3,.36,.14,1,.06),('E',1.4,9.5,.8,1.80,.18,.8,2.4,.36,.15,0,.08)):
            f=bump(a,b0,b0+2.4,b0+(l1-b0)*.62,l1)
            if f<=0: gc.normal(0,1,2); continue
            X3,Z3,m3=plane(L,cc+[gc.normal(0,.14),h,gc.normal(0,.14)]); e_=ease((a-b0+.6)/9.5); q=vv*f*brush(X3,Z3,r0+(r1-r0)*e_,w*(1-.4*(a-b0)/l1),-ph-tu*a,arc,sd,soft=.34 if ly in 'SE' else .17)*m3
            if ly=='E': L.E+=q
            else: T_=getattr(L,ly); np.maximum(T_,np.minimum(q,.60) if ly=='K' else q,out=T_); (np.maximum(L.D,np.minimum(q,1)*.80,out=L.D) if ly=='K' else 0)
        X3,Z3,m3=plane(L,cc+[0,.02,0]); np.maximum(L.K,(.42*bump(a,3,6,10,14)*np.exp(-(X3**2+Z3**2)/.55)*m3).astype(np.float32),out=L.K)
        g=np.random.default_rng(77)          # fine upright glints
        for k in range(7): p=cc+[g.normal(0,.9),g.uniform(.1,1.4),g.normal(-.3,.8)]; t0=g.uniform(1.5,8); star(L,p,g.uniform(.08,.18),g.uniform(.04,.07),bump(a,t0,t0+1,t0+2.5,t0+6)*.8)
        dust(L,cc+[-.1,.7,0],a,g,26,2.,16.,(.9,.45,.9))
    if t>=155.35:
        a=t-156; g=np.random.default_rng(9)
        if 1.5<a<27:       # two big wind rings: they hover 1 stud above the floor over the middle of the web, radius 5.3 and 7.2 (fitted to both recordings), turn quickly and fade
            c0=np.array([-.55,1.0,4.35]); rad=np.pi/180
            ti=(2.,3.,3.8,4.8,5.8,6.8,7.8,8.8,10.8,12.8,16.,20.)      # tail and head angles read frame by frame from the unrolled film (ringpolar.py, recording from behind)
            #   tail angles, head angles, radius tail, radius head (outer edge), width, value, start, full, fade from, end, seed, height
            for tl,hd,rt,rh,w,vv,b0,b1,l0,l1,sd,h in (((100,97,95,95,95,95,97,105,165,185,230,270),(172,222,262,292,322,336,360,375,388,396,410,420),5.80,5.50,.95,1.55,1.6,2.8,10.8,16.5,0,0.),((170,172,175,175,176,177,180,185,205,240,290,310),(215,238,262,285,330,362,378,388,402,410,425,440),4.60,5.10,.42,1.02,2.2,3.6,10.4,15.5,2,.06),
                    ((-182,-181,-180,-178,-175,-170,-165,-152,-130,-60,-10,10),(-168,-142,-118,-90,-58,-32,-2,18,45,62,90,108),7.05,7.45,.88,1.0,2.2,3.4,12.5,20.,1,0.),((-10,-5,0,15,35,55,75,92,102,127,170,192),(10,42,78,115,145,170,187,205,220,234,250,268),7.0,7.5,.84,.98,2.4,3.6,12.,17.5,3,0.)):
                f=bump(a,b0-.6,b1+1.8,l0,l1); w=w*(.34+.66*ease((a-2.4)/4.4)); gw=.72+.28*ease((a-1.5)/5.)+.012*max(0,a-6)
                if f<=0: continue
                X3,Z3,m3=plane(L,c0+[0,h,0]); np.maximum(L.M,vv*f*stroke(X3,Z3,rt*gw,rh*gw,w*(1-.35*cl((a-l0)/(l1-l0))),np.interp(a,ti,tl),np.interp(a,ti,hd),sd)*m3,out=L.M)
            for ly,b0,l1,r0,r1,w,vv,m0,tu,a0,a1_,sd,h in (('S',5.,21,6.4,7.5,1.1,.13,-120,5,120,190,0,-.05),('S',3.,20,4.6,6.0,1.1,.26,60,8,100,190,3,-.05),('S',5.5,21,5.6,6.9,.9,.22,-150,7,90,170,1,.05)):
                f=bump(a,b0,b0+1.4,b0+(l1-b0)*.76,l1)
                if f<=0: continue
                X3,Z3,m3=plane(L,c0+[0,h,0]); q=ease((a-b0+.4)/5.); qs=cl((a-b0)/5.5)**1.3; sp=(a0+(a1_-a0)*qs)*(1-.35*cl((a-l1*.6)/(l1*.4))); mid=m0+tu*(a-b0)*(1-.022*(a-b0)); q=vv*f*brush(X3,Z3,r0+(r1-r0)*q,w*(1-.40*cl((a-l1*.68)/(l1*.32))),(mid-sp/2)*rad,sp/360.,sd,pw=.65)*m3; np.maximum(L.S,q,out=L.S)
        if a<30:       # wind circles that leave behind the opponent (axis = kick direction): one thick white one first, then thin green ones that tilt and grow
            cc=np.array([-.78,3.5,5.3+.28*min(a,5)]); 
            for r0,r1,w,vv,ph,arc,b0,l1,ti,ly in((1.5,2.3,.50,2.6,3.6,.66,.6,5.6,.10,'H'),(1.4,2.25,.46,1.2,3.5,.74,.6,5.,.10,'E'),(1.5,2.32,.30,.62,3.6,.70,1.4,9.,.10,'S'),(1.2,1.75,.10,1.3,.4,.66,1.6,13,-.25,'E'),(1.9,2.65,.10,1.2,2.2,.60,2.6,20,.30,'E'),(1.5,2.95,.08,1.0,4.4,.55,3.4,27,.42,'E'),(1.0,2.35,.07,1.0,5.4,.50,3.,24,-.40,'E'),(.8,1.25,.07,1.,1.4,.7,2.,14,.2,'E'),(1.6,3.3,.06,.7,.9,.45,4.,27,.15,'E'),(1.4,2.6,.05,.9,3.1,.55,1.6,8,-.1,'S'),(1.7,2.55,.26,.42,1.1,.66,3.,17,.22,'E'),(1.3,2.9,.20,.36,3.9,.60,4.,24,-.3,'E'),(1.5,2.2,.13,.8,5.1,.75,2.6,15,.05,'E')):
                f=bump(a,b0,b0+1.2,b0+(l1-b0)*.34,min(l1,22))
                if f>0 and ti==.1: ringto(L,cc+[0,.02*a,.05*a],r0+(r1-r0)*ease((a-b0+.4)/6),0,w*(.34+.66*cl((4.2-a)/2.4)),vv*f,(.42,.36,.83),(-.75,.65+.03*a,0),arc,ly)
                elif f>0: L.soft_ring(cc+[0,.02*a,.05*a],r0+(r1-r0)*ease((a-b0+.4)/6),w,vv*f,(.55,.42,.75) if ti==.1 else (ti*(1+.06*a),.10+.5*abs(ti),1.),ph+a*.055,arc,lay=ly)
            (pp,),zp=L.p(cc); px=v.f*L.k/zp[0]; q2=(xx-pp[0])**2+(yy-pp[1])**2; L.E+=((.42*np.exp(-q2/(2*(px*.6)**2))+1.2*np.exp(-q2/(2*(px*.2)**2)))*bump(a,.2,1.5,3.4,8)*(L.z>zp[0]-.5)).astype(np.float32)
            fz=bump(a,.6,1.6,2.6,6.)
            fg=bump(a,1.2,2.9,4.1,7.6)          # patchy green mist that fills the ring, with dark holes (film frames 158 to 162)
            if fg>0:
                e_=np.hypot(1.55*v.R[0,0],.95*v.R[0,2])*(.62+.38*ease(a/4)); u_=(xx-pp[0])/px+np.zeros((L.h,1)); w_=(yy-pp[1])/px+.15+np.zeros((1,L.w)); r_=np.sqrt((u_/e_)**2+(w_/(1.75*(.62+.38*ease(a/4))))**2); lo=nz(u_/13+.3,w_/13+.1,0)*.6+nz(u_/6.5+.02*a,w_/6.5,1)*.4; vn=np.clip(1-np.abs(nz(u_/9+.5,w_/9-.012*a,2)-.5)*7.5,0,1); fi=np.clip(1-np.abs(nz(u_/5,w_/5+.2,3)-.5)*8,0,1); ms=np.clip((1.12-r_-.55*(lo-.5))/.42,0,1)*np.clip((L.z-zp[0]+.75)/.5,0,1)
                L.D=np.maximum(L.D,(.80*fg*ms*np.clip((.60-lo)/.20,0,1)).astype(np.float32)); mk=ms*fg*np.clip(.34+.60*vn+.40*fi,0,.95)*(.55+.45*np.clip((lo-.35)/.2,0,1)); np.maximum(L.W,(mk*.55*cl((4.2-a)/2)).astype(np.float32),out=L.W); np.maximum(L.K,mk.astype(np.float32),out=L.K); L.E+=(.30*fg*ms*vn*fi).astype(np.float32)
            for j in range(34 if fz>0 else 0):       # nest of fine green needles, a few small sparkles
                w_=2*np.pi*(j+g.uniform(-.4,.4))/34; d=np.array([np.cos(w_),np.sin(w_),0])@np.array([[.95,0,.2],[0,1,0],[-.2,0,1]]); r0=g.uniform(.05,.7); ln=g.uniform(.5,1.35)*(.55+.45*ease(a/4)); o_=cc+g.normal(0,.16,3); needle(L,o_+d*r0,o_+d*(r0+ln),g.uniform(.02,.055),g.uniform(.6,1.5)*fz,lay='E' if j%4 else 'D',pk=.35)
            for j in range(12 if fz>0 else 0): (p2,),z2=L.p(cc+g.normal(0,.55,3)); L.star4(p2,(0,1),g.uniform(.12,.42)*px,.34,1.5*fz*g.uniform(.5,1.),depth=z2[0])
            f=bump(a,5.5,9,13.5,23)*.55; kD=L.D; L.D=np.zeros_like(kD)          # dark smoke circle behind the player
            for j in range(4): L.soft_ring(np.array([-.25,2.75,3.1+.12*j]),(2.55+.10*j)+.03*a,.80-.12*j,f*[1.,.7,.6,.5][j],(.46+.04*j,0,1.),.4+j*.5+.02*a,[.97,.8,.7,.6][j],lay='D') if f>0 else None
            L.D=np.maximum(kD,cv2.GaussianBlur(L.D,(0,0),7*L.k)*(.55+.6*nz(xx/(330*L.k)+np.zeros((L.h,1)),yy/(330*L.k)+np.zeros((1,L.w)),2)).astype(np.float32)) if f>0 else kD
        if a<13:       # upright lines above the crater: thin black ones, wide clear green ones
            for j in range(9):
                o=np.array([-.55,0,3.95])+[g.normal(0,.30),0,g.normal(0,.28)]; hh=g.uniform(6,13); lo=g.uniform(.1,2.8)+.10*max(0,a-3); f=bump(a,1.2+.12*j,3.0+.12*j,4.2+.5*j,6.4+.8*j); ti=np.array([g.normal(0,.05),1.,g.normal(-.03,.05)]); needle(L,o+ti*lo,o+ti*(lo+hh*ease((a-.8)/3.)),g.uniform(.014,.040),.78*f,dark=True,pk=.3)
            for j in range(11):
                o=np.array([-.55,0,4.0])+[g.normal(0,.12),0,g.normal(0,.12)]; f=bump(a,2.2,4.4,7.+.25*j,12.8); w_=[.20,.13,.08,.06][j] if j<4 else g.uniform(.018,.05); hh=g.uniform(5.5,10.) if j>1 else 9.; needle(L,o,o+[0,hh,0],w_,(.36 if j<4 else .60)*f,lay='K' if j%3 else 'D',pk=.10); needle(L,o,o+[0,hh*.7,0],w_*.5,.22*f,pk=.10) if j<3 else None
        if 1.2<a<9:      # fine black hair lines, dense and short, right above the crater
            gb=np.random.default_rng(31)
            for j in range(34):
                o=np.array([-.55,0,3.85])+[gb.normal(0,.55),0,gb.normal(0,.42)]; ti=np.array([gb.normal(0,.10),1.,gb.normal(-.04,.10)]); lo=gb.uniform(.1,1.6); hh=gb.uniform(1.2,4.6); f=bump(a,1.4+.03*j,2.6+.03*j,4.+.06*j,6.2+.08*j); needle(L,o+ti*lo,o+ti*(lo+hh*ease((a-1.)/2.4)),gb.uniform(.008,.022),.72*f,lay='D' if j%4 else 'E',pk=.35)
        if a<6.5:      # short fan of lines at the moment of the hit
            for j in range(13):
                w1=g.normal(0,.10); w2=g.normal(-.22,.14); d=np.array([w1,1.,w2]); r_=g.uniform(.5,1.9)+.45*max(0,a); ln=g.uniform(1.2,3.0)*cl((a+.4)/1.); f=bump(a,-.4,.4,2.2,5.)*.62; o=np.array([-.45,.9,3.6]); k7=j%4; needle(L,o+d*r_,o+d*(r_+ln),g.uniform(.010,.022),(.9 if k7<2 else 1.3)*f,lay='D' if k7<2 else 'E' if k7==2 else 'H',pk=.4)
        if a<4:        # far burst: the force leaves on the other side
            c2=np.array([-.19,3.5,8.0+1.05*a]); (pp,),zp=L.p(c2); px=v.f*L.k/zp[0]; f=bump(a,-1,-.2,1.2,3.6)
            for j in range(26):
                w_=2*np.pi*(j+g.uniform(-.35,.35))/26; l=g.uniform(.6,1.5)*(1+.35*ease(a/6)); o=pp+px*(.05+.5*ease(a/6))*np.array([np.cos(w_),np.sin(w_)])
                if j%3==0: L.arm(o,[np.cos(w_),np.sin(w_)],px*l*1.35,px*.05,.9*f,p=1.3,depth=zp[0],lay='D')
                else: L.star4(o+px*l*.45*np.array([np.cos(w_),np.sin(w_)]),[np.cos(w_),np.sin(w_)],px*l*.5,.16,.95*f,depth=zp[0],lay='K',white=.7*cl((8-a)/6))
            q2=(xx-pp[0])**2+(yy-pp[1])**2; L.E+=(1.8*f*cl((3-a)/2)*np.exp(-q2/(2*(px*.14)**2))*(L.z>zp[0])).astype(np.float32)
        for j in range(15):   # big green leaves, thrown out of the crater in all directions
            lf=g.uniform(6.5,12) if j<12 else 22.; d=np.array([g.normal(0,.9),g.uniform(.15,1.6),g.normal(.35,.85)]); d/=np.linalg.norm(d); far=g.uniform(3.2,6.2); l0=g.uniform(.45,1.05); wt=g.uniform(.05,.6)
            if a>lf or a<2.7: continue
            q=.7+far*(1-np.exp(-(a-.6)/3.2)); p=np.array([-.4,2.2,4.6])+d*q; (pp,qq),zp=L.p(np.stack([p,p+d*.2])); px=v.f*L.k/zp[0]; k=np.linalg.norm(qq-pp)/(.2*px); f=cl((lf-a)/(lf*.5)); l=l0*(1-.55*a/lf)*px; L.lens(pp,qq-pp,l*max(k,.35),.095*px*(.5+.5*f),.93*f,depth=zp[0],lay='K',white=wt); L.lens(pp,qq-pp,l*.8*max(k,.35),.06*px*(.5+.5*f),.8*f*(.4+wt),depth=zp[0])
        for d,e,l0,b0,lf in(((1.55,3.5,-1.),(.12,1.,-.05),1.75,.6,9.),((-3.05,3.0,1.2),(-1.,.75,.2),1.55,1.0,8.5),((5.4,-2.0,-1.),(1.,-.32,-.2),1.45,.8,8.)):
            f=bump(a,b0,b0+.8,lf*.45,lf); q=ease((a-b0+.5)/4.)*1.0+.03*max(0,a-3)
            if f<=0: continue
            p=np.array([-.45,2.4,4.5])+np.array(d)*q; e=np.array(e); (pp,qq),zp=L.p(np.stack([p,p+e*.2])); px=v.f*L.k/zp[0]; l=l0*(1-.5*cl((a-3)/6.))*.55*px
            L.lens(pp,qq-pp,l,.10*px*(.4+.6*f),.95*f,depth=zp[0],lay='K',white=.30); L.lens(pp,qq-pp,l*.75,.055*px,.7*f,depth=zp[0])
        if a<44:       # black shards with a green heart fly off around the opponent, they shrink slowly; soft edges
            keep=L.D; L.D=np.zeros_like(keep); K_=[]
            for j in range(30):
                lf=g.uniform(20,44); d=np.array([g.normal(0,.9),g.normal(.42,.75),g.normal(.5,.85)]); d/=np.linalg.norm(d); far=g.uniform(1.3,4.6); l0=g.uniform(.45,.95)*(1.35 if j%3==0 else 1.); as_=g.uniform(.20,.38); sp=g.normal(0,.35,3)
                if a>lf or a<2.4: continue
                q=.4+far*(1-np.exp(-(a-2.4)/3.4))+.02*a; p=np.array([-.55,3.0,6.4])+d*q+[0,.010*a,0]; e=(d+sp) if j%3 else np.array([.05,1.,.05]); (pp,qq),zp=L.p(np.stack([p,p+e*.2])); l=l0*(.28+.72*np.exp(-max(0,a-5)/7.))*cl((a-2.0)/3.4)*cl((lf-a)/(lf*.4))*v.f*L.k/zp[0]
                if zp[0]<1 or l<.6: continue
                L.star4(pp,qq-pp,l,as_,.98,depth=zp[0],lay='D'); K_.append((pp,qq-pp,l*.42,as_*1.25,zp[0]))
            L.D=np.maximum(keep,np.minimum(1,1.12*cv2.GaussianBlur(L.D,(0,0),1.7*L.k)))
            keep=L.K; L.K=np.zeros_like(keep); [L.star4(p_,u_,l_,q_,.80,depth=z_,lay='K',white=0.) for p_,u_,l_,q_,z_ in K_]; L.K=np.maximum(keep,cv2.GaussianBlur(L.K,(0,0),1.1*L.k)*.72)
    bl=lambda A,s:cv2.GaussianBlur(A,(0,0),s*L.k); far=lambda A,s:cv2.resize(cv2.GaussianBlur(cv2.resize(A,None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA),(0,0),s*L.k/4),(L.w,L.h),interpolation=cv2.INTER_LINEAR)
    GR=np.array([.16,.74,.05],np.float32); MI=np.array([.62,.98,.42],np.float32); G=np.array([.42,1.,.16],np.float32); WH=np.array([.97,1,.95],np.float32)
    f_=(fm*.9+.10*(z<60))[...,None]; o=im+(amb[...,None]*(fm+.35*(1-fm)*(z<60))[...,None]*np.array([.03,1.,.0],np.float32)).astype(np.float32); o=o+(spec*fm)[...,None]*np.array([.12,.85,.10],np.float32)
    o=np.ascontiguousarray(o.astype(np.float32)); draw_rocks(o,L,t)
    D=np.clip(L.D,0,1); o=o*(1-D[...,None]*.985); K=np.clip(L.K,0,1); W=np.clip(L.W/np.maximum(L.K,1e-3),0,1); o=o*(1-K[...,None])+(GR*(1-W[...,None])+MI*W[...,None])*K[...,None]
    if L.G.max()>.01:
        g0=np.minimum(L.G,1); g1=np.clip(bl(g0,.95)*1.18,0,1)[...,None]; gw=np.clip(bl(np.minimum(L.GW,1.2),1.1),0,1)[...,None]; ha=(1-np.exp(-(1.05*bl(g0,3.2)+.95*far(g0,9)))) [...,None]
        o=1-(1-np.clip(o,0,1))*(1-np.array([.20,.95,.05],np.float32)*ha*.80); o=o*(1-g1)+(np.array([.20,.82,.055],np.float32)*(1-gw)+np.array([.68,1.,.62],np.float32)*gw)*g1
    if L.S.max()>.01: q=np.clip(L.S,0,1); q=np.clip(.75*q+.45*bl(q,1.6),0,1)[...,None]; o=o*(1-q)+np.array([.80,.86,.82],np.float32)*q
    if L.M.max()>.01: m_=np.clip(L.M,0,1)[...,None]; mw=np.clip((L.M-.95)/.62,0,1)[...,None]; al=1-(1-m_)**1.5; m2=m_**1.3; o=o*(1-al*.96)+(np.array([.40,.93,.26],np.float32)*(1-m2)+(np.array([.80,.985,.68],np.float32)*(1-mw)+np.array([.965,1.,.93],np.float32)*mw)*m2)*al*.96
    E=L.E; gl=.50*bl(np.minimum(L.M,1.2),3.5)+.26*far(np.minimum(L.M,1.2),12)+.55*bl(np.minimum(E,3),3)+.46*far(np.minimum(E,3),10)+.30*far(np.minimum(E,3),34)+.34*bl(L.K,3.5)+.12*far(L.K,13); a=1-np.exp(-1.0*gl); o=1-(1-np.clip(o,0,1))*(1-G*a[...,None]*.92)
    c_=1-np.exp(-1.5*E); hot=np.clip(1-np.exp(-1.15*np.maximum(E-.30,0)),0,1); mm=(1-np.exp(-1.1*E))[...,None]; col=(np.array([.24,.95,.12],np.float32)*(1-mm)+MI*mm)*(1-hot[...,None])+WH*hot[...,None]; o=o*(1-c_[...,None])+col*c_[...,None]
    if 157<t<206: o=np.ascontiguousarray(o.astype(np.float32)); draw_rocks(o,L,t,crater=True)
    if L.H.max()>.01:
        H=np.minimum(L.H,3.); h1=.42*bl(H,2.6)+.34*far(H,9)+.22*far(H,30); o=1-(1-np.clip(o,0,1))*(1-np.array([.42,1.,.30],np.float32)*(1-np.exp(-.95*h1))[...,None]*.95); h2=.55*bl(H,1.1)+.20*far(H,5); w=1-np.exp(-1.7*np.minimum(L.H,6)); w=1-(1-w)*(1-.75*(1-np.exp(-.8*h2))); hc=np.clip((w-.25)/.5,0,1)[...,None]; o=o*(1-w[...,None])+(np.array([.66,1.,.60],np.float32)*(1-hc)+np.array([1.,1.,1.],np.float32)*hc)*w[...,None]
    return o
