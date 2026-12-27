"""full moveset film from mv/full_KIND.npz: original | rebuild. python fullvid.py KINDS a b outdir [step] [workers]"""
import sys,os; os.environ['NUMBA_NUM_THREADS']='1'; os.environ['OPENBLAS_NUM_THREADS']='1'
import scene_mv as scene, world3d; from scene_mv import *; from mvclean import *; from mvfull import toworld; from solver import insetview; import multiprocessing as mp; cv2.setNumThreads(1)
FL=np.array([.824,.82,.776,.812,.814,.776,-.15,-.14,-.12]); BG=np.array([.66,.82,.87,.42,.70,.83])   # floor, sky, sun, shadow and face colours measured in the original (sunaz.py, colfit.py)
FL2=np.array([.90,.835,.71,.885,.82,.70,-.15,-.14,-.12]); BG2=np.array([.80,.86,.90,.70,.815,.885])   # the same for the small view (warmer light in the original)
FG1=np.array([.351,.537,.350,.36,.665,.83]); FG2=np.array([.40,.49,.33,.39,.46,.27])   # field and hills
KS={k:float(np.load(f'fit/path_{k}.npz')['K']) for k in('R6','R15') if os.path.exists(f'fit/path_{k}.npz')}
SUNS=suns([.425,.857,.247],.12,48); SHC=np.array([.565,.665,.715,.66,.40]); scene.PALF[1:8]=np.array([[.93,.085,.055],[.01,.735,.145],[.96,.86,.02],[.37,.12,.83],[.05,.60,1.],[.93,.96,.99],[.93,.895,.83]])
scene.PALF=np.vstack([scene.PALF,[[.52,.38,.24],[.075,.33,.52],[.98,.42,.30],[.80,.79,.75],[.36,.90,.85],[1.0,.86,.40],[.25,.08,.10],[.98,.42,.30]]]); LW=(0,15,300,500)
F0L={}
def loadz(k): z=np.load(os.environ.get('FULL','mv/full_%s.npz')%k); z={n:z[n] for n in z.files}; F0L[k]=float(z.get('f0',0.)); z['Gw']=toworld(z['G'],z['psi'],z['pos']); return z
SOL=world3d.solids()
BARD=7.5
def boxes(z,j,v,WH,K):
    """wall, tunnel, blocks and flags of the original place, only what this camera can see"""
    C=SOL[0]*K+np.array([0,float(z['fy'][j]),0]); S_=SOL[1]*K; e=np.array([[x,y,q] for x in(-.5,.5) for y in(-.5,.5) for q in(-.5,.5)]); P=((C[:,None]+e[None]*S_[:,None])-v.C)@v.R.T; zz=P[...,2]; k=WH[1]/720; zc=np.maximum(zz,.05); X=v.f*k*P[...,0]/zc+(v.cx-640)*k+WH[0]/2; Y=v.f*k*P[...,1]/zc+v.cy*k
    m=(zz.max(1)>.1)&((zz.min(1)<.1)|((X.max(1)>0)&(X.min(1)<WH[0])&(Y.max(1)>0)&(Y.min(1)<WH[1])))
    TU=np.array([0,5.35*K+float(z['fy'][j]),-47.*K]); dt=np.maximum(0,np.abs(v.C-TU)-np.array([5.3,.2,9.])*K); m&=~((SOL[2]==18)&(np.linalg.norm(dt)<BARD)); return np.repeat(np.eye(3)[None],m.sum(),0),C[m],S_[m],SOL[2][m]   # the roof bars of the tunnel are see-through while the camera is near
def side(fr,k='R6'):
    """the small camera swings to the side near the wall"""
    e=lambda x:np.clip(x,0,1)**2*(3-2*np.clip(x,0,1)); return max(e((fr-(3560 if k=='R6' else 3532))/24)*(1-e((fr-3676)/24)),e((fr-3752)/20)*(1-e((fr-4500)/30)))
X0=np.load('fit/insetcam.npy'); BASE=np.load('fit/smallcam.npy')[0]; CPATH=np.load('fit/campath.npy')   # small camera: calibration + measured yaw path per frame
SWC={k:np.load(f'fit/smallw_{k}.npy') for k in('R6','R15') if os.path.exists(f'fit/smallw_{k}.npy')}   # calibrated on the painted floor of the world (smallworld.py)
def smallcam(k,i,add=0.):
    """measured small camera in the root frame (floor = 0), pixels of the 1280 x 720 half"""
    import smallpar; Rw,C,fo=smallpar.small(k,np.degrees(SWC[k][0])+CPATH[0 if k=='R6' else 1][int(i)]+add); return View(np.diag([1,-1,-1])@Rw.T,C,fo,1070.,132.,None)
