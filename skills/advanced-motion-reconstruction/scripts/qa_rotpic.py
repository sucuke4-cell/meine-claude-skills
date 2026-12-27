"""is a coloured face TURNED against the film? works on a finished comparison film (left original, right ours), kick film. python qa_rotpic.py film.mp4 [frames]"""
import cv2,numpy as np,sys; from cls2 import classify2; import numba as nb; R=26; TH=np.radians(np.arange(-32,33,4.))
@nb.njit(cache=True,fastmath=True)
def best(p,y,x,cl,cy,cx,TH):
    H,W=p.shape; n=len(y); B=np.zeros(len(TH)); yy=np.empty(n,np.int64); xx=np.empty(n,np.int64)
    for a in range(len(TH)):
        c,s=np.cos(TH[a]),np.sin(TH[a]); m=0.
        for i in range(n): yy[i]=int(round(cy+s*(x[i]-cx)+c*(y[i]-cy))); xx[i]=int(round(cx+c*(x[i]-cx)-s*(y[i]-cy)))
        for dy in range(-10,11,2):
            for dx in range(-10,11,2):
                t=0
                for i in range(n):
                    u=yy[i]+dy; v=xx[i]+dx
                    if 0<=u<H and 0<=v<W and p[u,v]==cl: t+=1
                g=t/n-.0008*np.sqrt(dx*dx+dy*dy)
                if g>m: m=g
        B[a]=m
    return B
if __name__=='__main__':
    cap=cv2.VideoCapture(sys.argv[1]); N=int(sys.argv[2]) if len(sys.argv)>2 else 488; O=[]
    for n in range(N):
        ok,im=cap.read()
        if not ok: break
        w=im.shape[1]//2; A,B=[classify2(cv2.GaussianBlur(x,(3,3),0))[45:625] for x in(im[:,:w],im[:,w:])]; P=np.pad(A,R).astype(np.int64)
        for c in(1,3,4,5):
            m=cv2.morphologyEx((B==c).astype(np.uint8),cv2.MORPH_OPEN,np.ones((5,5),np.uint8)); k,l,st,_=cv2.connectedComponentsWithStats(m,connectivity=4)
            for i in range(1,k):
                if st[i][4]<700: continue
                y,x=np.nonzero(l==i); cy,cx=y.mean()+R,x.mean()+R
                if len(y)>900: q=np.random.default_rng(0).choice(len(y),900,False); y,x=y[q],x[q]
                b=best(P,y+R,x+R,c,cy,cx,TH); j=int(b.argmax()); z=len(TH)//2; O.append((n,c,np.degrees(TH[j]),b[z],b[j],cx-R,cy-R,st[i][4]))
    O=np.array(O); bad=(abs(O[:,2])>=8)&(O[:,4]-O[:,3]>.04)&(O[:,4]>.6); print('faces',len(O),'turned >= 8 deg with clear gain',bad.sum(),f'{100*bad.mean():.1f}%'); half=N//2; seen=[]
    for c in(1,3,4,5):
        e=O[bad&(O[:,1]==c)]
        for f in sorted(set(e[:,0].astype(int))):
            for q in e[e[:,0]==f]: seen.append((f//half,f%half,c,q[2],round(q[4]-q[3],2),int(q[5]),int(q[6]),int(q[7])))
    seen.sort(); print('view frame colour turn gain x y size'); print('\n'.join(' '.join(map(str,s)) for s in seen[:90]))
