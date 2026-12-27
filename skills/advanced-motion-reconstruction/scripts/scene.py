"""Small ray caster (numba) for clean previews: boxes with letter textures, rounded heads, floor grid, sun shadow, 2x2 AA."""
import numpy as np, numba as nb, cv2
import render as rd
PALF=np.array([[0,0,0],[206,12,10],[22,172,48],[245,200,10],[92,32,184],[20,132,235],[236,238,242],[226,214,196],[20,20,22],[176,160,134],[90,96,110]],float)/255  # rgb by class; 9 dummy, 10 stone
def tex3(tex):
    """per part/face/texel class"""
    out=np.empty_like(tex)
    for k in range(6): base=rd.FCOL[k]; out[:,k]=np.where(tex[:,k]>0,6 if base not in(3,6) else 8,base)
    return out
FAX=np.array([[0,1],[0,-1],[1,1],[1,-1],[2,1],[2,-1]])
@nb.njit(cache=True,fastmath=True)
def boxhit(o,d,h):
    t0=-1e9;t1=1e9;ax=0;sg=1
    for a in range(3):
        if abs(d[a])<1e-12:
            if abs(o[a])>h[a]: return -1.,0,1
            continue
        q=1/d[a]; u=(-h[a]-o[a])*q; v=(h[a]-o[a])*q; s=-1
        if u>v: u,v=v,u; s=1
        if u>t0: t0=u;ax=a;sg=s
        if v<t1: t1=v
    if t0>t1 or t1<0: return -1.,0,1
    return (t0 if t0>0 else -1.),ax,sg
@nb.njit(cache=True,fastmath=True)
def headhit(o,d,hs):
    b=o[0]*d[0]+o[1]*d[1]+o[2]*d[2]; c=o[0]**2+o[1]**2+o[2]**2-(.9*hs)**2; q=b*b-c
    if q<0: return -1.
    t=max(0.,-b-np.sqrt(q)); e=-b+np.sqrt(q); r=.22*hs
    for _ in range(24):
        x=o[0]+d[0]*t;y=o[1]+d[1]*t;z=o[2]+d[2]*t; q0=max(np.sqrt(x*x+z*z)-(.6*hs-r),0.);q1=max(abs(y)-(.6*hs-r),0.); dd=np.sqrt(q0*q0+q1*q1)-r
        if dd<.003: return t
        t+=dd
        if t>e: return -1.
    return -1.
