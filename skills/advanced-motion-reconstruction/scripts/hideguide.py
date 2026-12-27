"""hidden limb with two answers the picture cannot tell apart: search close to a natural guide (key angles of thigh / knee / foot), picture still counts. Mark such places as estimated.
python hideguide.py KIND in.npz out.npz lo hi LeftUpperLeg '{frame:[9 degrees],...}' [weight per degree]"""
import sys; GD=sys.argv[:]; sys.argv=['x','R6','R6','x','x']
from pathfix import *; from scipy.spatial.transform import Slerp
def jobg(a):
    i,im,q,g0,sl,w=a; S=MP(k,C.Z); S.at(im,i,RA.u_(k,i),ground(C.Z,i),0.); S.useS=S.useS and ground(C.Z,i); rg=np.random.default_rng(i); g=q.copy(); g[sl]=g0; S.begin(g,60); n=len(sl)//3; W=(1,1,.4)
    pen=lambda x:w*sum(W[j]*np.degrees((R.from_rotvec(g0[3*j:3*j+3]).inv()*R.from_rotvec(x[sl[3*j:3*j+3]])).magnitude()) for j in range(n)); B=[(val(S,g,g)+pen(g),g)]
    for t in range(700):
        x=B[rg.integers(min(4,len(B)))][1].copy(); z=rg.choice([.04,.12,.3])
        for j in range(n): b=sl[3*j:3*j+3]; x[b]=(R.from_rotvec(x[b])*R.from_rotvec(rg.normal(0,1,3)*np.array([.6,.3,.3])*z)).as_rotvec()
        B.append((val(S,x,x)+pen(x),x)); B=sorted(B,key=lambda t:t[0])[:8]
    x=B[0][1]; return i,x,S.ch(x),val(S,q,q),val(S,x,x)
if __name__=='__main__':
    import fastch; fastch.install(); k,src,out,lo,hi,l,keys=GD[1:8]; lo,hi=int(lo),int(hi); w=float(GD[8]) if len(GD)>8 else .004; C.Z=Z=loadz(k); H.ZZ={k:Z}; SF.FY0=float(np.load(f'fit/fy0_{k}.npy')); mvcam.worldcam(k,SF.FY0); r=np.load(src); f0=int(r['fr'][0]); Q=r['Q'].copy(); c=r['c'].copy(); S0=MP(k,Z); names=next(x for x in LIMB[k] if x[0]==l); sl=slots(S0,k,names); K=eval(keys); K={int(a):np.radians(b) for a,b in K.items()}; K.setdefault(lo,Q[lo-f0,sl]); K.setdefault(hi,Q[hi-f0,sl]); ks=sorted(K); G=lambda i:np.concatenate([Slerp(ks,R.from_rotvec(np.stack([K[a][3*j:3*j+3] for a in ks])))([i])[0].as_rotvec() for j in range(len(sl)//3)])
    with mp.get_context('fork').Pool(4) as p: O=p.map(jobg,[(i,im,Q[i-f0],G(i),sl,w) for i,im in frames(k,range(lo+1,hi))],chunksize=1)
    for i,x,ch,a,b in O: Q[i-f0]=x; c[i-f0]=ch
    print('picture cost before %.3f, now %.3f'%tuple(np.mean([o[3:] for o in O],0))); print([(o[0],np.degrees(o[1][sl[[0,3]]]).round().astype(int).tolist(),round(o[4]-o[3],2)) for o in O]); np.savez(out,fr=r['fr'],Q=Q,c=c)
