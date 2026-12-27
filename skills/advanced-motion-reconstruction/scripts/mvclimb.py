"""climbing loops with hands and feet pinned to the wall. python mvclimb.py KIND -> mv/loops_KIND_Climb.pkl
The wall runs past the body with the measured climb speed (6.0-6.1 studs/s up, down and sideways)."""
import sys,pickle; from mvloops import *; from hidden import repair; from mvfull import soft
SEG={'W':(4228,4425,67.6,(0,6.07)),'A':(3880,3981,27.,(-6.1,0)),'D':(3988,4089,27.,(6.1,0)),'S':(4096,4197,45.,(0,-6.08))}
TIP={'R6':{'LH':('Left Arm',),'RH':('Right Arm',),'LF':('Left Leg',),'RF':('Right Leg',)},'R15':{'LH':('LeftUpperArm','LeftLowerArm','LeftHand'),'RH':('RightUpperArm','RightLowerArm','RightHand'),'LF':('LeftUpperLeg','LeftLowerLeg','LeftFoot'),'RF':('RightUpperLeg','RightLowerLeg','RightFoot')}}
def tips(kind,Q):
    """most forward corner region of the last segment (contact point) per limb: mean of the 2 lowest-z end corners"""
    F=FT[kind]; r=F.rig; W,T=world(kind,Q); o={}
    for k,ch in TIP[kind].items():
        j=r.idx[ch[-1]]; s=r.size[j]/2; c=np.array([[a*s[0],-s[1],b*s[2]] for a in(-1,1) for b in(-1,1)]+([[a*s[0],s[1],b*s[2]] for a in(-1,1) for b in(-1,1)] if k[1]=='F' and kind=='R15' else [])); P=np.einsum('fij,kj->fki',np.array(W)[:,j],c)+np.array(T)[:,None,j]; o[k]=P
    return o
def tip1(kind,q,k,idx): P=tips(kind,q[None])[k][0]; return P[idx].mean(0)
def reach(kind,q,k,idx,goal,it=10):
    """damped least squares on the limb joints with incremental rotations (raised arms are close to 180 deg, a plain rotation vector would jump there); R6 may also slide a little in the joint"""
    F=FT[kind]; r=F.rig; ch=TIP[kind][k]; B=[(3+3*r.idx[n],1.) for n in (ch[:2] if kind=='R15' else ch)]; w=np.ones(3*len(B)); tb=None
    if kind=='R6': tb=F.nr+3*(r.idx[ch[0]]-1); w=np.r_[w,.35*np.ones(3)]
    else: w[4]=w[5]=.02
    def app(q,d):
        z=q.copy()
        for n_,(b,_) in enumerate(B): z[b:b+3]=(R.from_rotvec(q[b:b+3])*R.from_rotvec(d[3*n_:3*n_+3])).as_rotvec()
        if tb is not None: z[tb:tb+3]=q[tb:tb+3]+d[-3:]
        return z
    for _ in range(it):
        p=tip1(kind,q,k,idx); e=goal-p
        if np.linalg.norm(e)<3e-4: break
        J=np.stack([(tip1(kind,app(q,1e-4*u),k,idx)-p)/1e-4 for u in np.eye(len(w))],1); Jw=J*w; d=w*(Jw.T@np.linalg.solve(Jw@Jw.T+np.eye(3)*3e-3,e)); d*=min(1,.25/max(abs(d).max(),1e-9)); q=app(q,d)
    return q
