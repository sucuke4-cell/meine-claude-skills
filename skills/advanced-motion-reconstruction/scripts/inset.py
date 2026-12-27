import os; os.environ['OPENBLAS_NUM_THREADS']='1'
from fitT import *; from cls2 import classify2; import sys
from scipy.optimize import minimize
F=Fitter('R6'); F.cls=classify2
def mainview(f=514.15,hor=279.): th=np.arctan((360-hor)/f); return View([[1,0,0],[0,-np.cos(th),np.sin(th)],[0,-np.sin(th),-np.cos(th)]],(0,0,0),f,640,360,None)
HOR=92.
def insview(p):  # f,yaw,x,y,z ; small downward pitch, principal point above the crop centre (horizon row HOR)
    f,yaw,x,y,z=p; pi=-np.arctan(41/f); Rw=(R.from_euler('y',yaw)*R.from_euler('x',pi)).as_matrix(); return View(np.diag([1,-1,-1])@Rw.T,(x,y,z),f,1070.5,133,None)
def ign(img,b,ins=False):
    c=classify2(img,ins); own=cv2.morphologyEx(np.isin(c,(1,2,3,4)).astype(np.uint8),cv2.MORPH_OPEN,np.ones((3 if ins else 5,)*2,np.uint8)); n,l,st,_=cv2.connectedComponentsWithStats(cv2.dilate(own,np.ones((9,9),np.uint8))); k=1+st[1:,4].argmax(); near=cv2.dilate((l==k).astype(np.uint8),np.ones((19,19),np.uint8)); bx=st[k]
    w=((near==0)&(c>=5)|((c>=6) if ins else False)).astype(np.float32); return w,bx
IB=(872,24,392,216)
if __name__=='__main__':
    fr=[40,400,760,1150]; 
    for i in fr:
        os.system(f'ffmpeg -v error -y -i ref/moveset.mp4 -vf "select=eq(n\\,{i})" -frames:v 1 out/mm{i}.png') if not os.path.exists(f'out/mm{i}.png') else 0
    import multiprocessing as mp
    def job(i):
        im=cv2.imread(f'out/mm{i}.png')[:720]; v=mainview(); full=(400,250,400,464); w,bx=ign(im[:,:860],full); B=((bx[0]-16)//4*4,(bx[1]-60)//4*4,(bx[2]+40)//8*8,(bx[3]+90)//8*8); B=(B[0],B[1],B[2],min(B[3],(720-B[1])//8*8)); w=np.pad(w,((0,0),(0,420)),constant_values=1)
        cx,cy=bx[0]+bx[2]/2,bx[1]+bx[3]/2; q=np.zeros(F.np); d=9.9; ray=v.R.T@np.array([(cx-640)/v.f,(cy-20-360)/v.f,1]); q[:3]=ray*d; q[3:6]=eul(-10,-5,0)
        pr=lambda q:[(q,np.r_[np.zeros(3),np.full(3,.3),np.full(3,25.),np.full(3*F.n-6,.3),np.full(3*F.n-3,60.)])]
        for lv in(((.25,3.,10),),((.25,1.5,8),),((.5,1.,8),)): q,c=F.solve(q,[(v,B)],[im],levels=lv,prior=pr(q),ign=[w])
        wi,_=ign(im,IB,True); chw=np.array([1,1,1,1,1,0,0],np.float32); O=None
        v0=insview((143,np.pi,0,0,0)); v0.cls=lambda x:classify2(x,True); k=1.; o,wt=F.obs(im,v0,IB,k,3.,wi); W,T=F.fk(q); sw=(np.sqrt(wt)[...,None]*chw).astype(np.float32); kr=F.ker(3.); blank=np.zeros_like(F.tex)
        def cost(p): vv=insview(p); return rd.cost_only(W,T,F.rig.size,blank,F.isHead,F.noseC,F.noseS,*scaled(vv,IB,k),rd.C,rd.FCOL,kr,o,sw,.35)
        best=None
        for f0 in (319,):
            qq=q.copy(); yaw=np.radians(159.5); fw=R.from_euler('y',yaw).apply([0,0,-1]); p=np.array([yaw,*(q[:3]-fw*11.)]); p[2]=q[1]+1.56
            for rnd in range(5):
                W,T=F.fk(qq); sg=[4.,3.,2.,1.5,1.2][rnd]; o,wt=F.obs(im,v0,IB,k,sg,wi); sw=(np.sqrt(wt)[...,None]*chw).astype(np.float32); kr=F.ker(sg); s=np.array([.05,.4,.3,.6])*[1,1,.5,.3,.2][rnd]
                def cost(p): return rd.cost_only(W,T,F.rig.size,blank,F.isHead,F.noseC,F.noseS,*scaled(insview((f0,*p)),IB,k),rd.C,rd.FCOL,kr,o,sw,.35)
                r=minimize(lambda u:cost(p+u*s),np.zeros(4),method='Nelder-Mead',options=dict(maxfev=250,initial_simplex=np.vstack([np.zeros(4),np.eye(4)*.8]))); p=p+r.x*s
                if rnd==4: break
                vv=insview((f0,*p)); vv.cls=v0.cls; vv.tex=blank; vv.chw=chw
                qq,c2=F.solve(qq,[(v,B),(vv,IB)],[im,im],levels=((.5,1.2,5),),prior=pr(qq),ign=[w,wi])
            c1=F.cost(qq,[(v,B)],[F.obs(im,v,B,.5,1.,w)],.5,1.,[],np.array([1,1,1,1,1,.35,.6],np.float32)); print(i,'f',f0,'main',round(c1,1),'inset',round(r.fun,1),'yaw',np.degrees(p[0]).round(1),'C-root',(p[1:]-qq[:3]).round(2),flush=True)
            if best is None or c1+r.fun<best[0]: best=(c1+r.fun,np.r_[f0,p],qq)
        p=best[1]; q=best[2]; W,T=F.fk(q)
        vv=insview(p); F.tex*=0 if False else 1; lb,ib,_=rd.raster(W,T,F.rig.size,blank,F.isHead,F.noseC,F.noseS,*scaled(vv,IB,1.),rd.C,rd.FCOL); a=im[IB[1]:IB[1]+IB[3],IB[0]:IB[0]+IB[2]]; return np.hstack([a,np.where((lb>0)[...,None],PAL[lb],a),cv2.resize(overlay(F,q,v,B,im),(588,216))])
    with mp.get_context('fork').Pool(2) as p: cv2.imwrite('out/ins.png',np.vstack(p.map(job,fr,1)))
