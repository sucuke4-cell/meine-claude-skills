"""frames where the finished build agrees least with the film, spread over the take. python worst.py KIND [n]"""
import sys,numpy as np; from importlib import import_module
k=sys.argv[1]; n=int(sys.argv[2]) if len(sys.argv)>2 else 12; o=np.load(f'mv/qapic_ov_{k}.npy'); r=np.load(f'mv/qapic_{k}.npy'); sys.argv=['x']; from mvclean import TL
F=o[:,0]; s=np.nan_to_num(o[:,1:],nan=.8).mean(1); L=[]
for i in np.argsort(s):
    if all(abs(F[i]-x[0])>30 for x in L) and abs(F[i]-772)>12: L.append((int(F[i]),round(float(s[i]),2),next((t[2]+' '+t[3] for t in TL[k] if t[0]<=F[i]<=t[1]),'')))
    if len(L)==n: break
print(k,L); print('same colour+overlap median %.3f p5 %.3f'%(np.median(s),np.percentile(s,5)))
