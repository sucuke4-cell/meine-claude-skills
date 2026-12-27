"""is the rebuild early or late? Our pose of the frames i-3 .. i+3 is laid over the film frame i; the best fitting shift is the time error. python timeshift.py KIND [step]"""
import sys; TS=sys.argv[:]; sys.argv=['x']; import refit; from refit import *; import refitall as RA; from mvfull import toworld; import multiprocessing as mp
D=(-3,-2,-1,0,1,2,3)
def one(a): i,im,g=a; S.at(im,i,RA.u_(k,i)); return (i,*[sum(S.ch(q)) for q in g])
if __name__=='__main__':
    k=TS[1]; st=int(TS[2]) if len(TS)>2 else 9; z=dict(np.load(f'mv/full_{k}.npz')); Z=loadz(k); import mvcam; mvcam.worldcam(k,float(np.load(f'fit/fy0_{k}.npy'))); G=z['G'].copy(); G[:,1]+=float(z.get('f0',0)); S=MV(k,Z); f0=int(Z['fr'][0]); N=len(G)
    def job():
        for i,im in frames(k,range(330,5670,st)): j=i-f0; yield i,im,[toworld(G[[j+d]],Z['psi'][[j]],Z['pos'][[j]])[0] for d in D]
    with mp.get_context('fork').Pool(2) as p: o=np.array(list(p.imap(one,job(),4)))
    c=o[:,1:]; mv=c.max(1)-c.min(1)>.25   # only frames where something moves
    def best(m):
        q=c[m].mean(0); i=int(q.argmin()); 
        if i in(0,6): return D[i]
        a,b,e=q[i-1:i+2]; return D[i]+.5*(a-e)/(a-2*b+e)
    np.save(f'mv/timeshift_{k}.npy',o); rg=np.random.default_rng(0); ix=np.nonzero(mv)[0]; bs=[best(rg.choice(ix,len(ix))) for _ in range(300)]; print(k,'frames',len(o),'with movement',int(mv.sum()),'mean cost per shift',dict(zip(D,c[mv].mean(0).round(3).tolist())),'best shift %.2f frames (95 %% range %.2f .. %.2f)'%(best(mv),*np.percentile(bs,[2.5,97.5])))
    from mvclean import TL
    for n in('Walk','Run','Sprint','Jump','Land','Stop','Dash','Crouch','Climb','Fall','Fly'):
        m=mv&np.array([any(a<=i<=b for a,b,x,_ in TL[k] if x==n) for i in o[:,0]])
        if m.sum()>5: print('  %s %.2f (n %d)'%(n,best(m),m.sum()),end='')
    print()
