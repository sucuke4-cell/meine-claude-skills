import pickle,sys; from mvclean import *
def mir(kind,Q):
    """left/right mirrored pose (x -> -x)"""
    r=FT[kind].rig; n=r.n; O=Q.copy(); O[:,0]*=-1; sw=[r.idx[x.replace('Left','#').replace('Right','Left').replace('#','Right')] for x in r.names]
    for j in range(n): v=Q[:,3+3*sw[j]:6+3*sw[j]]; O[:,3+3*j:6+3*j]=v*[1,-1,-1]
    if Q.shape[1]>3+3*n:
        for j in range(1,n): k=sw[j]; O[:,3+3*n+3*(j-1):6+3*n+3*(j-1)]=Q[:,3+3*n+3*(k-1):6+3*n+3*(k-1)]*[-1,1,1]
    return O
if __name__=='__main__':
    for f in sys.argv[1:]:
        C={c['name'].split('_')[1]:c for c in pickle.load(open(f,'rb'))}; kind=f.split('_')[1]
        for a,b in(('W','W'),('S','S'),('D','A'),('WD','WA'),('SD','AS')):
            if a in C and b in C:
                A=feats(kind,C[a]['Q']); B=feats(kind,mir(kind,C[b]['Q'])); N=len(A); e=[np.median(np.linalg.norm(A-np.roll(B,k,0),axis=1)) for k in range(N)]; print(kind,a,b,'mirror diff',round(min(e),2),'shift',int(np.argmin(e)),'of',N,'worst',round(max(e),2))
