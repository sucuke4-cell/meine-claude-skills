"""picture maker of the MOVESET film (field, hills, two lights); the Kick Kick Slam uses scene2.py. Small ray caster (numba) for clean previews: boxes with letter textures, rounded heads, floor grid, sun shadow, 2x2 AA."""
import numpy as np, numba as nb, cv2
import render as rd
PALF=np.array([[0,0,0],[206,12,10],[22,172,48],[245,200,10],[92,32,184],[20,132,235],[236,238,242],[226,214,196],[20,20,22],[176,160,134],[90,96,110]],float)/255  # rgb by class; 9 dummy, 10 stone
def tex3(tex):
    """per part/face/texel class"""
    out=np.empty_like(tex)
    for k in range(6): base=rd.FCOL[k]; out[:,k]=np.where(tex[:,k]>0,6 if base not in(3,6) else 8,base)
    return out
FC_=(2,3,5,6,4,1)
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
# the small camera of the original is a Roblox ViewportFrame with its own light (measured from 5300 faces, litcal.py / litfit2.py: R6 and R15 give the same direction)
SSUN=np.array([.427,.849,-.311]); SSUN/=np.linalg.norm(SSUN); SA,SD,SS,SP=.75,.60,.33,37.
PALS=np.array([[0,0,0],[.705,.071,.072],[.113,.553,.204],[.848,.705,.076],[.370,.198,.573],[.131,.439,.841],[.813,.819,.832],[.79,.705,.585]])
PALX=np.full((40,3),-1.); PALX[3:11]=[[-1,-1,-1],[.16,.306,.36],[.865,.36,.26],[-1,-1,-1],[.45,.728,.64],[.864,.66,.337],[.14,.13,.16],[.865,.36,.26]]   # wood, navy, orange, stone, teal, yellow, flag, line
# main view: colour of every face class in the shade and in full sun, measured in the moveset film (the picture has its own tone curve: 1-(1-g)^1.6)
MSH=np.array([[8,5,10],[150,1,2],[2,121,21],[160,157,4],[50,15,148],[5,103,216],[172,188,217],[192,186,172],[8,5,10],[157,178,193]])/255.; MLI=np.array([[12,6,10],[227,2,5],[5,170,38],[235,222,6],[121,40,206],[22,158,243],[241,237,248],[238,228,212],[12,6,10],[232,234,236]])/255.   # .. white writing, head, black, white face
def pals(p): q=p.copy(); q[:8]=PALS; n=min(len(q),8+len(PALX)); q[8:n]=np.where(PALX[:n-8]>=0,PALX[:n-8],q[8:n]); return q
@nb.njit(cache=True,fastmath=True)
def cast(Rc,Cc,f,cx,cy,H,WW,W,T,size,kind,tx,tid,Ls,floorY,cell,gox,goz,grid,bg,ss,pal,flcol,outz,shc,nd_,ft,fo_,fn_,K_,sk,hl,pn,wp,fgr,shad,ik,msh,mli):
    """kind 0 box textured,1 head,2 plain(class in tid)"""
    n=len(T); nq=nd_; img=np.empty((H,WW,3),np.float32); loc=np.empty((n,3)); nl=len(Ls); L=Ls[0]; lloc=np.empty((n,3)); lls=np.empty((nl,n,3)); bb=np.empty((n,4))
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
    for i in range(nq):
        for a in range(3): ctr[a]+=T[i,a]/nq
        rad2[i]=(size[i,0]**2+size[i,1]**2+size[i,2]**2)*.25
    cr2=0.
    for i in range(nq): cr2=max(cr2,(np.sqrt((T[i,0]-ctr[0])**2+(T[i,1]-ctr[1])**2+(T[i,2]-ctr[2])**2)+np.sqrt(rad2[i]))**2)
    for y in range(H):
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
                    c0=0.;c1=0.;c2=0.; nd=0.;amb=.5; mx=0.;mz=0.; inkA=0.; cl=-1
                    if bi<0:
                        t=(floorY-Cc[1])/d[1] if d[1]<-1e-6 else 1e9
                        # hills on a cylinder around the place, sky at infinity (pano.py)
                        a_=d[0]*d[0]+d[2]*d[2]; b_=d[0]*Cc[0]+d[2]*Cc[2]; c_=Cc[0]*Cc[0]+Cc[2]*Cc[2]-(pn[0]*K_)**2; th=(-b_+np.sqrt(max(0.,b_*b_-a_*c_)))/max(a_,1e-9)
                        if t<th:
                            hp[0]=Cc[0]+d[0]*t;hp[1]=floorY+(shc[5] if len(shc)>5 else .001);hp[2]=Cc[2]+d[2]*t; zz=min(zz,t); mx=hp[0]/K_;mz=hp[2]/K_; nd=1.
                            if abs(mx)<150. and abs(mz)<150.:
                                fo=min(.35,t/620.); foot=t/f*max(1.,.45*t/max(.5,Cc[1]-floorY))/K_*16.*.62/ss; lv=min(4.99,max(0.,np.log2(max(foot,1e-3)))); l0=int(lv); lf=lv-l0
                                for q_ in range(2):
                                    lk=l0+q_; m_=fn_[lk]; r_=m_/300.; X_=(mx+150.)*r_-.5; Y_=(mz+150.)*r_-.5; X_=min(m_-1.001,max(0.,X_)); Y_=min(m_-1.001,max(0.,Y_)); xi=int(X_); yi=int(Y_); xf=X_-xi; yf=Y_-yi; ba=fo_[lk]+yi*m_+xi; wq=(1-lf) if q_==0 else lf
                                    c0+=wq*((ft[ba,0]*(1-xf)+ft[ba+1,0]*xf)*(1-yf)+(ft[ba+m_,0]*(1-xf)+ft[ba+m_+1,0]*xf)*yf); c1+=wq*((ft[ba,1]*(1-xf)+ft[ba+1,1]*xf)*(1-yf)+(ft[ba+m_,1]*(1-xf)+ft[ba+m_+1,1]*xf)*yf); c2+=wq*((ft[ba,2]*(1-xf)+ft[ba+1,2]*xf)*(1-yf)+(ft[ba+m_,2]*(1-xf)+ft[ba+m_+1,2]*xf)*yf)
                                c0*=flcol[0]/.824; c1*=flcol[1]/.82; c2*=flcol[2]/.776
                            else: fo=min(1.,t/1500.); c0=fgr[0];c1=fgr[1];c2=fgr[2]
                        else:
                            ln=np.sqrt(a_+d[1]*d[1]); W_=sk.shape[1]; hx=Cc[0]+d[0]*th; hz=Cc[2]+d[2]*th; hy=((Cc[1]-floorY+d[1]*th)/(pn[0]*K_)-pn[3])/pn[4]-.5; al=0.; g0=0.;g1=0.;g2=0.
                            if hy<hl.shape[0]-2:
                                Y_=max(0.,hy); X_=(np.arctan2(hx,-hz)/(2*np.pi)%1.)*W_-.5; yi=int(Y_); yf=Y_-yi; xi=int(np.floor(X_)); xf=X_-xi; x0=xi%W_; x1=(xi+1)%W_
                                al=(hl[yi,x0,3]*(1-xf)+hl[yi,x1,3]*xf)*(1-yf)+(hl[yi+1,x0,3]*(1-xf)+hl[yi+1,x1,3]*xf)*yf
                                g0=(hl[yi,x0,0]*(1-xf)+hl[yi,x1,0]*xf)*(1-yf)+(hl[yi+1,x0,0]*(1-xf)+hl[yi+1,x1,0]*xf)*yf; g1=(hl[yi,x0,1]*(1-xf)+hl[yi,x1,1]*xf)*(1-yf)+(hl[yi+1,x0,1]*(1-xf)+hl[yi+1,x1,1]*xf)*yf; g2=(hl[yi,x0,2]*(1-xf)+hl[yi,x1,2]*xf)*(1-yf)+(hl[yi+1,x0,2]*(1-xf)+hl[yi+1,x1,2]*xf)*yf
                            if shad:
                                Y_=min(sk.shape[0]-1.001,max(0.,(np.degrees(np.arcsin(d[1]/ln))-pn[1])/pn[2]-.5)); X_=(np.arctan2(d[0],-d[2])/(2*np.pi)%1.)*W_-.5; yi=int(Y_); yf=Y_-yi; xi=int(np.floor(X_)); xf=X_-xi; x0=xi%W_; x1=(xi+1)%W_
                                c0=(sk[yi,x0,0]*(1-xf)+sk[yi,x1,0]*xf)*(1-yf)+(sk[yi+1,x0,0]*(1-xf)+sk[yi+1,x1,0]*xf)*yf; c1=(sk[yi,x0,1]*(1-xf)+sk[yi,x1,1]*xf)*(1-yf)+(sk[yi+1,x0,1]*(1-xf)+sk[yi+1,x1,1]*xf)*yf; c2=(sk[yi,x0,2]*(1-xf)+sk[yi,x1,2]*xf)*(1-yf)+(sk[yi+1,x0,2]*(1-xf)+sk[yi+1,x1,2]*xf)*yf
                            else: k=min(1.,max(0.,(d[1]/ln+.02)*2.2)); c0=bg[0]*(1-k)+bg[3]*k; c1=bg[1]*(1-k)+bg[4]*k; c2=bg[2]*(1-k)+bg[5]*k
                            cr+=c0*(1-al)+g0*al; cg+=c1*(1-al)+g1*al; cb+=c2*(1-al)+g2*al; continue
                    else:
                        t=best; zz=min(zz,t); i=bi
                        for a in range(3): hp[a]=Cc[a]+d[a]*t; dl[a]=loc[i,a]+(W[i,0,a]*d[0]+W[i,1,a]*d[1]+W[i,2,a]*d[2])*t
                        if kind[i]==1:
                            hs=size[i,0]/1.2;r=.22*hs; rr=np.sqrt(dl[0]**2+dl[2]**2)+1e-9;q0=max(rr-(.6*hs-r),0.);q1=max(abs(dl[1])-(.6*hs-r),0.);qn=np.sqrt(q0*q0+q1*q1)+1e-9
                            nx=dl[0]/rr*q0/qn;ny=(q1/qn)*(1 if dl[1]>0 else -1);nz=dl[2]/rr*q0/qn; nd=nx*lloc[i,0]+ny*lloc[i,1]+nz*lloc[i,2]; cl=tid[i]
                        else:
                            nd=bs*lloc[i,bx]; h=size[i]*.5
                            if kind[i]==2:
                                cl=tid[i]
                                if cl==11 and bx==2 and bs>0:
                                    cl=-1; lv=min(2.,max(0.,np.log2(max(t/f/K_*40.*.7/ss,1e-3)))); l0=min(1,int(lv)); lf=lv-l0
                                    for q_ in range(2):
                                        lk=l0+q_; r_=40./2**lk; X_=min(38.*r_-1.01,max(0.,(dl[0]/K_+19.)*r_-.5)); Y_=min(25.*r_-1.01,max(0.,(24.-(dl[1]+h[1])/K_)*r_-.5)); xi=int(X_); yi=int(Y_); xf=X_-xi; yf=Y_-yi; yi+=0 if lk==0 else (1000 if lk==1 else 1500); wq=(1-lf) if q_==0 else lf
                                        a00=wq*(1-xf)*(1-yf);a01=wq*xf*(1-yf);a10=wq*(1-xf)*yf;a11=wq*xf*yf
                                        c0+=wp[yi,xi,0]*a00+wp[yi,xi+1,0]*a01+wp[yi+1,xi,0]*a10+wp[yi+1,xi+1,0]*a11; c1+=wp[yi,xi,1]*a00+wp[yi,xi+1,1]*a01+wp[yi+1,xi,1]*a10+wp[yi+1,xi+1,1]*a11; c2+=wp[yi,xi,2]*a00+wp[yi,xi+1,2]*a01+wp[yi+1,xi,2]*a10+wp[yi+1,xi+1,2]*a11
                            else:
                                if bx==0: s=(.5-dl[2]/h[2]*.5) if bs>0 else (.5+dl[2]/h[2]*.5); q=.5-dl[1]/h[1]*.5; k=0 if bs>0 else 1
                                elif bx==1: s=.5-dl[2]/h[2]*.5 if bs>0 else .5-dl[2]/h[2]*.5; q=(.5+dl[0]/h[0]*.5) if bs>0 else (.5-dl[0]/h[0]*.5); k=2 if bs>0 else 3
                                else: s=(.5+dl[0]/h[0]*.5) if bs>0 else (.5-dl[0]/h[0]*.5); q=.5-dl[1]/h[1]*.5; k=4 if bs>0 else 5
                                cl=FC_[k]
                                if shad:
                                    m=ik.shape[2]; X_=min(m-1.001,max(0.,s*m-.5)); Y_=min(m-1.001,max(0.,q*m-.5)); xi=int(X_); yi=int(Y_); xf=X_-xi; yf=Y_-yi; inkA=(ik[i,k,yi,xi]*(1-xf)+ik[i,k,yi,xi+1]*xf)*(1-yf)+(ik[i,k,yi+1,xi]*(1-xf)+ik[i,k,yi+1,xi+1]*xf)*yf
                        if cl>=0: c0=pal[cl,0];c1=pal[cl,1];c2=pal[cl,2]
                        if cl==14: c0=flcol[0];c1=flcol[1];c2=flcol[2]
                    sh=1.; inwall=False
                    if bi<0 and shad:   # ground in the shadow of the wall gets no second shadow from the figure
                        for i in range(nd_,n):
                            if tid[i]==11:
                                for a in range(3): ol[a]=W[i,0,a]*(hp[0]-T[i,0])+W[i,1,a]*(hp[1]-T[i,1])+W[i,2,a]*(hp[2]-T[i,2]); dl[a]=W[i,0,a]*L[0]+W[i,1,a]*L[1]+W[i,2,a]*L[2]
                                if boxhit(ol,dl,size[i]*.5)[0]>0: inwall=True
                    if nd>0 and shad and not inwall and (bi>=0 or t<100.*K_):
                        hit=0; q4=(nl+3)//(ss*ss) if nl>1 else 1; k0=(sy*ss+sx)*q4 if nl>1 else 0
                        for kk in range(k0,min(nl,k0+q4)):
                            LL=Ls[kk]; g0=hp[0]-ctr[0];g1=hp[1]-ctr[1];g2=hp[2]-ctr[2];g=g0*LL[0]+g1*LL[1]+g2*LL[2]
                            skip=(g0*g0+g1*g1+g2*g2-g*g>cr2) or (g>0 and g*g>cr2)
                            for i in range(0 if skip else nq):
                                g0=hp[0]-T[i,0];g1=hp[1]-T[i,1];g2=hp[2]-T[i,2];g=g0*LL[0]+g1*LL[1]+g2*LL[2]
                                if g0*g0+g1*g1+g2*g2-g*g>rad2[i]: continue
                                if i==bi: continue
                                for a in range(3): ol[a]=W[i,0,a]*(hp[0]-T[i,0])+W[i,1,a]*(hp[1]-T[i,1])+W[i,2,a]*(hp[2]-T[i,2])+lls[kk,i,a]*.03
                                if abs(ol[0])<size[i,0]*.5 and abs(ol[1])<size[i,1]*.5 and abs(ol[2])<size[i,2]*.5: continue
                                t2=headhit(ol,lls[kk,i],size[i,0]/1.2) if kind[i]==1 else boxhit(ol,lls[kk,i],size[i]*.5)[0]
                                if t2>(4.*K_ if bi>=nd_ and hp[2]<-90.*K_ and bx==2 else 0.): hit+=1; break   # flat light on the wall: Roblox leaves the first bit of the shadow out
                        sh=1.-hit/max(1,min(nl,k0+q4)-k0)
                    li=shc[3]+shc[4]*max(0.,nd)*sh
                    if not shad and bi>=0:
                        li=SA+SD*max(0.,nd)
                        if bi>=nd_ and tid[bi]==14: li=1.
                        if bi>=nd_ and tid[bi]==11 and cl<0: c0*=1.10;c1*=1.07;c2*=1.27
                        if bi<nd_ and kind[bi]!=1 and nd>0:   # soft highlight of the ViewportFrame light: faces in full light turn pale
                            ln=np.sqrt(d[0]**2+d[1]**2+d[2]**2); g0=L[0]-d[0]/ln;g1=L[1]-d[1]/ln;g2=L[2]-d[2]/ln; g=bs*(W[bi,0,bx]*g0+W[bi,1,bx]*g1+W[bi,2,bx]*g2)/np.sqrt(g0*g0+g1*g1+g2*g2)
                            if g>.7: g=SS*g**SP/li; c0+=g;c1+=g;c2+=g
                    if bi<0: c0=(c0*(shc[0]+(1-shc[0])*sh))*(1-fo)+(flcol[3] if abs(mx)<150. and abs(mz)<150. else .50*fgr[0]+.50*fgr[3])*fo;c1=(c1*(shc[1]+(1-shc[1])*sh))*(1-fo)+(flcol[4] if abs(mx)<150. and abs(mz)<150. else .50*fgr[1]+.50*fgr[4])*fo;c2=(c2*(shc[2]+(1-shc[2])*sh))*(1-fo)+(flcol[5] if abs(mx)<150. and abs(mz)<150. else .50*fgr[2]+.50*fgr[5])*fo
                    elif bi>=nd_ and tid[bi]==14 and nd>.8 and shad: c0*=shc[0]+(1-shc[0])*sh;c1*=shc[1]+(1-shc[1])*sh;c2*=shc[2]+(1-shc[2])*sh
                    elif shad and bi<nq and cl>=0:
                        g=1.-(1.-min(1.,max(0.,nd)*sh))**1.6; q_=9 if cl==6 else cl; c0=msh[q_,0]+(mli[q_,0]-msh[q_,0])*g; c1=msh[q_,1]+(mli[q_,1]-msh[q_,1])*g; c2=msh[q_,2]+(mli[q_,2]-msh[q_,2])*g
                        if inkA>.004: q_=8 if (cl==3 or cl==6) else 6; c0+=(msh[q_,0]+(mli[q_,0]-msh[q_,0])*g-c0)*inkA; c1+=(msh[q_,1]+(mli[q_,1]-msh[q_,1])*g-c1)*inkA; c2+=(msh[q_,2]+(mli[q_,2]-msh[q_,2])*g-c2)*inkA
                    elif shad and bi>=nd_ and nd>0 and hp[2]<-90.*K_ and abs(hp[0])<19.*K_:   # wall and its bars: strong shadow of the figure
                        li=(shc[3]+shc[4]*nd)*(.58+.42*sh)*(1.2 if tid[bi]==11 else 1.06); c0*=li;c1*=li;c2*=li
                    elif shad and bi>=nd_ and tid[bi]!=11 and tid[bi]!=14: li=(.74 if tid[bi]==13 or tid[bi]==18 else .80)+.22*max(0.,nd)*sh; c0*=li;c1*=li;c2*=li   # posts, beams, blocks
                    else: c0*=li;c1*=li;c2*=li
                    cr+=min(1.,c0) if not shad else c0;cg+=min(1.,c1) if not shad else c1;cb+=min(1.,c2) if not shad else c2
            k=1./(ss*ss); img[y,x,0]=cb*k;img[y,x,1]=cg*k;img[y,x,2]=cr*k; outz[y,x]=zz
    return img
