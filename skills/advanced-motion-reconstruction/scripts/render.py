import numpy as np, numba as nb
from PIL import Image,ImageDraw,ImageFont
# classes: 0 bg,1 R,2 G,3 Y,4 P,5 B,6 White,7 Head beige,8 black
# face order: +x R, -x L, +y U, -y D, +z B(ack), -z F
FCOL=np.array([2,3,5,6,4,1],np.uint8); LET='RLUDBF'; N=128
def shrink(m,sx,sy):
    """scale the letter about the middle of the face (measured in the original with facetex.py / letterfit.py)"""
    im=Image.fromarray((m*255).astype(np.uint8)); w,h=max(1,round(N*sx)),max(1,round(N*sy)); s=im.resize((w,h),Image.LANCZOS); o=Image.new('L',(N,N),0); o.paste(s,((N-w)//2,(N-h)//2)); return (np.array(o)>127).astype(np.uint8)
def glyph(t,asp=1.0,h=.62,font='fonts/m700.ttf'):
    """white mask on unit face, asp = width/height of the face"""
    H=512; W=int(H*asp); im=Image.new('L',(W,H),0); d=ImageDraw.Draw(im); s=int(H*h)
    f=ImageFont.truetype(font,s); b=d.textbbox((0,0),t,font=f); 
    while b[2]-b[0]>W*.92: s-=4; f=ImageFont.truetype(font,s); b=d.textbbox((0,0),t,font=f)
    d.text(((W-b[2]-b[0])/2,(H-b[3]-b[1])/2),t,font=f,fill=255); return (np.array(im.resize((N,N),Image.LANCZOS))>127).astype(np.uint8)
L6={'R':(.90,.47,.027),'L':(.87,.56,.027),'F':(.86,.56,.025),'B':(.90,.465,.027),'U':(.535,.585,.01),'D':(.625,.58,.02)}; L6T={**L6,'B':(.525,.575,.017),'U':(.90,.50,.01),'D':(.90,.415,.02)}   # R6: width, height, shift to the right (parts of the face), measured in the moveset film (facephoto.py, letterfit6.py)
def letter(t,W,H,dx):
    f=ImageFont.truetype('fonts/m700.ttf',400); im=Image.new('L',(900,700),0); ImageDraw.Draw(im).text((100,60),t,font=f,fill=255); im=im.crop(im.getbbox()); w,h=round(W*N),round(H*N); o=Image.new('L',(N,N),0); o.paste(im.resize((w,h),Image.LANCZOS),(round((N-w)/2+dx*N),(N-h)//2)); return (np.array(o)>127).astype(np.uint8)
def textures(rig):
    T=np.zeros((rig.n,6,N,N),np.uint8)
    for i,n in enumerate(rig.names):
        if n=='Head' or 'Hand' in n or 'Foot' in n or n=='LowerTorso': continue
        sx,sy,sz=rig.size[i]; tor='Torso' in n
        for k in range(6):
            w,h={0:(sz,sy),1:(sz,sy),2:(sz,sx),3:(sz,sx),4:(sx,sy),5:(sx,sy)}[k]
            if len(rig.names)==6 and not (tor and k==5): T[i,k]=letter(LET[k],*(L6T if tor else L6)[LET[k]]); continue
            t=LET[k]; H=1.08 if (tor and k==4) else .8   # cap height in studs
            if tor and k==5: t='FRONT'; H=.5
            sc=(1.08,1.08) if t=='FRONT' else (.84,.84) if tor else (.69,.69) if k in(2,3) else (.84,.90); T[i,k]=shrink(glyph(t,w/h,H/h/.7),*sc)   # Montserrat cap height = .7 em
    return T
# unit cube faces: corner order gives uv (0,0) top-left seen from outside
C=np.array([ # face, 4 corners (tl,tr,br,bl)
 [[1,1,1],[1,1,-1],[1,-1,-1],[1,-1,1]],      # +x seen from right: left side is back(+z)? viewer at +x looking -x: his right is -z
 [[-1,1,-1],[-1,1,1],[-1,-1,1],[-1,-1,-1]],
 [[-1,1,1],[-1,1,-1],[1,1,-1],[1,1,1]],
 [[1,-1,1],[1,-1,-1],[-1,-1,-1],[-1,-1,1]],
 [[-1,1,1],[1,1,1],[1,-1,1],[-1,-1,1]],
 [[1,1,-1],[-1,1,-1],[-1,-1,-1],[1,-1,-1]]],float)*.5
@nb.njit(cache=True,fastmath=True)
def quad(P,cls,tex,zb,lb,x0,y0,f,cx,cy,part,ib):
    # P 4x3 camera space (x right,y down,z fwd); intersect plane; convex planar parallelogram
    H,W=zb.shape
    for i in range(4):
        if P[i,2]<.2: return
    ux=P[1,0]-P[0,0];uy=P[1,1]-P[0,1];uz=P[1,2]-P[0,2]; vx=P[3,0]-P[0,0];vy=P[3,1]-P[0,1];vz=P[3,2]-P[0,2]
    nx=uy*vz-uz*vy; ny=uz*vx-ux*vz; nz=ux*vy-uy*vx; d=nx*P[0,0]+ny*P[0,1]+nz*P[0,2]
    if d<=1e-9: return
    uu=ux*ux+uy*uy+uz*uz; vv=vx*vx+vy*vy+vz*vz; uv=ux*vx+uy*vy+uz*vz; det=uu*vv-uv*uv
    a=1e9;b=-1e9;c=1e9;e=-1e9
    for i in range(4):
        px=f*P[i,0]/P[i,2]+cx-x0; py=f*P[i,1]/P[i,2]+cy-y0
        a=min(a,px);b=max(b,px);c=min(c,py);e=max(e,py)
    ax=max(0,int(a));bx=min(W-1,int(b)+1);ay=max(0,int(c));by=min(H-1,int(e)+1); n=tex.shape[0]
    for y in range(ay,by+1):
        ry=(y+y0+.5-cy)/f
        for x in range(ax,bx+1):
            rx=(x+x0+.5-cx)/f; q=nx*rx+ny*ry+nz
            if q<=1e-9: continue
            z=d/q
            if z>=zb[y,x]: continue
            hx=rx*z-P[0,0];hy=ry*z-P[0,1];hz=z-P[0,2]
            pu=hx*ux+hy*uy+hz*uz; pv=hx*vx+hy*vy+hz*vz
            s=(pu*vv-pv*uv)/det; t=(pv*uu-pu*uv)/det
            if s<0 or s>1 or t<0 or t>1: continue
            zb[y,x]=z; ib[y,x]=part
            lb[y,x]= (6 if cls!=6 and cls!=3 else 8) if tex[min(n-1,int(t*n)),min(n-1,int(s*n))] else cls
@nb.njit(cache=True,fastmath=True)
def head(Rc,tc,hs,zb,lb,x0,y0,f,cx,cy,part,ib):
    # rounded head: superellipsoid |x|^p+|z|^p.. rendered by ray march on implicit (rounded box)
    H,W=zb.shape; r=.36*hs; bx=.6*hs-r; 
    px=f*tc[0]/tc[2]+cx-x0; py=f*tc[1]/tc[2]+cy-y0; rad=f*1.05*hs/tc[2]
    o=-(Rc.T@tc)
    for y in range(max(0,int(py-rad)),min(H,int(py+rad)+1)):
        for x in range(max(0,int(px-rad)),min(W,int(px+rad)+1)):
            dx=(x+x0+.5-cx)/f; dy=(y+y0+.5-cy)/f; L=np.sqrt(dx*dx+dy*dy+1)
            v0=(Rc[0,0]*dx+Rc[1,0]*dy+Rc[2,0])/L;v1=(Rc[0,1]*dx+Rc[1,1]*dy+Rc[2,1])/L;v2=(Rc[0,2]*dx+Rc[1,2]*dy+Rc[2,2])/L
            t=tc[2]*L-1.2*hs; hit=False
            for _ in range(14):
                X=abs(o[0]+v0*t);Y=abs(o[1]+v1*t);Z=abs(o[2]+v2*t)
                # cylinder like in xz, rounded in y
                rr=np.sqrt(X*X+Z*Z); q0=max(rr-(.60*hs-.25*hs),0.);q1=max(Y-(.6*hs-.25*hs),0.)
                dd=np.sqrt(q0*q0+q1*q1)-.25*hs
                if dd<.004: hit=True; break
                t+=dd
                if t>tc[2]*L+1.5*hs: break
            if hit:
                z=t/L
                if z<zb[y,x]: zb[y,x]=z; lb[y,x]=7; ib[y,x]=part
@nb.njit(cache=True,fastmath=True)
def raster(W,T,size,tex,isHead,noseC,noseS,Rc,Cc,f,cx,cy,x0,y0,h,w,C,FCOL):
    zb=np.full((h,w),1e9); lb=np.zeros((h,w),np.uint8); ib=np.full((h,w),-1,np.int16); P=np.empty((4,3)); blank=np.zeros((1,1),np.uint8)
    for i in range(W.shape[0]):
        M=Rc@W[i]; t=Rc@(T[i]-Cc)
        if isHead[i]:
            head(M,t,size[i,0]/1.2,zb,lb,x0,y0,f,cx,cy,i,ib)
            tn=t+M@noseC
            for k in range(6):
                for j in range(4): P[j]=M@(C[k,j]*noseS)+tn
                quad(P,1,blank,zb,lb,x0,y0,f,cx,cy,i,ib)
        else:
            for k in range(6):
                for j in range(4): P[j]=M@(C[k,j]*size[i])+t
                quad(P,FCOL[k],tex[i,k],zb,lb,x0,y0,f,cx,cy,i,ib)
    return lb,ib,zb
NC=8
@nb.njit(cache=True)
def pool(lb,s):
    h,w=lb.shape; H=h//s;W=w//s; o=np.zeros((H,W,8),np.float32); k=1./(s*s)
    for y in range(H*s):
        for x in range(W*s):
            c=lb[y,x]
            if 0<c<8: o[y//s,x//s,c]+=k
    return o
def classify(bgr):
    a=bgr.astype(np.float32); b,g,r=a[...,0],a[...,1],a[...,2]; mx=a.max(-1); mn=a.min(-1); s=(mx-mn)/(mx+1)
    o=np.zeros(b.shape,np.uint8)
    red=(r>70)&(r>2.2*np.maximum(g,b)); o[red]=1
    grn=(g>60)&(g>1.7*np.maximum(r,b)); o[grn]=2
    yel=(r>110)&(g>.6*r)&(b<.45*r)&(g<1.05*r); o[yel]=3
    blu=(b>110)&(b>1.35*g)&(g>1.25*r)&(g>60); o[blu]=5
    pur=(b>60)&(b>1.6*g)&(r>1.25*g)&(o==0); o[pur]=4
    whi=(mn>125)&(s<.24)&(o==0); o[whi]=6
    hed=(mn>95)&(r>g)&(g>b)&(r-b>18)&(r-b<75)&(mx>150)&(o==0)|((whi)&(r-b>12)&(r>=g)); o[hed]=7
    return o
@nb.njit(cache=True,fastmath=True)
def blurpool(lb,ker,tmp,out):
    """2x2 pool to 7 class channels + separable gaussian; out (H,W,7)"""
    H=lb.shape[0]//2; W=lb.shape[1]//2; r=len(ker)//2; tmp[:]=0; out[:]=0
    for y in range(H):
        for dy in range(2):
            row=lb[2*y+dy]
            for x in range(W*2):
                c=row[x]
                if 0<c<8:
                    X=x//2
                    for k in range(-r,r+1):
                        q=X+k
                        if 0<=q<W: tmp[y,q,c-1]+=.25*ker[k+r]
    for y in range(H):
        for k in range(-r,r+1):
            q=y+k
            if 0<=q<H:
                w=ker[k+r]
                for x in range(W):
                    for c in range(7): out[y,x,c]+=w*tmp[q,x,c]
@nb.njit(cache=True,fastmath=True)
def part(i,W,T,size,tex,isHead,noseC,noseS,Rc,Cc,f,cx,cy,x0,y0,zb,lb,ib,C,FCOL,P,blank):
    M=np.empty((3,3)); t=np.empty(3)
    for a in range(3):
        for b in range(3): M[a,b]=Rc[a,0]*W[i,0,b]+Rc[a,1]*W[i,1,b]+Rc[a,2]*W[i,2,b]
        t[a]=Rc[a,0]*(T[i,0]-Cc[0])+Rc[a,1]*(T[i,1]-Cc[1])+Rc[a,2]*(T[i,2]-Cc[2])
    s0=size[i,0];s1=size[i,1];s2=size[i,2]; hd=isHead[i]
    if hd:
        head(M,t,s0/1.2,zb,lb,x0,y0,f,cx,cy,i,ib)
        for a in range(3): t[a]+=M[a,0]*noseC[0]+M[a,1]*noseC[1]+M[a,2]*noseC[2]
        s0=s1=s2=noseS
    for k in range(6):
        # back-face test: normal . (face centre) < 0
        ax=k//2; sg=1. if k%2==0 else -1.; hs=(s0 if ax==0 else s1 if ax==1 else s2)*.5
        n0=sg*M[0,ax];n1=sg*M[1,ax];n2=sg*M[2,ax]
        if n0*(t[0]+n0*hs)+n1*(t[1]+n1*hs)+n2*(t[2]+n2*hs)>=0: continue
        for j in range(4):
            x=C[k,j,0]*s0;y=C[k,j,1]*s1;z=C[k,j,2]*s2
            P[j,0]=M[0,0]*x+M[0,1]*y+M[0,2]*z+t[0];P[j,1]=M[1,0]*x+M[1,1]*y+M[1,2]*z+t[1];P[j,2]=M[2,0]*x+M[2,1]*y+M[2,2]*z+t[2]
        quad(P,1 if hd else FCOL[k],blank if hd else tex[i,k],zb,lb,x0,y0,f,cx,cy,i,ib)
@nb.njit(cache=True,fastmath=True)
def normal_eq(W,T,Wp,Tp,joint,eps,desc,size,tex,isHead,noseC,noseS,Rc,Cc,f,cx,cy,x0,y0,h,w,C,FCOL,ker,obs,sw,hd):
    """Gauss-Newton normal equations. Wp/Tp: perturbed poses (P,n,3,3)/(P,n,3); desc[j,i]=part i moved by joint j"""
    n=W.shape[0]; NP=Wp.shape[0]; H=h//2; Wd=w//2; P4=np.empty((4,3)); blank=np.zeros((1,1),np.uint8)
    zb=np.full((h,w),1e9); lb=np.zeros((h,w),np.uint8); ib=np.full((h,w),-1,np.int16); tmp=np.zeros((H,Wd,7),np.float32); base=np.zeros((H,Wd,7),np.float32); o=np.zeros((H,Wd,7),np.float32)
    for i in range(n): part(i,W,T,size,tex,isHead,noseC,noseS,Rc,Cc,f,cx,cy,x0,y0,zb,lb,ib,C,FCOL,P4,blank)
    blurpool(lb,ker,tmp,base)
    hub=np.empty((H,Wd,7),np.float32); res=np.empty((H,Wd,7),np.float32); cost=0.
    for y in range(H):
        for x in range(Wd):
            for c in range(7):
                r=(base[y,x,c]-obs[y,x,c])*sw[y,x,c]; q=np.sqrt(1+(r/hd)**2); cost+=hd*hd*(q-1); u=1/q; res[y,x,c]=r*sw[y,x,c]*u; hub[y,x,c]=sw[y,x,c]*np.sqrt(u)
    J=np.zeros((NP,H*Wd*7),np.float32); g=np.zeros(NP); last=-2; zb0=zb.copy(); lb0=lb.copy()
    for p in range(NP):
        j=joint[p]
        if j!=last:
            zb0[:]=1e9; lb0[:]=0
            for i in range(n):
                if not desc[j,i]: part(i,W,T,size,tex,isHead,noseC,noseS,Rc,Cc,f,cx,cy,x0,y0,zb0,lb0,ib,C,FCOL,P4,blank)
            last=j
        zb[:]=zb0; lb[:]=lb0
        for i in range(n):
            if desc[j,i]: part(i,Wp[p],Tp[p],size,tex,isHead,noseC,noseS,Rc,Cc,f,cx,cy,x0,y0,zb,lb,ib,C,FCOL,P4,blank)
        blurpool(lb,ker,tmp,o); m=0; s=0.; ie=1/eps[p]
        for y in range(H):
            for x in range(Wd):
                for c in range(7):
                    d=(o[y,x,c]-base[y,x,c])*ie
                    if d!=0: J[p,m]=d*hub[y,x,c]; s+=d*res[y,x,c]
                    m+=1
        g[p]=s
    return J,g,cost
@nb.njit(cache=True,fastmath=True)
def cost_only(W,T,size,tex,isHead,noseC,noseS,Rc,Cc,f,cx,cy,x0,y0,h,w,C,FCOL,ker,obs,sw,hd):
    n=W.shape[0]; H=h//2; Wd=w//2; P4=np.empty((4,3)); blank=np.zeros((1,1),np.uint8); zb=np.full((h,w),1e9); lb=np.zeros((h,w),np.uint8); ib=np.full((h,w),-1,np.int16); tmp=np.zeros((H,Wd,7),np.float32); base=np.zeros((H,Wd,7),np.float32)
    for i in range(n): part(i,W,T,size,tex,isHead,noseC,noseS,Rc,Cc,f,cx,cy,x0,y0,zb,lb,ib,C,FCOL,P4,blank)
    blurpool(lb,ker,tmp,base); cost=0.
    for y in range(H):
        for x in range(Wd):
            for c in range(7): r=(base[y,x,c]-obs[y,x,c])*sw[y,x,c]; cost+=hd*hd*(np.sqrt(1+(r/hd)**2)-1)
    return cost
from rig import _fk
@nb.njit(cache=True,fastmath=True)
def batch_cost(roots,Rjs,par,c0,c1,size,tex,isHead,noseC,noseS,Rc,Cc,f,cx,cy,x0,y0,h,w,C,FCOL,ker,obs,sw,hd,out):
    n=len(par); H=h//2; Wd=w//2; P4=np.empty((4,3)); blank=np.zeros((1,1),np.uint8); zb=np.empty((h,w)); lb=np.empty((h,w),np.uint8); ib=np.empty((h,w),np.int16); tmp=np.zeros((H,Wd,7),np.float32); base=np.zeros((H,Wd,7),np.float32); hi=np.float32(1/(hd*hd)); one=np.float32(1); hh=np.float32(hd*hd)
    for m in range(len(roots)):
        W,T=_fk(roots[m],Rjs[m],par,c0,c1); zb[:]=1e9; lb[:]=0
        for i in range(n): part(i,W,T,size,tex,isHead,noseC,noseS,Rc,Cc,f,cx,cy,x0,y0,zb,lb,ib,C,FCOL,P4,blank)
        blurpool(lb,ker,tmp,base); s=np.float32(0)
        for y in range(H):
            for x in range(Wd):
                for c in range(7): r=(base[y,x,c]-obs[y,x,c])*sw[y,x,c]; s+=np.sqrt(one+r*r*hi)-one
        out[m]+=s*hh
