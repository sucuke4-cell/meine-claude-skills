"""angle between the measured nose direction and the head of the rebuild, before and after"""
from headapply import *
for k in(KA or('R6','R15')):
    r=[]
    for d in(D,'mv/'):
        z=dict(np.load(d+f'full_{k}.npz')); W=np.array(world(k,z['G'])[0]); h=FT[k].rig.idx['Head']
        if not r: A,ok=measured2(k,z,W); M=euler(np.nan_to_num(A)).as_matrix()
        a=np.degrees(np.arccos(np.clip((M[:,:,2]*W[:,h,:,2]).sum(1),-1,1)))[ok]; r.append(np.percentile(a,[50,90]).round(1))
    print(k,'measured frames',ok.mean().round(3),'head direction error deg median/p90 before',r[0],'after',r[1])