def unflip(kind,O,rep,N,lim=26.,pad=4):
    """an elbow/knee that jumps to its second solution within 1-2 frames: turn it over several frames instead, then put hand or foot back on its hold"""
    from scipy.spatial.transform import Slerp
    F=FT[kind]; r=F.rig; O=O.copy(); G=tips(kind,O); H={k:st for k,st,_ in rep}
    for k,ch in TIP[kind].items():
        for _ in range(3):
            bad=np.zeros(len(O),bool); st=np.zeros(len(O)-1)
            for n in ch[:2]: b=3+3*r.idx[n]; q=R.from_rotvec(O[:,b:b+3]); st=np.maximum(st,np.degrees((q[:-1].inv()*q[1:]).magnitude()))
            run=[i for i in np.nonzero(st>lim)[0]]; gr=[]
            for i in run:
                if gr and i-gr[-1][1]<=pad: gr[-1][1]=i
                else: gr.append([i,i])
            if not gr: break
            for a,e in gr:
                a=max(0,a-pad); e=min(len(O)-1,e+1+pad); t=np.arange(a+1,e); u=(t-a)/(e-a); u=.5*u+.5*u*u*(3-2*u)
                for n in ch: b=3+3*r.idx[n]; O[t,b:b+3]=Slerp([0,1],R.from_rotvec(O[[a,e],b:b+3]))(u).as_rotvec()
        w=np.zeros(len(O)); D=np.zeros((len(O),3)); I={}; P=tips(kind,O)[k]
        for x,y in H[k]:
            for m in(-N,0,N):
                a,b=x+N+m,y+N+m
                if a<0 or b>=len(O): continue
                idx=np.argsort(np.median(G[k][a:b+1,:,2],0))[:2]; g=G[k][a:b+1][:,idx].mean(1)
                for i in range(a,b+1): D[i]=g[i-a]-P[i,idx].mean(0); w[i]=1; I[i]=idx
                for j in range(1,6):
                    e=1-j/6; e=e*e*(3-2*e)
                    for i,i0 in((a-j,a),(b+j,b)):
                        if 0<=i<len(O) and w[i]<e: w[i]=e; D[i]=D[i0]*e; I[i]=idx
        for i in np.nonzero(w)[0]:
            if np.linalg.norm(D[i])>1e-3: O[i]=reach(kind,O[i],k,I[i],P[i,I[i]].mean(0)+D[i])
    return O
