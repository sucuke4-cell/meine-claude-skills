"""biggest step per frame of a loop: which part jumps. python stepsee.py KIND NAME.."""
import sys; ST=sys.argv[:]; sys.argv=['x']; from mvloops import *; import pickle,glob
k=ST[1]; r=FT[k].rig
for g in('Walk','Run','Sprint','Crouch','Climb','Fly','Idle'):
    for c in pickle.load(open(f'mv/loops_{k}_{g}.pkl','rb')):
        if len(ST)>2 and c['name'] not in ST[2:]: continue
        W,T=world(k,c['Q']); W=np.array(W); T=np.array(T); s=T[:,:,None]+.7*np.swapaxes(W,2,3)*1.; s=np.concatenate([s,s[:3]]); v=np.diff(s,axis=0); a=np.linalg.norm(np.diff(v,axis=0),axis=-1).max(2)   # change of the step, per part
        i,p=np.unravel_index(a.argmax(),a.shape); m=np.sort(a.max(1))[::-1]; print(f"{c['name']:13} N {len(c['Q'])} src {c.get('src')} worst change {a.max():.2f} at {(i+1)%len(c['Q'])} {r.names[p]}, next {m[1:5].round(2)}, median {np.median(a.max(1)):.2f}")
