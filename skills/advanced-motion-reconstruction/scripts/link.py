from track import *; import multiprocessing as mp, glob, re
def seg(a):
    s,e,q0=a; st=1 if e>s else -1; out=[]; q=q0; pv=None; hist=[]
    for i in range(s,e+st,st):
        im=load(i); c=[q]
        if pv is not None: c.append(F.retract(q,.8*F.diff(q,pv)))
        n,co=fitframe(c,im)
        if i==s or (hist and co>1.2*np.median(hist[-5:])):
            q2,c2=fitframe([limbsearch(n,im,n=90,seed=i)],im)
            if c2<co*.97: n,co,pv,q=q2,c2,None,q2; hist.append(co); out.append((i,n,co)); continue
        pv,q=q,n; hist.append(co); out.append((i,n,co))
    return out
if __name__=='__main__':
    P={int(re.findall(r'\d+',f)[0]):np.load(f) for f in glob.glob('fit/seed*.npy')}
    o=np.load('fit/a_old.npy'); P[12]=o[o[:,0]==12][0][1:-1]; P[14]=np.load('fit/s14.npy'); b=np.load('fit/b.npy'); P[200]=b[b[:,0]==200][0][1:-1]
    K=sorted(P); J=[(K[0],0,P[K[0]]),(K[-1],243,P[K[-1]])]
    for x,y in zip(K,K[1:]): m=(x+y)//2; J+=[(x,min(m+2,y),P[x]),(y,max(m-1,x),P[y])]
    J.sort(key=lambda j:-abs(j[0]-j[1])); S={}; t=time.time()
    with mp.Pool(4) as p:
        for r in p.imap_unordered(seg,J,1):
            for i,q,c in r:
                if i not in S or c<S[i][1]: S[i]=(q,c)
            np.save('fit/K.npy',np.array([np.r_[i,S[i][0],S[i][1]] for i in sorted(S)])); print(r[0][0],r[-1][0],len(S),round(time.time()-t),flush=True)
