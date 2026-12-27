"""scene.py with round edges (kind 3), light and shadow colour per class measured in the film (pal2 = colour in shadow, extra colour in full sun).
Small ray caster (numba) for clean previews: boxes with letter textures, rounded heads, floor grid, sun shadow, 2x2 AA."""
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
@nb.njit(cache=True,fastmath=True)
def viewang(W,i,nx,ny,nz,d):
    r=0.
    for a in range(3): r-=(W[i,a,0]*nx+W[i,a,1]*ny+W[i,a,2]*nz)*d[a]
    return r/np.sqrt(d[0]**2+d[1]**2+d[2]**2)
@nb.njit(cache=True,fastmath=True)
def viewang2(W,i,bs,bx,d):
    r=0.
    for a in range(3): r-=bs*W[i,a,bx]*d[a]
    return r/np.sqrt(d[0]**2+d[1]**2+d[2]**2)
@nb.njit(cache=True,fastmath=True)
def rboxhit(o,d,h,r):
    """box with round edges: sphere tracing from the box hit; d not normalised; returns t"""
    t0=-1e9;t1=1e9
    for a in range(3):
        if abs(d[a])<1e-12:
            if abs(o[a])>h[a]: return -1.
            continue
        q=1/d[a]; u=(-h[a]-o[a])*q; v=(h[a]-o[a])*q
        if u>v: u,v=v,u
        t0=max(t0,u); t1=min(t1,v)
    if t0>t1 or t1<0: return -1.
    t=max(t0,0.); ln=np.sqrt(d[0]**2+d[1]**2+d[2]**2)
    for _ in range(14):
        q0=0.;ins=-1e9
        for a in range(3):
            w=abs(o[a]+d[a]*t)-(h[a]-r); ins=max(ins,w)
            if w>0: q0+=w*w
        dd=np.sqrt(q0)+min(ins,0.)-r
        if dd<.002: return t
        t+=dd/ln
        if t>t1: return -1.
    return t if dd<.012 else -1.