SUN=np.array([-.62,1.,-.33]); SUN/=np.linalg.norm(SUN)
def suns(d,soft=.09,n=16):
    """n directions around the sun -> soft shadow edges (spread over the 4 sub-samples of a pixel)"""
    d=np.asarray(d,float); d=d/np.linalg.norm(d); a=np.cross(d,[0,1,0]); a/=np.linalg.norm(a); b=np.cross(d,a); k=np.arange(n); r=np.sqrt((k+.5)/n)*soft; t=k*2.399963; o=d+np.outer(r*np.cos(t),a)+np.outer(r*np.sin(t),b); return o/np.linalg.norm(o,axis=1)[:,None]
def label(im,text,x,y,size=.9):
    for dx,dy in((-2,0),(2,0),(0,-2),(0,2),(-1,-1),(1,1),(-1,1),(1,-1),(2,2)): cv2.putText(im,text,(x+dx,y+dy),cv2.FONT_HERSHEY_DUPLEX,size,(0,0,0),1,16)
    cv2.putText(im,text,(x,y),cv2.FONT_HERSHEY_DUPLEX,size,(255,255,255),1,16)
import world3d
_W={}
def WORLD(plain=False):
    k='p' if plain else 'f'
    if k not in _W: _W[k]=world3d.mips(shadows=False) if plain else world3d.mips()
    return _W[k]
