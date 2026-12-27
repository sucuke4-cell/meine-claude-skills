"""Idle and flight loops: the calm part of the segment, closed by a cross-fade. python mvcalm.py KIND"""
from mvloops import *; kind=sys.argv[1]
z=dict(np.load(f'mv/full_{kind}.npz')); f0=int(z['fr'][0])
def blend(A,B,u):
    O=A*(1-u)+B*u; n=FT[kind].rig.n
    for j in range(n+0): s=slice(3+3*j,6+3*j); a_=R.from_rotvec(A[s]); O[s]=(a_*R.from_rotvec((a_.inv()*R.from_rotvec(B[s])).as_rotvec()*u)).as_rotvec()
    return O
def closed(name,a,b,X,pr):
    G=z['G'][a-f0:b-f0+1].copy(); N=len(G)-X; L=G[:N].copy()
    for i in range(X): u=(i+.5)/X; u=u*u*(3-2*u); L[i]=blend(G[N+i],G[i],u)
    st=np.linalg.norm(np.diff(feats(kind,np.concatenate([L,L[:1]])),axis=0),axis=1); print(name,N,'seam/med/max',[round(float(x),3) for x in(st[-1],np.median(st),st.max())]); return dict(kind=kind,name=name,Q=L,fps=60.,loop=True,speed=0.,dir=None,priority=pr,src=(a,b),rep=dict(frames=N,step=(np.median(st),st.max()),seam=st[-1]))
pickle.dump([closed('Idle',0,88,24,'Idle')],open(f'mv/loops_{kind}_Idle.pkl','wb')); F=[]
for a,b,n,k in TL[kind]:
    if n=='Fly' and b-a>=30 and not(k=='Sp' and a>5000) and not (k=='' and a>5000):
        nm={'':'Hover','Sp':'Up','Ct':'Down','W+Sh':'Fast','W+Ct':'DownFwd'}.get(k,k); s=18 if b-a<60 else 24
        F.append(closed('Fly_'+nm,a+s,b-1,min(12,(b-a-s)//3),'Movement'))
pickle.dump(F,open(f'mv/loops_{kind}_Fly.pkl','wb'))