GW=.068       # width of the grid lines in studs (measured)
@nb.njit(cache=True,fastmath=True)
def cast(Rc,Cc,f,cx,cy,H,WW,W,T,size,kind,tx,tid,Ls,floorY,cell,gox,goz,grid,bg,ss,pal,flcol,outz,shc,pal2,aov):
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
    for y in range(H):
        d=np.empty(3);dl=np.empty(3);ol=np.empty(3);hp=np.empty(3)
        for x in range(WW):
            cr=0.;cg=0.;cb=0.; zz=1e9
            for sy in range(ss):
                for sx in range(ss):
                    px=x+(sx+.5)/ss;py=y+(sy+.5)/ss; u=(px-cx)/f;v=(py-cy)/f
                    for a in range(3): d[a]=Rc[0,a]*u+Rc[1,a]*v+Rc[2,a]
                    best=1e9;bi=-1;bx=0;bs=1;gl=0.;fo=0.;nyw=0.;crease=1.;cl=0;nx=0.;ny=0.;nz=0.;t=0.;sh=1.
                    for i in range(n):
                        if px<bb[i,0] or px>bb[i,1] or py<bb[i,2] or py>bb[i,3]: continue
                        for a in range(3): dl[a]=W[i,0,a]*d[0]+W[i,1,a]*d[1]+W[i,2,a]*d[2]; ol[a]=loc[i,a]
                        if kind[i]==1:
                            ln=np.sqrt(dl[0]**2+dl[1]**2+dl[2]**2); t=headhit(ol,dl/ln,size[i,0]/1.2)/ln; ax=0;sg=1
                        elif kind[i]==3: t=rboxhit(ol,dl,size[i]*.5,.075); ax=0; sg=1
                        else: t,ax,sg=boxhit(ol,dl,size[i]*.5)
                        if t>0 and t<best: best=t;bi=i;bx=ax;bs=sg
                    c0=0.;c1=0.;c2=0.; nd=0.;amb=.5
                    if bi<0:
                        t=(floorY-Cc[1])/d[1] if d[1]<-1e-6 else 1e9
                        if t<330 and abs(Cc[0]+d[0]*t)<222. and Cc[2]+d[2]*t<214.:
                            hp[0]=Cc[0]+d[0]*t;hp[1]=floorY+.001;hp[2]=Cc[2]+d[2]*t; zz=min(zz,t)
                            fo=shc[6]*(1-np.exp(-max(0.,t-shc[7])/shc[8])); gl=0.; c0=flcol[0];c1=flcol[1];c2=flcol[2]; nd=1.
                            if grid:
                                w=GW*.5; gx=abs(((hp[0]-gox)/cell+.5)%1.-.5)*cell; gz=abs(((hp[2]-goz)/cell+.5)%1.-.5)*cell
                                if abs(hp[0]-gox)<40.6 and abs(hp[2]-goz)<40.6:      # thin painted lines, exact share of the pixel they cover; the grid is a finite patch like in the film
                                    k=np.sqrt(d[0]**2+d[2]**2)+1e-9; m0=t/f*1.15; m1=m0/max(1e-3,-d[1]/np.sqrt(k*k+d[1]**2)); fx=np.sqrt((d[0]/k*m1)**2+(d[2]/k*m0)**2)*.5; fz=np.sqrt((d[2]/k*m1)**2+(d[0]/k*m0)**2)*.5
                                    a0_=max(0.,min(gx+fx,w)-max(gx-fx,-w))/(2*fx); a1_=max(0.,min(gz+fz,w)-max(gz-fz,-w))/(2*fz); gl=min(1.,max(a0_,a1_))*np.exp(-max(0.,t-20.)/80.)
                        else:
                            k=min(1.,max(0.,(d[1]/np.sqrt(d[0]**2+d[1]**2+d[2]**2)+.02)*2.2)); cr+=bg[0]*(1-k)+bg[3]*k;cg+=bg[1]*(1-k)+bg[4]*k;cb+=bg[2]*(1-k)+bg[5]*k; continue
                    else:
                        t=best; zz=min(zz,t); i=bi
                        for a in range(3): hp[a]=Cc[a]+d[a]*t; dl[a]=loc[i,a]+(W[i,0,a]*d[0]+W[i,1,a]*d[1]+W[i,2,a]*d[2])*t
                        if kind[i]==1:
                            hs=size[i,0]/1.2;r=.22*hs; rr=np.sqrt(dl[0]**2+dl[2]**2)+1e-9;q0=max(rr-(.6*hs-r),0.);q1=max(abs(dl[1])-(.6*hs-r),0.);qn=np.sqrt(q0*q0+q1*q1)+1e-9
                            nx=dl[0]/rr*q0/qn;ny=(q1/qn)*(1 if dl[1]>0 else -1);nz=dl[2]/rr*q0/qn; nd=nx*lloc[i,0]+ny*lloc[i,1]+nz*lloc[i,2]; cl=tid[i]; nyw=W[i,1,0]*nx+W[i,1,1]*ny+W[i,1,2]*nz
                            if dl[2]<0:   # face: eyes + mouth
                                ex=.112*hs if tid[i]==9 else .17*hs; ey=.20*hs if tid[i]==9 else .09*hs; my=.37*hs if tid[i]==9 else .2*hs
                                if ((abs(dl[0])-ex)/(.042*hs if tid[i]==9 else .05*hs))**2+((dl[1]-ey)/(.10*hs if tid[i]==9 else .11*hs))**2<1.: cl=8
                                if abs(dl[0])<(.17*hs if tid[i]==9 else .2*hs) and abs(dl[1]+my-(0. if tid[i]==9 else .25)*dl[0]**2)<.022*hs: cl=8
                        elif kind[i]==3:
                            h=size[i]*.5; qn=0.; nx=max(abs(dl[0])-(h[0]-.075),0.);ny=max(abs(dl[1])-(h[1]-.075),0.);nz=max(abs(dl[2])-(h[2]-.075),0.); qn=np.sqrt(nx*nx+ny*ny+nz*nz)+1e-9
                            nx=nx/qn*(1 if dl[0]>0 else -1);ny=ny/qn*(1 if dl[1]>0 else -1);nz=nz/qn*(1 if dl[2]>0 else -1); cl=tid[i]
                            if size[i,1]>1.6 and size[i,0]<1.5:       # hand / foot seam near the lower end
                                yy=dl[1]+h[1]-.24
                                if abs(yy)<.03 and abs(ny)<.7: ny=(-.75 if yy>0 else .75); k=np.sqrt(nx*nx+nz*nz+ny*ny); nx/=k;ny/=k;nz/=k; crease=.80
                            nd=nx*lloc[i,0]+ny*lloc[i,1]+nz*lloc[i,2]; nyw=W[i,1,0]*nx+W[i,1,1]*ny+W[i,1,2]*nz
                        else:
                            nd=bs*lloc[i,bx]; h=size[i]*.5; nyw=bs*W[i,1,bx]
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
                    if bi<0 and aov.shape[0]==H and sx==0 and sy==0: aov[y,x,0]=-1;aov[y,x,1]=sh;aov[y,x,2]=t;aov[y,x,3]=-1
                    if bi<0:
                        c0=c0*(1-fo)+flcol[3]*fo;c1=c1*(1-fo)+flcol[4]*fo;c2=c2*(1-fo)+flcol[5]*fo; c0+=(flcol[6]-c0)*gl;c1+=(flcol[7]-c1)*gl;c2+=(flcol[8]-c2)*gl
                        c0*=shc[0]+(1-shc[0])*sh;c1*=shc[1]+(1-shc[1])*sh;c2*=shc[2]+(1-shc[2])*sh
                    else:
                        lt=max(0.,nd)*sh; up=.5+.5*nyw; vwa=(viewang(W,i,nx,ny,nz,d) if (kind[i]==1 or kind[i]==3) else viewang2(W,i,bs,bx,d))
                        if aov.shape[0]==H and sx==0 and sy==0: aov[y,x,0]=cl;aov[y,x,1]=lt;aov[y,x,2]=up;aov[y,x,3]=vwa
                        ri=(1-min(1.,max(0.,vwa)))**3
                        c0=(pal2[cl,0]+pal2[cl,3]*lt+pal2[cl,6]*(up-.5)+pal2[cl,9]*ri)*crease;c1=(pal2[cl,1]+pal2[cl,4]*lt+pal2[cl,7]*(up-.5)+pal2[cl,10]*ri)*crease;c2=(pal2[cl,2]+pal2[cl,5]*lt+pal2[cl,8]*(up-.5)+pal2[cl,11]*ri)*crease
                    if bi>=0 and kind[bi]==1:
                        k=np.sqrt(d[0]**2+d[1]**2+d[2]**2); g0=lloc[bi,0];g1=lloc[bi,1];g2=lloc[bi,2]; q0=0.
                        for a in range(3): q0+=((nx if a==0 else ny if a==1 else nz))*((g0 if a==0 else g1 if a==1 else g2)-(W[bi,0,a]*d[0]+W[bi,1,a]*d[1]+W[bi,2,a]*d[2])/k)
                        qn=0.
                        for a in range(3): qn+=((g0 if a==0 else g1 if a==1 else g2)-(W[bi,0,a]*d[0]+W[bi,1,a]*d[1]+W[bi,2,a]*d[2])/k)**2
                        k=.30*max(0.,q0/np.sqrt(qn+1e-9))**90*sh; c0+=k;c1+=k;c2+=k
                    cr+=c0;cg+=c1;cb+=c2
            k=1./(ss*ss); img[y,x,0]=cb*k;img[y,x,1]=cg*k;img[y,x,2]=cr*k; outz[y,x]=zz
    return img
