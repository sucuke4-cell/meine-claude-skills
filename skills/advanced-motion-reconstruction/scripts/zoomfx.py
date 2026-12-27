"""big look at one spot: top film, bottom ours. zoomfx.py out.jpg frames cols x0,y0,x1,y1 behind(0/1) [scale]  (box in pixels of one half of the comparison frame)"""
import sys,subprocess,cv2,numpy as np,os
o,fs=sys.argv[1],[int(x) for x in sys.argv[2].split(',')]; c=int(sys.argv[3]); x0,y0,x1,y1=map(int,sys.argv[4].split(',')); b=int(sys.argv[5]); s=float(sys.argv[6]) if len(sys.argv)>6 else 1.
d='out/fxz%d'%b; subprocess.run(['rm','-rf',d]); e=dict(os.environ); e.setdefault('KSRC','fit/Klock.npy'); e.setdefault('KTIME','fit/Ktime.npy'); subprocess.run(['ve/bin/python','vfxvid3.py','R15',d,'cmp',','.join(str(f+244*b) for f in fs)],check=True,env=e,stdout=subprocess.DEVNULL); r=[]
for i in range(0,len(fs),c):
    A=[cv2.imread(f'{d}/{f+244*b:04d}.jpg') for f in fs[i:i+c]]; w=A[0].shape[1]//2; T=[cv2.resize(x[y0:y1,x0:x1],None,fx=s,fy=s,interpolation=cv2.INTER_AREA) for x in A]; B=[cv2.resize(x[y0:y1,w+x0:w+x1],None,fx=s,fy=s,interpolation=cv2.INTER_AREA) for x in A]
    for q in(T,B): q+=[np.zeros_like(T[0])]*(c-len(q))
    [cv2.putText(T[k],str(f),(6,24),0,.8,(0,255,255),2) for k,f in enumerate(fs[i:i+c])]; r+=[np.hstack(T),np.hstack(B),np.full((6,T[0].shape[1]*c,3),255,np.uint8)]
cv2.imwrite(o,np.vstack(r),[1,90]); print(np.vstack(r).shape,A[0].shape)
