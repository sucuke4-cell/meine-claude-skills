"""pose refit with the measured small camera. class MV = Solver whose two views are fixed, measured cameras; everything in world coordinates of full_KIND.npz"""
from mvcam import *; import solver as SO, seecls
BASE=np.load('fit/smallcam.npy')[0]
CH[5]=.8; CLM=(1,2,3,4,5,6)   # the white writing and the white undersides count too (behind view): without them a folded lower leg is mistaken for a hanging one
def dtsm(L): return np.stack([np.minimum(cv2.distanceTransform((L!=c).astype(np.uint8),cv2.DIST_L2,3),14.) for c in CLM])
def chamferm(L,Lo,Do,pad=41,w6=.7):
    near=cv2.dilate(((L>0)&(L<6)).astype(np.uint8),np.ones((pad,pad),np.uint8))>0; Dl=dtsm(L); a=0.;n=1.
    for j,c in enumerate(CLM):
        w=w6 if c==6 else 1.; m=L==c; a+=w*Do[j][m].sum(); n+=w*m.sum(); m=(Lo==c)&near; a+=w*Dl[j][m].sum(); n+=w*m.sum()
    return a/n
def obsm(img,box,k):
    x0,y0,w,h=box; c=classify2(cv2.GaussianBlur(img[y0:y0+h,x0:x0+w],(3,3),0),False); c[c>6]=0; a_=img[y0:y0+h,x0:x0+w].astype(np.int16); c[(c==6)&(a_.min(-1)<152)&(a_[...,0]-a_[...,2]<27)&(a_[...,0]-a_[...,1]<7)]=0; fl=SO.FLY[0];   # soft shadow edges on the floor are no undersides
    body=cv2.dilate((np.isin(c,(1,2,3,4,5))).astype(np.uint8),np.ones((131 if fl else 31,)*2,np.uint8)); c[(c==6)&(body==0)]=0; c[(c==6)&(img[y0:y0+h,x0:x0+w,0].astype(int)<img[y0:y0+h,x0:x0+w,2].astype(int)+12)&fl]=0; return c[::int(1/k),::int(1/k)]
class MV(Solver):
    def __init__(s,k,z): super().__init__(k); s.z=z; s.k=k
    def at(s,img,i,u):
        CLIMB[0]=bool(s.z['climb'][int(i-s.z['fr'][0])]) or 4464<=i<=4508; POSTS[0]=3222<=i<=3560; s.setframe(img); s.main=mainv(s.z,i); s.small=smallv(s.z,s.k,i,u); s.small.tex=s.blank; s.small.cls=lambda x:classify2(x,True); s.small.chw=CHI; s.i=i; s.hfree=5058<=i<=5252
        x0,y0,w,h=MBX; Lm=seecls.main(img[y0:y0+h,x0:x0+w])[::2,::2].copy(); m=s.mM[MBX[1]:MBX[1]+MBX[3]:2,MBX[0]:MBX[0]+MBX[2]:2]; Lm[m>.5]=0; x0,y0,w,h=IBX; Ls=seecls.small(img[y0:y0+h,x0:x0+w]); s.ob=[(Lm,dtsm(Lm)),(Ls,dts(Ls))]; return s
    def views(s,q,insetOn=True): return [(s.main,s.B)]+([(s.small,s.IBx)] if insetOn else [])
    def align(s,q,k=1.,sig=2.): pass
    def ch(s,q,small=None):
        La=lab(s,q,s.main,MBX,.5,False)[0]; La[La==7]=0; a=chamferm(La,*s.ob[0]); b=chamfer(lab(s,q,s.small if small is None else small,IBX,1.,True)[0],*s.ob[1]); return a,b
MBX=(270,130,600,550)
def solve(S,q0,n=70,extra=(),seed=0,levels=((.25,1.6,5),(.5,.9,6))):
    """best of: refit from the old pose, global limb search, extra starts. score = chamfer(both views)"""
    R_=[]
    def add(q): c=S.ch(q); R_.append((c[0]+c[1],q,c))
    add(q0); q,_=S.fit([q0],levels=levels); add(q)
    for e in extra: q2,_=S.fit([e],levels=levels); add(q2)
    if n:
        b=min(R_,key=lambda t:t[0])[1]; q3,_=S.fit([S.limbs(b,n,seed)],levels=levels); add(q3)
    R_.sort(key=lambda t:t[0]); return R_[0]
