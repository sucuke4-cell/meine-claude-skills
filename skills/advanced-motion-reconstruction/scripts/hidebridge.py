"""parts nobody can see for a while: calm transition between the two seen ends, only kept where the picture does not object. python hidebridge.py KIND in.npz out.npz '[(lo,hi,["LeftLowerLeg","LeftFoot"]),...]' [allowed extra cost]"""
import sys; BR=sys.argv[:]; sys.argv=['x','R6','R6','x','x']
from pathfix import *; from scipy.spatial.transform import Slerp
if __name__=='__main__':
    import fastch; fastch.install(); k,src,out,what=BR[1:5]; tol=float(BR[5]) if len(BR)>5 else .06; C.Z=Z=loadz(k); H.ZZ={k:Z}; SF.FY0=float(np.load(f'fit/fy0_{k}.npy')); mvcam.worldcam(k,SF.FY0); r=np.load(src); f0=int(r['fr'][0]); Q=r['Q'].copy(); c=r['c'].copy(); S0=MP(k,Z)
    for lo,hi,ps in eval(what):
        N=Q.copy(); fr=list(range(lo+1,hi)); A=[]
        for n in ps:
            b=3+3*S0.rig.idx[n]; sl=Slerp([lo,hi],R.from_rotvec(np.stack([Q[lo-f0,b:b+3],Q[hi-f0,b:b+3]])))
            for i in fr: N[i-f0,b:b+3]=sl([i])[0].as_rotvec()
        for i,im in frames(k,fr): S0.at(im,i,RA.u_(k,i),ground(Z,i),0.); S0.begin(N[i-f0],60); A.append((i,S0.ch(Q[i-f0]),S0.ch(N[i-f0])))
        d=np.array([sum(b)-sum(a) for _,a,b in A]); print(k,lo,hi,ps,'extra cost',d.round(2).tolist(),'mean %.3f'%d.mean(),'->', 'taken' if d.mean()<tol else 'refused')
        if d.mean()<tol:
            Q=N
            for i,_,b in A: c[i-f0]=b
    np.savez(out,fr=r['fr'],Q=Q,c=c)
