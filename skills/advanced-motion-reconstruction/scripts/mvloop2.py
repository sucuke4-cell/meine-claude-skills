"""gait loops from ONE real, continuous cycle of the cleaned whole track (cross-fade only at the seam). Mixing two cycles by regression made limbs switch between both.
python mvloop2.py KIND GAIT T  -> replaces a loop in loops_KIND_GAIT.pkl when the new one is calmer"""
from mvloops import *
from scipy.spatial.transform import Slerp
def blendq(A,B,u,n):
    O=A*(1-u)+B*u
    for j in range(n): s=slice(3+3*j,6+3*j); a_=R.from_rotvec(A[s]); O[s]=(a_*R.from_rotvec((a_.inv()*R.from_rotvec(B[s])).as_rotvec()*u)).as_rotvec()
    return O
def cyc(kind,name,G,a,b,k,T,v,X=7,head=5):
    n=FT[kind].rig.n; at=lambda x:blendq(G[int(x)],G[min(int(x)+1,len(G)-1)],x-int(x),n); F=feats(kind,G[a:b+6]); N=int(round(T)); best=[]
    for s in range(a+head,max(a+head+1,int(b+3-T-X)+1)):
        i=s-a; e=[np.linalg.norm(F[min(i+j,len(F)-1)]-F[min(int(round(i+j+T)),len(F)-1)]) for j in range(X)]; best.append((np.mean(e)+.004*abs(s+T/2-(a+b)/2),s))
    sc,s=min(best); L=[]; 
    for j in range(N):
        t=j*T/N; q=at(s+t)
        if t<X and s+t+T<len(G)-1: u=(t+.5)/X; u=u*u*(3-2*u); q=blendq(at(s+t+T),q,u,n)
        L.append(q)
    L=np.array(L); d=keydir(k); sp=float(v@d); R3=np.concatenate([L]*3)
    for _ in range(2):
        W,X_=world(kind,R3); lo=soles(kind,W,X_)[1].min(1); R3[:,1]-=floorshift(lo) if MVSRC else gaussian_filter1d(np.clip(minimum_filter1d(lo,9),-1,1),4,mode='wrap')
    tr=np.outer(np.arange(3*N)-N,d)*sp*T/N/60; Wd=R3.copy(); Wd[:,0]+=tr[:,0]; Wd[:,2]+=tr[:,1]; ST,P,lo,_s=stances(kind,Wd,v=v); Pn,ST=pintrim(kind,Wd,ST); sl,mn=slide(kind,Pn,ST); O=Pn.copy(); O[:,0]-=tr[:,0]; O[:,2]-=tr[:,1]; O=O[N:2*N]
    st=np.linalg.norm(np.diff(feats(kind,np.concatenate([O,O[:1]])),axis=0),axis=1)
    return dict(kind=kind,name=name,Q=O,fps=60*N/T,loop=True,speed=sp,dir=d,priority='Movement',src=(a,b),start=s,L=L,rep=dict(name=name,frames=N,period=T,speed=sp,slide=max(sl) if sl else None,low=mn,seam=st[-1],step=(np.median(st),st.max()),cyclediff=float(sc),stances=[[(x-N,y-N) for x,y in q if N<=x<2*N] for q in ST],method='one cycle'))
def jerk(c):
    """largest change of the per-frame step over the closed loop: a real fast swing is fast AND smooth, a tracking jump is not"""
    Q=c['Q']; f=feats(c['kind'],np.concatenate([Q[-2:],Q,Q[:2]])); return float(np.linalg.norm(np.diff(f,2,axis=0),axis=1).max())
if __name__=='__main__':
    kind,g,T=sys.argv[1],sys.argv[2],float(sys.argv[3]); z=np.load(f'mv/full_{kind}.npz'); G=z['G']; yaw=np.load(f'mv/tr_{kind}.npy'); ry=lambda a,b:abs(np.median(yaw[(yaw[:,0]>=a+5)&(yaw[:,0]<=b),3])*60*57.3)
    p=f'mv/loops_{kind}_{g}.pkl'; old={c['name']:c for c in pickle.load(open(p,'rb'))}; new={}
    for a,b,n,k in TL[kind]:
        if n!=g or b+5<a+T or (ry(a,b)>25 and g!='Sprint'): continue
        nm=f'{g}_{k.replace("+","")}'; v,_=travel_speed(kind,a+6,b-1,k)
        for X in(3,5,8,11): new.setdefault(nm,[]).append(cyc(kind,nm,G,a,b,k,T,v,X=X))
    from loopcost import cost; out={}
    for nm in {**old,**new}:
        o=old.get(nm); cand=([o]+o.pop('alts',[]) if o else [])+new.get(nm,[]); sc=[(cost(c)+1.*jerk(c)+.5*max(0,c['rep']['seam']-1.4*c['rep']['step'][1]),j) for j,c in enumerate(cand)]; best=min(sc)[1]; w=cand[best]
        out[nm]=w; r=w['rep']; print(nm,'cost+jerk of all versions',[round(x,2) for x,_ in sc],'->',best,r.get('method','mix'),'jerk',round(jerk(w),2),w['src'],'speed',round(w['speed'],1),'slide %',None if r['slide'] is None else round(float(r['slide']),2),'seam/med/max',[round(float(x),2) for x in(r['seam'],*r['step'])],flush=True)
    pickle.dump(list(out.values()),open(p,'wb'))
