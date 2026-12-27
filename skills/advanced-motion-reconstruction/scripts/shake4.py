from shake3 import *
def score(P,A,B,v,r_,d):
    n,m,_=P.shape; x=np.r_[0,0,0,v.R.T@np.array([r_,d,0])]; u,w=pr(v,x,P.reshape(-1,3)); b=cv2.remap(B,u.reshape(n,m).astype(np.float32),w.reshape(n,m).astype(np.float32),1,borderMode=cv2.BORDER_REPLICATE); b=b-b.mean(1,keepdims=True); s=b.std(1)+1.; c=(b*A).mean(1)/s; c=np.sort(np.maximum(c,0)**2); return c[-int(n*.5):].mean()
import shake3; shake3.score=score
if __name__=='__main__':
    fr=[154]+list(range(156,169))
    S=np.zeros((244,2,4)); 
    with mp.Pool(4) as p:
        for i,j,*r in p.imap_unordered(job3,[(i,j) for i in fr for j in(0,1)],1):
            S[i,j]=r; np.save('fit/shake3.npy',S); print(i,f'v{j} right {r[0]:+.3f} down {r[1]:+.3f} score {r[2]:.2f} 2nd {r[3]:.2f}',flush=True)
