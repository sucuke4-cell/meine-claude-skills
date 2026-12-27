"""climbing: movement of the wall texture (px) around the body -> climb travel in studs (wall plane, depth given)"""
import sys,cv2,numpy as np,json; cv2.setNumThreads(1)
def run(kind,a,b,depth):
    from inset import mainview; f=mainview().f; cap=cv2.VideoCapture('ref/moveset.mp4'); cap.set(1,a); pg=None; o=[]
    M=np.zeros((720,1280),np.uint8); M[230:560,300:840]=255; M[300:560,470:700]=0
    for i in range(a,b+1):
        F=cap.read()[1]; F=F[:720] if kind=='R6' else F[720:]; g=cv2.cvtColor(F,cv2.COLOR_BGR2GRAY)
        if pg is not None:
            p=cv2.goodFeaturesToTrack(pg,200,.005,7,mask=M); q,st,_=cv2.calcOpticalFlowPyrLK(pg,g,p,None,winSize=(31,31),maxLevel=4); d=(q-p)[st[:,0]>0,0]; o.append([i,*(np.median(d,0)*depth/f),len(d)])
        pg=g
    return np.array(o)
if __name__=='__main__':
    for k in('R6','R15'):
        r=np.concatenate([run(k,a,b,12.4) for a,b in((3545,3648),(3772,4470))]); np.save(f'mv/wall_{k}.npy',r)
        for a in range(0,len(r),40): print(k,int(r[a,0]),'climb studs/s right',round(-np.median(r[a:a+40,1])*60,2),'up',round(np.median(r[a:a+40,2])*60,2))
