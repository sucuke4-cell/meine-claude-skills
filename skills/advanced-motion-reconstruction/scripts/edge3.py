from loc3 import *
def edge(im):
    """first floor pixel under the green field per column (far edge of the floor)"""
    b,g,r=[im[...,j].astype(int) for j in range(3)]; fl=(r>165)&(g>160)&(b>145)&(r-b<45)&(abs(r-g)<16); o=[]
    for x in range(14,1266,4):
        ys=np.nonzero(fl[258:480,x])[0]
        if len(ys):
            y=ys[0]+258
            if fl[y:y+6,x].all() and (g[y-8:y-4,x]>r[y-8:y-4,x]+20).all() and (g[y-8:y-4,x]>b[y-8:y-4,x]+5).all(): o.append((x+.5,y-1.5))
    return np.array(o).reshape(-1,2)
