"""real time of EVERY film frame (both recordings, all 244) for the final track -> fit/Ktime.npy"""
import sys; TA=sys.argv[:]; sys.argv=['x']; import jointtime3 as jt; from jointtime3 import *
jt.QQ=np.load(TA[1]); 
with mp.get_context('fork').Pool(3) as p: R_=p.map(shift,[(i,j,.5,.8) for i in range(244) for j in(0,1)],chunksize=4)
C=np.zeros((244,2,len(SG))); S=np.zeros((244,2))
for i,j,c in R_: C[i,j]=c
for j,m in((0,.2),(1,-.2)):
    E=C[:,j]-C[:,j].min(1)[:,None]; S[:,j]=viterbi(E,m,6.); still=(C[:,j].max(1)-C[:,j].min(1))<12; print('view',j,'mean',S[:,j].mean().round(2),'min/max',S[:,j].min(),S[:,j].max(),'frames without readable movement',still.sum())
np.save(TA[2] if len(TA)>2 else 'fit/Ktime.npy',S); print('cost at measured time',np.mean([[C[i,j][np.abs(SG-S[i,j]).argmin()] for j in(0,1)] for i in range(244)]).round(1),'at even time',C[:,:,len(SG)//2].mean().round(1)); print(S[150:,0]); print(S[150:,1])
