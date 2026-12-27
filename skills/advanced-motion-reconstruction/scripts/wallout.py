"""last climb step: a swinging hand or foot that still dips into the wall is led around it on a soft curve (the correction starts and ends slowly). python wallout.py KIND"""
import sys; WO=sys.argv[:]; sys.argv=['x']; from kinkfix import *; from mvclimb import tips,reach
def wallout(k,Q,wall,sig=2.2,lim=.03):
    N=len(Q); O=np.concatenate([Q]*3)
    for n in('LH','RH','LF','RF'):
        for _ in range(4):
            P=tips(k,O)[n]; dip=np.maximum(0,wall-lim-P[:,:,2].min(1)); 
            if dip.max()<.01: break
            m=np.maximum.reduce([np.roll(dip,j) for j in range(-3,4)]); m=gaussian_filter1d(m,sig,mode='wrap')
            for i in np.nonzero(m>.004)[0]:
                if N-9<=i<2*N+9: ix=np.argsort(P[i,:,2])[:2]; O[i]=reach(k,O[i],n,ix,P[i,ix].mean(0)+[0,0,m[i]])
        O=np.concatenate([O[N:2*N]]*3)
    return O[N:2*N]
if __name__=='__main__':
    for k in WO[1:]:
        p=f'mv/loops_{k}_Climb.pkl'; C=pickle.load(open(p,'rb'))
        for c in C:
            w=c['wall']; d=lambda Q:min(float((x[:,:,2]-w).min()) for x in tips(k,Q).values()); a=d(c['Q'])
            if a>-.05: print(k,c['name'],'ok %.3f'%a); continue
            Q=wallout(k,c['Q'].copy(),w); print(k,c['name'],'deepest in the wall %.2f -> %.2f'%(a,d(Q)),'worst step change %.2f -> %.2f'%(change(k,c['Q']).max(),change(k,Q).max())); c['Q']=Q; c['rep']['through_wall']=d(Q)
        pickle.dump(C,open(p,'wb'))
