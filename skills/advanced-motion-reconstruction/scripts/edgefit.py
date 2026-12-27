"""sub-pixel refinement of a pose: every colour edge of our own render (box edges, letters, silhouettes) is looked up in the original along its normal,
then the whole skeleton is moved so that all edges fit (Gauss-Newton, robust). Several views together; optional camera shift per view with a prior."""
import numpy as np, cv2, sys, numba as nb; cv2.setNumThreads(1)
from fit import Fitter,kick_views
import render as rd
F=Fitter('R15'); r=F.rig; V=kick_views(); D=F._desc(); K_=2.
def prep(img):
    a=cv2.resize(img,None,fx=K_,fy=K_,interpolation=cv2.INTER_CUBIC); return rd.classify(a),cv2.GaussianBlur(a,(0,0),1.).astype(np.float32)
def edges(q,v,cam,step=2):
    """edge points of our render: 2x pixel position, normal, classes on both sides, part, 3-D point"""
    import copy; w=copy.copy(v); w.C=v.C+v.R.T@np.asarray(cam,float); W,T=F.fk(q); p=(T-w.C)@w.R.T; u=w.f*p[:,:2]/p[:,2:]+[w.cx,w.cy]; m=110
    x0,y0=np.floor(np.maximum(u.min(0)-m,0)).astype(int); x1,y1=np.ceil(np.minimum(u.max(0)+m,[1280,720])).astype(int); b=(x0,y0,x1-x0,y1-y0)
    lb,ib,zb=F.labels(q,w,b,K_); P=[]
    # smooth class boundaries -> normals from the blurred one-hot of the class on the front side
    H,Wd=lb.shape; E=[]
    for dy,dx in((0,1),(1,0)):
        A=lb[:H-dy,:Wd-dx]; B=lb[dy:,dx:]; yy,xx=np.nonzero(A!=B); E.append(np.stack([yy,xx,yy+dy,xx+dx],1))
    E=np.concatenate(E); E=E[(E[:,:2].min(1)>8)&(E[:,2]<H-8)&(E[:,3]<Wd-8)]; E=E[::step]
    if len(E)==0: return None
    ya,xa,yb,xb=E.T; za,zb_=zb[ya,xa],zb[yb,xb]; fa=za<=zb_; yf,xf=np.where(fa,ya,yb),np.where(fa,xa,xb); part=ib[yf,xf]; z=zb[yf,xf]; ca,cb=lb[ya,xa],lb[yb,xb]
    N=np.zeros((len(E),2))
    for c in range(9):
        s=np.nonzero(ca==c)[0]
        if len(s)==0: continue
        g=cv2.GaussianBlur((lb==c).astype(np.float32),(0,0),2.); gx=cv2.Sobel(g,cv2.CV_32F,1,0,ksize=3);gy=cv2.Sobel(g,cv2.CV_32F,0,1,ksize=3); N[s,0]=-gx[ya[s],xa[s]];N[s,1]=-gy[ya[s],xa[s]]
    n=np.linalg.norm(N,axis=1); ok=n>.02; N/=n[:,None]+1e-9
    px=(xa+xb)/2+.5; py=(ya+yb)/2+.5; X0,Y0=int(b[0]*K_),int(b[1]*K_); px=px+X0; py=py+Y0    # absolute 2x px (pixel centres at +.5)
    U=np.stack([(px/K_-w.cx)/w.f,(py/K_-w.cy)/w.f,np.ones(len(E))],1)*z[:,None]; Xw=U@w.R+w.C
    return dict(p=np.stack([px,py],1)[ok],n=N[ok],a=ca[ok],b=cb[ok],part=part[ok],X=Xw[ok],W=W,T=T,w=w)
@nb.njit(cache=True)
def search(p,n,a,b,cl,im,R):
    """signed offset (2x px) along n where the original changes from class a to class b; nan when nothing fits"""
    H,W=cl.shape; out=np.full(len(p),np.nan); q=np.zeros(len(p)); M=int(R*2)
    for i in range(len(p)):
        best=0.; bs=0.
        for m in range(-M,M+1):
            s=m*.5; sa=0.;sb=0.
            for k in range(6):
                d=1.3+k*.9; xa=int(p[i,0]+n[i,0]*(s-d));ya=int(p[i,1]+n[i,1]*(s-d)); xb=int(p[i,0]+n[i,0]*(s+d));yb=int(p[i,1]+n[i,1]*(s+d))
                if xa<0 or ya<0 or xb<0 or yb<0 or xa>=W or xb>=W or ya>=H or yb>=H: sa=-9; break
                sa+=cl[ya,xa]==a[i]; sb+=cl[yb,xb]==b[i]
            sc=min(sa,sb)+.25*(sa+sb)-.02*abs(s)
            if sc>best: best=sc;bs=s
        if best<6.5: continue      # at least ~4 of 6 samples right on each side
        # sub-pixel: strongest colour change around it
        g0=-1.;gs=0.; G=np.zeros(9)
        for k in range(9):
            s=bs+(k-4)*.5; x=p[i,0]+n[i,0]*(s+.6)-.5;y=p[i,1]+n[i,1]*(s+.6)-.5;x2=p[i,0]+n[i,0]*(s-.6)-.5;y2=p[i,1]+n[i,1]*(s-.6)-.5; d=0.
            if min(x,x2)<1 or min(y,y2)<1 or max(x,x2)>W-3 or max(y,y2)>H-3: continue
            for c in range(3):
                e=0.
                for (xx,yy,sg) in((x,y,1.),(x2,y2,-1.)):
                    ix=int(xx);iy=int(yy);fx=xx-ix;fy=yy-iy
                    e+=sg*((im[iy,ix,c]*(1-fx)+im[iy,ix+1,c]*fx)*(1-fy)+(im[iy+1,ix,c]*(1-fx)+im[iy+1,ix+1,c]*fx)*fy)
                d+=e*e
            G[k]=np.sqrt(d)
        k=int(np.argmax(G)); f=0.
        if 0<k<8:
            den=G[k-1]-2*G[k]+G[k+1]
            if den<0: f=.5*(G[k-1]-G[k+1])/den
        out[i]=bs+(k-4+f)*.5; q[i]=best
    return out,q
