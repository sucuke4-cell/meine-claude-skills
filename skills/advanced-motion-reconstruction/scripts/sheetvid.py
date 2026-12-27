"""every clip from front, side and back, R6 top and R15 bottom. The floor grid runs past with the measured speed, so sliding feet are visible. python sheetvid.py outdir [step]"""
import sys,os,pickle; os.environ['NUMBA_NUM_THREADS']='1'; os.environ['OPENBLAS_NUM_THREADS']='1'
from fullvid import *
import scene2 as _grid; _P=scene.PALF; _grid.PALF=_P; Scene=_grid.Scene   # calm grid floor (picture maker of the kick), colours of the moveset film
def dress(S): S.fl=FL; S.bg=BG; S.suns=SUNS; S.shc=np.r_[SHC,0.,.9,24.,60.,120.]; return S
KS=('R6','R15'); CL={k:{c['name']:c for c in pickle.load(open(f'mv/clips_{k}.pkl','rb'))} for k in KS}; FY={}
WALL={k:{c['name']:c['wall'] for c in pickle.load(open(f'mv/loops_{k}_Climb.pkl','rb'))} for k in KS}
PO={}; TOP={}
for k in KS: z=np.load(f'mv/full_{k}.npz'); FY[k]=z['fy']; PO[k]=z['pos']; TOP[k]=float(z['top'])
def ledge(k,c,j):
    """the wall edge he pulls himself up on, in the frame of the body: planks, red rail, pale roof; the front camera stands above the roof and only sees the roof"""
    a=c['src'][0]; u=j-int(j); i=int(j); n=min(i+1,c['src'][1]); m=lambda A:A[i]*(1-u)+A[n]*u; ty=float(m(FY[k]))+TOP[k]; fz=float(PO[k][a][1])+WALL[k]['Climb_Up']-float(m(PO[k])[1]); E=np.eye(3); H=40.
    full=(np.stack([E]*3),np.array([[0,ty-.9-H/2,fz-10],[0,ty-.45,fz-.05],[0,ty-.46,fz-10.2]]),np.array([[60,H,20.],[60,.9,.2],[60,.88,20.]]),np.array([11,13,14]))
    d=30.+fz; roof=None if ty>4.6 else (np.stack([E]*2),np.array([[0,ty-.2,fz-.1],[0,ty-.2,fz-.2-d/2]]),np.array([[60,.4,.2],[60,.4,d]]),np.array([13,14])); return full,roof
def cam(yaw,d=11.5,h=2.3,f=860.,y0=2.6):
    C=np.array([0,y0,0.]); fw=np.array([np.sin(np.radians(yaw)),0,-np.cos(np.radians(yaw))]); P=C+fw*d+np.array([0,h,0]); a=C-P; a/=np.linalg.norm(a); r=np.cross(a,[0,1,0]); r/=np.linalg.norm(r); u=np.cross(r,a); return View(np.stack([r,-u,a]),P,f,640,360,None)
VS=[(cam(12),'FRONT'),(cam(90),'SIDE'),(cam(180),'BACK')]
def plan():
    L=[]
    for n,c in CL['R6'].items():
        if n not in CL['R15']: continue
        T=len(c['W'])/c['fps']
        if c['loop']: L+= [(n,t/60.,1.,True) for t in range(int(round(60*max(1.4,2*T) if T<3 else 60*T)))]
        elif not n.startswith(('FlySeg','Turn','Stop_')) and T>.12:
            for sp in(1.,.5): L+=[(n,t/60.*sp,sp,False) for t in range(int(60*T/sp)+(6 if sp==1 else 10))]
    return L
def pose(c,t):
    n=len(c['W']); x=t*c['fps']; x=x%n if c['loop'] else min(x,n-1); i=int(x); j=(i+1)%n if c['loop'] else min(i+1,n-1); u=x-i
    if u<1e-3: return c['W'][i],c['T'][i]
    A,B=R.from_matrix(c['W'][i]),R.from_matrix(c['W'][j]); return (A*R.from_rotvec((A.inv()*B).as_rotvec()*u)).as_matrix(),c['T'][i]*(1-u)+c['T'][j]*u
def job2(a):
    m,(n,t,sp,lp),out=a; global S2
    if 'S2' not in globals(): S2={k:dress(Scene([(FT[k],None)])) for k in KS}
    rows=[]
    for k in KS:
        c=CL[k][n]; q=pose(c,t); off=(0,0); fl=0.; ex=None; d=c.get('dir'); v=c.get('speed') or 0
        if 'Climb_' in n and lp:
            d=np.array(d); H=60.; s=-d*t; ex=(np.eye(3)[None],np.array([[0,-3+((s[1])%4.5)-4.5+H/2-9,WALL[k][n]-.5]]),np.array([[60,H,1.]]),np.array([11])); fl=-1000.
        elif lp and v and d is not None: off=(-d[0]*v*t,-d[1]*v*t)
        elif lp and n.startswith('Fly'): fl=-6.
        elif not lp: a_=c['src'][0]; j=min(a_+t*60,c['src'][1]); y=FY[k][int(j)]-FY[k][a_]*0; fl=float(y); led=ledge(k,c,min(a_+t*60,c['src'][1])) if 'Ledge' in n else None
        im=[]
        for w,nm in VS:
            if 'Ledge' in n: e=led[1] if nm=='FRONT' else led[0]
            elif ex is not None and nm=='FRONT': e=None
            else: e=ex
            p=u8(S2[k].frame([q],w,(480,450),2,fl,4.,off,True,e)); put(p,f'{k} {nm}',10,26,.65); im.append(p)
        rows.append(np.hstack(im))
    im=np.vstack(rows); put(im,f'{n}   {int(sp*100)} %',10,888,.85); cv2.imwrite(f'{out}/{m:05d}.jpg',im,[1,93])
if __name__=='__main__':
    out=sys.argv[1]; st=int(sys.argv[2]) if len(sys.argv)>2 else 1; os.makedirs(out,exist_ok=True); P=plan(); print('frames',len(P))
    with mp.get_context('fork').Pool(4) as p:
        for _ in p.imap(job2,[(m,x,out) for m,x in enumerate(P)][::st],1): pass
