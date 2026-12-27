"""calibrate the small camera against the painted floor of the world (rings + spokes seen in the small view).
python smallworld.py KIND a b step  -> camera in the HRP frame: yaw, pitch, x, y over the floor, z, f"""
import sys; A_=sys.argv[:]; sys.argv=['x']; from mvcam import *; from scipy.optimize import least_squares; sys.argv=A_
BX=(868,18,404,228); CXY=(202.,114.)
def lines(im):
    """dark painted lines on the pale floor -> pixel list (x,y) in the small view, sub pixel by weights"""
    c=im[BX[1]:BX[1]+BX[3],BX[0]:BX[0]+BX[2]].astype(np.float32); g=c.min(2)*.0+c@np.float32([.114,.587,.299]); bh=cv2.morphologyEx(g,cv2.MORPH_CLOSE,np.ones((9,9)))-g; sat=c.max(2)-c.min(2); pale=(g>150)&(c[...,2]>c[...,0]+15)&(sat<90)
    near=cv2.blur(pale.astype(np.float32),(13,13)); body=((sat>95)&(g<190)).astype(np.uint8); body[:, :]=cv2.morphologyEx(body,cv2.MORPH_OPEN,np.ones((5,5),np.uint8)); body=cv2.dilate(body,np.ones((15,15),np.uint8))
    m=(bh>38)&(near>.45)&(body==0)&(sat<75); z=(bh>9)&(bh<30)&(near>.8)&(body==0)&(cv2.blur(m.astype(np.float32),(9,9))==0); m=m.astype(np.uint8)+2*z.astype(np.uint8); m[:2]=0; m[-2:]=0; m[:,:2]=0; m[:,-2:]=0; return m,bh
def cam(u): Rw=(R.from_euler('y',u[0])*R.from_euler('x',-u[1])).as_matrix(); return Rw
def hit(xy,u,psi,pos,h,K):
    """pixel -> floor point in map studs. u: yaw,pitch,x,y over floor,z,f in HRP frame"""
    Rw=cam(u); d=np.stack([(xy[:,0]-CXY[0])/u[5],-(xy[:,1]-CXY[1])/u[5],-np.ones(len(xy))],1)@Rw.T; M=R.from_euler('y',psi).as_matrix(); d=d@M.T; C=M@np.array([u[2],0,u[4]]); t=-(u[3]+h)/np.minimum(d[:,1],-1e-4); return np.stack([(C[0]+pos[0]+d[:,0]*t)/K,(C[2]+pos[1]+d[:,2]*t)/K],1),d[:,1]<-1e-3
def dist(P):
    r=np.hypot(P[:,0],P[:,1]); a=np.arctan2(P[:,0],-P[:,1]); D=[r-q for q in(10,20,30,40)]
    k=np.round(a/(np.pi/4))*(np.pi/4); v=r*np.sin(a-k); D.append(np.where((r>2.6)&(r<43),v,99.)); D=np.stack(D); j=np.abs(D).argmin(0); return D,j
def distj(P):
    D=np.stack([P[:,0]-10*np.round(P[:,0]/10),P[:,1]-10*np.round(P[:,1]/10)]); D[:,np.abs(P).max(1)>141]=99.; return D,np.abs(D).argmin(0)
def res(xy,kd,u,psi,pos,h,K):
    P,ok=hit(xy,u,psi,pos,h,K); D,j=dist(P); J,jj=distj(P); jt=kd==2; D=np.vstack([D,J]); j=np.where(jt,jj+5,j); n=np.arange(len(xy)); d0=D[j,n]; e=[]
    for s in((1.,0),(0,1.)): Q,_=hit(xy+np.array(s),u,psi,pos,h,K); e.append(np.vstack([dist(Q)[0],distj(Q)[0]])[j,n]-d0)
    g=np.hypot(*e); x=d0/np.maximum(g,1e-6); return np.where(ok,np.clip(x,-6,6),6.)
def data(k,FR,Z):
    o=[]
    for i,im in frames(k,FR):
        m,bh=lines(im); y,x=np.nonzero(m); 
        if len(x)<60: continue
        rg=np.random.default_rng(i); k_=m[y,x]; s=np.concatenate([rg.permutation(np.nonzero(k_==q)[0])[:300] for q in(1,2)]); j=int(i-Z['fr'][0]); o.append((i,np.stack([x[s]+.5,y[s]+.5],1).astype(float),k_[s],Z['psi'][j],Z['pos'][j],-Z['fy'][j]))
    return o
def loadz3(k):
    z=np.load(f'fit/Zsolve_{k}.npz'); z={n:z[n] for n in z.files}; p=np.load(f'fit/path_{k}.npz'); z.update(psi=p['psi'],pos=p['pos'],fy=-p['h'],air=~p['on'].astype(bool)); return z
U0=np.array([np.radians(155.6),np.radians(7.5),5.1,4.8,-11.0,371.])
if __name__=='__main__':
    k=A_[1]; Z=loadz3(k); K=float(np.load(f'fit/path_{k}.npz')['K']); a,b,st=map(int,A_[2:5]); F=[i for i in range(a,b,st) if not Z['air'][i-int(Z['fr'][0])]]; O=data(k,F,Z); print(len(O),'frames',sum(len(o[1]) for o in O))
    if len(A_)>5: X=np.load(A_[5]); U0=X
    u=U0.copy(); T=6.
    H_=np.array([1e-4,1e-4,2e-3,2e-3,2e-3,.1]); allr=lambda v:np.concatenate([res(o[1],o[2],v,*o[3:],K) for o in O])
    def robust(v,T): e=np.abs(allr(v)); return np.minimum(e,T).mean()
    for T in(6.,4.,3.,2.,1.5,1.5):
        lam=1e-3; c=robust(u,T)
        for it in range(25):
            e=allr(u); w=(np.abs(e)<T)/np.sqrt(1+(e/.5)**2); J=np.stack([(allr(u+np.eye(6)[n]*H_[n])-allr(u-np.eye(6)[n]*H_[n]))/(2*H_[n]) for n in range(6)],1); J[np.abs(J*H_).max(1)>1.]=0; A=J.T@(J*w[:,None]); g=J.T@(w*e); ok=False
            for _ in range(8):
                v=u-np.linalg.solve(A+lam*np.diag(np.diag(A)),g); cv=robust(v,T)
                if cv<c: ok=True; break
                lam*=6
            if not ok: break
            d=c-cv; u,c=v,cv; lam=max(lam/6,1e-7)
            if d<1e-5: break
        e=np.abs(allr(u)); print('T',T,'it',it,'yaw %.2f pitch %.2f  C %.3f %.3f %.3f  f %.1f'%(np.degrees(u[0]),np.degrees(u[1]),*u[2:]),'vfov %.2f'%np.degrees(2*np.arctan(114/u[5])),'dist %.2f'%np.hypot(u[2],u[4]),'cost %.3f px median %.2f'%(c,np.median(e)),'used %.2f'%(e<T).mean(),flush=True)
    np.save(f'fit/smallw_{k}.npy',u); print('per frame',[(o[0],round(float(np.median(np.abs(res(o[1],o[2],u,*o[3:],K)))),2)) for o in O][::max(1,len(O)//24)])
