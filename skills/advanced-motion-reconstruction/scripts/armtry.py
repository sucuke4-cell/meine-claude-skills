"""one limb of one frame: many throws around the whole range, cost of the picture for each. python armtry.py KIND frame LeftArm [n] [in.npz] -> best poses"""
import sys; AT=sys.argv[:]; sys.argv=['x']; from loopcost import *
CH={'Left Leg':('Left Leg',),'Right Leg':('Right Leg',),'Left Arm':('Left Arm',),'Right Arm':('Right Arm',),'LeftArm':('LeftUpperArm','LeftLowerArm','LeftHand'),'RightArm':('RightUpperArm','RightLowerArm','RightHand'),'LeftLeg':('LeftUpperLeg','LeftLowerLeg','LeftFoot'),'RightLeg':('RightUpperLeg','RightLowerLeg','RightFoot')}
if __name__=='__main__':
    k,f,l=AT[1],int(AT[2]),AT[3]; n=int(AT[4]) if len(AT)>4 else 1500; src=AT[5] if len(AT)>5 else 'fit/y5_R15.npz'
    S,Z,G,F,IM=ctx(k); s=np.load(src); i0=int(np.nonzero(s['fr']==f)[0][0]); q0=s['Q'][i0]; im=dict(frames(k,[f]))[f]; S.at(im,f,RA.u_(k,f)); js=[FT[k].rig.idx[x] for x in CH[l]]; c=lambda q:S.ch(q); print('start',np.round(c(q0),3),'pose',[np.degrees(q0[3+3*j:6+3*j]).round().tolist() for j in js])
    rg=np.random.default_rng(1); B=[(sum(c(q0)),q0)]
    for t in range(n):
        q=(B[0][1] if t%2 else q0).copy(); 
        if k=='R6':   # one block: turn over the whole range and slide in the joint
            j=js[0]; b=S.nr+3*(j-1); w=t<n*.5
            if not w: q=B[rg.integers(min(4,len(B)))][1].copy()
            g=1. if w else rg.choice([.08,.2,.4]); q[3+3*j:6+3*j]=(R.from_rotvec(q[3+3*j:6+3*j])*R.from_rotvec(rg.normal(0,1,3)*np.array([.9,.6,.7])*g)).as_rotvec(); q[b:b+3]+=rg.normal(0,1,3)*np.array([.2,.4,.4])*g; x=sum(c(q)); B.append((x,q)); B=sorted(B,key=lambda a:a[0])[:12]; continue
        if t<n*.6: e=rg.normal(0,1,9)*np.array([.9,.6,.7,.8,.02,.02,.3,.1,.1]); q=q0.copy()
        else: e=rg.normal(0,1,9)*np.array([.25,.2,.25,.3,.02,.02,.2,.1,.1])*rg.choice([.3,1,1]); q=B[rg.integers(min(4,len(B)))][1].copy()
        for m,j in enumerate(js): q[3+3*j:6+3*j]=(R.from_rotvec(q[3+3*j:6+3*j])*R.from_rotvec(e[3*m:3*m+3])).as_rotvec()
        x=sum(c(q)); B.append((x,q)); B=sorted(B,key=lambda a:a[0])[:12]
    for x,q in B[:5]: print(round(x,3),np.round(c(q),3),[np.degrees(q[3+3*j:6+3*j]).round().tolist() for j in js])
    s=dict(fr=np.array([f]),Q=B[0][1][None],c=np.array([c(B[0][1])])); np.savez('fit/try.npz',**s)
