"""third refinement: both recordings stutter independently. Alternate: time of every frame of every view against the smooth motion -> poses with these times -> smooth motion"""
from edgetime import *
DS=np.arange(-1.5,1.51,.125)
def tjob(a):
    i,X,cam=a; imgs=[prep(cv2.imread(f'frames/k/{i+244*j:04d}.png')) for j in(0,1)]; o=[]
    for j in(0,1):
        c=np.array([cost_(at(X,i+d),imgs,cam,j) for d in DS]); c=c+.04*DS**2; k=int(c.argmin()); d=DS[k]
        if 0<k<len(DS)-1:
            den=c[k-1]-2*c[k]+c[k+1]; d+=.125*.5*(c[k-1]-c[k+1])/den if den>1e-9 else 0
        o.append((d,c[len(DS)//2]-c[k],c[k]))
    return i,np.array(o)
def cost_(q,imgs,cam,j):
    e,s=residuals(q,imgs,cam,11,(j,))[0]; a=np.nan_to_num(np.abs(s)/2,nan=5.5); return float(np.minimum(a,5.5).mean())
def times(X,C,n=4):
    D=np.zeros((244,2)); g=np.zeros((244,2))
    with mp.Pool(n) as p:
        for i,o in p.imap_unordered(tjob,[(i,X,C[i]) for i in range(244)],2): D[i]=o[:,0]; g[i]=o[:,1]
    D[g<.01]=0; return D,g
def solveF(a):   # fixed times
    i,X,cam,free,dl=a; imgs=[prep(cv2.imread(f'frames/k/{i+244*j:04d}.png')) for j in(0,1)]; q,c,d=solveT(i,X,X[i],imgs,cam,dl,free,it=((10,4),(6,5),(5,5)),wd=60.,ws=0.); A=np.zeros((48,48))
    for j in(0,1): A+=info(F.retract(q,rel(X,i,d[j])),imgs,c,(j,))[0]
    return i,q,c,d,A,scoreT(i,X,q,imgs,c,d),scoreT(i,X,X[i],imgs,cam,dl)
if __name__=='__main__':
    from edgesmooth import jitter
    C0,fr=cams(); z=np.load('fit/E3.npz'); X=smooth(z['Q'],z['A'],scale=.01,lam_r=300,lam_p=2000,cr=np.radians(8),cp=.1); X[0]=X[1]
    for n,sc in((4,.02),(5,.03)):
        D,g=times(X,C0); print('stutter: v0 sd',D[1:200,0].std().round(2),'v1 sd',D[1:200,1].std().round(2),flush=True)
        Q=X.copy();C=C0.copy();A=np.zeros((244,48,48));B=np.zeros((244,12)); T=D.copy()
        with mp.Pool(4) as p:
            for i,q,c,d,a,s,s0 in p.imap_unordered(solveF,[(i,X,C0[i],fr[i].any(),D[i]) for i in range(244)],1): Q[i]=q;C[i]=c;T[i]=d;A[i]=a;B[i]=[*s,*s0]
        X0=X; X=smooth(Q,A,scale=sc,lam_r=300,lam_p=2000,cr=np.radians(6),cp=.08); np.savez(f'fit/E{n}.npz',Q=Q,C=C,D=T,A=A,B=B,X=X,X0=X0)
        f=lambda Q:np.degrees(np.percentile(np.linalg.norm(jitter(Q[:200,3:]),axis=2),[50,80],axis=0)).mean(1).round(1)
        print(f'E{n} px med',np.median(B[:,[0,3]]).round(3),'p90',np.median(B[:,[1,4]]).round(2),'| smooth motion before this pass px',np.median(B[:,[6,9]]).round(3),'jitter raw',f(Q),'smooth',f(X),flush=True)
