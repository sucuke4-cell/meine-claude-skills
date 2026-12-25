# jumps.py bones.json cam-cuts(comma) : where the body jumps although the camera does not cut
import json,sys,numpy as np
F=json.load(open(sys.argv[1])); cuts=[float(x) for x in sys.argv[2].split(',') if x]; N=[n for n in F[0]['J']]
P=np.array([[f['J'][n][12:15] for n in N] for f in F]); T=np.array([f['t'] for f in F]); V=np.linalg.norm(np.diff(P,axis=0),axis=2)
for i in range(2,len(V)-2):
    b=np.median(np.r_[V[i-2:i],V[i+1:i+3]],axis=0); e=(V[i]-b)
    if e.max()>.9 or np.median(e)>.45:
        c=any(T[i]-1e-3<=q<=T[i+1]+1e-3 for q in cuts); print('%6.2f-%5.2f  median %.2f  max %.2f %s %s'%(T[i],T[i+1],np.median(e),e.max(),N[int(e.argmax())],'(camera cut)' if c else '<<<'))