def rend(S,k,z,i):
    j=int(i-z['fr'][0]); x0,z0,y0=z['ref']; psi=z['psi'][j]; M=R.from_euler('y',psi).as_matrix(); p=np.array([z['pos'][j][0],0,z['pos'][j][1]]); fy=float(z['fy'][j]); q=z['Gw'][j]; K=KS.get(k,1.)
    if fy<-1000: fy=-1000
    def mv(v,C): return type(v)(v.R@M.T,M@C+p,v.f,v.cx,v.cy,None)
    v=mv(CAMV,np.array([-x0,-y0,-z0])); a=u8(S.frame([q],v,(1024,576),2,fy,4.,(0,0),True,boxes(z,j,v,(1024,576),K),K)); iv=smallcam(k,i); g_=720/228; v2=type(iv)(iv.R@M.T,M@iv.C+p,iv.f*g_,640+(iv.cx-868-202)*g_,(iv.cy-18)*g_,None); S.fl,S.bg,S.fgr=FL2,BG2,FG2; b=u8(S.frame([q],v2,(640,360),2,fy,4.,(0,0),True,boxes(z,j,v2,(640,360),K),K,True)); S.fl,S.bg,S.fgr=FL,BG,FG1; return a,b
REST={'R6':3.,'R15':2.9}; WZ={'R6':1.6,'R15':1.75}
def comp(m,s): m=m[104:544,216:696] if m.shape[0]==576 else cv2.resize(m[130:680,270:870],(480,440),interpolation=cv2.INTER_AREA); s=cv2.resize(s,(480,270),interpolation=cv2.INTER_AREA); return np.vstack([m,s])
def put(p,t,x,y,s=.7): scene.label(p,t,x,y,s)
def dress(S): S.fl=FL; S.bg=BG; S.fgr=FG1; S.suns=SUNS; S.shc=SHC; return S
def job(a):
    i,f,out=a; global SC
    if 'SC' not in globals():
        SC={}
        for k in ZZ: SC[k]=dress(Scene([(FT[k],None)]))
    C=[]; O=[]; t=[x for x in TL['R6'] if x[0]<=i<=x[1]]; nm=f'{t[0][2]}' if t else ''
    for k in ZZ:
        o=f[:720] if k=='R6' else f[720:]; ins=o[18:246,868:1272]; A=comp(o,ins); m,s=rend(SC[k],k,ZZ[k],i); p=np.hstack([A,comp(m,s)]); put(p,f'{k} ORIGINAL',8,26); put(p,f'{k} REBUILD',488,26); C.append(p)
        r=cv2.resize(m,(960,540),interpolation=cv2.INTER_AREA); q=cv2.resize(s,(303,171),interpolation=cv2.INTER_AREA); r[12:187,649:956]=(238,238,238); r[14:185,651:954]=q; put(r,f'{k}  REBUILD',14,34,.95); put(r,nm,14,520,.8); l=cv2.resize(o,(960,540),interpolation=cv2.INTER_AREA); put(l,'ORIGINAL',112,34,.95); O.append(np.hstack([l,r]))
    im=np.hstack(C); put(im,(f'{t[0][2]} {t[0][3]}   ' if t else '')+f'frame {i}',8,700,.8); cv2.imwrite(f'{out}/{i:05d}.jpg',im,[1,int(os.environ.get('JQ','93'))]); w=np.vstack(O); w[539:541]=(30,30,30); w[:,959:961]=(30,30,30); cv2.imwrite(f'{out}_whole/{i:05d}.jpg',w,[1,93])
if __name__=='__main__':
    ks,a,b,out=sys.argv[1].split(','),int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]; st=int(sys.argv[5]) if len(sys.argv)>5 else 1; n=int(sys.argv[6]) if len(sys.argv)>6 else 4; ZZ={k:loadz(k) for k in ks}; os.makedirs(out,exist_ok=True); os.makedirs(out+'_whole',exist_ok=True); cap=cv2.VideoCapture('ref/moveset.mp4')
    def gen():
        cap.set(1,a)
        for i in range(a,b+1):
            ok=cap.grab()
            if (i-a)%st==0: yield i,cap.retrieve()[1],out
    with mp.get_context('fork').Pool(n) as p:
        for _ in p.imap(job,gen(),1): pass