FILM=np.zeros((len(PALF),12)); FILM[:,:3]=PALF*.5; FILM[:,3:6]=PALF*.56      # measured with calcol.py in the original kick film: shadow rgb, sun rgb, sky side rgb, rim rgb
for c_,v_ in {1:(.36,.007,.010,.37,.02,.018,.061,.002,.009,.10,0,0),2:(.017,.329,.071,.037,.375,.124,.012,-.017,.028,.003,.055,.01),3:(.47,.46,.015,.424,.388,.019,.079,.076,.006,.07,.05,0),4:(.125,.05,.392,.358,.143,.36,.05,.024,.041,.022,0,.04),5:(.018,.239,.642,.039,.287,.184,.009,.068,.05,.002,.08,.10),6:(.466,.569,.646,.251,.211,.168,.057,.052,.038,.17,.12,.10),7:(.567,.563,.511,.35,.318,.302,.023,.024,.035,.02,.016,.012),8:(.03,.018,.012,.045,.02,.02,.01,.01,0,0,0,0),9:(.308,.327,.29,.425,.317,.233,.116,.095,.086,.035,.124,.213)}.items(): FILM[c_]=v_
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
        s.size=np.array(sz,float);s.kind=np.array(kd);s.tid=np.array(ti);s.tx=np.array(tx); s.extra=None; s.suns=SUN[None]; s.shc=np.array([.55,.55,.55,.5,.56,0.,.97,9.5,22.,120.]); s.pal2=np.c_[PALF*.5,PALF*.56,PALF*0,PALF*0]; s.aov=np.zeros((1,1,4),np.float32)
        s.fl=np.array([.215,.245,.325,.25,.335,.42,.2,.24,.27]); s.bg=np.array([.60,.77,.82,.45,.66,.80])
    def frame(s,qs,view,size=(1280,720),ss=2,floor=0.,cell=3.,off=(0,-.58),grid=True,extra=None,pal2=None):
        Ws=[];Ts=[]
        for (F,pl),q in zip(s.rigs,qs):
            W,T=q if isinstance(q,tuple) else F.fk(q)
            if pl is None: h=int(np.argmax(F.isHead)); W=np.concatenate([W,W[h:h+1]]);T=np.concatenate([T,(T[h]+W[h]@F.noseC)[None]])
            Ws.append(W);Ts.append(T)
        W=np.concatenate(Ws);T=np.concatenate(Ts); sz,kd,ti,tx=s.size,s.kind,s.tid,s.tx
        if extra is not None and len(extra[0]):   # (W,T,size,class)
            W=np.concatenate([W,extra[0]]);T=np.concatenate([T,extra[1]]);sz=np.concatenate([sz,extra[2]]);kd=np.r_[kd,np.full(len(extra[0]),2)];ti=np.r_[ti,extra[3]];tx=np.concatenate([tx,np.repeat(tx[:1],len(extra[0]),0)])
        w,h=size; k=h/720; z=np.empty((h,w),np.float32)
        im=cast(view.R,view.C,view.f*k,(view.cx-640)*k+w/2,view.cy*k,h,w,W,T,sz,kd,tx,ti,s.suns,floor,cell,off[0],off[1],grid,s.bg,ss,PALF,s.fl,z,s.shc,s.pal2 if pal2 is None else pal2,s.aov); s.z=z
        return im
def u8(im): return (np.clip(im,0,1)*255).astype(np.uint8)
