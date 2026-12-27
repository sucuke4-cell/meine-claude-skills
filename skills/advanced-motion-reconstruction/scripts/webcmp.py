"""broken floor seen from straight above, film | ours, both recordings. python webcmp.py dir out.jpg frames [height]"""
import sys; WC=sys.argv[:]; sys.argv=['x','x','.35','170']
from floormap import top; import cv2,numpy as np
d=WC[1]; h=float(WC[4]) if len(WC)>4 else .35; r=[]
for n in [int(x) for x in WC[3].split(',')]:
    row=[]
    for j in(0,1):
        a=cv2.imread(f'{d}/{n+244*j:04d}.jpg'); c=np.zeros((720,1280,3),np.uint8)
        for s in(0,1): c[60:720,200:1100]=a[:,900*s:900*s+900]; row.append(top(n,j,h,im=c.copy(),R=6.,n=470))
    cv2.putText(row[0],str(n),(8,28),0,.9,(255,255,255),2); r.append(np.hstack(row))
v=np.vstack(r); cv2.imwrite(WC[2],v); print(v.shape)
