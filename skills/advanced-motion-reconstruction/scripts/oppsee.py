"""does the mirrored opposite direction fit a loop? python oppsee.py KIND"""
import sys; OP=sys.argv[:]; sys.argv=['x']; from loopcost import *; from mirror import mir
k=OP[1]; OPP={'WD':'WA','WA':'WD','D':'A','A':'D','SD':'AS','AS':'SD','WShD':'WShA','WShA':'WShD','ShD':'ShA','ShA':'ShD','ShSD':'ShAS','ShAS':'ShSD'}
if __name__=='__main__':
    for g in('Walk','Run','Sprint'):
        C={c['name'].split('_')[1]:c for c in pickle.load(open(f'mv/loops_{k}_{g}.pkl','rb'))}
        for d,o in OPP.items():
            if d not in C or o not in C: continue
            A=C[d]; Q=mir(k,C[o]['Q'].copy()); N=len(A['Q']); fa=feats(k,A['Q']); fq=feats(k,Q); I=np.arange(9,N-2); e=[np.median(np.linalg.norm(fq[(I+s)%N]-fa[I],axis=1)) for s in range(N)]; s=int(np.argmin(e)); q=np.roll(Q,-s,0); q[:,:3]+=np.median(A['Q'][I,:3]-q[I,:3],0); x=dict(A,Q=q); print(g,d,'<- mirrored',o,'shift',s,'pose distance %.2f'%e[s],'cost own %.2f mirrored %.2f'%(cost(A,2),cost(x,2)),'worst step change own/other')
