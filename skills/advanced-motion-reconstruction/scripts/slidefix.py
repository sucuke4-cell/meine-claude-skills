"""the few contacts of the whole take that still slide more than the limit: hold the carrying edge once more, only there. python slidefix.py KIND [limit %]"""
import sys; SX=sys.argv[:]; sys.argv=['x']; from slidecheck import touch; from penet import *; from mvfull import toworld; import contactfix
def cont(k,z,G): W,T=world(k,toworld(G,z['psi'],z['pos'])); W=np.array(W);T=np.array(T); air=z['air']; return [x for x in touch(k,W,T,np.zeros(2),False) if not (air|z['climb'].astype(bool))[x[1]:x[2]+1].any()]
k=SX[1]; lim=float(SX[2]) if len(SX)>2 else .9; z=dict(np.load(f'mv/full_{k}.npz')); G=z['G'].copy(); f0=int(z['fr'][0]); o=cont(k,z,G); bad=[x for x in o if x[3]>lim]; print(k,'contacts',len(o),'max %.2f'%max(x[3] for x in o),'to fix',[(x[0],int(x[1]+f0),int(x[2]+f0),round(float(x[3]),2)) for x in bad])
for x in bad:
    a,b=max(0,x[1]-10),min(len(G),x[2]+11); best=(x[3],None)
    for vm in(.09,.13,.18):
        for ml in(2,3):
            S=slice(a,b); Q=toworld(G[S],z['psi'][S],z['pos'][S]); m=np.zeros(b-a,bool); m[x[1]-a:x[2]-a+1]=True; N=contactfix.fix(k,Q,m,vm,.045,6,.07,ml); H=G.copy(); H[S]=toworld(N,z['psi'][S],z['pos'][S],-1); y=[c for c in cont(k,z,H) if c[0]==x[0] and c[1]<=x[2] and c[2]>=x[1]]; s=max([c[3] for c in y] or [9]); mv=np.linalg.norm(np.array(world(k,N)[1])-np.array(world(k,Q)[1]),axis=2).max()
            if s<best[0]: best=(s,H,mv,vm,ml)
    if best[1] is not None: G=best[1]; print('  ',x[0],int(x[1]+f0),'%.2f -> %.2f %%'%(x[3],best[0]),'foot moved at most %.3f studs'%best[2],best[3:])
z['G']=G; np.savez(f'mv/full_{k}.npz',**z); o=cont(k,z,G); print(k,'now: contacts',len(o),'max %.2f'%max(x[3] for x in o),'over 1 %%: %d'%sum(x[3]>1 for x in o))
