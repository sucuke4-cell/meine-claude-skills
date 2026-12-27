"""calibrate the small camera while climbing: pose from the main view, then sweep yaw/height; offset closed-form from the blob"""
import sys; from solver import *; import solver; import multiprocessing as mp
def blobfit(S,q,yaw):
    IYAW[0]=yaw; x0,y0,w,h=IB; c=classify2(S.img[y0:y0+h,x0:x0+w],True); o=np.isin(c,(1,2,3,4,5))&(S.mI[y0:y0+h,x0:x0+w]<.5); y,x=np.nonzero(o); X=np.percentile(x,[1,99])+x0; Y=np.percentile(y,[1,99])+y0; S.off=np.zeros(3); S.IBx=IB
    for _ in range(5):
        v=S.views(q)[1][0]; W,T=S.fk(q); lb,_,_=rd.raster(W,T,S.rig.size,S.blank,S.isHead,S.noseC,S.noseS,*scaled(v,IB,1.),rd.C,rd.FCOL); lb=np.asarray(lb); k=lb.shape[0]/IB[3]; yy,xx=np.nonzero(np.isin(lb,(1,2,3,4,5)))
        if len(xx)<50: return 1e9
        a=np.percentile(xx,[1,99])/k+x0; b=np.percentile(yy,[1,99])/k+y0; p=v.R@(q[:3]-v.C); z=p[2]; nz=z*np.clip((b[1]-b[0])/(Y[1]-Y[0]),.8,1.25); d=np.array([(X.mean()-a.mean())*nz/v.f,(Y.mean()-b.mean())*nz/v.f,nz-z]); S.off=S.off-v.R.T@d
    return 0
def job(a):
    kind,i=a; CLIMB[0]=True; f=f'out/mm{i}.png'; S=Solver(kind); S.setframe(half(cv2.imread(f),kind)); q,c=S.scratch(insetOn=False) if False else (None,None)
    # main-view pose
    best=None; v=S.main; bx=S.bx
    for y0 in(-20,0,20):
        q=np.zeros(S.np); ray=v.R.T@np.array([(bx[0]+bx[2]/2-v.cx)/v.f,(bx[1]+bx[3]*.38-v.cy)/v.f,1]); q[:3]=ray*9.9; q[3:6]=eul(y0,0,0); q=S.rescale(q)
        for r_ in range(2): q=S.limbs(q,80,r_,False); q,c=S.fit([q],insetOn=False)
        if best is None or c<best[1]: best=(q,c)
    q,c=best; out=[]
    for y in range(60,166,8):
        blobfit(S,q,np.radians(y)); vs=S.views(q); O=S.data(vs,.25,1.2); t=S.bcost([q],vs[1:],O[1:],.5,1.2)[0]; out.append((t,y,S.off.copy()))
    out.sort(key=lambda x:x[0]); fin=[]
    for t,y,o in out[:3]:
        IYAW[0]=np.radians(y); S.off=o.copy(); S._o={}; z,c2=S.fit([q]); z=S.limbs(z,80,3); z,c2=S.fit([z]); fin.append((c2,y,S.off.copy(),z,IYAW[0]))
    fin.sort(key=lambda x:x[0]); c2,y,o,z,yy=fin[0]; S.off=o; IYAW[0]=yy; print(kind,i,'main',round(c),'sweep',[(round(float(t)),y) for t,y,_ in out[:4]],'final',[(round(float(x[0])),x[1],x[2].round(2).tolist()) for x in fin],flush=True); np.save(f'mv/seed_{kind}_{i}.npy',np.r_[i,z,o,c2,yy]); return overlayI(S,z)
if __name__=='__main__':
    kind=sys.argv[1]; fr=[int(x) for x in sys.argv[2].split(',')]; cap=cv2.VideoCapture('ref/moveset.mp4')
    for i in fr: cap.set(1,i); cv2.imwrite(f'out/mm{i}.png',cap.read()[1])
    with mp.get_context('fork').Pool(3) as p: cv2.imwrite(f'out/cc_{kind}.png',np.vstack(p.map(job,[(kind,i) for i in fr],1)))
