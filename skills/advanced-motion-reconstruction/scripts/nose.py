"""head direction from the red square (nose) in the small view. python nose.py [KIND..] -> mv/nose_KIND.npy rows: frame, head x,y (found), predicted x,y, scale px/stud, nose x,y, nose area, share of skin around the nose, contour score"""
import cv2,numpy as np,sys
from fullvid import *
def cam(k,f): return smallcam(k,f)   # measured camera path (first version: 156 or 76 degrees)
A_=np.linspace(0,2*np.pi,72,endpoint=False); SE=np.stack([np.sign(np.cos(A_))*np.abs(np.cos(A_))**.55,np.sign(np.sin(A_))*np.abs(np.sin(A_))**.55],1); SE=SE[SE[:,1]<.72]
YY,XX=np.mgrid[:400,:500].astype(np.float32)
def one(a):
    f,im,u,w,s,HW,HH,pc,pa=a; b,g,r=[im[...,i].astype(np.float32) for i in range(3)]
    rd=((r>92)&(g<105)&(b<110)&(r-g>.52*r)&(r-g>55)).astype(np.uint8); sk=((r>112)&(g>98)&(b>75)&(r-b>8)&(r-b<90)&(r-g<48)&(r-g>0)).astype(np.uint8)
    n,l,st,ce=cv2.connectedComponentsWithStats(rd,connectivity=4); C=[]
    for i in range(1,n):
        x0,y0,ww,hh,ar=st[i]
        if not(14<=ar<=110) or ww>13 or hh>13: continue
        d=np.hypot(ce[i][0]-u,ce[i][1]-w)
        if d>HW*s+28: continue
        m=(l==i).astype(np.uint8); ring=cv2.dilate(m,np.ones((9,9),np.uint8))-cv2.dilate(m,np.ones((5,5),np.uint8)); v=float(sk[ring>0].mean())
        if v>.3: wt=np.clip(r-g-30,0,None)*cv2.dilate(m,np.ones((3,3),np.uint8)); C.append((ce[i][0],ce[i][1],ar,v,(wt*XX[:im.shape[0],:im.shape[1]]).sum()/wt.sum(),(wt*YY[:im.shape[0],:im.shape[1]]).sum()/wt.sum()))
    G=np.zeros(im.shape[:2],np.float32)
    for c in(b,g,r): c=cv2.GaussianBlur(c,(0,0),.8); G=np.maximum(G,np.hypot(cv2.Sobel(c,cv2.CV_32F,1,0),cv2.Sobel(c,cv2.CV_32F,0,1)))
    G=np.minimum(G,160); skb=cv2.blur(sk.astype(np.float32),(9,9))
    def search(cx,cy,rg,st_,angs,rgx=None):
        D=np.arange(-rg,rg+.01,st_); dx,dy=np.meshgrid(D,D); best=(-1e9,)
        for an in angs:
            q=np.radians(an); c_,s_=np.cos(q),np.sin(q); P=SE*[HW*s,HH*s]; P=np.stack([c_*P[:,0]-s_*P[:,1],s_*P[:,0]+c_*P[:,1]],1); X=(cx+dx[...,None]+P[:,0]).astype(np.float32); Y=(cy+dy[...,None]+P[:,1]).astype(np.float32); sh=X.shape
            e=cv2.remap(G,X.reshape(-1,sh[2]),Y.reshape(-1,sh[2]),1).reshape(sh); sc=np.minimum(e,90).mean(2)-pc*((cx+dx-u)**2+(cy+dy-w)**2)-pa*abs(an)
            sc=sc+40*cv2.remap(skb,(cx+dx).astype(np.float32),(cy+dy-.25*HH*s).astype(np.float32),1)
            if C:   # the nose has to lie on the head
                N=np.stack([np.hypot((cx+dx-c[4])/(1.1*HW*s+3),(cy+dy-c[5])/(.95*HH*s))+(1-c[3])*.0 for c in C]).min(0); sc=sc-60*np.clip(N-1,0,1)
            i=np.unravel_index(sc.argmax(),sc.shape)
            if sc[i]>best[0]: best=(float(sc[i]),cx+dx[i],cy+dy[i],an)
        return best
    A=search(u,w,24,1.5,range(-40,41,10)); A=search(A[1],A[2],2,.5,range(A[3]-8,A[3]+9,2)); cx,cy=A[1],A[2]
    N=[c for c in C if np.hypot((c[4]-cx)/(1.15*HW*s+3),(c[5]-cy)/(HH*s))<1.05]; b_=max(N,key=lambda c:c[3]*min(1,c[2]/30)) if N else None
    return (f,cx,cy,u,w,s,*((b_[4],b_[5],b_[2],b_[3]) if b_ else (np.nan,np.nan,0,0)),A[0],A[3])
