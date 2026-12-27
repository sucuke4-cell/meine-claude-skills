"""the place of the original as a set for our film: floor with joints, rings, spokes, boards (measured, loc3/tiles), wall (wallmap), tunnel, blocks, flags. All sizes in map studs."""
import numpy as np, cv2, os
N=150.; RES=16; NAVY=np.array([.03,.235,.35]); PALE=np.array([.824,.82,.776]); RED=np.array([.93,.40,.29]); JO=np.array([.70,.69,.65])
SUN=np.array([.425,.857,.247])
H=24.38; ZF=-93.67; WD=19.2
def solids():
    """boxes: centre, size, class (11 wall with picture, 12 navy, 13 red, 14 pale, 15 teal, 16 yellow)"""
    b=[]; a=lambda c,s,k:b.append((c,s,k)); a((0,H/2,ZF-WD/2),(36.4,H,WD),11); a((0,H+.01,ZF-WD/2),(36.42,.04,WD+.02),14); a((0,H-.23,ZF+.06),(37.2,.48,.12),13)
    for s in(-1,1): a((s*18.85,11.78,ZF-.4),(1.5,23.56,1.4),12)
    for s in(-1,1):
        for j in range(7): a((s*5.2,2.6,-38.-3*j),(.4,5.2,.4),13)
        a((s*5.2,5.39,-47.),(.42,.38,18.4),12)
    for j in range(7): a((0,5.,-38.-3*j),(10.81,.41,.41),18)
    a((-84.9,2.,-30.5),(10,4,10),15); a((-99.4,4.,-46.),(10,8,10),16); a((-85.,6.,-62.4),(11.,12,10),13)
    for c,q in(((-84.9,4.,-30.5),(10,10)),((-99.4,8.,-46.),(10,10)),((-85.,12.,-62.4),(11.,10))): a((c[0],c[1]+.02,c[2]),(q[0]+.02,.06,q[1]+.02),14)   # pale tops
    for x,z in((0,-145),(133,-131),(145,0),(133,131),(0,145),(-133,131),(-145,0),(-133,-131)): a((x,13,z),(.6,26,.6),12); a((x,23.6,z+1.6),(.3,3.2,2.8),17)
    for n in range(1,18): a((.1,1.3735*n-.148,ZF+.085),(34.9,.19 if n%4==0 else .17,.17),13 if n%4==0 else 12)   # painted bars on the wall (barfit.py)
    return np.array([x[0] for x in b],float),np.array([x[1] for x in b],float),np.array([x[2] for x in b])
