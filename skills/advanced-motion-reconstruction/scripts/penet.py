"""interpenetration: share of a limb (outer 70 % of its length) that is deeper than .12 studs inside the torso. python penet.py KIND [clips.pkl]"""
import sys,pickle; from mvclean import *
def penet(kind,W,T):
    r=FT[kind].rig; W=np.array(W);T=np.array(T); g=np.linspace(-.45,.45,6); h=np.linspace(-.5,.2,8); P=np.array([[a,b,c] for a in g for b in h for c in g]); out={}
    tor=['Torso'] if kind=='R6' else ['UpperTorso','LowerTorso']; limbs=[n for n in r.names if n not in tor and n!='Head' and not(kind=='R15' and 'Upper' in n)]
    for n in limbs:
        k=r.idx[n]; X=np.einsum('fij,pj->fpi',W[:,k],P*r.size[k])+T[:,None,k]; ins=np.zeros(X.shape[:2],bool)
        for t in tor: j=r.idx[t]; L=np.einsum('fji,fpj->fpi',W[:,j],X-T[:,None,j]); ins|=(abs(L)<r.size[j]/2-.12).all(-1)
        out[n]=ins.mean(1)
    return out
def runs(b,gap=3):
    g=[]
    for i in np.nonzero(b)[0]:
        if g and i-g[-1][1]<=gap: g[-1][1]=int(i)
        else: g.append([int(i),int(i)])
    return g
if __name__=='__main__':
    k=sys.argv[1]
    if len(sys.argv)>2:
        for c in pickle.load(open(sys.argv[2],'rb')):
            o=penet(k,c['W'],c['T']); b={n:round(float(v.max()),2) for n,v in o.items() if v.max()>.15}
            if b: print(k,c['name'],b)
    else:
        z=np.load(f'mv/full_{k}.npz'); W,T=world(k,z['G']); o=penet(k,W,T); f0=int(z['fr'][0]); m=np.max(list(o.values()),0); print(k,'frames with a limb >15% inside the torso:',int((m>.15).sum()),'of',len(m),'| >35%:',int((m>.35).sum()))
        for n,v in o.items(): print(n,[(a+f0,b+f0,round(float(v[a:b+1].max()),2)) for a,b in runs(v>.25)])
