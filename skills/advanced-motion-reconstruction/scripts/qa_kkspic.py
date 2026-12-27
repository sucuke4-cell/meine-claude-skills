"""Kick Kick Slam: how far are our coloured faces from the same faces in the film? (finished comparison film, left original, right ours). python qa_kkspic.py film.mp4"""
import cv2,numpy as np,sys; from cls2 import classify2
cap=cv2.VideoCapture(sys.argv[1]); O=[]; r=16; n=0; H=[]
while True:
    ok,im=cap.read()
    if not ok: break
    w=im.shape[1]//2; A,B=[classify2(cv2.GaussianBlur(x,(3,3),0))[45:625] for x in(im[:,:w],im[:,w:])]; P=np.pad(A,r)
    body=np.isin(B,(1,3,4,5)); ys=np.nonzero(body.any(1))[0]; H.append(np.ptp(ys) if len(ys) else 0)
    for c in(1,3,4,5):
        m=cv2.morphologyEx((B==c).astype(np.uint8),cv2.MORPH_OPEN,np.ones((5,5),np.uint8)); k,l,st,_=cv2.connectedComponentsWithStats(m,connectivity=4)
        for i in range(1,k):
            if st[i][4]<350: continue
            y,x=np.nonzero(l==i); q=np.arange(len(y)) if len(y)<900 else np.random.default_rng(0).choice(len(y),900,False); y,x=y[q],x[q]; best=(-1,0,0)
            for dy in range(-r,r+1):
                for dx in range(-r,r+1):
                    t=(P[y+r+dy,x+r+dx]==c).mean()-.003*np.hypot(dx,dy)
                    if t>best[0]: best=(t,dx,dy)
            O.append((n,c,np.hypot(best[1],best[2]) if best[0]>.35 else np.nan,best[1],best[2],best[0]))
    n+=1
O=np.array(O); h=np.percentile(H,75)*1.27; ok=~np.isnan(O[:,2]); print(sys.argv[1],'pictures',n,'faces',len(O),'found %.1f %%'%(100*ok.mean()),'shift px median %.1f p90 %.1f'%tuple(np.percentile(O[ok,2],[50,90])),'figure height about %.0f px -> %% of height median %.2f p90 %.2f'%(h,*(100*np.percentile(O[ok,2],[50,90])/h)),'mean direction',np.median(O[ok,3:5],0))
for v,a in(('side view',O[:,0]<n/2),('front view',O[:,0]>=n/2)): m=a&ok; print('  ',v,'found %.0f %%'%(100*ok[a].mean()),'px median %.1f p90 %.1f'%tuple(np.percentile(O[m,2],[50,90])))
f=O[:,0].astype(int)%(n//2); b=[(int(q*12),round(float(np.nanmedian(O[(f//12==q),2])),1),round(float(np.isnan(O[f//12==q,2]).mean()),2)) for q in range(n//24)]; print('   per 12 pictures (first picture, median px, share not found)',b)
