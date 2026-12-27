import sys,os; os.environ['NUMBA_NUM_THREADS']='1'; os.environ['OPENBLAS_NUM_THREADS']='1'
from scene import *; from fit import *; import multiprocessing as mp, subprocess
from dummytrack_fn import dq
from kworld import *
F=Fitter('R15'); G=Fitter('R6'); V=kick_views(); D=np.load('fit/Dworld.npy')
def job(a):
    i,j,src,out,cmp_=a; global S,Q
    if 'S' not in globals(): S=style(Scene([(F,None),(G,9)])); Q=np.load(src) if src.endswith('npy') else list(zip(*[np.load(src)[k] for k in'wt'])); S=S if src.endswith('npy') else style(Scene([(G,None),(G,9)]))
    im=u8(S.frame([wq(Q[i],i),wq(dq(D[i]),i)],wv(V[j],i,SHK[i,j]),off=GRID)); 
    if cmp_:
        o=cv2.imread(f'frames/k/{i+244*j:04d}.png'); im=np.hstack([o[60:,200:1100],im[60:,200:1100]])
        for x,t in((14,'ORIGINAL'),(914,'REBUILD R15 (motion only)' if src.endswith('npy') else 'R6 VERSION (own adaptation)')): label(im,t,x,34)
        label(im,f'{"side" if j==0 else "behind"} view, frame {i}',14,646,.7)
    cv2.imwrite(f'{out}/{i+244*j:04d}.jpg',im,[cv2.IMWRITE_JPEG_QUALITY,95]); return i
if __name__=='__main__':
    src,out,cm=sys.argv[1],sys.argv[2],sys.argv[3]=='cmp'; os.makedirs(out,exist_ok=True); fr=[int(x) for x in sys.argv[4].split(',')] if len(sys.argv)>4 else range(488)
    with mp.Pool(4) as p: list(p.imap_unordered(job,[(i%244,i//244,src,out,cm) for i in fr],4))