@nb.njit(cache=True,fastmath=True,parallel=True)
def cast(Rc,Cc,f,cx,cy,H,WW,W,T,size,kind,tx,tid,Ls,floorY,cell,gox,goz,grid,bg,ss,pal,flcol,outz,shc):
    """kind 0 box textured,1 head,2 plain(class in tid)"""
    n=len(T); img=np.empty((H,WW,3),np.float32); loc=np.empty((n,3)); nl=len(Ls); L=Ls[0]; lloc=np.empty((n,3)); lls=np.empty((nl,n,3)); bb=np.empty((n,4))
    for i in range(n):
        for a in range(3):
            loc[i,a]=W[i,0,a]*(Cc[0]-T[i,0])+W[i,1,a]*(Cc[1]-T[i,1])+W[i,2,a]*(Cc[2]-T[i,2]); lloc[i,a]=W[i,0,a]*L[0]+W[i,1,a]*L[1]+W[i,2,a]*L[2]
            for kk in range(nl): lls[kk,i,a]=W[i,0,a]*Ls[kk,0]+W[i,1,a]*Ls[kk,1]+W[i,2,a]*Ls[kk,2]
        a0=1e9;a1=-1e9;b0=1e9;b1=-1e9
        for k in range(8):
            p=np.zeros(3); s0=(1 if k&1 else -1)*size[i,0]/2;s1=(1 if k&2 else -1)*size[i,1]/2;s2=(1 if k&4 else -1)*size[i,2]/2
            for a in range(3): p[a]=W[i,a,0]*s0+W[i,a,1]*s1+W[i,a,2]*s2+T[i,a]-Cc[a]
            z=Rc[2,0]*p[0]+Rc[2,1]*p[1]+Rc[2,2]*p[2]
            if z<.05: a0=-1e9;a1=1e9;b0=-1e9;b1=1e9;break
            X=f*(Rc[0,0]*p[0]+Rc[0,1]*p[1]+Rc[0,2]*p[2])/z+cx;Y=f*(Rc[1,0]*p[0]+Rc[1,1]*p[1]+Rc[1,2]*p[2])/z+cy
            a0=min(a0,X);a1=max(a1,X);b0=min(b0,Y);b1=max(b1,Y)
        bb[i,0]=a0-1;bb[i,1]=a1+1;bb[i,2]=b0-1;bb[i,3]=b1+1
    ctr=np.zeros(3);rad2=np.empty(n)
    for i in range(n):
        for a in range(3): ctr[a]+=T[i,a]/n
        rad2[i]=(size[i,0]**2+size[i,1]**2+size[i,2]**2)*.25
    cr2=0.
    for i in range(n): cr2=max(cr2,(np.sqrt((T[i,0]-ctr[0])**2+(T[i,1]-ctr[1])**2+(T[i,2]-ctr[2])**2)+np.sqrt(rad2[i]))**2)
    for y in nb.prange(H):
        d=np.empty(3);dl=np.empty(3);ol=np.empty(3);hp=np.empty(3)
        for x in range(WW):
            cr=0.;cg=0.;cb=0.; zz=1e9
            for sy in range(ss):
                for sx in range(ss):
                    px=x+(sx+.5)/ss;py=y+(sy+.5)/ss; u=(px-cx)/f;v=(py-cy)/f
                    for a in range(3): d[a]=Rc[0,a]*u+Rc[1,a]*v+Rc[2,a]
                    best=1e9;bi=-1;bx=0;bs=1
                    for i in range(n):
                        if px<bb[i,0] or px>bb[i,1] or py<bb[i,2] or py>bb[i,3]: continue
                        for a in range(3): dl[a]=W[i,0,a]*d[0]+W[i,1,a]*d[1]+W[i,2,a]*d[2]; ol[a]=loc[i,a]
                        if kind[i]==1:
                            ln=np.sqrt(dl[0]**2+dl[1]**2+dl[2]**2); t=headhit(ol,dl/ln,size[i,0]/1.2)/ln; ax=0;sg=1
                        else: t,ax,sg=boxhit(ol,dl,size[i]*.5)
                        if t>0 and t<best: best=t;bi=i;bx=ax;bs=sg
                    c0=0.;c1=0.;c2=0.; nd=0.;amb=.5
                    if bi<0:
                        t=(floorY-Cc[1])/d[1] if d[1]<-1e-6 else 1e9
                        if t<260:
                            hp[0]=Cc[0]+d[0]*t;hp[1]=floorY+.001;hp[2]=Cc[2]+d[2]*t; zz=min(zz,t)
                            fo=min(1.,t/170.)**1.0; c0=flcol[0];c1=flcol[1];c2=flcol[2]; nd=1.
                            if grid:
                                w=.035+.0011*t; gx=abs(((hp[0]-gox)/cell+.5)%1.-.5)*cell; gz=abs(((hp[2]-goz)/cell+.5)%1.-.5)*cell; g=max(max(0.,1-gx/w),max(0.,1-gz/w))*max(0.,1-t/75.)
                                c0+=flcol[6]*g;c1+=flcol[7]*g;c2+=flcol[8]*g
                        else:
                            k=min(1.,max(0.,(d[1]/np.sqrt(d[0]**2+d[1]**2+d[2]**2)+.02)*2.2)); cr+=bg[0]*(1-k)+bg[3]*k;cg+=bg[1]*(1-k)+bg[4]*k;cb+=bg[2]*(1-k)+bg[5]*k; continue
                    else:
                        t=best; zz=min(zz,t); i=bi
                        for a in range(3): hp[a]=Cc[a]+d[a]*t; dl[a]=loc[i,a]+(W[i,0,a]*d[0]+W[i,1,a]*d[1]+W[i,2,a]*d[2])*t
                        if kind[i]==1:
                            hs=size[i,0]/1.2;r=.22*hs; rr=np.sqrt(dl[0]**2+dl[2]**2)+1e-9;q0=max(rr-(.6*hs-r),0.);q1=max(abs(dl[1])-(.6*hs-r),0.);qn=np.sqrt(q0*q0+q1*q1)+1e-9
                            nx=dl[0]/rr*q0/qn;ny=(q1/qn)*(1 if dl[1]>0 else -1);nz=dl[2]/rr*q0/qn; nd=nx*lloc[i,0]+ny*lloc[i,1]+nz*lloc[i,2]; cl=tid[i]
                            if dl[2]<0:   # face: eyes + mouth
                                if abs(abs(dl[0])-.17*hs)<.045*hs and abs(dl[1]-.1*hs)<.11*hs: cl=8
                                if abs(dl[0])<.2*hs and abs(dl[1]+.2*hs-.25*dl[0]**2)<.022*hs: cl=8
                        else:
                            nd=bs*lloc[i,bx]; h=size[i]*.5
                            if kind[i]==2:
                                cl=tid[i]
                                if cl==11 and bx==2:   # climbing wall: painted boards every 1.5 studs
                                    yy=dl[1]+h[1]; r_=int(yy/1.5)
                                    if yy-1.5*r_>.49 and yy-1.5*r_<.71: cl=13 if r_%3==0 else 12
                                    if h[1]-dl[1]<.42: cl=13
                            else:
                                if bx==0: s=(.5-dl[2]/h[2]*.5) if bs>0 else (.5+dl[2]/h[2]*.5); q=.5-dl[1]/h[1]*.5; k=0 if bs>0 else 1
                                elif bx==1: s=.5-dl[2]/h[2]*.5 if bs>0 else .5-dl[2]/h[2]*.5; q=(.5+dl[0]/h[0]*.5) if bs>0 else (.5-dl[0]/h[0]*.5); k=2 if bs>0 else 3
                                else: s=(.5+dl[0]/h[0]*.5) if bs>0 else (.5-dl[0]/h[0]*.5); q=.5-dl[1]/h[1]*.5; k=4 if bs>0 else 5
                                m=tx.shape[2]; cl=tx[i,k,min(m-1,max(0,int(q*m))),min(m-1,max(0,int(s*m)))]
                        c0=pal[cl,0];c1=pal[cl,1];c2=pal[cl,2]
                    sh=1.
                    if nd>0:
                        hit=0; q4=(nl+3)//(ss*ss) if nl>1 else 1; k0=(sy*ss+sx)*q4 if nl>1 else 0
                        for kk in range(k0,min(nl,k0+q4)):
                            LL=Ls[kk]; g0=hp[0]-ctr[0];g1=hp[1]-ctr[1];g2=hp[2]-ctr[2];g=g0*LL[0]+g1*LL[1]+g2*LL[2]
                            skip=(g0*g0+g1*g1+g2*g2-g*g>cr2) or (g>0 and g*g>cr2)
                            for i in range(0 if skip else n):
                                g0=hp[0]-T[i,0];g1=hp[1]-T[i,1];g2=hp[2]-T[i,2];g=g0*LL[0]+g1*LL[1]+g2*LL[2]
                                if g0*g0+g1*g1+g2*g2-g*g>rad2[i]: continue
                                if i==bi: continue
                                for a in range(3): ol[a]=W[i,0,a]*(hp[0]-T[i,0])+W[i,1,a]*(hp[1]-T[i,1])+W[i,2,a]*(hp[2]-T[i,2])+lls[kk,i,a]*.03
                                if abs(ol[0])<size[i,0]*.5 and abs(ol[1])<size[i,1]*.5 and abs(ol[2])<size[i,2]*.5: continue
                                t2=headhit(ol,lls[kk,i],size[i,0]/1.2) if kind[i]==1 else boxhit(ol,lls[kk,i],size[i]*.5)[0]
                                if t2>0: hit+=1; break
                        sh=1.-hit/max(1,min(nl,k0+q4)-k0)
                    li=shc[3]+shc[4]*max(0.,nd)*sh
                    if bi<0: c0=(c0*(shc[0]+(1-shc[0])*sh))*(1-fo)+flcol[3]*fo;c1=(c1*(shc[1]+(1-shc[1])*sh))*(1-fo)+flcol[4]*fo;c2=(c2*(shc[2]+(1-shc[2])*sh))*(1-fo)+flcol[5]*fo
                    else: c0*=li;c1*=li;c2*=li
                    cr+=c0;cg+=c1;cb+=c2
            k=1./(ss*ss); img[y,x,0]=cb*k;img[y,x,1]=cg*k;img[y,x,2]=cr*k; outz[y,x]=zz
    return img