def WALL():
    if 'w' not in _W: _W['w']=world3d.wallpic()
    return _W['w']
def PANO(plain=False):
    if 'p0' not in _W:
        z=np.load('fit/pano.npz'); h=z['hill'].copy(); _W['p0']=(z['sky'],h,np.array([float(z[k]) for k in('rh','el0','de','hr0','dh')])); g=h.copy(); l=h[...,:3].mean(-1,keepdims=True); r=(h[...,1:2]-h[...,2:3]); g[...,:3]=np.clip(np.array([.385,.50,.345])*(l/l[h[...,3]>.9].mean())**1.1+np.array([.35,.0,-.55])*(r-r[h[...,3]>.9].mean()),0,1); _W['p1']=(z['sky'],g,_W['p0'][2])
    return _W['p1' if plain else 'p0']
class Scene:
    def __init__(s,rigs):   # rigs: list of (Fitter, plainclass or None)
        s.rigs=rigs; sz=[];kd=[];ti=[];tx=[]
        for F,pl in rigs:
            t=tex3(F.tex)
            for i in range(F.rig.n):
                hd=F.isHead[i]; sz.append(F.rig.size[i]); kd.append(1 if hd else (0 if pl is None else 2)); ti.append((7 if pl is None else pl) if hd else (pl or 0)); tx.append(t[i])
            if pl is None: sz.append([.2,.2,.2]);kd.append(2);ti.append(1);tx.append(t[0])   # nose
        s.size=np.array(sz,float);s.kind=np.array(kd);s.tid=np.array(ti);s.tx=np.array(tx); s.ik=np.concatenate([np.concatenate([np.stack([np.stack([cv2.GaussianBlur(F.tex[i,k].astype(np.float32),(0,0),.8) for k in range(6)]) for i in range(F.rig.n)]),np.zeros((1 if pl is None else 0,6,128,128),np.float32)]) for F,pl in rigs]); s.tp=np.stack([np.stack([np.full_like(s.tx[0][0],rd.FCOL[k]) for k in range(6)])]*len(s.tx)); s.extra=None; s.suns=SUN[None]; s.shc=np.array([.55,.55,.55,.5,.56])
        s.fl=np.array([.215,.245,.325,.25,.335,.42,.2,.24,.27]); s.bg=np.array([.60,.77,.82,.45,.66,.80]); s.fgr=np.array([.351,.537,.350,.36,.665,.83])
    def frame(s,qs,view,size=(1280,720),ss=2,floor=0.,cell=3.,off=(0,-.58),grid=True,extra=None,K=1.,plain=False):
        Ws=[];Ts=[]
        for (F,pl),q in zip(s.rigs,qs):
            W,T=q if isinstance(q,tuple) else F.fk(q)
            if pl is None: h=int(np.argmax(F.isHead)); W=np.concatenate([W,W[h:h+1]]);T=np.concatenate([T,(T[h]+W[h]@F.noseC)[None]])
            Ws.append(W);Ts.append(T)
        W=np.concatenate(Ws);T=np.concatenate(Ts); sz,kd,ti,tx=s.size,s.kind,s.tid,s.tx
        if extra is not None and len(extra[0]):   # (W,T,size,class)
            W=np.concatenate([W,extra[0]]);T=np.concatenate([T,extra[1]]);sz=np.concatenate([sz,extra[2]]);kd=np.r_[kd,np.full(len(extra[0]),2)];ti=np.r_[ti,extra[3]];tx=np.concatenate([tx,np.repeat(tx[:1],len(extra[0]),0)])
        nd_=len(s.size); w,h=size; su=s.suns
        if plain: tx=s.tp if extra is None or not len(extra[0]) else np.concatenate([s.tp,np.repeat(s.tp[:1],len(tx)-len(s.tp),0)]); su=SSUN[None]
        k=h/720; z=np.empty((h,w),np.float32)
        im=cast(view.R,view.C,view.f*k,(view.cx-640)*k+w/2,view.cy*k,h,w,W,T,sz,kd,tx,ti,su,floor,cell,off[0],off[1],grid,s.bg,ss,pals(PALF) if plain else PALF,s.fl,z,s.shc,nd_,*WORLD(plain),K,*PANO(plain),WALL(),s.fgr,not plain,s.ik,MSH,MLI); s.z=z
        return im
def u8(im): return (np.clip(im,0,1)*255).astype(np.uint8)
