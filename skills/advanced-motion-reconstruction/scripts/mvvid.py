"""comparison video of the moveset: left original, right rebuild (own renderer, same two cameras). python mvvid.py R6.npz R15.npz a b outdir"""
import sys,os; os.environ['NUMBA_NUM_THREADS']='1'; os.environ['OPENBLAS_NUM_THREADS']='1'
import scene; from scene import *; from mvclean import *; from solver import insetview; import multiprocessing as mp; cv2.setNumThreads(1)
scene.SUN[:]=np.array([.45,1.,.5])/np.linalg.norm([.45,1.,.5]); FL=np.array([.70,.69,.66,.62,.70,.72]); BG=np.array([.78,.88,.92,.38,.66,.86])
def setup(k,z):
    S=Scene([(FT[k],None)]); S.fl=FL; S.bg=BG; return S
def env(k,i,z):
    """ground height and wall for frame i"""
    return z['floor'][list(z['fr']).index(i)] if 'floor' in z else float(z['y0'])
def panel(k,z,i,S,orig=None):
    j=int(i-z['fr'][0]); q=z['G'][j]; y=env(k,i,z); off=z['off'][j] if 'off' in z else (0,0); ex=walls(z,j) if 'wall' in z else None
    v=CAMV; im=u8(S.frame([q],v,(1280,720),2,y,4.,off,True,ex)); iv=insetview(q[:3],np.array([0,0,0.]),dist=10.9*1.02); im2=u8(S.frame([q],type(v)(iv.R,iv.C,iv.f*720/216/1.0,640,133*720/216-0,None),(1280,720),2,y,4.,off,True,ex)); return im,im2
def compose(main,ins): m=cv2.resize(main[100:700,290:890],(480,480),interpolation=cv2.INTER_AREA); s=cv2.resize(ins,(480,int(480*ins.shape[0]/ins.shape[1])),interpolation=cv2.INTER_AREA); return np.vstack([m,s])[:744]
def job(a):
    i,fr,out=a; global SC,ZZ; rows=[]
    if 'SC' not in globals(): ZZ={k:np.load(f) for k,f in SRC.items()}; ZZ={k:{n:z[n] for n in z.files} for k,z in ZZ.items()}; SC={k:setup(k,ZZ[k]) for k in ZZ}
    cols=[]
    for k in ZZ:
        o=fr[:720] if k=='R6' else fr[720:]; a_=compose(o,o[16:246,866:1274]); im,im2=panel(k,ZZ[k],i,SC[k]); b_=compose(im,im2[18:18+702,17:17+1246]); h=min(a_.shape[0],b_.shape[0]); p=np.hstack([a_[:h],b_[:h]])
        for x,t in((8,f'{k} ORIGINAL'),(488,f'{k} REBUILD')): cv2.putText(p,t,(x,26),cv2.FONT_HERSHEY_DUPLEX,.7,(0,0,0),5,16); cv2.putText(p,t,(x,26),cv2.FONT_HERSHEY_DUPLEX,.7,(255,255,255),1,16)
        cols.append(p)
    h=min(c.shape[0] for c in cols)//2*2; im=np.hstack([c[:h] for c in cols]); t=[x for x in TL['R6'] if x[0]<=i<=x[1]]; s=f'{t[0][2]} {t[0][3]}  frame {i}' if t else f'frame {i}'
    cv2.putText(im,s,(8,h-12),cv2.FONT_HERSHEY_DUPLEX,.8,(0,0,0),5,16); cv2.putText(im,s,(8,h-12),cv2.FONT_HERSHEY_DUPLEX,.8,(255,255,255),1,16); cv2.imwrite(f'{out}/{i:05d}.jpg',im,[cv2.IMWRITE_JPEG_QUALITY,93])
def go(src,frames,out,n=4):
    global SRC; SRC=src; os.makedirs(out,exist_ok=True); cap=cv2.VideoCapture('ref/moveset.mp4')
    def gen():
        last=-9
        for i in frames:
            if i!=last+1: cap.set(1,i)
            last=i; yield i,cap.read()[1],out
    with mp.get_context('fork').Pool(n) as p:
        for _ in p.imap(job,gen(),1): pass
if __name__=='__main__':
    src=dict(a.split('=') for a in sys.argv[1].split(',')); fr=range(int(sys.argv[2]),int(sys.argv[3])+1,int(sys.argv[5]) if len(sys.argv)>5 else 1); go(src,fr,sys.argv[4],2)
