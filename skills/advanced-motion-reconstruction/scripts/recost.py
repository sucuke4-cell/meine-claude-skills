"""picture cost of finished poses again (after the colour reading has changed). python recost.py KIND in.npz out.npz -> same poses, new c, old cost in c_old"""
import sys; RC=sys.argv[:]; sys.argv=['x','R6','R6','x','x']
from pathfix import *
if __name__=='__main__':
    import fastch; fastch.install(); k,src,out=RC[1:4]; C.Z=Z=loadz(k); H.ZZ={k:Z}; SF.FY0=float(np.load(f'fit/fy0_{k}.npy')); mvcam.worldcam(k,SF.FY0); r=np.load(src); F=r['fr'].astype(int); Q=r['Q']; c=np.zeros((len(F),2)); t=time.time()
    with mp.get_context('fork').Pool(4) as p:
        for n,(i,x) in enumerate(p.imap_unordered(jobc,((k,i,im,Q[i-F[0]]) for i,im in frames(k,list(F))),chunksize=4)): c[i-F[0]]=x
    d=c.sum(1)-r['c'].sum(1); np.savez(out,fr=r['fr'],Q=Q,c=c,c_old=r['c']); print(k,'median %.3f -> %.3f'%(np.median(r['c'].sum(1)),np.median(c.sum(1))),'worse by >.05: %d >.15: %d >.4: %d | better by >.05: %d'%tuple([(d>v).sum() for v in(.05,.15,.4)]+[(d<-.05).sum()]),round((time.time()-t)/60,1),'min')
