"""time error per frame: which of OUR frames looks most like original frame f (both views)? colour chamfer against our frames f-2..f+2. lagscan.py dir [out.npy]"""
import cv2,numpy as np,sys; from cls2 import classify2; from multiprocessing import Pool
d=sys.argv[1]; CLS=(1,3,4,5,2)
def dt(m): return np.minimum(cv2.distanceTransform((~m).astype(np.uint8),cv2.DIST_L2,3),25)
def lab(a): return classify2(cv2.GaussianBlur(cv2.resize(a,None,fx=.6,fy=.6,interpolation=cv2.INTER_AREA),(3,3),0))
def job(v):
    A=[];B=[]
    for f in range(216):
        a=cv2.imread(f'{d}/{f+244*v:04d}.jpg'); w=a.shape[1]//2; A.append(lab(a[45:630,:w])); B.append(lab(a[45:630,w:]))
    DB=[[dt(b==c) if (b==c).sum()>30 else np.full(b.shape,25.,np.float32) for c in CLS] for b in B]; N=[cv2.dilate(np.isin(b,(1,2,3,4,5)).astype(np.uint8),np.ones((21,21),np.uint8))>0 for b in B]; O=np.full((216,5),np.nan)
    for f in range(216):
        cl=CLS if f<145 else CLS[:4]; near=np.maximum.reduce([N[g] for g in range(max(0,f-2),min(216,f+3))]); a=np.where(near,A[f],0); DA=[dt(a==c) if (a==c).sum()>30 else np.full(a.shape,25.,np.float32) for c in CLS]
        for k in range(5):
            g=f+k-2
            if not 0<=g<216: continue
            s=0;n=1
            for j,c in enumerate(cl): m=a==c; s+=DB[g][j][m].sum(); n+=m.sum(); m=B[g]==c; s+=DA[j][m].sum(); n+=m.sum()
            O[f,k]=s/n
    return O
if __name__=='__main__':
    with Pool(2) as p: R=np.array(p.map(job,(0,1)))
    np.save(sys.argv[2] if len(sys.argv)>2 else 'out/lag.npy',R)
    for v in(0,1):
        O=R[v]; L=np.zeros(216); sure=np.zeros(216,bool)
        for f in range(2,214):
            j=int(np.nanargmin(O[f])); L[f]=j-2
            if 0<j<4: a,b,c=O[f,j-1:j+2]; L[f]+=.5*(a-c)/(a-2*b+c+1e-9)
            sure[f]=np.nanmax(O[f])-np.nanmin(O[f])>.8
        x=L[sure]; print(('side','behind')[v],'fast frames',sure.sum(),'|lag| median %.2f p90 %.2f'%(np.median(abs(x)),np.percentile(abs(x),90)),'mean %.2f'%x.mean(),'>0.7:',[(f,round(float(L[f]),1),round(float(O[f,2]),1),round(float(np.nanmin(O[f])),1)) for f in np.nonzero(sure&(abs(L)>.7))[0]])