def jac(e):
    """d(image position, 2x px)/d(q) for every edge point, projected on its normal"""
    X,part,W,T,w=e['X'],e['part'],e['W'],e['T'],e['w']; m=len(X); c=(X-w.C)@w.R.T; z=c[:,2]; f=w.f*K_; n=e['n']
    # row vector dS/dX (3) in world
    gx=n[:,0]*f/z; gy=n[:,1]*f/z; gz=-(gx*c[:,0]+gy*c[:,1])/z; gc=np.stack([gx,gy,gz],1); g=gc@w.R; J=np.zeros((m,F.np)); J[:,:3]=g
    for j in range(F.n):
        s=np.nonzero(D[j][part])[0]
        if len(s)==0: continue
        piv=T[j]+W[j]@r.c1[j]; d=X[s]-piv
        for a in range(3): J[s,3+3*j+a]=np.einsum('ij,ij->i',g[s],np.cross(W[j][:,a],d))
    Jc=-np.stack([gx,gy],1); return J,Jc
def residuals(q,imgs,cam,R,views):
    out=[]
    for j in views:
        e=edges(q,V[j],cam[j]); s,_=search(e['p'],e['n'],e['a'].astype(np.int64),e['b'].astype(np.int64),*imgs[j],R); out.append((e,s))
    return out
W0=np.full(48,1.); 
def solve(q,imgs,cam=None,camw=None,q0=None,pw=None,it=((14,4),(8,4),(5,5)),views=(0,1),verbose=False):
    """pw: prior weight per parameter (1/sigma^2 in px units); camw: prior weight of the camera shift (None = fixed)"""
    q=q.copy(); q0=q.copy() if q0 is None else q0; cam=np.zeros((2,3)) if cam is None else np.array(cam,float); c0=cam.copy(); pw=np.r_[np.full(3,40.),np.full(45,25.)] if pw is None else pw
    for R,n in it:
        for k in range(n):
            res=residuals(q,imgs,cam,R,views); A=np.diag(pw).copy(); g=pw*F.diff(q,q0); B=np.zeros((52,52)); h=np.zeros(52)
            B[:48,:48]=A; h[:48]=g
            for j,(e,s) in zip(views,res):
                ok=~np.isnan(s); J,Jc=jac(e); J=J[ok];Jc=Jc[ok]; y=s[ok]/2; J=J/2;Jc=Jc/2; c=max(1.,1.5*np.median(np.abs(y-np.median(y)))*1.5) if R>6 else 1.2; wt=1/(1+(y/c)**2)**2*.12
                JJ=np.zeros((len(J),52)); JJ[:,:48]=J; JJ[:,48+2*j:50+2*j]=Jc; B+=JJ.T@(JJ*wt[:,None]); h+=JJ.T@(wt*-y)
            cw=1e9 if camw is None else camw; B[48:,48:]+=np.eye(4)*cw; h[48:]+=(cam-c0)[:,:2].ravel()*cw*(camw is not None)
            d=-np.linalg.solve(B+np.eye(52)*1e-3,h); d[:48]=np.clip(d[:48],-.12,.12); q=F.retract(q,d[:48]); 
            if camw is not None: cam[:,:2]+=np.clip(d[48:].reshape(2,2),-.1,.1)
            if np.abs(d[:48]).max()<.0015: break
    return q,cam
def score(q,imgs,cam=None,R=8,views=(0,1)):
    cam=np.zeros((2,3)) if cam is None else cam; o=[]
    for e,s in residuals(q,imgs,cam,R,views): ok=~np.isnan(s); a=np.abs(s[ok])/2; o+=[round(float(np.median(a)),2),round(float(np.percentile(a,90)),2),round(float(ok.mean()),2)]
    return o
if __name__=='__main__':
    import time; Q=np.load(sys.argv[1]); fr=[int(x) for x in sys.argv[2].split(',')]
    for i in fr:
        imgs=[prep(cv2.imread(f'frames/k/{i+244*j:04d}.png')) for j in(0,1)]; t=time.time(); a=score(Q[i],imgs); q,c=solve(Q[i],imgs); print(i,'before',a,'after',score(q,imgs),'dq',np.abs(F.diff(q,Q[i])[:3]).max().round(3),'deg',np.degrees(np.linalg.norm(F.diff(q,Q[i])[3:].reshape(-1,3),axis=1)).max().round(1),round(time.time()-t,1),'s',flush=True); Q[i]=q
    np.save('fit/edge_test.npy',Q)