def make_climb(kind,d):
    a,b,T,v=SEG[d]; ref=reference(kind); fr,Q,c=track(kind,a,b); L=loop(kind,fr,Q,c,T,skip=2); N=len(L); L=soft(kind,repair(kind,np.concatenate([L]*3)),FT[kind].rig.n,.8)[N:2*N]; L=shift(L,*ref); L[:,:3]-=np.r_[np.median(L[:,0]),np.median(L[:,1])-HIP[kind],0]; R3=np.concatenate([L]*3); dt=T/N/60; tr=np.zeros((3*N,3)); tr[:,0]=(np.arange(3*N)-N)*v[0]*dt; tr[:,1]=(np.arange(3*N)-N)*v[1]*dt
    Wd=R3.copy(); Wd[:,:3]+=tr; P=tips(kind,Wd); fz=np.concatenate([P[k].min(1)[:,2] for k in('LH','RH')]); wall=np.percentile(fz,12); O=Wd.copy(); rep=[]; done=[]
    # nothing through the wall: push the swinging limbs out
    P2=tips(kind,O); pen={k:float(min(0,(P2[k][:,:,2]-wall).min())) for k in P2}
    for k in P2:
        for i in range(3*N):
            z=P2[k][i,:,2]; 
            if z.min()<wall-1e-3: idx=np.argsort(z)[:2]; g=P2[k][i,idx].mean(0); g[2]+=wall-z.min(); O[i]=reach(kind,O[i],k,idx,g)
    Wd=O.copy(); P=tips(kind,Wd); rep=[]
    for k in P:
        p=P[k]; z=p[:,:,2].min(1); m=p.mean(1); s=np.linalg.norm(np.gradient(gaussian_filter1d(m,1.,axis=0),axis=0)[:,:2],axis=1)*60; near=(z<wall+(.55 if k[1]=='H' else .8)); st=spans((s<.62*np.linalg.norm(v))&near,mn=4,gap=3); O0=O.copy(); EX={}
        for _try in range(16):   # a hold only lasts as long as the limb really reaches it
            O=O0.copy(); w=np.zeros(3*N); D=np.zeros((3*N,3)); IDX={}
            for x,y in st:
                y=min(y,3*N-1); idx=np.argsort(np.median(p[x:y+1,:,2],0))[:2]; g=np.median(p[x:y+1][:,idx].mean(1),0); g[2]=wall+EX.get((k,x),0.)
                for i in range(x,y+1): D[i]=g-p[i,idx].mean(0); w[i]=1; IDX[i]=idx
                for j in range(1,6):
                    e=1-j/6; e=e*e*(3-2*e)
                    for i,i0 in((x-j,x),(y+j,y)):
                        if 0<=i<3*N and w[i]<e: w[i]=e; D[i]=D[i0]*e; IDX[i]=idx
            for i in range(3*N):
                if w[i]>0: O[i]=reach(kind,O[i],k,IDX[i],p[i,IDX[i]].mean(0)+D[i])
            P2=tips(kind,O)[k]; S2=[]; cut=False
            if _try<4:
                for x,y in st:
                    ov=wall-.03-float(P2[x:y+1,:,2].min())
                    if ov>.01: EX[(k,x)]=EX.get((k,x),0.)+ov; cut=True
                if cut: continue
            for x,y in st:
                h=P2[x:y+1][:,IDX[x]].mean(1); e=np.linalg.norm(h-np.median(h,0),axis=1)
                if e.max()>.045:
                    cut=True
                    if e[0]>=e[-1]: x+=1
                    else: y-=1
                if y-x>=3: S2.append((x,y))
            if not cut: break
            st=S2
        P2=tips(kind,O)[k]; rep.append((k,[(x-N,y-N) for x,y in st if N<=x<2*N],round(float(max([np.linalg.norm((P2[x:y+1][:,IDX[x]].mean(1)-P2[x:y+1][:,IDX[x]].mean(1).mean(0))[:,:3],axis=1).max() for x,y in st] or [0])),3)))
    for k in P:
        P2=tips(kind,O)[k]; dip=np.maximum(0,wall-.03-P2[:,:,2].min(1)); dip=gaussian_filter1d(np.maximum.reduce([np.roll(dip,j) for j in(-2,-1,0,1,2)]),1.2)
        for i in np.nonzero(dip>.004)[0]: idx=np.argsort(P2[i,:,2])[:2]; O[i]=reach(kind,O[i],k,idx,P2[i,idx].mean(0)+[0,0,dip[i]])
    O=unflip(kind,O,rep,N)
    O[:,:3]-=tr; O=O[N:2*N]; f=feats(kind,np.concatenate([O,O[:1]])); s_=np.linalg.norm(np.diff(f,axis=0),axis=1); PF=tips(kind,np.concatenate([O]*3)); thr=min(float((x[:,:,2]-wall).min()) for x in PF.values()); r=dict(through_wall=thr,name='Climb_'+{'W':'Up','S':'Down','A':'Left','D':'Right'}[d],frames=N,period=T,speed=float(np.hypot(*v)),holds=rep,wall_z=float(wall),pushed=pen,seam=s_[-1],step=(np.median(s_),s_.max()),slide=None,low=0.)
    E_=tips(kind,O+np.pad(tr[N:2*N],((0,0),(0,O.shape[1]-3)))); r['hold_final']=max([float(np.linalg.norm(E_[k][x:y+1][:,ix].mean(1)-np.median(E_[k][x:y+1][:,ix].mean(1),0),axis=1).max()) for k,st,_ in rep for x,y in st if x>=0 and y<N for ix in[np.argsort(np.median(E_[k][x:y+1,:,2],0))[:2]]] or [0]); print({k:(round(float(x),3) if isinstance(x,(float,np.floating)) else x) for k,x in r.items()},flush=True); return dict(kind=kind,name=r['name'],Q=O,fps=60*N/T,loop=True,speed=r['speed'],dir=v,priority='Movement',rep=r,src=(a,b),wall=float(wall))
import export_rbx; HIP={k:export_rbx.REST[k] for k in('R6','R15')}
if __name__=='__main__': kind=sys.argv[1]; pickle.dump([make_climb(kind,d) for d in 'WADS'],open(f'mv/loops_{kind}_Climb.pkl','wb'))
