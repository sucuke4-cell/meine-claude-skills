"""whole moveset: smooth track + floor level + travel speed. python mvworld.py KIND a b out.npz"""
from mvclean import *; from scipy.ndimage import minimum_filter1d, gaussian_filter1d
from inset import mainview
CAM=mainview().C; GROUND=('Idle','Turn','Walk','Run','Sprint','Stop','Crouch','Dash','Land')
def label(kind,f):
    for t in TL[kind]:
        if t[0]<=f<=t[1]: return t[2],t[3]
    return '',''
FEET={'R6':('Left Leg','Right Leg'),'R15':('LeftFoot','RightFoot')}
def soles(kind,W,T):
    """(f,2,3) centre of the lowest corner(s) region of each foot + lowest height"""
    r=FT[kind].rig; o=[];lo=[]
    for nm in FEET[kind]: k=r.idx[nm]; o.append(T[:,k]-W[:,k,:,1]*r.size[k,1]/2); lo.append(((rd.C.reshape(-1,3)*r.size[k])@W[:,k].transpose(0,2,1)+T[:,k][:,None])[...,1].min(1))
    return np.stack(o,1),np.stack(lo,1)
def ground(kind,fr,S,y0,it=2):
    """move the root along the camera ray (nothing changes in the picture) until the feet meet the floor"""
    S=S.copy(); g=np.array([label(kind,f)[0] in GROUND for f in fr])
    for _ in range(it):
        W,T=world(kind,S); lo=soles(kind,W,T)[1].min(1); m=minimum_filter1d(lo,9)-y0; m=np.where(g,m,np.nan); i=np.arange(len(m)); ok=~np.isnan(m)
        if ok.sum()<2: return S
        m=gaussian_filter1d(np.interp(i,i[ok],m[ok]),4); ray=S[:,:3]-CAM; ray=ray/ray[:,1:2]; S[:,:3]-=ray*m[:,None]
    return S
def speed(kind,fr,S,y0):
    W,T=world(kind,S); P,lo=soles(kind,W,T); V=np.gradient(P,axis=0)*60; out={}
    for a,b,nm,k in TL[kind]:
        if nm not in('Walk','Run','Sprint','Crouch') or a<fr[0] or b>fr[-1]: continue
        d=keydir(k); i=np.arange(a-fr[0]+6,b-fr[0]-3)
        if not d.any(): continue
        s=lo[i].argmin(1); v=V[i,s][:,[0,2]]; ok=lo[i].min(1)<y0+.18; v=-v[ok]; out[(nm,k,a)]=(np.median(v@d) if len(v) else np.nan,np.median(v@[d[1],-d[0]]) if len(v) else np.nan,len(v))
    return out
def build(kind,a,b):
    fr,Q,c=track(kind,a,b); n=FT[kind].rig.n; S=smooth_track(fr,Q,c,n); return fr,S,c
if __name__=='__main__':
    kind,a,b,out=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]; fr,S,c=build(kind,a,b); W,T=world(kind,S); lo=soles(kind,W,T)[1].min(1); y0=float(np.median(minimum_filter1d(lo,9))); print('floor',y0,'spread',np.percentile(lo,[5,95])); G=ground(kind,fr,S,y0); np.savez(out,fr=fr,S=S,G=G,c=c,y0=y0)
    for k,v in speed(kind,fr,G,y0).items(): print(k,[round(float(x),2) for x in v])
    print('max move by grounding',abs(G[:,:3]-S[:,:3]).max(0).round(2))