def floor(plain=False):
    NAVY=np.array([.15,.25,.31]) if plain else globals()['NAVY']
    n=int(2*N*RES); I=np.empty((n,n,3),np.float32); I[:]=PALE; px=lambda v:(np.asarray(v)+N)*RES; S=8   # cv2 sub pixel shift 3
    L=np.zeros((n,n),np.float32); 
    for v in np.arange(-140,141,10.): 
        a=px(v); 
        for j in range(int(a)-1,int(a)+2): w=max(0.,1-abs(j+.5-a)/1.05); L[:,j]=np.maximum(L[:,j],w); L[j]=np.maximum(L[j],w)
    I=I*(1-L[...,None])+JO.astype(np.float32)*L[...,None]
    yy,xx=np.mgrid[0:n,0:n].astype(np.float32); X=(xx+.5)/RES-N; Z=(yy+.5)/RES-N; r=np.hypot(X,Z); an=np.arctan2(X,-Z); al=np.zeros((n,n),np.float32); e=lambda d,w:np.clip((w-d)*RES+.5,0,1)
    for q in(10,20,30,40):
        m=int(1.6*q+24); ph=(an/(2*np.pi)*m+.5)%1.; al=np.maximum(al,e(np.abs(r-q),.16)*np.clip((.275-np.abs(ph-.5))*q*2*np.pi/m*RES+.5,0,1))   # 40 56 72 88 dashes, counted in the unrolled floor (polar.py)
    rd=np.zeros((n,n),np.float32)
    for j in range(8):
        t=j*np.pi/4; u=X*np.sin(t)-Z*np.cos(t); v=X*np.cos(t)+Z*np.sin(t); q=e(np.abs(v),.265 if j%2==0 else .165)*((u>2.03)&(u<42.1)); 
        if j==0: rd=q
        else: al=np.maximum(al,q)
    al*=(rd==0); I=I*(1-al[...,None])+NAVY.astype(np.float32)*al[...,None]; I=I*(1-rd[...,None])+RED.astype(np.float32)*rd[...,None]
    for j,t in enumerate(('F','FR','R','BR','B','BL','L','FL')):   # boards with letters, readable from the middle
        s=44; U=np.zeros((s*4,s*4),np.uint8); (w,h),_=cv2.getTextSize(t,0,2.6,14); 
        if not plain: cv2.putText(U,t,((s*4-w)//2,(s*4+h)//2),0,2.6,255,14,16)
        U=(np.rot90(U)/255.)[...,None]; T=((RED if j==0 else NAVY)*(1-U)+PALE*U).astype(np.float32); a=j*np.pi/4; cx,cz=44.8*np.sin(a),-44.8*np.cos(a); R_=np.array([[np.cos(a),-np.sin(a)],[np.sin(a),np.cos(a)]]); hw=2.2; q=(np.array([[-hw,-hw],[hw,-hw],[hw,hw],[-hw,hw]])@R_.T+[cx,cz]+N)*RES; M=cv2.getPerspectiveTransform(np.float32([[0,0],[s*4,0],[s*4,s*4],[0,s*4]]),q.astype(np.float32)); W=cv2.warpPerspective(T,M,(n,n),flags=cv2.INTER_AREA); K=cv2.warpPerspective(np.ones((s*4,s*4),np.float32),M,(n,n),flags=cv2.INTER_LINEAR); I=I*(1-K[...,None])+W*K[...,None]
    b=np.maximum(np.abs(X),np.abs(Z))>N-1.; I[b]=NAVY
    if plain: return I   # the small view of the original has no letters and no shadows
    # still shadows of the solids: project the boxes along the sun
    sh=np.zeros((n,n),np.uint8); C,S_,k_=solids(); C,S_=C[k_!=18],S_[k_!=18]; d=SUN[[0,2]]/SUN[1]
    for c,s in zip(C,S_):
        p=np.array([[x,y,z] for x in(-.5,.5) for y in(-.5,.5) for z in(-.5,.5)])*s+c; g=p[:,[0,2]]-np.maximum(p[:,1:2],0)*d; cv2.fillConvexPoly(sh,cv2.convexHull(((g+N)*RES).astype(np.int32)),1)
    k=cv2.GaussianBlur(sh.astype(np.float32),(0,0),2.2)[...,None]; I=I*(1-k*np.array([.50,.41,.37],np.float32)); return I
def mips(shadows=True):
    f='fit/floor3d.npy' if shadows else 'fit/floor3d_plain.npy'
    if not os.path.exists(f): np.save(f,floor(not shadows))
    a=np.load(f); o=[a]
    for _ in range(5): o.append(cv2.resize(o[-1],None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA))
    off=np.cumsum([0]+[x.size//3 for x in o]); return np.concatenate([x.reshape(-1,3) for x in o]).astype(np.float32),off,np.array([len(x) for x in o])
def wallpic():
    """planks of the wall put together from the film at 40 px per stud (walltrack.py); bars are own boxes, behind them the planks go on; shadow and glow of the figure are taken out. Three sizes below each other: 40, 20, 10 px per stud"""
    z=np.load('fit/wallsharp.npz'); I=z['M'].astype(np.float32).clip(0,255); ny,nx=I.shape[:2]; bad=(z['B']<=0)|(I.max(-1)<18); Y=lambda y:int(round((24.-y)*40))
    for n in range(1,18): c=1.3735*n-.148; bad[max(0,Y(c+.30)):Y(c-.27)]=True
    bad[:,:44]=True; bad[:,1476:]=True; bad[:Y(23.25)]=True; bad[Y(.12):]=True; g=I@np.float32([.114,.587,.299]); ok=(~bad).astype(np.float32); m=cv2.GaussianBlur(g*ok,(0,0),30)/np.maximum(cv2.GaussianBlur(ok,(0,0),30),1e-3); t=np.median(g[~bad]); I*=np.clip(t/np.maximum(m,20),.6,2.2)[...,None]
    S=I.copy(); B=bad.copy()
    for d in(80.6,-80.6,161.2,-161.2,40.3,-40.3,241.8,-241.8,322.4,-322.4,403.,-403.):   # one plank is 40.3 px high: fill with the planks two rows further
        for e in(0,167,-167): k=np.roll(np.roll(S,int(round(d)),0),e,1); q=np.roll(np.roll(bad,int(round(d)),0),e,1); y=np.arange(ny)[:,None]-int(round(d)); x=np.arange(nx)[None]-e; u=B&~q&(y>=0)&(y<ny)&(x>=0)&(x<nx); I[u]=k[u]; B&=~u
    if B.any(): I=cv2.inpaint(I.clip(0,255).astype(np.uint8),B.astype(np.uint8),5,cv2.INPAINT_TELEA).astype(np.float32)
    o=np.zeros((ny*7//4,nx,3),np.float32); o[:ny]=I; h=cv2.resize(I,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA); o[ny:ny+ny//2,:nx//2]=h; q=cv2.resize(h,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA); o[ny+ny//2:,:nx//4]=q
    return o[...,::-1].clip(0,255)/255/.93
if __name__=='__main__': cv2.imwrite('out/z1.png',(cv2.resize(floor(),(1200,1200),interpolation=cv2.INTER_AREA)[...,::-1]*255).astype(np.uint8)); cv2.imwrite('out/z2.png',(wallpic()[...,::-1]*255).clip(0,255).astype(np.uint8))
