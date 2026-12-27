import numpy as np,cv2
def classify2(bgr,inset=False):
    """moveset video: sandy ground, sky, orange/navy props"""
    a=bgr.astype(np.float32); b,g,r=a[...,0],a[...,1],a[...,2]; mx=a.max(-1); mn=a.min(-1); o=np.zeros(b.shape,np.uint8)
    o[(r>60)&(g<.33*r)&(b<.36*r)]=1
    o[(g>60)&(g>1.7*r)&(g>1.7*b)]=2
    o[(r>90)&(g>.6*r)&(b<.26*r)&(g<1.02*r)]=3
    o[(b>120)&(b>1.45*g)&(g>1.4*r)&(g>60)]=5
    o[(b>55)&(b>1.7*g)&(r>1.25*g)&(o==0)]=4
    if not inset: o[(mn>120)&(b>=r+3)&(mx-mn<60)&(o==0)]=6
    else: o[(mn>120)&(b>=r-6)&(mx-mn<45)&(o==0)]=6
    o[(mn>110)&(r-b>(24 if not inset else 40))&(r-b<95)&(r-g<45)&(g-b>8)&(mx>160)&(o==0)]=7
    return o
