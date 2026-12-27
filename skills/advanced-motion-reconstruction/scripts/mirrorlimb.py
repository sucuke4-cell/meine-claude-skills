"""R6: a limb hidden behind the body for a while, but the other side shows the same movement half a round earlier or later. That one is mirrored, used as guide, and the picture still counts.
python mirrorlimb.py in.npz out.npz 'Left Leg' '[(lo,hi),...]' [weight]   lo, hi = last / next good frame. Mark these frames as estimated."""
import sys; ML=sys.argv[:]; sys.argv=['x','R6','R6','x','x']
from pathfix import *; from scipy.spatial.transform import Slerp
k='R6'; SG=np.array([1,-1,-1,-1,1,1.])
def jobm(a):
    i,im,q,G,sl,w=a; S=MP(k,C.Z); S.at(im,i,RA.u_(k,i),ground(C.Z,i),0.); rg=np.random.default_rng(i); out=[]; g=q.copy(); g[sl]=G; S.begin(g,60)
    pen=lambda x:w*(np.degrees((R.from_rotvec(G[:3]).inv()*R.from_rotvec(x[sl[:3]])).magnitude())+35*np.linalg.norm(x[sl[3:]]-G[3:])); B=[(val(S,g,g)+pen(g),g)]
    for t in range(800):
        x=B[rg.integers(min(4,len(B)))][1].copy(); z=rg.choice([.05,.15,.4]); x[sl[:3]]=(R.from_rotvec(x[sl[:3]])*R.from_rotvec(rg.normal(0,1,3)*z)).as_rotvec(); x[sl[3:]]+=rg.normal(0,1,3)*z*.6; B.append((val(S,x,x)+pen(x),x)); B=sorted(B,key=lambda t:t[0])[:8]
    x=B[0][1]; return i,x,S.ch(x),val(S,q,q),val(S,x,x)
if __name__=='__main__':
    import fastch; fastch.install(); src,out,l,sp=ML[1:5]; w=float(ML[5]) if len(ML)>5 else .004; C.Z=Z=loadz(k); H.ZZ={k:Z}; SF.FY0=float(np.load(f'fit/fy0_{k}.npy')); mvcam.worldcam(k,SF.FY0); r=np.load(src); f0=int(r['fr'][0]); Q=r['Q'].copy(); c=r['c'].copy(); S0=MP(k,Z); o={'Left':'Right','Right':'Left'}[l.split()[0]]+' '+l.split()[1]; sl=np.asarray(slots(S0,k,[l])); so=np.asarray(slots(S0,k,[o])); assert len(sl)==6,sl
    D=lambda a,b:np.degrees((R.from_rotvec(a[:3]).inv()*R.from_rotvec(b[:3])).magnitude())+35*np.linalg.norm(a[3:]-b[3:])
    for lo,hi in eval(sp):
        al=[i for i in[*range(lo-9,lo+1),*range(hi,hi+10)]]; best=min((np.mean([D(Q[i-f0,sl],Q[i-f0+h,so]*SG) for i in al]),h) for h in[*range(-44,-25),*range(26,45)]); h=best[1]; g=np.array([Q[i-f0+h,so]*SG for i in range(lo,hi+1)])
        # the ends run softly into what is seen
        n=hi-lo; G=[]
        ea=R.from_rotvec(Q[lo-f0,sl][:3])*R.from_rotvec(g[0][:3]).inv(); eb=R.from_rotvec(Q[hi-f0,sl][:3])*R.from_rotvec(g[-1][:3]).inv()
        for t in range(n+1):
            a=max(0,1-t/5); b=max(0,1-(n-t)/5); G.append(np.r_[(R.from_rotvec(ea.as_rotvec()*a)*R.from_rotvec(eb.as_rotvec()*b)*R.from_rotvec(g[t][:3])).as_rotvec(),g[t][3:]+(Q[lo-f0,sl][3:]-g[0][3:])*a+(Q[hi-f0,sl][3:]-g[-1][3:])*b])
        with mp.get_context('fork').Pool(4) as p: O=p.map(jobm,[(i,im,Q[i-f0],G[i-lo],sl,w) for i,im in frames(k,range(lo+1,hi))],chunksize=1)
        for i,x,ch,_,_ in O: Q[i-f0]=x; c[i-f0]=ch
        st=[int(D(Q[i-f0,sl],Q[i+1-f0,sl])) for i in range(lo,hi)]; print(l,lo,hi,'shift %d fits the seen ends to %.0f'%(h,best[0]),'picture before %.3f now %.3f'%tuple(np.mean([o_[3:] for o_ in O],0)),'steps',st,flush=True)
    np.savez(out,fr=r['fr'],Q=Q,c=c)