def gen(k,z,T,h,off=None):
    cap=cv2.VideoCapture('ref/moveset.mp4'); f0=int(z['fr'][0]); HS={"R6":(.625,.615),"R15":(.625,.615)}[k]
    for i in range(int(z['fr'][-1])+1):
        cap.grab()
        if i<f0: continue
        im=cap.retrieve()[1]; o=im[:720] if k=='R6' else im[720:]; im=o[18:246,868:1272].copy(); v=cam(k,i); p=v.R@(T[i-f0,h]-v.C); s=v.f/p[2]; o_=(0,0) if off is None else off[i-f0]; q=next((x[2] for x in TL[k] if x[0]<=i<=x[1]),''); yield i,im,v.cx+s*p[0]-868+o_[0],v.cy+s*p[1]-18+o_[1],s,*HS,(.03 if off is None else .2),(.03 if side(i,k)>.3 else .12 if q in('Fly','Dash') else .45)
if __name__=='__main__':
    for k in(sys.argv[1:] or('R6','R15')):
        z=loadz(k); W,T=world(k,z['G']); h=FT[k].rig.idx['Head']
        with mp.get_context('fork').Pool(4) as p: O=np.array(list(p.imap(one,gen(k,z,T,h),16)))
        from scipy.ndimage import median_filter,gaussian_filter1d
        # second pass: close to the running median of the found places
        off=np.stack([gaussian_filter1d(median_filter(O[:,1+c]-O[:,3+c],25),3) for c in(0,1)],1)
        with mp.get_context('fork').Pool(4) as p: O=np.array(list(p.imap(one,gen(k,z,T,h,off),16)))
        np.save(f'mv/nose_{k}.npy',O); ok=O[:,9]>.3; print(k,len(O),'nose found',ok.mean().round(3),'centre shift median',np.median(O[:,1:3]-O[:,3:5],0).round(2),'p5-95',np.percentile(O[:,1:3]-O[:,3:5],[5,95],axis=0).round(1).tolist(),'area',np.median(O[ok,8]))
        e=(O[:,6:8]-O[:,1:3])/O[:,5:6]
        for n in('Idle','Turn','Walk','Run','Sprint','Jump','Land','Stop','Dash','Crouch','Climb','Fall','Fly'):
            m=np.array([any(a<=f<=b for a,b,q,_ in TL[k] if q==n) for f in O[:,0]]); print(n,int(m.sum()),'found',ok[m].mean().round(2),end=' | ')
        print()
        cap=cv2.VideoCapture('ref/moveset.mp4'); V=[]
        for f in(2000,1900,1550,2905,2935,2975,3005,3040,3075,3110,4726,4958):
            cap.set(1,f); im=cap.read()[1]; im=(im[:720] if k=='R6' else im[720:])[18:246,868:1272]; q=O[int(f-O[0,0])]; c=im[max(0,int(q[2])-32):int(q[2])+32,int(q[1])-32:int(q[1])+32]; c=cv2.resize(c,(384,384),interpolation=cv2.INTER_CUBIC); ox,oy=int(q[1])-32,max(0,int(q[2])-32)
            q_=np.radians(q[11]); RR=np.array([[np.cos(q_),np.sin(q_)],[-np.sin(q_),np.cos(q_)]])
            for p_ in SE@RR: cv2.circle(c,(int((q[1]+p_[0]*.625*q[5]-ox+.5)*6),int((q[2]+p_[1]*.615*q[5]-oy+.5)*6)),2,(255,0,255),-1)
            if q[9]>.3: cv2.circle(c,(int((q[6]-ox+.5)*6),int((q[7]-oy+.5)*6)),6,(0,255,0),2)
            cv2.putText(c,str(f),(8,24),0,.7,(0,0,0),2); V.append(c)
        cv2.imwrite(f'out/ns_{k}.png',np.vstack([np.hstack(V[:6]),np.hstack(V[6:])]))
