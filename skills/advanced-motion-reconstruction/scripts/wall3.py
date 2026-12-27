"""the climbing wall as a second map: face plane z=ZW, x from XL to XR, bars at fixed heights"""
from loc3 import *
def wood(im):
    b,g,r=[im[...,j].astype(int) for j in range(3)]; return ((r-b>28)&(r-b<100)&(r>60)&(r<175)&(g<r)&(g-b>8)&(r-g<62)).astype(np.uint8)
def base(im):
    """lowest wall pixel per column (wood or bar above, pale floor below)"""
    b,g,r=[im[...,j].astype(int) for j in range(3)]; fl=(r>150)&(g>145)&(b>130)&(abs(r-g)<16)&(r-b<45); w=wood(im); o=[]
    for x in list(range(20,460,8))+list(range(770,1270,8)):
        ys=np.nonzero(w[:,x])[0]
        if len(ys)<20: continue
        y=ys[-1]
        for t in range(y,min(y+12,712)):
            if fl[t:t+6,x].all(): o.append((x+.5,t)); break
    return np.array(o).reshape(-1,2)
