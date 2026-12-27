"""how far is every video frame of each view in front of / behind the common clock? cost of the interpolated motion at i+d against the picture"""
from edgeall import *
def at(X,t):
    t=float(np.clip(t,0,len(X)-1)); a=min(int(t),len(X)-2); f=t-a; o=X[a].copy(); o[:3]=X[a,:3]*(1-f)+X[a+1,:3]*f
    A,B=[R.from_rotvec(X[k,3:].reshape(-1,3)) for k in(a,a+1)]; o[3:]=(A*R.from_rotvec((A.inv()*B).as_rotvec()*f)).as_rotvec().ravel(); return o
def cost(q,imgs,cam,j,R_=9):
    e,s=residuals(q,imgs,cam,R_,(j,))[0]; a=np.minimum(np.nan_to_num(np.abs(s)/2,nan=4.5),4.5); w=np.ones(len(a)); return float((a*w).mean()),len(a)
DS=np.arange(-1.5,1.51,.25)
def job(a):
    i,X,cam=a; imgs=[prep(cv2.imread(f'frames/k/{i+244*j:04d}.png')) for j in(0,1)]; return i,np.array([[cost(at(X,i+d),imgs,cam,j)[0] for d in DS] for j in(0,1)])
if __name__=='__main__':
    X=np.load(sys.argv[1]); C=np.load(sys.argv[2])['C']; out=np.zeros((244,2,len(DS)))
    with mp.Pool(4) as p:
        for i,c in p.imap_unordered(job,[(i,X,C[i]) for i in range(244)],2): out[i]=c
    np.save(sys.argv[3],out)
    for i in range(0,216): 
        b=[DS[out[i,j].argmin()] for j in(0,1)]; g=[out[i,j].max()-out[i,j].min() for j in(0,1)]; print(i,'v0 %+.2f (%.2f) v1 %+.2f (%.2f)'%(b[0],g[0],b[1],g[1]),end=' | ' if i%4<3 else '\n')
