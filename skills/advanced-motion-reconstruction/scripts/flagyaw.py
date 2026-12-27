"""small camera angle from the thin flag poles in front of sky and hills: original against our render. python flagyaw.py KIND "[frames]" """
import sys,os; A_=sys.argv[:]; os.environ['FULL']='mv/pre_%s.npz'; sys.argv=['x']; from fullvid import *; from mvcam import frames
K=A_[1]; Z=loadz(K); S=dress(Scene([(FT[K],None)])); from scipy.ndimage import gaussian_filter1d
def poles(a):
    g=a[30:100].astype(float).sum(2); d=gaussian_filter1d(g,6,axis=1)-g; c=np.clip(d,0,90).mean(0); return c
for i,im in frames(K,eval(A_[2])):
    a,b=rend(S,K,Z,i); o=cv2.resize(im[18:246,868:1272],(640,361))[:360]; p,q=poles(o),poles(b); p=gaussian_filter1d(p,1.5); q=gaussian_filter1d(q,1.5); s=np.arange(-60,61); c=[(p[60:-60]*q[60-x:640-60-x]).sum() for x in s]; x=s[int(np.argmax(c))]; print(i,'shift px',x,'deg %.2f'%np.degrees(np.arctan(x/(376.8*640/404))),'score %.2f'%(max(c)/np.sqrt((p**2).sum()*(q**2).sum())),flush=True)
