"""film strips, original over rebuild, cut to the figure: strip.py dir view(0/1) frames cols out"""
import cv2,numpy as np,sys
d,j,f,n,o=sys.argv[1],int(sys.argv[2]),list(eval(sys.argv[3])),int(sys.argv[4]),sys.argv[5]; x,y,w,h=((90,60,480,560) if j==0 else (150,90,480,560))
def c(i): a=cv2.imread(f'{d}/{i+244*j:04d}.jpg'); p=np.vstack([a[y:y+h,x:x+w],a[y:y+h,900+x:900+x+w]]); p=cv2.resize(p,None,fx=.5,fy=.5,interpolation=3); cv2.putText(p,str(i),(4,20),0,.6,(255,255,255),2); return p
A=[c(i) for i in f]; A+=[A[-1]*0]*((-len(A))%n); cv2.imwrite(o,np.vstack([np.hstack(A[k:k+n]) for k in range(0,len(A),n)]))
