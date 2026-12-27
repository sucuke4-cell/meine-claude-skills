import re; s=open('sunfit.py').read().split("def score")[0]; s=s.replace("FR=[30,200,340,520,700,860,1000,1150,1300,2300,2650,2900,5400,5660]","FR=list(range(30,3400,120))+list(range(4600,5680,120))"); exec(s)
def shot(i,d,shc):
    S.suns=suns(d,.02,1); S.shc=np.array(shc,float); j=int(i-z['fr'][0]); x0,z0,y0=z['ref']; psi=z['psi'][j]; M=R.from_euler('y',psi).as_matrix(); p=np.array([z['pos'][j][0],0,z['pos'][j][1]]); v=type(CAMV)(CAMV.R@M.T,M@np.array([-x0,-y0,-z0])+p,CAMV.f,CAMV.cx,CAMV.cy,None)
    return u8(S.frame([z['Gw'][j]],v,(512,288),1,max(-1000,float(z['fy'][j])),4.,(0,0),False,None))[52:272,108:348].astype(np.float32)/255
out=[]
for i,A in zip(FR,O):
    m=cv2.resize(omask(A)[0].astype(np.uint8),(240,220),interpolation=0)>0; psi=float(z['psi'][i-int(z['fr'][0])]); r=[]
    for el in(50,58,66,74):
        for az in range(0,360,15):
            e=np.radians(el);q=np.radians(az); d=np.array([np.cos(e)*np.sin(q),np.sin(e),np.cos(e)*np.cos(q)]); a=shot(i,d,[0,0,0]);b=shot(i,d,[1,1,1]); k=(abs(a-b).max(2)>.1); fig=cv2.dilate((b.max(2)-b.min(2)>.2).astype(np.uint8),np.ones((5,5)))>0; u=~fig; u[:95]=0; u[175:,:58]=0; r.append((((k&m&u).sum())/max(1,((k|m)&u).sum()),el,az))
    r.sort(reverse=True); out.append((i,np.degrees(psi)%360,)+r[0]); print(i,'psi %.0f'%(np.degrees(psi)%360),'best iou %.2f el %d az %d'%r[0],'| 2nd %.2f %d %d'%r[3],'fy %.1f'%z['fy'][i-int(z['fr'][0])],flush=True)
