exec(open('litfit.py').read().split("best=None")[0])
def run(m,tag,p0):
    n,v,c,y=N[m],V[m],cl[m],Y[m]; H=lambda p:(lambda L:np.maximum(0,(n*((L+v)/np.linalg.norm(L+v,axis=1)[:,None])).sum(1)))(p[:3]/np.linalg.norm(p[:3])); w=np.where(H(p0)>.88,2.5,1.)[:,None]
    f=lambda p:np.r_[((model(p,n,v,c)-y)*w).ravel(),.05*(p[3]-.75)]; r=least_squares(f,p0,loss='soft_l1',f_scale=.03); e=np.abs(model(r.x,n,v,c)-y).max(1); h=H(r.x)>.88; print(tag,m.sum(),'err med',np.median(e).round(3),'p90',np.percentile(e,90).round(3),'highlight',h.sum(),np.median(e[h]).round(3),(r.x[:3]/np.linalg.norm(r.x[:3])).round(3),r.x[3:7].round(3),'\n   ',r.x[7:].reshape(6,3).round(3).tolist()); return r.x
p0=np.load('fit/litfit.npy'); p0[5]=.45; p0[6]=30; a=run(O[:,0]==0,'R6',p0); b=run(O[:,0]==1,'R15',p0); np.save('fit/litfit6.npy',a); np.save('fit/litfit15.npy',b)
