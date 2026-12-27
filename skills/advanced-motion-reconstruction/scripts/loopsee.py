"""a loop laid over the film frame by frame: cost per frame and which part is off. python loopsee.py KIND NAME"""
import sys; LS=sys.argv[:]; sys.argv=['x']; from loopcost import *
k,nm=LS[1:3]; g=nm.split('_')[0]; c=next(c for c in pickle.load(open(f'mv/loops_{k}_{g}.pkl','rb')) if c['name']==nm)
S,Z,G,F,IM=ctx(k); f0=int(Z['fr'][0]); a,b=c['src']; T=c['rep'].get('period',len(c['Q'])); Q=c['Q']; N=len(Q); I=np.arange(a,b+1); fl=feats(k,Q); ph=lambda s:np.round(((I-a)*N/T+s))%N
e=[np.median(np.linalg.norm(fl[ph(s).astype(int)]-F[I-f0],axis=1)) for s in range(N)]; s=int(np.argmin(e)); P=Q[ph(s).astype(int)].copy(); P[:,:3]+=np.median(G[I-f0,:3]-P[:,:3],0); R1=toworld(P,Z['psi'][I-f0],Z['pos'][I-f0]); R0=toworld(G[I-f0],Z['psi'][I-f0],Z['pos'][I-f0]); r=FT[k].rig
for i,im in frames(k,[int(i) for i in I[::2]]):
    j=i-a; S.at(im,i,RA.u_(k,i)); d=[round(float(np.degrees((R.from_rotvec(P[j,3+3*x:6+3*x]).inv()*R.from_rotvec(G[i-f0,3+3*x:6+3*x])).magnitude()))) for x in range(r.n)]; print(i,'phase',int(ph(s)[j]),'loop %.2f take %.2f'%(sum(S.ch(R1[j])),sum(S.ch(R0[j]))),dict(zip([n[:9] for n in r.names],d)))
