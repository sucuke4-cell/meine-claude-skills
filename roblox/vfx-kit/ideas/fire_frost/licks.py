# licks of fire: noise stretched upwards runs up through a flame shape and tears its top into tongues
import sys; sys.path.insert(0,'.'); import draw as D, numpy as np
from scipy.ndimage import map_coordinates as mc, gaussian_filter as gf
st=D.A.st
def field(seed,cx,cy,n=512):   # smooth noise that repeats, cells cx wide, cy high
    r=np.random.default_rng(seed); o=0
    for k,a in ((1,1),(2,.5),(4,.24)): f=gf(r.standard_normal((n,n)),(cy/k,cx/k),mode='wrap'); o=o+a*f/f.std()
    return o/o.std()
def lick(name,seed,wide,rag,lean):
    n=512; x,y=D.xy(n); A=field(seed,15,44); B=field(seed+1,24,50); W=field(seed+2,46,80); fr=[]
    Y,X=np.mgrid[0:n,0:n].astype(float)
    for i in range(16):
        t=i/15; up=i*23.; wx=mc(W,[(Y+up*.8)%n,X],order=1,mode='grid-wrap')*.10; u=(.90-y)/1.78; bend=wx*np.clip(u*1.5,0,1)+lean*np.sin(u*3.2-t*4)*u
        n1=mc(A,[(Y+up)%n,(X+wx*110)%n],order=1,mode='grid-wrap'); n2=mc(B,[(Y+up*1.25)%n,(X+190+wx*80)%n],order=1,mode='grid-wrap')
        grow=min(1,.45+t*1.9); w=wide*(np.clip(u/.10,0,1)**.5)*np.clip(1.12-u/grow,0,1)**.72+1e-3; e=1-(np.abs(x-bend)/w)**1.35; e=np.clip(e,-3,1)
        f=e*.95+.10-rag*np.clip(u*1.5/grow,0,1)**1.1*(.62+.50*n1+.26*n2)+.10*n1; die=st(.62,1,np.float32(t)); f=f-die*(.75+1.1*u+.35*n2)
        a=st(0,.085,f)*(u>0)*st(.0,.24,u+.05*n2)*(w>.03); v=.70+.30*st(.22,.62,f-.25*u); fr.append((D.A.down(a)*D.A_edge if hasattr(D,'A_edge') else D.A.down(a)*D.A.edge(256,.04),D.A.down(v)))
    D.save(name,D.book([a for a,_ in fr],4),D.book([v for _,v in fr],4))
if __name__=='__main__': lick('new_flip_tongue_a_4x4',5,.50,.62,.07); lick('new_flip_tongue_b_4x4',21,.62,.60,.10)
