"""path of the small camera over the film: it always looks at one point above the feet (Ty) from the distance D; only its direction and its height change (shot presets).
python smallpath.py KIND step -> fit/smallpath_KIND.npy [frame, yaw, height, cost]"""
import sys; SP_=sys.argv[:]; sys.argv=['x']; import smallworld as SW; from smallworld import *; import refitall as RA, multiprocessing as mp; cv2.setNumThreads(1)
k=SP_[1]; st=int(SP_[2]); Z=loadz3(k); K=float(np.load(f'fit/path_{k}.npz')['K']); TY,D,FO=3.16,12.5,376.2
def par(y,h): a=np.radians(y); r=np.sqrt(D*D-(h-TY)**2); return np.array([a,np.arctan2(h-TY,r),r*np.sin(a),h,r*np.cos(a),FO])   # camera at +r along its own back axis
def one(o):
    f=lambda y,h:float(np.minimum(np.abs(res(o[1],o[2],par(y,h),*o[3:],K)),3.).mean()); y0=np.degrees(np.load(f'fit/smallw_{k}_keep.npy')[0])+RA.u_(k,o[0])[0]+2.2
    G=[(f(y,h),y,h) for y in y0+np.arange(-9,9.1,1.5) for h in np.arange(1.6,8.1,.4)]+[(f(y,h),y,h) for y in np.arange(0,360,3.) for h in(3.2,4.36,4.84,6.)]; G.sort(); O=[]
    for c,y,h in G[:6]:
        s=1.
        while s>.02:
            T=[(f(y+a*s,h+b*s*.4),y+a*s,h+b*s*.4) for a,b in((1,0),(-1,0),(0,1),(0,-1),(1,1),(-1,-1),(1,-1),(-1,1))]; t=min(T)
            if t[0]<c-1e-5: c,y,h=t
            else: s*=.5
        O.append((c,y%360,h))
    return (o[0],*min(O)[1:],min(O)[0],len(o[1]),y0%360)
if __name__=='__main__':
    print('check sign',par(155.3,4.84)[:5].round(2),np.load(f'fit/smallw_{k}_keep.npy').round(2))
    with mp.Pool(4) as p: R_=p.map(one,data(k,range(0,5687,st),Z),chunksize=4)
    R_=np.array(R_); np.save(f'fit/smallpath_{k}.npy',R_)
    for r in R_[::max(1,len(R_)//110)]: print('%d y %.1f (%.1f) h %.2f c %.2f n%d'%(r[0],r[1],r[5],r[2],r[3],r[4]),end=' | ')
