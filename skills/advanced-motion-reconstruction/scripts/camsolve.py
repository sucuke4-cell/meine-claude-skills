import numpy as np,json
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as R
import calib,re,subprocess
raw=subprocess.run(['ve/bin/python','gridl.py'],capture_output=True,text=True).stdout.split('\n')
LS={};cur=None
for l in raw:
    if l.startswith('v'): cur=l[:2]; LS[cur]=[]
    elif l: a=re.findall(r'-?[\d.]+',l); LS[cur].append([float(x) for x in a[1:5]])
def ln(s): a=np.array([s[0]-640,s[1]-360,1.]);b=np.array([s[2]-640,s[3]-360,1.]);l=np.cross(a,b);return l/np.hypot(l[0],l[1])
def vp(L):
    w=np.array([ln(s) for s in L]);S=np.array([1/800,1/800,1]);_,_,v=np.linalg.svd(w*np.array([800,800,1])/800);x=v[-1]*np.array([800,800,1]);return x
out={}
def model(p):  # camera from grid: rotvec world->cv cam, cam pos (grid units), f
    return R.from_rotvec(p[:3]).as_matrix(),p[3:6],p[6]
def pline(p,axis,k):
    Rm,C,f=model(p); 
    a=np.array([k,0,0.]) if axis==0 else np.array([0,0,k]); d=np.array([0,0,1.]) if axis==0 else np.array([1.,0,0])
    A=Rm@(a-C); B=Rm@d; l=np.cross(A,B); l=np.array([l[0]*1/f,l[1]/f,l[2]]); return l/np.hypot(l[0],l[1])
for v,L in LS.items():
    ang=[np.degrees(np.arctan2(s[3]-s[1],s[2]-s[0]))%180 for s in L]
    A=[s for s,a in zip(L,ang) if a<25]; B=[s for s,a in zip(L,ang) if a>=25]
    va,vb=vp(A),vp(B); f2=-(va[0]*vb[0]+va[1]*vb[1])/(va[2]*vb[2]); f=np.sqrt(max(f2,1e4))
    da=np.array([va[0]/f,va[1]/f,va[2]]);db=np.array([vb[0]/f,vb[1]/f,vb[2]]);da/=np.linalg.norm(da);db/=np.linalg.norm(db)
    if da[0]<0: da=-da     # A runs along +x' (screen right)
    up=np.cross(da,db); up/=np.linalg.norm(up)
    if up[1]>0: up=-up     # cv y is down
    zz=np.cross(da,up); zz/=np.linalg.norm(zz)  # right handed x,y(up),z
    Rm=np.c_[da,up,zz]
    # height 1: line offsets, spacing
    def off(s,axis):
        P=[]
        for q in((s[0],s[1]),(s[2],s[3])):
            r=Rm.T@np.array([(q[0]-640)/f,(q[1]-360)/f,1]); P.append(r*(-1/r[1]))
        return np.mean([p[0 if axis==0 else 2] for p in P])
    oB=np.array([off(s,0) for s in B]); oA=np.array([off(s,1) for s in A])
    best=None
    for s in np.linspace(.05,1.5,6000):
        e=0
        for o in(oA,oB):
            k=np.abs(o)<8; w=1/(1+np.abs(o[k])); z=np.exp(2j*np.pi*o[k]/s); e+=np.abs((z*w).sum())/w.sum()
        e-=.02*np.log(1/s) if s<.2 else 0
        if best is None or e>best[0]+.01: best=(e,s)
    sp=best[1]; h=1/sp
    ph=[np.angle(np.sum(np.exp(2j*np.pi*o/sp)/(1+np.abs(o))))/(2*np.pi) for o in(oB,oA)]
    C=np.array([-ph[0],h,-ph[1]]); p0=np.r_[R.from_matrix(Rm).as_rotvec(),C,f]
    kB=np.round(oB/sp-ph[0]); kA=np.round(oA/sp-ph[1])
    def res(p):
        r=[]
        for S,K,ax in((B,kB,0),(A,kA,1)):
            for s,k in zip(S,K):
                l=pline(p,ax,k); r+=[l@np.array([s[0]-640,s[1]-360,1]),l@np.array([s[2]-640,s[3]-360,1])]
        return np.array(r)
    r=least_squares(res,p0,loss='soft_l1',f_scale=1.0); p=r.x; e=res(p)
    print(v,'f init',f.round(1),'score',round(best[0],3),'spacing/h',sp.round(4),'-> f',p[6].round(2),'vfov',np.degrees(2*np.arctan(360/p[6])).round(2),'C(grid)',p[3:6].round(3),'med|e|',np.median(abs(e)).round(2),'max',abs(e).max().round(2))
    # dummy in grid: pose yaw, x,z, scale studs per cell
    corr=calib.v1 if v=='v1' else calib.v2; X=np.array([a for a,_ in corr],float);x=np.array([b for _,b in corr],float)
    Rm,Cc,f=model(p)
    def dres(q):
        yaw,tx,tz,s=q; W=X@R.from_euler('y',yaw).as_matrix().T+np.array([tx,0,tz]); c=(W/s-Cc)@Rm.T
        return (np.c_[640+f*c[:,0]/c[:,2],360+f*c[:,1]/c[:,2]]-x).ravel()
    b=min((least_squares(dres,[y,0,0,s0],loss='soft_l1') for y in np.arange(0,6.3,.5) for s0 in(4,)),key=lambda r:r.cost)
    print('  dummy yaw',np.degrees(b.x[0]).round(2)%360,'pos',b.x[1:3].round(3),'studs/cell',b.x[3].round(3),'rms',np.sqrt((b.fun**2).reshape(-1,2).sum(1).mean()).round(2),b.fun.reshape(-1,2).round(1).tolist())
    out[v]=dict(p=p.tolist(),dummy=b.x.tolist())
json.dump(out,open('cam_raw.json','w'))
