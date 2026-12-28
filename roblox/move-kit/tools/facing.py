"""Is a shape inside out? Looks at every shape from 24 sides: the first surface a ray meets must face the eye (Roblox draws one side only).
python tools/facing.py"""
import json, os
import numpy as np
d = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../out/shapes.json')))
def one(name,views=24):
    s=d[name]; w=np.array(s['p']).reshape(-1,3); f=np.array(s['i']).reshape(-1,3); T=w[f]; e1=T[:,1]-T[:,0]; e2=T[:,2]-T[:,0]; N=np.cross(e1,e2)
    lo,hi=w.min(0),w.max(0); mid=(lo+hi)/2; R=np.linalg.norm(hi-lo); r=np.random.default_rng(1); bad=tot=0; dirs={}
    for v in range(views):
        a=v/views*2*np.pi; el=[.15,.5,-.1][v%3]; o=mid+R*3*np.array([np.sin(a)*np.cos(el),np.sin(el),np.cos(a)*np.cos(el)]); b=0;n=0
        for _ in range(25):
            t0=w[r.integers(len(w))]+r.normal(size=3)*R*.01; D=t0-o; h=np.cross(D,e2); A=(e1*h).sum(1); A=np.where(abs(A)<1e-12,1e-12,A); s_=o-T[:,0]; u=(s_*h).sum(1)/A; q=np.cross(s_,e1); vv=(q@D)/A; t=(e2*q).sum(1)/A
            ok=np.where((u>=0)&(vv>=0)&(u+vv<=1)&(t>0))[0]
            if len(ok): k=ok[np.argmin(t[ok])]; tie=ok[abs(t[ok]-t[k])<1e-6]; n+=1; b+=not (N[tie]@D<0).any()
        bad+=b; tot+=n
        if v%6==0: dirs[int(np.degrees(a))]=round(b/max(n,1),2)
    return bad/max(tot,1),dirs
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(3) as ex:
        bad = [f"{n} {b:.0%} wrong way round" for n, (b, dd) in zip(d, ex.map(one, d)) if b > .25 and not n.endswith("_rim")]  # rims are hulls that are turned inside out on purpose
    print(f"{len(d) - len(bad)} of {len(d)} shapes face outwards", *bad, sep="\n  "); raise SystemExit(1 if bad else 0)
