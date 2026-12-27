"""global check of both cameras with the new colour measure: poses fixed, one camera value changed for all frames. python camcheck.py KIND poses.npz"""
import sys; CK=sys.argv[:]; sys.argv=['x']; import chpolish as C; from chpolish import *; import fastch,smallpar; fastch.install()
k=CK[1]; C.Z=Z=loadz(k); H.ZZ={k:Z}; SF.FY0=float(np.load(f'fit/fy0_{k}.npy')); mvcam.worldcam(k,SF.FY0); r=np.load(CK[2]); D=dict(zip(r['fr'].astype(int).tolist(),r['Q'])); S=MP(k,Z); X=[]
B=smallpar.SFIX[k].copy(); IM=[(i,im.copy()) for i,im in frames(k,list(D))]; OB=[]
for i,im in IM: S.at(im,i,RA.u_(k,i),ground(Z,i),0.); S.begin(D[i],60); OB.append((i,S.ob,S.bx,S.main,S.small))
def small(p):   # p: yaw, look height, distance, f, camera height, pixel shift x, y
    smallpar.SFIX[k]=B+np.array([0,p[4],0,p[4],p[1],p[2],p[3]]); o=[]
    for i,ob,bx,mv,_ in OB:
        u=RA.u_(k,i).copy(); u[0]+=p[0]; v=smallv(Z,k,i,u); v=type(v)(v.R,v.C,v.f,v.cx+p[5],v.cy+p[6],None); S.ob,S.bx,S.main,S.small=ob,bx,mv,v; o.append(S.ch(D[i])[1])
    return float(np.mean(o))
def main_(p):   # f factor, pixel shift, pitch, roll, yaw (deg)
    o=[]
    for i,ob,bx,mv,sv in OB:
        E_=R.from_euler('xyz',np.radians(p[3:6])).as_matrix(); v=type(mv)(E_@mv.R,mv.C,mv.f*(1+p[0]),mv.cx+p[1],mv.cy+p[2],None); S.ob,S.bx,S.main,S.small=ob,bx,v,sv; o.append(S.ch(D[i])[0])
    return float(np.mean(o))
from refit import smallv
if __name__=='__main__':
    print(k,'small now %.3f main now %.3f'%(small(np.zeros(7)),main_(np.zeros(6))))
    for f,nm,st in((small,'yaw look dist f height px py'.split(),[.5,.05,.15,4,.08,.7,.7]),(main_,'f px py pitch roll yaw'.split(),[.01,1,1,.3,.4,.3])):
        for j,n in enumerate(nm):
            o=[]
            for m in(-4,-2,-1,0,1,2,4): p=np.zeros(len(nm)); p[j]=m*st[j]; o.append('%+.2f:%.3f'%(p[j],f(p)))
            print('  ',f.__name__,n,' '.join(o))
