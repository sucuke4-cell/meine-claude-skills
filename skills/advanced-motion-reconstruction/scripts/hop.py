"""long search for key frames: python hop.py KIND "[frames]" in.npz out.npz [hops] [passes]. basin hopping on root distance / body pitch / waist / limbs; between passes neighbours exchange their poses"""
import sys; AA=sys.argv; import refit; from refit import *; sys.argv=AA; import refitall as RA
LV=((.25,1.6,8),(.5,.9,8))
def pert(S,q,rng,M,s=1.):
    q=q.copy(); r=S.rig; f=M@np.array([0,0,-1.]); rt=M@np.array([1.,0,0]); m=rng.integers(0,4)
    q[:3]+=f*rng.normal(0,.45*s)+np.array([0,1,0])*rng.normal(0,.12*s)
    a=rng.normal(0,10*s); q[3:6]=(R.from_rotvec(rt*np.radians(a))*R.from_rotvec(q[3:6])).as_rotvec()
    if S.kind=='R15':
        u=r.idx['UpperTorso']; q[3+3*u:6+3*u]=(R.from_rotvec(np.radians(rng.normal(0,8*s,3)))*R.from_rotvec(q[3+3*u:6+3*u])).as_rotvec()
        if m>0:
            for U,e,h,leg,sd in S.L:
                if (m==1 and leg) or (m==2 and not leg) or m==3: q[3+3*U:6+3*U]=(R.from_rotvec(q[3+3*U:6+3*U])*R.from_rotvec(rng.normal(0,.3*s,3))).as_rotvec(); q[3+3*e]+=rng.normal(0,.5*s); q[3+3*h]+=rng.normal(0,.3*s)
    elif m>0:
        for U,e,h,leg,sd in S.L: q[3+3*U:6+3*U]=(R.from_rotvec(q[3+3*U:6+3*U])*R.from_rotvec(rng.normal(0,.25*s,3))).as_rotvec(); j=S.nr+3*(U-1); q[j:j+3]+=rng.normal(0,.12*s,3)
    return q
def hop(S,z,i,starts,n,seed=0,big=2):
    rng=np.random.default_rng(seed+i); _,M,_p=frm(z,i); P=[]
    def add(q): q,_=S.fit([q],levels=LV); c=S.ch(q); P.append((sum(c)+.0*0,q,c)); P.sort(key=lambda t:t[0]); del P[4:]
    for q in starts: add(q)
    for t in range(n):
        if t%12==5 and t<big*12: add(S.limbs(P[0][1],60,seed+t)); continue
        add(pert(S,P[0 if t%3 else min(len(P)-1,t//3%4)][1],rng,M,1. if t<n*.5 else .5))
    return P[0]
def jb(a): k,i,img,st,n,sd=a; S=MV(k,ZZ[k]); S.at(img,i,RA.u_(k,i)); return i,hop(S,ZZ[k],i,st,n,sd)
def conv(z,q,i,j):
    """pose of frame i put into the root frame of frame j"""
    _,A,pa=frm(z,i); _,B,pb=frm(z,j); M=B@A.T; o=q.copy(); o[:3]=M@(q[:3]-pa)+pb; o[3:6]=(R.from_matrix(M)*R.from_rotvec(q[3:6])).as_rotvec(); return o
if __name__=='__main__':
    K=AA[1]; FR=eval(AA[2]); ZZ={K:loadz(K)}; z=ZZ[K]; r=np.load(AA[3]); D=dict(zip(r['fr'].tolist(),r['Q'])); n=int(AA[5]) if len(AA)>5 else 36; ps=int(AA[6]) if len(AA)>6 else 2; IM=dict(frames(K,FR)); B={}; import time; t0=time.time()
    with mp.get_context('fork').Pool(4) as p:
        for q_ in range(ps):
            J=[]
            for i in FR:
                st=[B[i][1]] if i in B else [D[i]]; nb=sorted(FR,key=lambda j:abs(j-i))[1:3] if B else []; st+=[conv(z,B[j][1],j,i) for j in nb]
                if not B:
                    _,M,_p=frm(z,i); q=D[i].copy(); q[:3]+=M@np.array([0,0,-1.2]); st.append(q)
                J.append((K,i,IM[i],st,n if q_==0 else n//2,q_*100))
            for i,b in p.imap_unordered(jb,J,1):
                if i not in B or b[0]<B[i][0]: B[i]=b
            print('pass',q_,round(time.time()-t0),'s',{i:(round(B[i][0],2),)+tuple(np.round(B[i][2],2).tolist()) for i in FR},flush=True)
    for i in FR: _,M,ps_=frm(z,i); print(i,'root local',(M.T@(B[i][1][:3]-ps_)).round(2),'body',R.from_matrix(M.T@R.from_rotvec(B[i][1][3:6]).as_matrix()).as_euler('YXZ',degrees=True).round(0))
    np.savez(AA[4],fr=np.array(FR),Q=np.array([B[i][1] for i in FR]),c=np.array([B[i][2] for i in FR]))
