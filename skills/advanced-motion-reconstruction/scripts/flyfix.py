"""lying flight: starts from a straight body instead of a gait pose. python flyfix.py KIND in.npz out.npz a b [step]
key frames: grid of (torso pitch, hip angle, leg spread) with the arms kept in the world; then neighbours from both sides"""
import sys; BB=sys.argv[:]; import refit; import hop as H; from hop import *; sys.argv=BB; import time
rx=lambda a:R.from_euler('x',a,degrees=True)
refit.SO.FLY[0]=True
class MV(refit.MV):
    def ch(s,q,small=None):
        La=lab(s,q,s.main,MBX,.5,False)[0]; La[La==7]=0; return refit.chamferm(La,*s.ob[0],w6=.7),refit.chamfer(lab(s,q,s.small if small is None else small,IBX,1.,True)[0],*s.ob[1])
def straight(S,q,dp,hip,knee,neck,roll=0.):
    """same upper torso (turned by dp), everything below in one line, arms keep their world direction, head looks along the flight"""
    r=S.rig; W,T=S.fk(q); W=[R.from_matrix(w) for w in np.array(W)]; ix=r.idx; N={}; ut=W[ix['UpperTorso']]*rx(dp); N['UpperTorso']=ut; N['LowerTorso']=ut
    for s in('Left','Right'):
        N[s+'UpperLeg']=ut*rx(hip); N[s+'LowerLeg']=N[s+'UpperLeg']*rx(-knee); N[s+'Foot']=N[s+'LowerLeg']
        for p in('UpperArm','LowerArm','Hand'): N[s+p]=W[ix[s+p]]
    N['Head']=ut*rx(neck); o=q.copy(); o[3:6]=N['LowerTorso'].as_rotvec()
    for n in r.names[1:]: k=ix[n]; o[3+3*k:6+3*k]=(N[r.names[r.par[k]]].inv()*N[n]).as_rotvec()
    W2,T2=S.fk(o); o[:3]+=np.array(T)[ix['UpperTorso']]-np.array(T2)[ix['UpperTorso']]; return o
def straight6(S,q,dp,hip,neck,spread=0.):
    """R6: torso turned by dp, both legs in line behind it, arms keep their world direction"""
    r=S.rig; W,T=S.fk(q); W=[R.from_matrix(w) for w in np.array(W)]; ix=r.idx; N={}; ut=W[ix['Torso']]*rx(dp); N['Torso']=ut; N['Head']=ut*rx(neck)
    for j,s in enumerate(('Left','Right')): N[s+' Leg']=ut*rx(hip+(spread if j else -spread)); N[s+' Arm']=W[ix[s+' Arm']]
    o=q.copy(); o[3:6]=ut.as_rotvec()
    for n in r.names[1:]: k=ix[n]; o[3+3*k:6+3*k]=(N[r.names[r.par[k]]].inv()*N[n]).as_rotvec()
    W2,T2=S.fk(o); o[:3]+=np.array(T)[ix['Torso']]-np.array(T2)[ix['Torso']]; return o
def superman(S,q,M,p,roll,yaw,ra,la,neck):
    """R6 fast flight: torso lies, legs and left arm in line with it, right arm reaches forward, head looks ahead"""
    r=S.rig; W,T=S.fk(q); ix=r.idx; N={}; ut=R.from_matrix(M)*R.from_euler('y',yaw,degrees=True)*R.from_euler('z',roll,degrees=True)*rx(-p); N['Torso']=ut; N['Head']=ut*rx(neck); N['Left Arm']=ut*rx(la); N['Right Arm']=ut*rx(ra); N['Left Leg']=ut; N['Right Leg']=ut
    o=q.copy(); o[3:6]=ut.as_rotvec(); o[3+3*r.n:]=0
    for n in r.names[1:]: k=ix[n]; o[3+3*k:6+3*k]=(N[r.names[r.par[k]]].inv()*N[n]).as_rotvec()
    W2,T2=S.fk(o); o[:3]+=np.array(T)[ix['Torso']]-np.array(T2)[ix['Torso']]; return o
