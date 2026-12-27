"""which face colour is this pixel? colour table learned from the film (seelearn.py) instead of colour rules; thin strips survive. main(img) / small(img): class pictures in full size
python seecls.py KIND '[frames]' out.png"""
import numpy as np,cv2; P_=np.load('fit/seelut.npz')['P']; COL=(1,2,3,4,5)
def look(I,v): return P_[v][I[...,2]>>2,I[...,1]>>2,I[...,0]>>2].copy()
def comps(m): return cv2.connectedComponentsWithStats(m.astype(np.uint8),connectivity=8)
def body(c,r,mn,op,I=None):
    """only what hangs together with the coloured body: big coloured pieces, small ones close to them; writing and undersides only when they touch it"""
    col=np.isin(c,COL); k,l,st,_=comps(col); big=st[:,4]>=mn; big[0]=False; core=big[l]; near=cv2.dilate(core.astype(np.uint8),np.ones((r,r),np.uint8))>0; keep=np.zeros(k,bool); keep[np.unique(l[near&col])]=True; keep[st[:,4]<4]=False; keep[0]=False; c[col&~keep[l]]=0; col=np.isin(c,COL)
    w=(c==6).astype(np.uint8); c[(w>0)&(cv2.morphologyEx(w,cv2.MORPH_OPEN,np.ones((op,op),np.uint8))==0)]=0   # mixed pixels at the edges look white
    t=cv2.dilate(col.astype(np.uint8),np.ones((5,5),np.uint8))>0; t9=cv2.dilate(col.astype(np.uint8),np.ones((9,9),np.uint8))>0
    for q in(6,8):
        k,l,st,_=comps(c==q); ok=np.zeros(k,bool); w=(c==q); touch=np.bincount(l[w&t],minlength=k); edge=np.bincount(l[w&(cv2.erode(w.astype(np.uint8),np.ones((3,3),np.uint8))==0)],minlength=k); ok=(touch>=np.maximum(3,.30*edge))&(st[:,4]>=5); 
        if q==6 and I is not None:   # the end of an arm or leg seen from the front is a neutral grey square that touches the colours with one side only (the floor there is beige): keep it
            for j in np.nonzero(~ok&(st[:,4]>=45))[0]:
                if j==0: continue
                m=np.median(I[l==j].astype(int),0); ok[j]=abs(m[0]-m[2])<16 and abs(m[1]-(m[0]+m[2])/2)<9 and 128<m.mean()<235 and st[j,4]>.55*st[j,2]*st[j,3]*.6 and (t9&(l==j)).sum()>=5
        ok[0]=False; c[w&~ok[l]]=0
    return c
def main(img): c=look(img,0); c[c==7]=0; return body(c,61,60,3)
def small(img):
    c=look(img,1); a=img.astype(np.int16); b,g,r=a[...,0],a[...,1],a[...,2]; c[(r>222)&(g>58)&(g<150)&(abs(b-g)<15)&(r-g>88)]=1   # red in full sun (salmon; orange props have less blue)
    c[c==7]=0; return body(c,45,40,2,img)
if __name__=='__main__':
    import sys; av=sys.argv[:]; sys.argv=['x']; from mvcam import frames; sys.argv=av; pal=np.array([[60,60,60],[206,12,10],[22,172,48],[245,200,10],[92,32,184],[20,132,235],[236,238,242],[226,190,150],[0,0,0]],np.uint8)[:,::-1]; P=[]; K=sys.argv[1]
    for i,im in frames(K,eval(sys.argv[2])):
        a=im[250:610,430:830]; b=im[18:246,868:1272]; ca=main(im)[250:610,430:830]; cb=small(b); h=560; f=lambda x:cv2.resize(x,(int(x.shape[1]*h/x.shape[0]),h),interpolation=0)
        o=np.hstack([f(a),f(pal[ca]),f(b),f(pal[cb])]); cv2.putText(o,str(i),(5,30),0,1,(0,0,255),2); P.append(o)
    n=len(P); P=P+[P[0]*0]*(n%2); cv2.imwrite(sys.argv[3],np.vstack([np.hstack(P[j:j+2]) for j in range(0,len(P),2)]) if n>3 else np.vstack(P))
