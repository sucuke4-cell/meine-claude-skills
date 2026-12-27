"""second pass over a finished track: where limbs jump or the cost peaks, follow the pose from the left and from the right, then pick the cheapest smooth path (dynamic programming).
python mv_heal.py KIND a b  -> mv/KIND_h_a_b.npy"""
from solver import *; from mvplot import load; from mvclean import feats
def flag(kind,X):
    f=feats(kind,X[:,1:-4]); st=np.linalg.norm(np.diff(f,axis=0),axis=1); c=X[:,-1]; N=len(X); med=np.array([np.median(st[max(0,i-15):i+16]) for i in range(N-1)]); cm=np.array([np.median(c[max(0,i-20):i+21]) for i in range(N)])
    bad=np.zeros(N,bool); j=np.nonzero(st>np.maximum(.62,2.4*med))[0]; bad[j]=bad[j+1]=True; bad|=c>1.4*cm; g=np.convolve(bad,np.ones(7),'same')>0; out=[];i=0
    while i<N:
        if g[i]:
            k=i
            while k+1<N and g[k+1:k+5].any(): k+=1
            out.append((max(0,i-1),min(N-1,k+1))); i=k+1
        else: i+=1
    return out,st
def heal(kind,a,b,maxlen=130):
    D=load(kind,'gabcdefijklm'); fr=[i for i in range(a,b+1) if i in D]; X=np.array([D[i] for i in fr]); W,st=flag(kind,X); S=Solver(kind); cap=cv2.VideoCapture('ref/moveset.mp4'); t0=time.time(); print(kind,a,b,'windows',[(fr[x],fr[y]) for x,y in W],flush=True)
    for x,y in W:
        parts=[(x,y)] if y-x<=maxlen else [(k,min(y,k+maxlen)) for k in range(x,y,maxlen)]
        for x,y in parts:
            cap.set(1,fr[x]); im=[half(cap.read()[1],kind) for _ in range(x,y+1)]; C=[[X[i]] for i in range(x,y+1)]
            for order in(range(1,y-x+1),range(y-x-1,-1,-1)):
                order=list(order); q=X[x if order and order[0]==1 else y].copy(); S.off=q[-4:-1].copy(); p=q[1:-4]; pv=None
                for i in order:
                    S.setframe(im[i]); cand=[p]+([S.retract(p,.8*S.diff(p,pv))] if pv is not None else []); cand+=[S.rescale(cand[-1].copy())]; n,c=S.fit(cand,levels=((.25,1.6,4),(.5,.9,4))); pv,p=p,n; C[i].append(np.r_[fr[x+i],n,S.off,c])
            # best path
            N=len(C); Fe=[feats(kind,np.array(z)[:,1:-4]) for z in C]; co=[np.array([z[-1] for z in c]) for c in C]; J=[co[0]]; B=[]
            for i in range(1,N):
                d=np.linalg.norm(Fe[i][:,None]-Fe[i-1][None],axis=2); m=J[-1][None]+22*np.maximum(d-.3,0)**1.0*1.; k=m.argmin(1); B.append(k); J.append(co[i]+m[np.arange(len(k)),k])
            k=int(J[-1].argmin()); path=[k]
            for z in B[::-1]: k=int(z[k]); path.append(k)
            for i,k in enumerate(path[::-1]): X[x+i]=C[i][k]
            print(kind,fr[x],fr[y],'path',''.join(map(str,path[::-1])),round(time.time()-t0),flush=True)
    s2=flag(kind,X); np.save(f'mv/{kind}_h_{a}_{b}.npy',X); print(kind,a,b,'left',[(fr[x],fr[y]) for x,y in s2[0]],'max step',st.max().round(2),s2[1].max().round(2),flush=True)
if __name__=='__main__': heal(sys.argv[1],int(sys.argv[2]),int(sys.argv[3]))
