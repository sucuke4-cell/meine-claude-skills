"""R6: both legs (and both arms) are equal blocks, so the picture cannot tell left from right. Per frame: keep or swap, chosen as the calmest path through the whole film (Viterbi), hips on their own side preferred.
python unswap.py in.npz out.npz"""
import sys; US=sys.argv[:]; sys.argv=['x']; import numpy as np; from scipy.spatial.transform import Rotation as R; from mvclean import *
def poses(Q):
    r=FT['R6'].rig; W,T=world('R6',Q); return np.array(W),np.array(T),r
def swapped(Q,a,b):
    """the same picture with the two limbs exchanged"""
    r=FT['R6'].rig; nr=3+3*len(r.idx); Q2=Q.copy(); A,B=r.idx[a],r.idx[b]; W,T,_=poses(Q); t=r.idx['Torso']
    for x,y in((A,B),(B,A)):
        Q2[:,3+3*x:6+3*x]=Q[:,3+3*y:6+3*y]; Q2[:,nr+3*(x-1):nr+3*x]=0
    W2,T2,_=poses(Q2); 
    for x,y in((A,B),(B,A)):
        assert abs(W2[:,x]-W[:,y]).max()<1e-6; d=np.einsum('nji,nj->ni',W[:,t],T[:,y]-T2[:,x]); Q2[:,nr+3*(x-1):nr+3*x]=d
    W3,T3,_=poses(Q2); e=max(abs(T3[:,A]-T[:,B]).max(),abs(T3[:,B]-T[:,A]).max()); print(a,b,'swap error',e); return Q2
if __name__=='__main__':
    s=dict(np.load(US[1])); Q=s['Q'].copy(); F=s['fr'].astype(int); r=FT['R6'].rig; nr=3+3*len(r.idx); print('parts',list(r.idx),'nr',nr,'len',Q.shape)
    for a,b in(('Left Leg','Right Leg'),):
        Q2=swapped(Q,a,b); X=[Q,Q2]; P=[]
        for q in X:
            W,T,_=poses(q); t=r.idx['Torso']; loc=lambda j:(np.einsum('nji,njk->nik',W[:,t],W[:,j]),np.einsum('nji,nj->ni',W[:,t],T[:,j]-T[:,t])); P.append([loc(r.idx[a]),loc(r.idx[b])])
        def tip(L): return np.concatenate([L[1]+L[0][:,:,1],L[1]-L[0][:,:,1],L[1]+.6*L[0][:,:,2]],1)   # both ends of the block and its front
        D=[np.concatenate([tip(p[0]),tip(p[1])],1) for p in P]; hip=[np.linalg.norm(p[0][1]+p[0][0][:,:,1]-[-.5,-1,0],axis=1)+np.linalg.norm(p[1][1]+p[1][0][:,:,1]-[.5,-1,0],axis=1) for p in P]; own=[.25*np.abs(q[:,nr+3*(r.idx[a]-1):nr+3*r.idx[b]]).sum(1) for q in X]
        V=np.array([hip[0][0],hip[1][0]]); B=[]
        for i in range(1,len(Q)):
            M=np.array([[V[m]+min(6.,np.linalg.norm(D[n][i]-D[m][i-1])**2) for m in(0,1)] for n in(0,1)]); B.append(M.argmin(1)); V=M.min(1)+.06*np.array([hip[0][i],hip[1][i]])
        st=int(V.argmin()); path=[st]
        for x in B[::-1]: st=int(x[st]); path.append(st)
        path=np.array(path[::-1]); ch=np.nonzero(path)[0]; g=np.split(ch,np.nonzero(np.diff(ch)>1)[0]+1) if len(ch) else []; print(a,'swapped frames',len(ch),[(int(F[x[0]]),int(F[x[-1]])) for x in g]); Q[ch]=Q2[ch]
        jump=lambda q,D_:0
        d0=np.linalg.norm(np.diff(D[0],axis=0),axis=1); Dn=np.where(path[:,None]==1,D[1],D[0]); d1=np.linalg.norm(np.diff(Dn,axis=0),axis=1); print('steps over 1.5 studs: %d -> %d'%((d0>1.5).sum(),(d1>1.5).sum()),'left at',[(int(F[j]),round(float(d1[j]),1)) for j in np.nonzero(d1>1.5)[0]][:60])
    s['Q']=Q; np.savez(US[2],**s)
