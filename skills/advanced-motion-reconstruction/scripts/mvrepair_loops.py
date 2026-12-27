"""repair of hidden limbs in the finished cycle loops. python mvrepair_loops.py KIND"""
from hidden import *; from mvloops import soles; k=sys.argv[1]
for g in('Walk','Run','Sprint','Crouch','Climb'):
    p=f'mv/loops_{k}_{g}.pkl'; C=pickle.load(open(p,'rb'))
    for c in C:
        W,T=world(k,c['Q']); m=max(float(v.max()) for v in penet(k,W,T).values())
        if m>.38:   # the original itself pulls a leg up to ~25 % into the torso in every running step: that stays
            N=len(c['Q']); c['Q']=repair(k,np.concatenate([c['Q']]*3),verbose=False)[N:2*N]; W,T=world(k,c['Q']); print(k,c['name'],round(m,2),'->',round(max(float(v.max()) for v in penet(k,W,T).values()),2),'seam',round(float(np.linalg.norm(feats(k,c['Q'][-1:])-feats(k,c['Q'][:1]))),2),'lowest',round(float(soles(k,W,T)[1].min()),2)); c['rep']['repaired']=round(m,2)
    pickle.dump(C,open(p,'wb'))
