"""yaw of the small camera from the hills on the horizon (independent of the figure): python hills.py KIND -> fit/hills_KIND.npy [frame] relative yaw step (deg), quality"""
import sys,os; os.environ['OPENBLAS_NUM_THREADS']='1'; import cv2,numpy as np,multiprocessing as mp; cv2.setNumThreads(1)
f=322.; cx=204.35; xs=np.arange(404)
def strip(img): a=cv2.GaussianBlur(img[18+6:18+80,868:1272],(0,0),1.).astype(np.float32); return a
def est(p):
    A,B,g=p; best=None
    w=np.ones((74,404),np.float32); w[:,120:300]=0; w[:,:8]=0; w[:,396:]=0
    def res(d,W=None):
        x=(f*np.tan(np.arctan((xs-cx)/f)+d)+cx).astype(np.float32); mx=np.repeat(x[None],74,0); my=np.repeat(np.arange(74,dtype=np.float32)[:,None],404,1); C=cv2.remap(B,mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT,borderValue=(-999,-999,-999)); ok=(C[...,0]>-1)&(w>0); return (np.minimum(np.abs(C-A).mean(2),40)*ok).sum()/max(1,ok.sum())
    G=np.radians(np.r_[np.arange(-14,14.1,.5)]) if g is None else g+np.radians(np.arange(-3,3.1,.5)); c=[res(d) for d in G]; j=int(np.argmin(c)); d=G[j]; h=np.radians(.25)
    for _ in range(5):
        a,b,e=res(d-h),res(d),res(d+h); q=a-2*b+e; s=0 if q<=1e-6 else .5*h*(a-e)/q; s=np.clip(s,-h,h); d2=d+s
        if res(d2)<=b: d=d2
        h*=.5
    return np.degrees(d),res(d),res(0.)
if __name__=='__main__':
    K=sys.argv[1]; cap=cv2.VideoCapture('ref/moveset.mp4'); 
    def gen():
        P=None
        for i in range(5687):
            ok,fr=cap.read()
            if not ok: break
            s=strip(fr[:720] if K=='R6' else fr[720:])
            if P is not None: yield P,s,None
            P=s
    with mp.get_context('fork').Pool(4) as p: r=np.array(p.map(est,gen(),32))
    np.save(f'fit/hills_{K}.npy',np.vstack([[0,0,0],r])); print(K,len(r),np.percentile(r[:,1],[50,90,99]))
