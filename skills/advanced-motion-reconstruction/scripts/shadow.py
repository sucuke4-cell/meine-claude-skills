"""the shadow on the floor as a third view (the sun looks from above): observed shadow mask and model shadow for the behind camera"""
import cv2,numpy as np
from mvcam import *
SB=(200,250,760,470); SK=.5; HUD=(425,570)   # key display bottom left: grey glass looks like a shadow
#      # box x,y,w,h in the 1280 x 720 half, working scale
FLC=np.array([.824,.82,.776]); SHR=np.array([.50,.59,.63]); SUN=np.array([.406,.857,.317])
CR=np.array([[a,b,c] for a in(-.5,.5) for b in(-.5,.5) for c in(-.5,.5)])
def observed(img,k=SK):
    """darkness 0..1 of the floor (1 = full shadow) and weight (0 = no floor: body, painted lines, props)"""
    x,y,w,h=SB; c=cv2.resize(img[y:y+h,x:x+w],None,fx=k,fy=k,interpolation=cv2.INTER_AREA)[...,::-1].astype(np.float32)/255; l=np.log(np.maximum(c,.02)/FLC); d=np.log(SHR); t=(l@d)/(d@d); r=np.linalg.norm(l-t[...,None]*d,axis=2); ok=(r<.10+.05*np.clip(t,0,1))&(t>-.15)&(t<1.35); ok[int((HUD[1]-y)*k):,:int((HUD[0]-x)*k)]=False; return np.clip((1-np.exp(t*d[1]))/(1-SHR[1]),0,1.1),ok.astype(np.float32)
def model(W,T,size,isHead,v,fy=0.,sun=SUN,k=SK,L=None):
    """polygons of the box shadows on the plane y=fy"""
    x,y,w,h=SB; m=np.zeros((int(h*k),int(w*k)),np.uint8)
    for i in range(len(T)):
        P=CR*size[i]*(np.array([.92,1,.92]) if isHead[i] else 1)@W[i].T+T[i]; P=P-((P[:,1]-fy)/sun[1])[:,None]*sun; c=(P-v.C)@v.R.T
        if c[:,2].min()<.2: continue
        u=np.stack([v.f*c[:,0]/c[:,2]+v.cx-x,v.f*c[:,1]/c[:,2]+v.cy-y],1)*k; cv2.fillConvexPoly(m,np.round(cv2.convexHull(u.astype(np.float32))*8).astype(np.int32),1,cv2.LINE_8,3)
    return m
def floorok(v,fy,k=SK):
    """pixels whose ray meets the floor within 30 studs"""
    x,y,w,h=SB; X,Y=np.meshgrid((np.arange(int(w*k))+.5)/k+x,(np.arange(int(h*k))+.5)/k+y); d=np.stack([(X-v.cx)/v.f,(Y-v.cy)/v.f,np.ones_like(X)],2)@v.R; t=(fy-v.C[1])/np.where(abs(d[...,1])<1e-6,-1e-6,d[...,1]); return (t>0)&(t<25)
def score(F,q,v,o,wt,fy,sun=SUN,sig=1.2):
    W,T=F.fk(q); m=model(np.array(W),np.array(T),F.rig.size,F.isHead,v,fy,sun).astype(np.float32); L=lab(F,q,v,SB,SK,False)[0]; b=cv2.dilate((L>0).astype(np.uint8),np.ones((5,5),np.uint8))>0; w=wt*(~b)*floorok(v,fy); e=(cv2.GaussianBlur(m,(0,0),sig)-o)*w; near=cv2.dilate(m,np.ones((25,25),np.uint8))>0; e=e*near; return float((e**2).sum()/max(1.,(m*w).sum())),m,w
if __name__=='__main__':
    import sys; K=A[1]; r=np.load(A[2]); FR=eval(A[3]); Z=loadz(K); F=FT[K]; D=dict(zip(r['fr'].tolist(),r['Q'])); IM=[(i,*observed(im)) for i,im in frames(K,FR)]
    f=lambda u,I=IM:np.mean([score(F,D[i],mainv(Z,i),o,w,u[0],np.array([u[1],.857,u[2]]))[0] for i,o,w in I])
    u0=np.array([0,.406,.317]); print('start',f(u0)); 
    for fy in np.arange(-.1,.41,.05): print('floor',round(fy,2),round(f((fy,.406,.317)),4))
    o=minimize(f,u0+[.1,0,0],method='Nelder-Mead',options=dict(maxfev=120,initial_simplex=u0+[.1,0,0]+np.vstack([np.zeros(3),np.diag([.08,.05,.05])]))); print('best floor, sun x, sun z',o.x.round(3),o.fun)
