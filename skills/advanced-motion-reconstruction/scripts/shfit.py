"""third measurement: the shadow on the floor, plus floor contact. class MS = MV with these two extra terms in every fit"""
import sys; AA=sys.argv; import hop as H; from hop import *; sys.argv=AA; import shadow as SH; from shadow import SB,observed,model,floorok
SUN2=np.array([.425,.857,.247]); FY0=.11; SHRINK=.10; WS=.6; WF=60.; WC=12.; FEETN=('LeftFoot','RightFoot','Left Leg','Right Leg')
class MS(MV):
    def at(s,img,i,u,shadow=True,contact=0.):
        super().at(img,i,u); s.fy=max(-1000,float(s.z['fy'][int(i-s.z['fr'][0])]))+FY0; s.o1,s.w1=observed(img,.5); s.w1=s.w1*floorok(s.main,s.fy,.5); s.useS=shadow and not CLIMB[0] and s.w1.sum()>500; s.contact=contact; s.ff=[k for k,n in enumerate(s.rig.names) if n in FEETN]; s.szs=np.maximum(s.rig.size-2*SHRINK,.05); s.wm=None; s.CP=np.array([SH.CR*s.szs[k]*(np.array([.92,1,.92]) if s.isHead[k] else 1) for k in range(s.rig.n)]); s.CF=np.array([SH.CR*s.rig.size[k] for k in range(s.rig.n)]); return s
    def smask(s,q): L=lab(s,q,s.main,SB,.5,False)[0]; b=cv2.dilate((L>0).astype(np.uint8),np.ones((9,9),np.uint8))>0; s.wm=np.sqrt(s.w1*(~b))
    def polys(s,W,T,ids=None):
        """projected shadow outline of every box (part of the 1280 x 720 half, working scale .5)"""
        v=s.main; ids=range(s.rig.n) if ids is None else ids; o={}
        P=np.einsum('kij,kpj->kpi',W,s.CP)+T[:,None]; P=P-((P[:,:,1]-s.fy)/SUN2[1])[:,:,None]*SUN2; c=(P-v.C)@v.R.T; z=c[:,:,2]; u=np.stack([v.f*c[:,:,0]/np.maximum(z,.1)+v.cx-SB[0],v.f*c[:,:,1]/np.maximum(z,.1)+v.cy-SB[1]],2)*.5
        for i in ids: o[i]=cv2.convexHull(u[i].astype(np.float32)) if z[i].min()>.2 else None
        return o
    def fill(s,H,b):
        x0,y0,x1,y1=b; m=np.zeros((y1-y0,x1-x0),np.uint8)
        for h in H.values():
            if h is not None: cv2.fillConvexPoly(m,np.round((h-np.array([x0,y0],np.float32))*8).astype(np.int32),1,cv2.LINE_8,3)
        return cv2.GaussianBlur(m.astype(np.float32),(0,0),2.)
    def smod(s,W,T): return s.fill(s.polys(W,T),(0,0,int(SB[2]*.5),int(SB[3]*.5)))
    def low(s,W,T): return (np.einsum('kij,kpj->kpi',W,s.CF)+T[:,None])[:,:,1].min(1)-s.fy
    def res(s,W,T,box,H=None):
        r=[]
        if s.useS: x0,y0,x1,y1=box; m=s.fill(s.polys(W,T) if H is None else H,box); r.append(((m-s.o1[y0:y1,x0:x1])*s.wm[y0:y1,x0:x1])[::2,::2].ravel()*np.sqrt(WS))
        lo=s.low(W,T); r.append(np.sqrt(WF)*np.minimum(lo,0)); r.append(np.array([np.sqrt(s.contact)*np.clip(lo[s.ff].min(),-.5,.5)])); return np.concatenate(r)
    def box(s,q):
        W,T=s.fk(q); m=s.smod(W,T); x,y,w,h=cv2.boundingRect((m>.05).astype(np.uint8)); g=14; return max(0,x-g),max(0,y-g),min(m.shape[1],x+w+g),min(m.shape[0],y+h+g)
    def extra(s,q,b):
        W,T=s.fk(q); H0=s.polys(W,T) if s.useS else None; r=s.res(W,T,b,H0); NP=s.nr if s.rig.n==15 else s.np; e=.03; J=np.zeros((s.np,len(r)),np.float32)
        if not hasattr(s,'D'): s.D=s._desc()
        for p in range(NP):
            d=np.zeros(s.np); d[p]=e; w,t=s.fk(s.retract(q,d)); H1=H0
            if s.useS:
                j=0 if p<3 else (p-3)//3 if p<s.nr else (p-s.nr)//3+1; H1=dict(H0); H1.update(s.polys(w,t,[i for i in range(s.rig.n) if p<3 or s.D[j][i]]))
            J[p]=(s.res(w,t,b,H1)-r)/e
        return J@J.T,J@r
    def gn(s,q,k,sig,it,prior,insetOn=True):
        vs=s.views(q,insetOn); O=s.data(vs,k,sig); mu=1.; f=4*min(1,k*2)**2; s.smask(q); b=s.box(q); ex=lambda q:.5*f*float((s.res(*s.fk(q),b)**2).sum()); c0=s.costv(q,vs,O,k,sig,prior)+ex(q)
        for _ in range(it):
            A=np.zeros((s.np,s.np)); g=np.zeros(s.np)
            for j,(vb,o) in enumerate(zip(vs,O)): a,b_,_c=s.step(q,[vb],[o],k if j==0 else min(1.,2*k),sig,(),0,CH); A+=a; g+=b_
            for q0,w in prior: A+=np.diag(w); g+=w*s.diff(q,q0)
            a,b_=s.extra(q,b); A+=f*a; g+=f*b_; ok=False
            for _t in range(5):
                d=np.clip(-np.linalg.solve(A+np.diag(mu*np.diag(A)*.1+mu*.05),g),-.4,.4); q1=s.retract(q,d); c1=s.costv(q1,vs,O,k,sig,prior)+ex(q1)
                if c1<c0: ok=True; break
                mu*=4
            if not ok: break
            gain=(c0-c1)/c0; q,c0=q1,c1; mu=max(mu*.4,.01)
            if gain<.003: break
        return q,c0
    def sh(s,q):
        """shadow error (0 = perfect) and height of the lowest foot corner above the floor"""
        s.smask(q); W,T=s.fk(q); m=s.smod(W,T); n=cv2.dilate((m>.3).astype(np.uint8),np.ones((25,25),np.uint8)); w=s.wm**2*n; lo=s.low(W,T)[s.ff]; return float((((m-s.o1)**2)*w).sum()/max(60.,(np.minimum(s.o1,1)*w).sum())) if s.useS else 0.,lo
if __name__=='__main__':
    K=AA[1]; r=np.load(AA[2]); FR=eval(AA[3]); Z=loadz(K); H.ZZ={K:Z}; D=dict(zip(r['fr'].tolist(),r['Q'])); S=MS(K,Z); import time
    for i,im in frames(K,FR):
        q0=D[i]; t=time.time()
        for con in(0.,WC):
            S.at(im,i,RA.u_(K,i),True,con); q,_=S.fit([q0],levels=LV); a,b=S.ch(q0),S.sh(q0); c,d=S.ch(q),S.sh(q); print(i,'contact' if con else 'shadow ','before',np.round(a,2),round(b[0],2),np.round(b[1],2),'after',np.round(c,2),round(d[0],2),np.round(d[1],2),'root',(q[:3]-q0[:3]).round(2),round(time.time()-t,1),flush=True)
