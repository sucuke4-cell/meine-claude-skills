from footlock import *
ST=[('Left',0,25,.0),('Left',48,54,.3),('Left',69,72,.5),('Left',94,103,.5),('Left',158,175,1.),('Left',188,243,0),
    ('Right',0,3,0),('Right',25,48,.0),('Right',72,75,.4),('Right',77,102,.15),('Right',160,175,.1),('Right',186,243,0)]
def sole(q,s): W,T=fk(q); k=r.idx[s+'Foot']; return T[k]-W[k]@[0,.15,0],W[k]
def steps(Q):
    # 180-187: legs measured wrong there (hidden); the steps back into the stance are rebuilt from the frames before and after, timing read from the video
    Q=Q.copy(); O=Q.copy()
    for s,a,t0,t1,b,h in(('Left',179,181.5,186.5,188,.3),('Right',179,179,186,188,.12)):
        pa,Ra=sole(O[a],s); pb,Rb=sole(np.mean(O[190:196],0),s); pb=np.mean([sole(q,s)[0] for q in O[190:196]],0); G=Slerp([0,1],R.from_matrix([Ra,sole(O[192],s)[1]])); pv=poles(O,s)
        if s=='Left': a=175; G0=G; pa=np.median([sole(q,s)[0] for q in O[158:176]],0); pa[1]=0; G=Slerp([0,.0001,1],R.from_matrix([Ra,Ra,sole(O[192],s)[1]])); G1=Slerp([175,179],R.from_matrix([sole(O[175],s)[1],Ra]))
        for i in range(a+1,b+2):
            t=np.clip((i-t0)/(t1-t0),0,1); e=t*t*(3-2*t); p=pa*(1-e)+pb*e; p[1]=max(p[1],0)+h*np.sin(np.pi*e); w=(i-a)/(b+2-a); Rf=(G1(i) if s=='Left' and i<179 else G(e)).as_matrix(); Q[i]=solve_leg(Q[i],s,p,Rf,pv[174 if s=='Left' else a]*(1-w)+pv[192]*w)
    return Q
Q=np.load('fit/Khead.npy'); from fit import kick_views; Q=steps(Q); O=lock(Q,ST,cams=[v.C for v in kick_views()]); np.save('fit/Klock.npy',O)
import feet; f=feet.foot(O)
for s in f: print(s,'low',(f[s][...,1].min(1)*100).round().astype(int).tolist())
for sd,a,b,_ in ST: c=f[sd].mean(1)[a:b+1][:,[0,2]]; print(sd,a,b,'max slide % body height',round(100*np.linalg.norm(c-c[0],axis=1).max()/5,2), 'moved from measured (studs)',np.round(np.abs(Q[a:b+1]-O[a:b+1]).max(),2))

for sd,a,b,_ in ST:
    D=[np.linalg.norm((sole(Q[i],sd)[0]-sole(O[i],sd)[0])[[0,2]]).round(1) for i in range(a,b+1)]; print(sd,a,'pin offset',[float(x) for x in D])
