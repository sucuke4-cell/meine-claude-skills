"""loops where the video shows less than one cycle or no cycle at all. python mvcyc.py KIND -> loops_KIND_{Crouch,Idle,Fly}.pkl
Crouch: 33 frames per direction, one cycle is ~45: the rest comes from the mirrored opposite direction (phase by comparison, checked against the running gait clock).
Idle/Fly: the calm part of the segment, closed by a cross-fade."""
from mvloops import *; from mirror import mir; import mvloops; _av=sys.argv; import loopcost as LC; sys.argv=_av
def jerk_(c): Q=c['Q']; f=feats(c['kind'],np.concatenate([Q[-2:],Q,Q[:2]])); return float(np.linalg.norm(np.diff(f,2,axis=0),axis=1).max())
kind=sys.argv[1]; ref=reference(kind); D=hload(kind); T=float(sys.argv[2]) if len(sys.argv)>2 else 45.5
seg=[t for t in TL[kind] if t[2]=='Crouch' and t[0]<3150 and t[3]!='Ct']; tr={t[3].replace('+Ct','').replace('+',''):t for t in seg}; sk=5; out=[]
def src(k): a,b=tr[k][:2]; fr,Q,c=track(kind,a+1,b+1,D); return fr,Q,c
long=[c for c in pickle.load(open(f'mv/loops_{kind}_Crouch.pkl','rb')) if c['src'][0]==3228]
if not long:
    t=[t for t in TL[kind] if t[2]=='Crouch' and t[1]-t[0]>200][0]; long=[make(kind,'Crouch_W',t[0],t[1]-6,'W+Ct',T,ref)]
if "calm" not in sys.argv: pass
c=long[0]; c['name']='Crouch_W'; out.append(c)
print('Crouch_W',c['rep']['frames'],round(c['speed'],1),c['rep']['slide'],c['rep']['step'])
OPP={'WD':'WA','D':'A','SD':'AS','S':'S'}; OPP.update({v:k for k,v in OPP.items()})
for k in tr:
    if k=='W': continue
    a,b,_,ks=tr[k]; fr,Q,cc=src(k); f2,Q2,c2=src(OPP[k]); Qm=mir(kind,Q2); p1=(fr-(fr[0]+sk)).astype(float); p2=(f2-(fr[0]+sk)).astype(float); A=feats(kind,Q); B=feats(kind,Qm); best=[]
    use1=fr>=fr[0]+sk; use2=f2>=f2[0]+sk
    for sh in np.arange(0,T,1.):
        d=(p1[:,None]-(p2[None]+sh)+T/2)%T-T/2; I,J=np.nonzero((abs(d)<.6)&use1[:,None]&use2[None]); 
        if len(I)>=10: best.append((np.median(np.linalg.norm(A[I]-B[J],axis=1)),sh,len(I)))
    best.sort(); near=[x for x in best if abs((x[1]-T/2+T/2)%T-T/2)<=6]; pick=near[0] if near and near[0][0]<best[0][0]*1.35 else best[0]
    if OPP[k]==k: pick=(pick[0],T/2,pick[2])   # own mirror image: exactly half a cycle later
    dp=np.median(Q[use1][:,:3],0)-np.median(Qm[use2][:,:3],0); Qm[:,:3]+=dp; w=conf(c2)*np.clip(np.minimum(f2-f2[0]-sk+3,f2[-1]-f2+3)/6.,.02,1)*use2
    V=[]
    for g_ in(.6,.2,.06,.02):   # how much the mirrored opposite direction may say where own frames exist: the version closest to the film wins
        try: z_=make(kind,'Crouch_'+k,a+1,b-3,ks,T,ref,skip=sk,pool=(p2+pick[1],Qm,w*g_)); z_['src']=(a,b); V.append((LC.cost(z_)+jerk_(z_),g_,z_))
        except Exception as e: print('failed',k,g_,e)
    V.sort(key=lambda t:t[0]); print([(round(x[0],2),x[1]) for x in sorted(V,key=lambda t:-t[1])]); z=V[0][2]; z['src']=(a+1,b-3); z['rep']['mirror_pool']=(OPP[k],float(pick[0]),float(pick[1])); r=z['rep']; out.append(z)
    print(z['name'],'mirror',pick,'best',best[0],'speed',round(r['speed'],1),'slide',r['slide'] and round(float(r['slide']),2),'seam/med/max',[round(float(x),2) for x in(r['seam'],*r['step'])],flush=True)
for c in out: c.pop('raw',None)
pickle.dump(out,open(f'mv/loops_{kind}_Crouch.pkl','wb'))
# calm loops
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
