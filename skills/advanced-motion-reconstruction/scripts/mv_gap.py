"""bridge pass: short stretches where the track loses a hidden limb are started again from the interpolation between the good frames on both sides and refined on the picture, staying close to that path.
python mv_gap.py KIND a b -> mv/KIND_q_a_b.npy"""
from solver import *; from mvplot import load,climbing; from mvclean import feats
from scipy.spatial.transform import Slerp
def mix(S,a,b,u):
    q=a+(b-a)*u; n=S.rig.n
    for j in range(n): R_=R.from_rotvec([a[3+3*j:6+3*j],b[3+3*j:6+3*j]]); q[3+3*j:6+3*j]=Slerp([0,1],R_)([u]).as_rotvec()[0]
    return q
def run(kind,a,b,pad=0,maxgap=16):
    D=load(kind); cm=climbing(kind,a); fr=[i for i in range(a,b+1) if i in D and climbing(kind,i)==cm]; tag='c' if cm else 'q'; X={i:D[i].copy() for i in fr}; S=Solver(kind)
    if cm: CLIMB[0]=True; IYAW[0]=np.radians(76); S.offp=np.array([.7,.45,.1]) if kind=='R6' else np.array([.9,.95,.05]); S.offw=8.
    cap=cv2.VideoCapture('ref/moveset.mp4'); t=time.time()
    F=dict(zip(fr,feats(kind,np.array([X[i][1:-4] for i in fr])))); c=np.array([X[i][-1] for i in fr]); st=np.array([max([np.linalg.norm(F[i]-F[j]) for j in(i-1,i+1) if j in F] or [0]) for i in fr]); N=len(fr)
    loc=np.array([np.percentile(c[max(0,i-25):i+26],25) for i in range(N)]); ms=np.array([np.median(st[max(0,i-20):i+21]) for i in range(N)]); bad=(c>1.25*loc)|(st>np.maximum(.55,2.*ms)); s0=st.copy(); W=[];i=0
    while i<N:
        if bad[i]:
            k=i
            while k+1<N and (bad[k+1] or (k+2<N and bad[k+2])): k+=1
            i_=i; i,k0=max(1,i-pad),k; k=min(N-2,k+pad)
            if k-i<maxgap and (not W or i>W[-1][1]+1): W.append((i,k))
            k=k0
            i=k+1
        else: i+=1
    print(kind,a,b,'gaps',len(W),'frames',sum(k-i+1 for i,k in W),flush=True); nc=0
    for n_,(i,k) in enumerate(W):
        A,B=X[fr[i-1]],X[fr[k+1]]; cap.set(1,fr[i]); prev=A[1:-4]; al=1.25*np.linalg.norm(feats(kind,A[None,1:-4])[0]-feats(kind,B[None,1:-4])[0])/(k-i+2)+.08
        path=[]
        for m in range(i,k+1):
            S.setframe(half(cap.read()[1],kind)); u=(m-i+1)/(k-i+2); q0=mix(S,A[1:-4],B[1:-4],u); o=A[-4:-1]+(B[-4:-1]-A[-4:-1])*u; best=None; old=X[fr[m]]
            for x,w in((q0,4.),(q0,.6),(mix(S,prev,B[1:-4],1/(k+2-m)),4.)):
                S.off=o.copy(); n,cc=S.fit([S.rescale(x.copy())],wt=w,levels=((.25,1.6,4),(.5,.9,4))); d=np.linalg.norm(feats(kind,n[None])[0]-feats(kind,prev[None])[0]); sc=cc+45*max(0,d-al)
                if best is None or sc<best[0]: best=(sc,n,S.off.copy(),cc)
            d=np.linalg.norm(feats(kind,old[None,1:-4])[0]-feats(kind,prev[None])[0]); so=old[-1]+45*max(0,d-al)
            if best[0]<so: X[fr[m]]=np.r_[fr[m],best[1],best[2],best[3]]; nc+=1
            prev=X[fr[m]][1:-4]
        if n_%10==9: print(kind,fr[k],n_+1,'changed',nc,round(time.time()-t),flush=True); np.save(f'mv/{kind}_{tag}_{a}_{b}.npy',np.array([X[j] for j in fr]))
    f=feats(kind,np.array([X[i][1:-4] for i in fr])); s1=np.linalg.norm(np.diff(f,axis=0),axis=1); f0=feats(kind,np.array([D[i][1:-4] for i in fr])); s0=np.linalg.norm(np.diff(f0,axis=0),axis=1)
    np.save(f'mv/{kind}_{tag}_{a}_{b}.npy',np.array([X[j] for j in fr])); print('done',kind,a,b,'changed',nc,'cost p90',np.percentile(c,90).round(),'->',np.percentile([X[j][-1] for j in fr],90).round(),'step p99',np.percentile(s0,99).round(2),'->',np.percentile(s1,99).round(2),'jumps>.8',(s0>.8).sum(),'->',(s1>.8).sum(),flush=True)
if __name__=='__main__': [run(sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),pad=p) for p in(0,2)]
