"""shaking: third difference of the corner positions (studs) of several pose files. python rough.py KIND a.npz b.npz ..."""
import sys; RO=sys.argv[:]; sys.argv=['x']; from mvloops import *; from mvfull import toworld
k=RO[1]; Z=np.load(f'mv/full_{k}.npz')
for f in RO[2:]:
    a=np.load(f); q=a['Q'].copy(); n=len(q); G=toworld(q,Z['psi'][:n],Z['pos'][:n],-1); W,T=world(k,G); W=np.array(W); T=np.array(T); s=T[:,:,None]+.7*np.swapaxes(W,2,3); J=np.linalg.norm(np.diff(s,3,axis=0),axis=-1).max((1,2)); print(f,'third difference median %.3f p90 %.3f p99 %.3f'%tuple(np.percentile(J,[50,90,99])))
