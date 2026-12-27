"""feet + shadow, original | ours, big. python footzoom.py KIND frames out rf.npz"""
import sys; BB=sys.argv[:]; sys.argv=['bigw.py',BB[1],'[0]','1',BB[3],BB[4]]
import cv2,numpy as np
src=open('bigw.py').read().split('for i,o in frames')[0]; exec(src)
P=[]
for i,o in frames(k,eval(BB[2])):
    q=D[i]; a,b=draw(i,o,q); m=lab(None,q,mainv(Z,i),(270,130,600,550),.5,False)[0] if 0 else None; c=np.s_[430:650,480:760]; r=np.hstack([o[c],a[c]]); r=cv2.resize(r,None,fx=2.4,fy=2.4,interpolation=cv2.INTER_CUBIC); cv2.putText(r,str(i),(6,30),0,1,(0,0,255),2); P.append(r)
n=2; P+=[P[0]*0]*((-len(P))%n); cv2.imwrite(BB[3],np.vstack([np.hstack(P[j:j+n]) for j in range(0,len(P),n)]))
