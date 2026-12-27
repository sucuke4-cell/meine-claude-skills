from physmooth import *
CT=[('Left',8,24,'C'),('Left',48,53,'T'),('Left',96,104,'C'),('Left',159,180,'T'),('Left',193,215,'C'),
    ('Right',0,4,'C'),('Right',26,50,'C'),('Right',73,93,'C'),('Right',96,99,'T'),('Right',159,174,'T'),('Right',178,182,'C'),('Right',188,215,'C')]
def dist(CT,cen,X,t):
    for (s,a,b,pv),c in zip(CT,cen.values()):
        k=r.idx[s+'Foot']; P=np.array([point(X[i],k,pivot(k,pv))[0]+[0,0,t[i]] for i in range(a,b+1)]); print(s,a,b,pv,'spread x z y',(P-c).std(0)[[0,2,1]].round(3),'max',np.abs(P-c).max(0)[[0,2,1]].round(3),'mean y',P[:,1].mean().round(2))
def exact(X,t,cen,ease=4):
    """last touch: contact points exactly on their spot, soles exactly on the floor; the small rest is faded in and out"""
    from footlock import solve_leg
    X=X.copy(); n=len(X)
    for s in('Left','Right'):
        k=r.idx[s+'Foot']; dl=np.zeros((n,3)); has=np.zeros(n,bool); G=[F.fk(q) for q in X]
        low=np.array([((CR*r.size[k])@W[k].T+T[k])[:,1].min() for W,T in G])
        for (sd,a,b,pv),c in zip(CT,cen.values()):
            if sd!=s: continue
            for i in range(a,b+1): W,T=G[i]; p=W[k]@pivot(k,pv)+T[k]+[0,0,t[i]]; dl[i]=c-p; dl[i,1]=-low[i]; has[i]=1
        d=dl.copy()
        for i in range(n):
            if has[i]: continue
            for a in range(1,ease+1):
                e=1-a/(ease+1); e=e*e*(3-2*e)
                for j in(i-a,i+a):
                    if 0<=j<n and has[j] and abs(d[i]).sum()==0: d[i]=dl[j]*e
            d[i,1]=max(d[i,1],-low[i],0) if low[i]<0 else max(d[i,1],-low[i])
        for i in range(n):
            if np.abs(d[i]).max()<1e-5: continue
            W,T=G[i]; X[i]=solve_leg(X[i],s,T[k]-W[k]@[0,.15,0]+d[i],W[k])
        print(s,'exact step max',np.abs(d).max(0).round(3))
    return X
if __name__=='__main__':
    t0=travel();t0=(t0-t0[0])[:216]; z=np.load('fit/P1n.npz'); Q,A=z['Q'][:216],z['A'][:216]
    Y,c,_=psmooth(Q,A,t0,(),it=6); print('before contact'); dist(CT,{n:np.r_[np.median([point(Y[i],r.idx[s+'Foot'],pivot(r.idx[s+'Foot'],p))[0][:2] for i in range(a,b+1)],0),np.median([point(Y[i],r.idx[s+'Foot'],pivot(r.idx[s+'Foot'],p))[0][2]+t0[i] for i in range(a,b+1)])] for n,(s,a,b,p) in enumerate(CT)},Y,t0)
    X,c,t=psmooth(Q,A,t0,CT,it=10,X0=Y); X=exact(X,t,c);  print('after'); dist(CT,c,X,t); print('travel change max',np.abs(t-t0).max().round(3),'end',t0[-1].round(3),t[-1].round(3)); np.savez('fit/F1.npz',X=X,t=t,t0=t0,Y=Y)
    print('root change by contacts: max',np.abs(X[:,:3]-Y[:,:3]).max(0).round(3))
