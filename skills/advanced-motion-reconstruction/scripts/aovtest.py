import sys; from fit import *; import scene2 as sc; from scene2 import *; from dummytrack_fn import dq; from kworld import *
F=Fitter('R15');G=Fitter('R6');V=kick_views();D=np.load('fit/Dworld.npy');Q=np.load('out/Kj2.npy')
def st(S): S.fl=np.array([.197,.234,.305,.262,.350,.422,.325,.378,.455]); S.bg=np.array([.71,.816,.851,.60,.77,.83]); S.pal2=sc.FILM.copy(); S.suns=suns([-.92,1.,-.62],.10); S.shc=np.array([.28,.436,.52,.5,.56,0.,.97,9.5,22.,120.]); return S
def mk():
    S=st(sc.Scene([(F,None),(G,9)])); n=F.rig.n+1; b=S.kind[n:]; b[b==2]=3; S.kind[n:]=b; S.size[n:][b==3]-=[.05,.03,.03]; return S
if __name__=='__main__':
    S=mk(); r=[]
    for i,j in((8,0),(30,0),(30,1),(210,0)): im=u8(S.frame([wq(Q[i],i),wq(dq(D[i]),i)],wv(V[j],i,SHK[i,j]),off=GRID)); r.append(np.hstack([cv2.imread(f'frames/k/{i+244*j:04d}.png')[60:660,400:900],im[60:660,400:900]]))
    cv2.imwrite('out/aov.jpg',np.vstack([np.hstack(r[:2]),np.hstack(r[2:])]))
