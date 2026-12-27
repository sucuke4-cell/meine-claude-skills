"""last pass over the loops: (1) direction with tracking jumps -> mirrored opposite direction when that one is clearly smoother (named in the report), (2) knee pop at toe-off: small cyclic smoothing + wider ease of the foot pin.
python mvpolish.py KIND"""
from mvloop2 import *; from mirror import mir
kind=sys.argv[1]; n=FT[kind].rig.n
def smooth(Q,sg):
    N=len(Q); O=Q.copy(); t=np.arange(-3,4); w=np.exp(-.5*(t/sg)**2); w/=w.sum()
    for j in range(n):
        q=R.from_rotvec(Q[:,3+3*j:6+3*j])
        for k in range(N): c=q[k]; O[k,3+3*j:6+3*j]=(c*R.from_rotvec((w[:,None]*(c.inv()*q[(k+t)%N]).as_rotvec()).sum(0))).as_rotvec()
    X=[0,1,2]+list(range(3+3*n,Q.shape[1])); O[:,X]=sum(wi*np.roll(Q[:,X],-ti,0) for ti,wi in zip(t,w)); return O
def repin(c,Q,ease):
    N=len(Q); d=np.array(c['dir']); tr=np.outer(np.arange(3*N)-N,d)*c['speed']/c['fps']; Wd=np.concatenate([Q]*3); Wd[:,0]+=tr[:,0]; Wd[:,2]+=tr[:,1]; ST=[[(a+N*k,b+N*k) for k in(-1,0,1,2) for a,b in s if a+N*k>=0 and b+N*k<3*N] for s in [[(x+N,y+N) for x,y in q] for q in c['rep']['stances']]]
    import mvloops; o=mvloops.pin; mvloops.pin=lambda k_,q_,s_:o(k_,q_,s_,ease)
    try: P,ST=pintrim(kind,Wd,ST)
    finally: mvloops.pin=o
    sl,mn=slide(kind,P,ST); P=P.copy(); P[:,0]-=tr[:,0]; P[:,2]-=tr[:,1]; return P[N:2*N],(max(sl) if sl else None),mn
OPP={'A':'D','D':'A'}; from loopcost import cost
for g in('Walk','Run','Sprint','Crouch'):
    p=f'mv/loops_{kind}_{g}.pkl'; C=pickle.load(open(p,'rb')); by={''.join(sorted(c['name'].split('_')[1])):c for c in C}; J={k:jerk(c) for k,c in by.items()}; out=[]
    for c in C:
        k=''.join(sorted(c['name'].split('_')[1])); o=''.join(sorted(OPP.get(x,x) for x in k)); j0=J[k]; note=''
        if j0>.6 and o in by and o!=k and J[o]<.7*j0:
            z=by[o]; m_={**c,'Q':mir(kind,z['Q']),'fps':z['fps'],'rep':{**z['rep'],'name':c['name'],'mirrored_from':z['name'],'stances':z['rep']['stances'][::-1]}}; 
            if cost(m_)<cost(c)+.1: c=m_; note='mirrored '+z['name']   # only when the film does not contradict
        best=(jerk(c),c['Q'],c['rep']['slide'],c['rep']['low'],'as is')
        if best[0]>(.75 if MVSRC else .45 if kind=='R15' else .5) and c.get('dir') is not None and 'stances' in c['rep']:
            for sg,e in((.7,6),(.9,6),(1.1,7)):
                Q,sl,mn=repin(c,smooth(c['Q'],sg),e); j=jerk({**c,'Q':Q})
                if j<best[0]*.93 and(sl is None or sl<1.0) and cost({**c,'Q':Q})<cost(c)+.12: best=(j,Q,sl,mn,f'smooth {sg}')
        c={**c,'Q':best[1]}; st=np.linalg.norm(np.diff(feats(kind,np.concatenate([c['Q'],c['Q'][:1]])),axis=0),axis=1); c['rep']={**c['rep'],'slide':best[2],'low':best[3],'jerk':best[0],'polish':best[4],'seam':st[-1],'step':(np.median(st),st.max())}; out.append(c); print(c['name'],round(j0,2),'->',round(best[0],2),best[4],note,'slide',best[2] if best[2] is None else round(float(best[2]),2),'max step',round(float(st.max()),2),'speed',round(float(c['speed']),1),flush=True)
    pickle.dump(out,open(p,'wb'))
