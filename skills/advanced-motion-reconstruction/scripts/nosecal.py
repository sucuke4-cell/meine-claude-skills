"""calibration of the nose measurement on our own pictures with a KNOWN head: python nosecal.py KIND full_%s.npz -> prints measured minus true yaw/pitch/roll, saves fit/nosecal_KIND.npz (linear correction)"""
import sys,os; NCAL=sys.argv[:]; os.environ['FULL']=NCAL[2]; sys.argv=['x']; import nose; from nose import *; from headdir import ypr; import headdir
if __name__=='__main__':
    k=NCAL[1]; z=loadz(k); f0=int(z['fr'][0]); W,T=world(k,z['G']); W=np.array(W); h=FT[k].rig.idx['Head']; S=dress(Scene([(FT[k],None)])); rng=np.random.default_rng(1); I=np.arange(40,5600,int(NCAL[3]) if len(NCAL)>3 else 40); HS=(.625,.615)
    # known random head directions around the real ones
    from scipy.spatial.transform import Rotation as RR; par=FT[k].rig.par[h]; Gw=z['Gw'].copy()
    for i in I: j=i-f0; e=ypr(W[j:j+1,h])[0]; t=RR.from_euler('YXZ',[np.clip(e[0]*.5,-20,20)+rng.normal(0,14),np.clip(e[1],-45,30)+rng.normal(0,9),rng.normal(0,8)],degrees=True); Gw[j,3+3*h:6+3*h]=(RR.from_matrix(W[j,par]).inv()*t).as_rotvec() ; z['G'][j,3+3*h:6+3*h]=Gw[j,3+3*h:6+3*h]
    z['Gw']=Gw; W,T=world(k,z['G']); W=np.array(W)
    def job(i):
        cv2.setNumThreads(1); a,b=rend(S,k,z,int(i)); im=cv2.resize(b,None,fx=228/360,fy=228/360,interpolation=cv2.INTER_AREA); im=im[:228,:404]
        if im.shape[1]<404: im=cv2.copyMakeBorder(im,0,0,0,404-im.shape[1],cv2.BORDER_REPLICATE)
        im=cv2.imdecode(cv2.imencode('.jpg',im,[1,80])[1],1); v=cam(k,i); p=v.R@(T[i-f0,h]-v.C); s=v.f/p[2]; return one((i,im,v.cx+s*p[0]-868,v.cy+s*p[1]-18,s,*HS,.2,.12))
    with mp.get_context('fork').Pool(4) as p: O=np.array(p.map(job,I))
    np.save(f'mv/nosecal_{k}.npy',O); f=lambda q:q
    # same formula as headdir.heads
    _l=np.load; np.load=lambda p_,*a,**b: O if 'nose_' in str(p_) else _l(p_,*a,**b); O2,M=headdir.heads(k,z,W); np.load=_l; ok=~np.isnan(M[:,0,0]); X=ypr(M)[ok]; Y=ypr(W[I-f0,h])[ok]; d=(X-Y+180)%360-180; print(k,'found',ok.mean().round(2),'measured - true y/p/r median',np.median(d,0).round(1),'mad',np.median(abs(d-np.median(d,0)),0).round(1)); C=np.load('fit/campath.npy')[0 if k=='R6' else 1][I[ok]]
    for lo,hi in((-80,-60),(-1,1),(24,26)):
        m=(C>=lo)&(C<hi); 
        if m.sum()>4: print('camera',lo,hi,m.sum(),np.median(d[m],0).round(1),np.median(abs(d[m]-np.median(d[m],0)),0).round(1))
    F=lambda X,C:np.stack([np.ones(len(X)),X[:,0]/30,X[:,1]/30,X[:,2]/30,C/40,(C/40)**2,X[:,0]*X[:,1]/900,X[:,0]*C/1200],1); Q=F(X,C); D=(Y-X+180)%360-180; w=np.ones(len(X))
    for _ in range(6): B=np.linalg.solve((Q*w[:,None]).T@Q+np.eye(8)*.5,(Q*w[:,None]).T@D); e=np.abs(D-Q@B).max(1); w=1/(1+(e/6)**2)
    e=D-Q@B; print('after correction mad',np.median(abs(e),0).round(1),'p90',np.percentile(abs(e),90,axis=0).round(1)); print(B.round(1).tolist())
    np.savez(f'fit/nosecal_{k}.npz',B=B,X=X,Y=Y,C=C,i=I[ok])
