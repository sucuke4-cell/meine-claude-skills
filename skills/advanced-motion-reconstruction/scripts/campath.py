"""yaw path of the small camera: constant 0, climb -79, tunnel +22, swings measured (every 2nd frame: scan with pose refit, then smooth). -> fit/campath.npy [2,5687] yaw offsets to smallcam"""
import sys; AA=sys.argv; import refit; from refit import *; sys.argv=AA; from scipy.ndimage import median_filter,gaussian_filter1d
SW=[(3196,3262),(3478,3560),(3686,3784),(4502,4566)]
def jb(a):
    k,i,img,y0=a; S=MV(k,ZZ[k]); q0=ZZ[k]['Gw'][int(i-ZZ[k]['fr'][0])]; o=[]
    for y in y0+np.arange(-15,16,5.): S.at(img,i,BASE+[y,0,0,0]); o.append(solve(S,q0,0)[0])
    return k,i,y0,np.array(o)
if __name__=='__main__':
    ZZ={k:loadz(k) for k in('R6','R15')}; P=np.zeros((2,5687)); FR=[i for a,b in SW for i in range(a,b,2)]; J=[]
    for m,k in enumerate(ZZ):
        O=np.load(f'fit/scam_{k}.npy')[:,0]; O[~np.isfinite(O)]=np.nan; x=np.arange(0,5684,4); y=O[x]-BASE[0]; y[(x>3246)&(x<3484)]=22; g=np.isfinite(y); y=np.interp(np.arange(5687),x[g],median_filter(y[g],5)); P[m]=y
        J+=[(k,i,im,P[m,i]) for i,im in frames(k,FR)]
    R_={'R6':{},'R15':{}}
    with mp.get_context('fork').Pool(4) as p:
        for k,i,y0,o in p.imap_unordered(jb,J,1): R_[k][i]=(y0,o); 
    pickle_=R_; np.save('fit/campath_raw.npy',np.array([R_],object),allow_pickle=True)
    for m,k in enumerate(R_):
        F=np.zeros(5687); F[3250:3484]=22; F[3550:3692]=-79; F[3776:4506]=-79
        for a,b in SW:
            f=np.arange(a,b,2); G=np.arange(-95,45,1.); C=np.stack([np.interp(G,R_[k][i][0]+np.arange(-15,16,5.),R_[k][i][1],left=R_[k][i][1][0]+.05,right=R_[k][i][1][-1]+.05)+np.maximum(0,abs(G-R_[k][i][0])-15)*.05 for i in f]); C=np.minimum(C,C.min(1,keepdims=True)+1.2)
            ends=(0 if a==3196 else 22 if a==3478 else -79, 22 if b==3262 else -79 if b in(3560,3784) else 0); C[0]=abs(G-ends[0]); C[-1]=abs(G-ends[1])   # smoothest cheapest path (dynamic programming on yaw)
            D=C[0].copy(); T=[]; W=.012*(G[:,None]-G[None])**2/4
            for t in range(1,len(f)): M=D[None]+W; j=M.argmin(1); T.append(j); D=M[np.arange(len(G)),j]+C[t]
            j=int(D.argmin()); pth=[j]
            for t in T[::-1]: j=t[j]; pth.append(j)
            y=gaussian_filter1d(G[pth[::-1]],1.5,mode='nearest'); F[a:b]=np.interp(np.arange(a,b),f,y); print(k,a,b,[(int(i),int(v)) for i,v in zip(f[::3],y[::3])],flush=True)
        P[m]=F
    np.save('fit/campath.npy',P)
