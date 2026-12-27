"""Kick-Kick-Slam picture maker, third version: everything is a function of the real time t. In the comparison every film frame is shown next to OUR animation at the time that film frame really shows (both recordings stutter by up to +-1 frame);
without film our animation runs evenly, one frame = 1/60 s.  python vfxvid3.py R15|R6 outdir cmp|- [frames] [nofx]"""
import sys,os; os.environ['NUMBA_NUM_THREADS']='1'; os.environ['OPENBLAS_NUM_THREADS']='1'
import scene2 as sc; from scene2 import *; from fit import *; import multiprocessing as mp, vfx3 as vfx
from dummytrack_fn import dq; from kworld import SHK,TRf,TR; import copy
cv2.setNumThreads(1); F=Fitter('R15'); import rig; rig.over(F.rig); G=Fitter('R6'); V=kick_views(); SRC=os.environ.get('KSRC','fit/Klock.npy'); Q15=np.load(SRC); TS=np.load(os.environ.get('KTIME','fit/Ktime.npy')); D=np.load(os.environ.get('KDUM','fit/Dworld.npy')); K6F=os.environ.get('K6','fit/K6.npz'); GOFF=(0,None)
from kworld import GRID
QW=Q15.copy(); QW[:,2]+=TR[:len(QW)]
def pose15(t):
    t=float(np.clip(t,0,243)); n=min(int(t),242); return F.retract(QW[n],F.diff(QW[n+1],QW[n])*(t-n))
_6=None
def pose6(t):
    global _6
    if _6 is None: z=np.load(K6F); _6=(z['w'],z['t']+np.c_[np.zeros(244),np.zeros(244),TR][:,None])
    w,p=_6; t=float(np.clip(t,0,243)); n=min(int(t),242); f=t-n; A=R.from_matrix(w[n]); B=R.from_matrix(w[n+1]); return (A*R.from_rotvec((A.inv()*B).as_rotvec()*f)).as_matrix(),p[n]*(1-f)+p[n+1]*f
def dummy(t):
    t=float(np.clip(t,0,243)); n=min(int(t),242); f=t-n; d=D[n]*(1-f)+D[n+1]*f; q=dq(d); q[2]+=TRf(t); return q
def cam(j,t,shake=None): w=copy.copy(V[j]); w.C=V[j].C+[0,0,TRf(t)]+(V[j].R.T@shake if shake is not None else 0); return w
def style2(S,dum):
    S.fl=np.array([.197,.234,.305,.262,.350,.422,.365,.415,.49]); S.bg=np.array([.71,.816,.851,.60,.77,.83]); S.pal2=sc.FILM.copy(); S.suns=suns([-.92,1.,-.62],.10,32); S.shc=np.array([.28,.436,.52,.5,.56,0.,.97,9.5,22.,120.])
    k=S.kind[dum:]; k[k==2]=3; S.kind[dum:]=k; m=np.r_[np.zeros(dum,bool),S.kind[dum:]==3]; S.size[m]-=[.05,.03,.03]; return S
WHT=np.r_[.84,.80,.77,.10,.10,.09,.03,.03,.03,.02,.06,.09]     # opponent while it flashes white
HL=.62
def frame(t,v,kind='R15',fx=True):
    global S
    if 'S' not in globals(): S={}
    if kind not in S: K=F if kind=='R15' else G; S[kind]=style2(sc.Scene([(K,None),(G,9)]),K.rig.n+1)
    s=S[kind]; f=vfx.flash(t) if fx else 0; s.pal2[9]=sc.FILM[9]*(1-f)+WHT*f; q=pose15(t) if kind=='R15' else pose6(t); s.aov=np.zeros((720,1280,4) if f>.02 else (1,1,4),np.float32); im=s.frame([q,dummy(t)],v,off=GRID)
    if fx:
        i0=im; im=vfx.apply(np.ascontiguousarray(im.copy()),s.z,v,t,QW)
        if f>.02: k=(HL*f*cv2.GaussianBlur((s.aov[...,0]==9).astype(np.float32),(0,0),.8))[...,None]*np.clip((i0.max(2)-im.max(2))/.14,0,1)[...,None]; im=im*(1-k)+i0*k      # the white flash of the opponent makes dark lines and shards in front of him pale (film), bright stars and trails stay
    return u8(im)
def job(a):
    i,j,kind,out,cmp_,fx=a; t=i+TS[i,j] if cmp_ else float(i); im=frame(t,cam(j,t,SHK[i,j]),kind,fx)
    if cmp_:
        o=cv2.imread(f'frames/k/{i+244*j:04d}.png'); im=np.hstack([o[60:,200:1100],im[60:,200:1100]])
        for x,tx in((14,'ORIGINAL'),(914,('REBUILD R15' if kind=='R15' else 'R6 VERSION')+(' + EFFECTS' if fx else ' (motion only)'))): label(im,tx,x,34)
        label(im,f'{"side" if j==0 else "behind"} view, frame {i}',14,646,.7)
    cv2.imwrite(f'{out}/{i+244*j:04d}.jpg',im,[cv2.IMWRITE_JPEG_QUALITY,95]); return i
if __name__=='__main__':
    kind,out,cm=sys.argv[1],sys.argv[2],sys.argv[3]=='cmp'; os.makedirs(out,exist_ok=True); fr=[int(x) for x in sys.argv[4].split(',')] if len(sys.argv)>4 and sys.argv[4]!='all' else range(488); fx=not(len(sys.argv)>5 and sys.argv[5]=='nofx')
    with mp.Pool(int(os.environ.get('NP','4'))) as p: list(p.imap_unordered(job,[(i%244,i//244,kind,out,cm,fx) for i in fr],2))
