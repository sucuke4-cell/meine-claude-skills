import cv2,numpy as np,sys
for n,f in(('v1','out/f0.png'),('v2','out/f244.png')):
    im=cv2.imread(f).astype(np.float32); g=im.mean(2); bg=cv2.GaussianBlur(g,(0,0),9); d=g-bg
    hsv=cv2.cvtColor(im.astype(np.uint8),cv2.COLOR_BGR2HSV); m=((d>5)&(hsv[...,1]<130)&(g<150)).astype(np.uint8)
    m[:210]=0
    # Figuren maskieren
    if n=='v1': m[190:600,330:830]=0
    else: m[180:650,430:810]=0
    cv2.imwrite(f'out/line_{n}.png',m*255); np.save(f'out/line_{n}.npy',m)
    L=cv2.HoughLinesP(m,1,np.pi/720,60,minLineLength=90,maxLineGap=12); L=L.reshape(-1,4); L=sorted(L.tolist(),key=lambda l:-np.hypot(l[2]-l[0],l[3]-l[1]))
    keep=[]
    for l in L:
        th=np.arctan2(l[3]-l[1],l[2]-l[0])%np.pi; n_=np.array([-np.sin(th),np.cos(th)]); r=n_@np.array([(l[0]+l[2])/2,(l[1]+l[3])/2])
        mid=np.array([(l[0]+l[2])/2,(l[1]+l[3])/2])
        if all(not(min(abs(th-t),np.pi-abs(th-t))<.03 and abs(nn@mid-rr)<6) for t,nn,rr,_ in keep): keep.append((th,n_,r,l))
    print(n,len(keep)); [print(round(np.degrees(k[0]),1),k[3]) for k in keep[:34]]