SUN=np.array([-.62,1.,-.33]); SUN/=np.linalg.norm(SUN)
def suns(d,soft=.09,n=16):
    """n directions around the sun -> soft shadow edges (spread over the 4 sub-samples of a pixel)"""
    d=np.asarray(d,float); d=d/np.linalg.norm(d); a=np.cross(d,[0,1,0]); a/=np.linalg.norm(a); b=np.cross(d,a); k=np.arange(n); r=np.sqrt((k+.5)/n)*soft; t=k*2.399963; o=d+np.outer(r*np.cos(t),a)+np.outer(r*np.sin(t),b); return o/np.linalg.norm(o,axis=1)[:,None]
def label(im,text,x,y,size=.9):
    for dx,dy in((-2,0),(2,0),(0,-2),(0,2),(-1,-1),(1,1),(-1,1),(1,-1),(2,2)): cv2.putText(im,text,(x+dx,y+dy),cv2.FONT_HERSHEY_DUPLEX,size,(0,0,0),1,16)
    cv2.putText(im,text,(x,y),cv2.FONT_HERSHEY_DUPLEX,size,(255,255,255),1,16)
class Scene:
    def __init__(s,rigs):   # rigs: list of (Fitter, plainclass or None)
        s.rigs=rigs; sz=[];kd=[];ti=[];tx=[]
        for F,pl in rigs:
            t=tex3(F.tex)
            for i in range(F.rig.n):
                hd=F.isHead[i]; sz.append(F.rig.size[i]); kd.append(1 if hd else (0 if pl is None else 2)); ti.append((7 if pl is None else pl) if hd else (pl or 0)); tx.append(t[i])
            if pl is None: sz.append([.2,.2,.2]);kd.append(2);ti.append(1);tx.append(t[0])   # nose
        s.size=np.array(sz,float);s.kind=np.array(kd);s.tid=np.array(ti);s.tx=np.array(tx); s.extra=None; s.suns=SUN[None]; s.shc=np.array([.55,.55,.55,.5,.56])
        s.fl=np.array([.215,.245,.325,.25,.335,.42,.2,.24,.27]); s.bg=np.array([.60,.77,.82,.45,.66,.80])
    def frame(s,qs,view,size=(1280,720),ss=2,floor=0.,cell=3.,off=(0,-.58),grid=True,extra=None):
        Ws=[];Ts=[]
        for (F,pl),q in zip(s.rigs,qs):
            W,T=q if isinstance(q,tuple) else F.fk(q)
            if pl is None: h=int(np.argmax(F.isHead)); W=np.concatenate([W,W[h:h+1]]);T=np.concatenate([T,(T[h]+W[h]@F.noseC)[None]])
            Ws.append(W);Ts.append(T)
        W=np.concatenate(Ws);T=np.concatenate(Ts); sz,kd,ti,tx=s.size,s.kind,s.tid,s.tx
        if extra is not None and len(extra[0]):   # (W,T,size,class)
            W=np.concatenate([W,extra[0]]);T=np.concatenate([T,extra[1]]);sz=np.concatenate([sz,extra[2]]);kd=np.r_[kd,np.full(len(extra[0]),2)];ti=np.r_[ti,extra[3]];tx=np.concatenate([tx,np.repeat(tx[:1],len(extra[0]),0)])
        w,h=size; k=h/720; z=np.empty((h,w),np.float32)
        im=cast(view.R,view.C,view.f*k,(view.cx-640)*k+w/2,view.cy*k,h,w,W,T,sz,kd,tx,ti,s.suns,floor,cell,off[0],off[1],grid,s.bg,ss,PALF,s.fl,z,s.shc); s.z=z
        return im
def u8(im): return (np.clip(im,0,1)*255).astype(np.uint8)
