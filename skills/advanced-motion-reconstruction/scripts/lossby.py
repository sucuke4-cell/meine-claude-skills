"""which body part makes the smoothed pose worse than the single-frame pose. python lossby.py KIND raw.npz smooth.npz '[frames]'"""
import sys; LB=sys.argv[:]; sys.argv=['x','R6','R6','x','x']
from pathfix import *
if __name__=='__main__':
    import fastch; fastch.install(); k=LB[1]; C.Z=Z=loadz(k); H.ZZ={k:Z}; SF.FY0=float(np.load(f'fit/fy0_{k}.npy')); mvcam.worldcam(k,SF.FY0); a=np.load(LB[2]); b=np.load(LB[3]); f=a['fr'].astype(int).tolist(); S=MP(k,Z)
    for i,im in frames(k,eval(LB[4])):
        j=f.index(i); A=a['Q'][j]; B=b['Q'][j]; S.at(im,i,RA.u_(k,i),ground(Z,i),0.); S.half=False; S.begin(A,60); cr=S.ch(A); S.begin(B,60); cs=S.ch(B); o=[]
        for nm,sl in [('root',np.arange(6)),('Head',slots(S,k,['Head']) if k=='R6' else np.arange(3+3*S.rig.idx['Head'],6+3*S.rig.idx['Head']))]+[(n[0],slots(S,k,n)) for n in LIMB[k]]:
            q=A.copy(); q[sl]=B[sl]; S.begin(q,60); o.append(f'{nm} {sum(S.ch(q))-sum(cr):+.2f}')
        print(i,'raw %.2f+%.2f'%tuple(cr),'smooth %.2f+%.2f'%tuple(cs),' '.join(o))
