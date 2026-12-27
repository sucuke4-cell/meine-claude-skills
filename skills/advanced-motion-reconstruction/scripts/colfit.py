import sys; sys.argv=['x']; import fullvid as F, scene; from fullvid import *; from scene import suns
z=loadz('R6'); F.ZZ={'R6':z}; FR=[30,340,390,510,630,750,870,990,1230,1350,1590,2430,2670,3270,5320,5560]; cap=cv2.VideoCapture('ref/moveset.mp4'); d=suns([.406,.857,.317],.10); P0=scene.PALF.copy(); ob=[];al=[];nl=[];cl=[];fl_=[];sk=[]
S=Scene([(FT['R6'],None)]); S.fl=FL; S.bg=BG; S.suns=d
def main(i,sh,pal):
    j=int(i-z['fr'][0]); x0,z0,y0=z['ref']; psi=z['psi'][j]; M=R.from_euler('y',psi).as_matrix(); p=np.array([z['pos'][j][0],0,z['pos'][j][1]]); v=type(CAMV)(CAMV.R@M.T,M@np.array([-x0,-y0,-z0])+p,CAMV.f,CAMV.cx,CAMV.cy,None); scene.PALF[:]=pal; S.shc=np.array(sh,float); return S.frame([z['Gw'][j]],v,(1024,576),2,float(z['fy'][j]),4.,(0,0),False,None)
idp=np.zeros_like(P0); idp[:,2]=np.arange(len(P0))/20.
for i in FR:
    cap.set(1,i); o=cap.read()[1][:720]; o=comp(o,o[18:246,868:1272])[:440].astype(float)/255
    crop=lambda a:cv2.resize(a[130:680,270:870],(480,440),interpolation=cv2.INTER_AREA) if a.shape[0]!=576 else a[104:544,216:696]
    I=crop(main(i,[1,1,1,1,0],idp)); L=crop(main(i,[1,1,1,0,1],np.ones_like(P0))); c=I[...,0]*20; ok=(abs(c-np.round(c))<.01)&(c>.5); f=cv2.erode(ok.astype(np.uint8),np.ones((7,7)))>0; c=np.round(c).astype(int)
    fig=cv2.dilate((I[...,1]==0).astype(np.uint8),np.ones((3,3)))>0
    ob.append(o[f]);cl.append(c[f]);nl.append(L[...,0][f])
    sk.append([np.median(o[y,160:300],0) for y in range(5,95,10)]); g=o[250:430,300:470].reshape(-1,3); g=g[(g.max(1)-g.min(1)<.12)&(g.mean(1)>.6)]; fl_.append(np.median(g,0)); g=o[125:140,20:460].reshape(-1,3); sk[-1].append(np.median(g,0))
scene.PALF[:]=P0; ob=np.concatenate(ob);cl=np.concatenate(cl);nl=np.concatenate(nl); N=['','red F','green R','yellow L','purple B','blue U','white','head']
print('floor near rgb',np.median(fl_,0)[::-1].round(3),'floor far',np.median([s[-1] for s in sk],0)[::-1].round(3)); print('sky rows rgb'); print(np.median([s[:-1] for s in sk],0)[:,::-1].round(2))
for k in range(1,8):
    m=(cl==k)&(abs(ob[:,::-1]/(ob.max(1)[:,None]+1e-6)-P0[k]/P0[k].max()).max(1)<.45)
    if m.sum()<300: print(N[k],'few'); continue
    for a,b in((-.01,.02),(.05,.3),(.3,.6),(.6,1.01)):
        q=m&(nl>=a)&(nl<b)
        if q.sum()>150: print(N[k],'nl %.2f'%nl[q].mean(),q.sum(),'orig rgb',np.median(ob[q],0)[::-1].round(3),'ours',(P0[k]*(.5+.56*nl[q].mean())).round(3))
