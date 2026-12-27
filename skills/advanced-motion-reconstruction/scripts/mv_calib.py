import os; os.environ['OPENBLAS_NUM_THREADS']='1'
from fitT import *; from cls2 import classify2; import sys

F=Fitter('R6'); F.cls=classify2; im=cv2.imread('out/m40.png')[:720]
def view(f,hor=279.): th=np.arctan((360-hor)/f); Rm=np.array([[1,0,0],[0,-np.cos(th),np.sin(th)],[0,-np.sin(th),-np.cos(th)]]); return View(Rm,(0,0,0),f,640,360,None)  # camera at origin looking -z, pitched down
def ign(img,b):
    c=classify2(img); own=cv2.morphologyEx(np.isin(c,(1,2,3,4)).astype(np.uint8),cv2.MORPH_OPEN,np.ones((5,5),np.uint8)); n,l,st,_=cv2.connectedComponentsWithStats(cv2.dilate(own,np.ones((9,9),np.uint8))); k=1+st[1:,4].argmax(); near=cv2.dilate((l==k).astype(np.uint8),np.ones((23,23),np.uint8))
    return ((near==0)&(c>=5)).astype(np.float32)
B=(440,330,264,304); best=None
for fov in (60,70):
    f=360/np.tan(np.radians(fov/2)); v=view(f); d=2.0*f/100; q=np.zeros(F.np); 
    ray=v.R.T@np.array([(558-640)/f,(455-360)/f,1]); q[:3]=ray*d; q[3:6]=eul(-10,0,0); vb=[(v,B)]; ig=[ign(im,B)]
    for lv in (((.5,2.,8),),((.5,1.,8),(1.,.8,8))): q,c=F.solve(q,vb,[im],levels=lv,prior=[(q,np.r_[np.zeros(3),np.full(3*F.n,.4),np.full(3*F.n-3,60.)])],ign=ig)
    W,T=F.fk(q); foot=(T+np.einsum('nij,j->ni',W,np.array([0,-1.,0])))[[3,5]].round(2); print(fov,round(c,1),'root',q[:3].round(2),'feet',foot.tolist(),'tr',q[F.nr:].round(2),R.from_matrix(F.rot(q)).as_euler('YXZ',degrees=True).round(0).tolist(),flush=True)
    if best is None or c<best[0]: best=(c,fov,q,v)
cv2.imwrite('out/mc.png',cv2.resize(overlay(F,best[2],best[3],B,im),None,fx=1.7,fy=1.7))
