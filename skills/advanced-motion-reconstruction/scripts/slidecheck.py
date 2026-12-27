"""independent of any stored stance list: how far does the lowest sole corner move over the floor while the sole touches it (<.03 studs)? the first/last frame of a contact is not counted"""
from penet import *; from mvloops import spans,FEET; import render as rd
def touch(kind,W,T,vel,loop,h=.03):
    N=len(W); M=3 if loop else 1; W=np.concatenate([W]*M);T=np.concatenate([T]*M); X=np.arange(len(W))[:,None]*np.asarray(vel); r=FT[kind].rig; o=[]
    for nm in FEET[kind]:
        k=r.idx[nm]; C=np.einsum('fij,pj->fpi',W[:,k],np.array(rd.C,float).reshape(-1,3)*r.size[k]*(1 if abs(np.array(rd.C)).max()<.6 else .5))+T[:,None,k]; C[:,:,[0,2]]+=X[:,None]; low=C[:,:,1]; on=low.min(1)<h
        for a,b in spans(on,3,0):
            if loop and not(N<=a<2*N): continue
            # sum over frames of the movement of the corner that carries the weight in both frames
            s=0; mx=0
            for i in range(a+1,b-1):
                j=np.argmin(low[i]+low[i+1]); d=C[i+1,j,[0,2]]-C[i,j,[0,2]]; s=s+d; mx=max(mx,np.linalg.norm(s))
            o.append((nm,a-N if loop else a,b-N if loop else b,round(float(mx*20),2)))
    return o
if __name__=='__main__':
    for k in sys.argv[1:] or('R6','R15'):
        A=[]
        for c in pickle.load(open(f'mv/clips_{k}.pkl','rb')):
            g=c['name'].split('_')[0]
            if c['loop'] and g in('Walk','Run','Sprint','Crouch'): o=touch(k,np.array(c['W']),np.array(c['T']),np.array(c['dir'])*c['speed']/c['fps'],True); A+=[x[3] for x in o]; print(k,c['name'],[x[1:] for x in o])
        print(k,'contacts',len(A),'slide % body height median',np.median(A),'p90',np.percentile(A,90),'max',max(A))
