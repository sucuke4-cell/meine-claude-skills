import sys,numpy as np; from scipy.ndimage import gaussian_filter as G; import subprocess
def load(p,w,h): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-f','rawvideo','-pix_fmt','gbrpf32le','-'],capture_output=True).stdout,'<f4').reshape(3,h,w)[[2,0,1]].transpose(1,2,0)
def fin(p,out,w,h,bloom=.35,th=.9,exp=1,sat=1.05,con=1.05):
    from PIL import Image
    a=np.nan_to_num(load(p,w,h))*exp; b=np.clip(a-th,0,3); k=w/1200
    a=a+bloom*sum(np.stack([G(b[...,i],s*k) for i in range(3)],-1)*q for s,q in((3,.5),(12,.35),(40,.25)))
    a=np.where(a<.7,a,.7+.3*(1-np.exp(-(a-.7)/.3))); l=a.mean(-1,keepdims=True); a=np.clip(l+(a-l)*sat,0,1); a=np.where(a<=.0031308,a*12.92,1.055*a**(1/2.4)-.055); a=np.clip((a-.5)*con+.5,0,1); Image.fromarray((a*255+.5).astype('u1')).save(out,quality=92)
if __name__=='__main__': fin(sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]),**{k:float(v) for k,v in(x.split('=') for x in sys.argv[5:])})
