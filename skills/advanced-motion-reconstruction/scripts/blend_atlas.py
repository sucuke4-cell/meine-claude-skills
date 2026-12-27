import numpy as np,cv2; from fit import Fitter; from scene import tex3,PALF
for k in('R6','R15'):
    t=tex3(Fitter(k).tex); n=t.shape[0]; m=t.shape[2]; im=np.zeros((n*m,6*m,3),np.uint8)
    for i in range(n):
        for f in range(6): im[i*m:(i+1)*m,f*m:(f+1)*m]=PALF[t[i,f]][...,::-1]*255
    i=Fitter(k).rig.idx['Head']; im[i*m:(i+1)*m]=PALF[7][::-1]*255; a=im[i*m:(i+1)*m,5*m:6*m].copy(); d=(20,20,22); e=m//16
    for x in(.36,.64): cv2.ellipse(a,(int(x*m),int(.42*m)),(e,int(e*1.7)),0,0,360,d,-1)
    cv2.ellipse(a,(m//2,int(.62*m)),(m//5,m//12),0,20,160,d,3); cv2.rectangle(a,(int(.44*m),int(.47*m)),(int(.56*m),int(.59*m)),(10,12,206),-1); im[i*m:(i+1)*m,5*m:6*m]=a
    cv2.imwrite(f'fit/atlas_{k}.png',im)