def cands(S,b):
    if S.rig.n==15: return [straight(S,b,dp,hip,kn,nk) for dp in(-30,-20,-10,0,10,20) for hip in(-20,0,20) for kn in(5,30) for nk in(0,60)]
    M=frm(Z,S.i)[1]; return [superman(S,b,M,p,rl,yw,ra,la,60) for p in(55,70,85) for rl in(-40,-20,0,20,40) for yw in(-20,0,20) for ra in(150,180) for la in(0,25)]
def best(S,q0,nb=(),full=True):
    P=[]
    def add(q): c=S.ch(q); P.append((sum(c),q,c))
    add(q0)
    if full and S.rig.n!=15: q,_=S.fit([q0],levels=LV); add(q)
    for q in nb: q,_=S.fit([q],levels=LV); add(q)
    if full:
        A=[]
        for b in [min(P,key=lambda t:t[0])[1]]:
            for q in cands(S,b): A.append((sum(S.ch(q)),q))
        A.sort(key=lambda t:t[0])
        for _,q in A[:7]: q,_=S.fit([q],levels=((.25,1.6,8),)+tuple(LV)); add(q)
        for t in range(12): b=sorted(P,key=lambda t:t[0])[t%3][1]; _,M,_p=frm(Z,S.i); q,_=S.fit([pert(S,b,np.random.default_rng(S.i*50+t),M,.6)],levels=LV); add(q)
    P.sort(key=lambda t:t[0]); return P[0]
def key(a): k,i,im,q=a; S=MV(k,Z); S.at(im,i,RA.u_(k,i)); return i,best(S,q)
def mid(a): k,i,im,q,nb,full=a; S=MV(k,Z); S.at(im,i,RA.u_(k,i)); return i,best(S,q,nb,full)
if __name__=='__main__':
    AA=BB; K,src,out,a,b=AA[1],AA[2],AA[3],int(AA[4]),int(AA[5]); st=int(AA[6]) if len(AA)>6 else 6; Z=loadz(K); H.ZZ={K:Z}; import mvcam; mvcam.worldcam(K,float(np.load(f'fit/fy0_{K}.npy'))); r=np.load(src); D={int(i):(sum(c),q,c) for i,q,c in zip(r['fr'],r['Q'],r['c'])}; t=time.time(); FR=[i for i in range(a,b+1) if i in D]; KY=FR[::st]
    old=np.array([D[i][0] for i in FR]); IM=dict((i,im.copy()) for i,im in frames(K,FR)); print('old',old.mean().round(2),old.max().round(2),flush=True)
    with mp.get_context('fork').Pool(4) as p:
        for i,x in p.imap_unordered(key,[(K,i,IM[i],D[i][1]) for i in KY]): print(i,'%.2f -> %.2f'%(D[i][0],x[0]),end=' ',flush=True); D[i]=x
        print(round((time.time()-t)/60,1),'min',flush=True)
        for rd in range(2):
            J=[(K,i,IM[i],D[i][1],[conv(Z,D[j][1],j,i) for j in KY if j!=i and abs(j-i)<=2*st],False) for i in KY]
            for i,x in p.imap_unordered(mid,J): D[i]=x
        for d in(st//2,1,1,1):
            J=[(K,i,IM[i],D[i][1],[conv(Z,D[j][1],j,i) for j in sorted(KY if d>1 else FR,key=lambda j:(abs(j-i)<(1 if d>1 else 1),abs(j-i),D[j][0]))[:(2 if d>1 else 3)] if j!=i],False) for i in FR if d==1 or i not in KY]
            for i,x in p.imap_unordered(mid,J): D[i]=x
            print('pass',np.mean([D[i][0] for i in FR]).round(3),np.max([D[i][0] for i in FR]).round(2),round((time.time()-t)/60,1),'min',flush=True)
    np.savez(out,fr=np.array(FR),Q=np.array([D[i][1] for i in FR]),c=np.array([D[i][2] for i in FR])); print('done')
