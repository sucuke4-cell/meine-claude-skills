#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""ANY picture(s) -> one closed, textured 3D model whose outlines match them.
  python3 any_to_3d.py cfg.json --grid      cut-outs with a coordinate grid (seconds)
  python3 any_to_3d.py cfg.json --preview   limits, carvings and hidden spots drawn on the pictures
  python3 any_to_3d.py cfg.json             full build: .blend .glb _roblox.glb sheet.jpg info.json
Config: see references/anything.md. All coordinates are pixels of the picture they are read from."""
import cv2, numpy as np, json, sys, os, time, math, ctypes, subprocess
T0=time.time(); say=lambda *a: print(f'[{time.time()-T0:5.0f}s]',*a,flush=True)
C=json.load(open(sys.argv[1])); BASE=os.path.dirname(os.path.abspath(sys.argv[1])); NAME=C['name']; HERE=os.path.dirname(os.path.abspath(__file__))
OUT=os.path.join(C.get('out',BASE),NAME); os.makedirs(OUT,exist_ok=True); o_=lambda f: os.path.join(OUT,f)
KIND=C.get('kind','soft'); assert KIND in ('soft','hard','round','flat','puff'),'kind must be soft, hard, round, flat or puff'
G=lambda a,s: cv2.GaussianBlur(np.asarray(a,np.float32),(0,0),s) if s>0 else np.asarray(a,np.float32)
dt=lambda m: cv2.distanceTransform(np.pad(m.astype(np.uint8),1),cv2.DIST_L2,5)[1:-1,1:-1]
def nearest(bad):
    _,lab=cv2.distanceTransformWithLabels(bad.astype(np.uint8),cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL); ys,xs=np.nonzero(~bad); t=np.zeros((lab.max()+1,2),int); t[lab[ys,xs]]=np.c_[ys,xs]; q=t[lab]; return q[...,0],q[...,1]
# ---------------------------------------------------------------- pictures -> cut-outs -> views
def load(p):
    im=cv2.imread(os.path.join(BASE,p),cv2.IMREAD_UNCHANGED); assert im is not None,'cannot read '+p
    if im.dtype==np.uint16: im=(im>>8).astype(np.uint8)
    if im.ndim==2: im=cv2.cvtColor(im,cv2.COLOR_GRAY2BGR)
    al=None
    if im.shape[2]==4: al=im[...,3]; a=al[...,None]/255.; im=(im[...,:3]*a+190*(1-a)).astype(np.uint8); al=None if al.min()>250 else al
    return np.ascontiguousarray(im[...,:3]),al
def cut(im,al):
    H,W=im.shape[:2]; hm=C.get('hole_min',90)
    if al is not None: return (al>127).astype(np.uint8)
    f=im.astype(np.float32); b=max(5,W//250); yy,xx=np.mgrid[0:H,0:W].astype(np.float32); xx/=W; yy/=H; e=np.zeros((H,W),bool); e[:b]=e[-b:]=True; e[:,:b]=e[:,-b:]=True; ys,xs=np.nonzero(e); j=slice(None,None,max(1,len(ys)//15000)); ys,xs=ys[j],xs[j]; B=lambda x,y: [np.ones_like(x),x,y,x*x,y*y]; A=np.stack(B(xs/W,ys/H),1); bg=np.zeros_like(f)
    for c in range(3):    # soft gradient background, ignoring anything that touches the border
        v=f[ys,xs,c]; w=np.ones(len(v))
        for _ in range(8): q=np.linalg.lstsq(A*w[:,None],v*w,rcond=None)[0]; w=1/(1+((A@q-v)/5)**2)
        bg[...,c]=sum(k*t for k,t in zip(q,B(xx,yy)))
    d=np.abs(f-bg).max(2); tol=C.get('bg_tolerance',14); n,l,st,_=cv2.connectedComponentsWithStats((d<tol).astype(np.uint8),connectivity=4); keep=np.isin(l,1+np.flatnonzero(st[1:,4]>hm)); keep=keep if C.get('inner_holes',True) else np.isin(l,np.setdiff1d(np.unique(np.r_[l[0],l[-1],l[:,0],l[:,-1]]),[0]))   # false: white clothes on a light background are not holes
    for x,y in C.get('not_holes',[]): keep&=l!=l[int(y),int(x)]
    m=np.where(keep,cv2.GC_PR_BGD,cv2.GC_PR_FGD).astype(np.uint8); m[cv2.erode(keep.astype(np.uint8),np.ones((9,9)))>0]=cv2.GC_BGD; m[cv2.erode((~keep).astype(np.uint8),np.ones((11,11)))>0]=cv2.GC_FGD; m[(l==1+int(np.argmax(st[1:,4])))&(d<tol*.8)]=cv2.GC_BGD
    for x,y in C.get('gaps',[]): q=np.zeros((H+2,W+2),np.uint8); cv2.floodFill((d<tol*1.6).astype(np.uint8),q,(int(x),int(y)),1,flags=4|cv2.FLOODFILL_MASK_ONLY|(1<<8)); m[q[1:-1,1:-1]>0]=cv2.GC_BGD
    for p in C.get('cut',[]): cv2.fillPoly(m,[np.array(p,np.int32)],cv2.GC_BGD)
    for p in C.get('keep',[]): cv2.fillPoly(m,[np.array(p,np.int32)],cv2.GC_FGD)
    cv2.grabCut(im,m,None,np.zeros((1,65)),np.zeros((1,65)),3,cv2.GC_INIT_WITH_MASK); return np.isin(m,(1,3)).astype(np.uint8)
def tidy(q):
    n,l,st,_=cv2.connectedComponentsWithStats(1-q,connectivity=4); q=q.copy(); q[np.isin(l,[j for j in range(1,n) if st[j,4]<C.get('hole_min',90)])]=1; return (G(q,1.)>.5).astype(np.uint8)
ORDER={1:['front'],2:['front','side'],3:['front','side','back'],4:['front','side','back','top']}
PIC,MASK,SRC={},{},{}
if 'sheet' in C:
    im,al=load(C['sheet']); m=cut(im,al); order=C.get('order'); g=cv2.dilate(m,np.ones((C.get('join',9),)*2,np.uint8)); n,l,st,ce=cv2.connectedComponentsWithStats(g); big=[i for i in 1+np.argsort(-st[1:,4]) if st[i,4]>.04*st[1:,4].max()]; big=big[:len(order)] if order else big[:4]; order=order or ORDER[len(big)]
    assert len(big)==len(order),f'found {len(big)} separate views, expected {order}: they touch, or "order" is wrong'
    big.sort(key=lambda i: ce[i][1]); hh=np.median([st[i,3] for i in big]); rows=[[big[0]]]
    for i in big[1:]: rows[-1].append(i) if ce[i][1]-np.mean([ce[j][1] for j in rows[-1]])<.55*hh else rows.append([i])
    for v,i in zip(order,[i for r in rows for i in sorted(r,key=lambda i: ce[i][0])]): PIC[v],MASK[v],SRC[v]=im,tidy(((l==i)&(m>0)).astype(np.uint8)),C['sheet']
else:
    for v,p in C['views'].items(): im,al=load(p); m=cut(im,al); n,l,st,_=cv2.connectedComponentsWithStats(cv2.dilate(m,np.ones((C.get('join',9),)*2,np.uint8))); PIC[v],MASK[v],SRC[v]=im,tidy(((l==1+int(np.argmax(st[1:,4])))&(m>0)).astype(np.uint8)),p
def rough_cut(im,poly):   # a photo with a busy background: a rough outline drawn by hand, then snapped to the real edge
    H,W=im.shape[:2]; a=np.zeros((H,W),np.uint8); cv2.fillPoly(a,[np.array(poly,np.int32)],1); e=max(5,W//70)|1; m=np.full((H,W),cv2.GC_BGD,np.uint8); m[cv2.dilate(a,np.ones((e,e)))>0]=cv2.GC_PR_BGD; m[a>0]=cv2.GC_PR_FGD; m[cv2.erode(a,np.ones((e+6,e+6)))>0]=cv2.GC_FGD
    cv2.grabCut(im,m,None,np.zeros((1,65)),np.zeros((1,65)),4,cv2.GC_INIT_WITH_MASK); q=np.isin(m,(1,3)).astype(np.uint8); n,l,st,_=cv2.connectedComponentsWithStats(q); q=(l==1+np.argmax(st[1:,4])).astype(np.uint8); return (G(cv2.morphologyEx(q,cv2.MORPH_CLOSE,np.ones((7,7),np.uint8)),2)>.5).astype(np.uint8)
if C.get('original'):   # put the user's own picture on top of the generated one, matched by points both pictures show
    from scipy.interpolate import RBFInterpolator
    q=C['original']; oi,oa=load(q['image']); om=rough_cut(oi,q['outline']) if 'outline' in q else (oa>127).astype(np.uint8) if oa is not None else cut(oi,None); v=q['view']; H,W=PIC[v].shape[:2]; pp=np.array(q['points'],float); g=8; gy,gx=np.mgrid[0:H+g:g,0:W+g:g]; f=RBFInterpolator(pp[:,2:4],pp[:,:2],kernel='thin_plate_spline',smoothing=q.get('loose',2.))(np.c_[gx.ravel(),gy.ravel()].astype(float)).reshape(*gx.shape,2).astype(np.float32); f=cv2.resize(f,(gx.shape[1]*g,gx.shape[0]*g),interpolation=cv2.INTER_CUBIC); sh_=(g-1)/2; f=cv2.warpAffine(f,np.array([[1,0,-sh_],[0,1,-sh_]],np.float32),(W,H),borderMode=cv2.BORDER_REPLICATE); k=q.get('trim',5); src=oi[nearest(cv2.erode(om,np.ones((2*k+1,2*k+1),np.uint8))==0)]; a=G(cv2.remap(cv2.erode(om,np.ones((2*k+1,2*k+1),np.uint8)).astype(np.float32),f[...,0],f[...,1],cv2.INTER_LINEAR),q.get('feather',4))[...,None]*(MASK[v][...,None]>0)
    for p in q.get('skip',[]): z=np.zeros((H,W),np.uint8); cv2.fillPoly(z,[np.array(p,np.int32)],1); a=a*(1-G(z,3)[...,None])
    PIC[v]=(PIC[v]*(1-a)+cv2.remap(src,f[...,0],f[...,1],cv2.INTER_CUBIC)*a).clip(0,255).astype(np.uint8); cv2.imwrite(o_('original_on_'+v+'.png'),PIC[v]); say('original picture placed on the',v,'view, covers',round(float((a[...,0]>.5).sum()/MASK[v].sum()),2))
assert set(PIC)<={'front','back','side','side2','top','bottom'},'views are front, back, side, side2, top, bottom'
def box(m): y,x=np.nonzero(m); return int(x.min()),int(x.max()),int(y.min()),int(y.max())
for key,val in (('add',1),('sub',0)):   # correct an outline by hand where the pictures disagree
    for v,ps in C.get(key,{}).items(): [cv2.fillPoly(MASK[v],[np.array(p,np.int32)],val) for p in ps]
BOX={v:box(m) for v,m in MASK.items()}
for v,b in C.get('boxes',{}).items(): BOX[v]=(int(b[0]),int(b[2]),int(b[1]),int(b[3]))    # line the views up on the body only, when something (mirrors, a hat) sticks out in one picture but not in the other
if '--grid' in sys.argv:
    for p in dict.fromkeys(SRC.values()):
        vs=[v for v in SRC if SRC[v]==p]; g=PIC[vs[0]].copy(); H,W=g.shape[:2]; a=sum(MASK[v] for v in vs)==0; g[a]=g[a]//2+np.array([90,0,90],np.uint8)
        for q in range(0,W,50): cv2.line(g,(q,0),(q,H),(0,0,255) if q%100==0 else (170,170,255),1); q%100==0 and cv2.putText(g,str(q),(q+2,12),0,.42,(0,0,0),1)
        for q in range(0,H,50): cv2.line(g,(0,q),(W,q),(0,0,255) if q%100==0 else (170,170,255),1); q%100==0 and cv2.putText(g,str(q),(2,q-2),0,.42,(0,0,0),1)
        for v in vs: cv2.putText(g,v,(BOX[v][0],max(14,BOX[v][2]-8)),0,.8,(0,110,0),2)
        cv2.imwrite(o_('grid.png' if len(set(SRC.values()))==1 else f'grid_{vs[0]}.png'),g)
    say('views',BOX); sys.exit()
# one shared space: x right (front picture), y depth (0 = front), z down (row). All pictures are stretched onto the same box
ALONE=None
if len(PIC)==1 or KIND in ('round','flat','puff'):
    ALONE=next(iter(PIC)); 
    if ALONE!='front': 
        for D in (PIC,MASK,SRC,BOX): D['front']=D.pop(ALONE)
    if KIND in ('soft','hard'): KIND='puff' if KIND=='soft' else 'flat'
wh=lambda v: (BOX[v][1]-BOX[v][0]+1.,BOX[v][3]-BOX[v][2]+1.); first=lambda *a: next((v for v in a if v in BOX),None); fv,sv,tv=first('front','back'),first('side','side2'),first('top','bottom')
TURN={'down':None,'up':cv2.ROTATE_180,'left':cv2.ROTATE_90_COUNTERCLOCKWISE,'right':cv2.ROTATE_90_CLOCKWISE}[C.get('top_front','down')]
if tv and TURN is not None:
    if 'top' in PIC:
        H,W=MASK['top'].shape; x0,x1,y0,y1=BOX['top']; q=np.zeros((H,W),np.uint8); q[y0:y1+1,x0:x1+1]=1; PIC['top']=cv2.rotate(PIC['top'],TURN); MASK['top']=cv2.rotate(MASK['top'],TURN); BOX['top']=box(cv2.rotate(q,TURN))
if 'top' in PIC and 'top_front' not in C: say('top view: taking the FRONT to be at the BOTTOM of that picture; if not, set "top_front" to up, left or right')
if ALONE: X,Z=wh('front'); Y={'round':X if C.get('axis','z')=='z' else Z,'flat':C.get('depth',.12)*min(X,Z),'puff':C.get('depth',.6)*min(X,Z)}[KIND]
elif fv: X,Z=wh(fv); Y=wh(sv)[0]*Z/wh(sv)[1] if sv else wh(tv)[1]*X/wh(tv)[0]
else: Y,Z=wh(sv); X=wh(tv)[0]*Y/wh(tv)[1]
Y*=C.get('stretch_depth',1); K=C.get('units',900)/max(X,Y,Z); P=16; Xk,Yk,Zk=X*K,Y*K,Z*K; NX,NY,NZ=[int(round(a))+2*P for a in (Xk,Yk,Zk)]; FACES=C.get('side_faces','left')
flip={'front':False,'back':True,'side':FACES=='right','side2':FACES!='right','top':False,'bottom':False}; UV_={'front':(Xk,Zk),'back':(Xk,Zk),'side':(Yk,Zk),'side2':(Yk,Zk),'top':(Xk,Yk),'bottom':(Xk,Yk)}; vflip={'top':True,'bottom':False}
def matrix(v):   # object position -> picture pixel
    b=BOX[v]; a,c=UV_[v]; su,sw=(b[1]-b[0])/a,(b[3]-b[2])/c; M=np.zeros((2,4),np.float32); iu=1 if v.startswith('side') else 0; iw=1 if v in ('top','bottom') else 2
    M[0,iu],M[0,3]=(-su,b[1]+su*P) if flip[v] else (su,b[0]-su*P); M[1,iw],M[1,3]=(-sw,b[3]+sw*P) if vflip.get(v) else (sw,b[2]-sw*P); return M
def to_axis(v,i,px):   # picture pixel -> object coordinate
    M=matrix(v); r=0 if abs(M[0,i])>0 else 1; return (np.asarray(px,float)-M[r,3])/M[r,i]
RNG={'front':(1,('side','side2','top','bottom')),'back':(1,('side','side2','top','bottom')),'side':(0,('front','back','top')),'side2':(0,('front','back','top')),'top':(2,('front','back','side')),'bottom':(2,('front','back','side'))}
def canvas(a,v,w,h):   # that picture resampled onto the shared grid
    M=matrix(v); iu=1 if v.startswith('side') else 0; iw=1 if v in ('top','bottom') else 2; k=min(1.,1/max(abs(M[0,iu]),abs(M[1,iw]))); a=G(a,.42/k-.3) if k<.75 else a; return cv2.warpAffine(np.asarray(a,np.float32),np.array([[M[0,iu],0,M[0,3]],[0,M[1,iw],M[1,3]]],np.float32),(w,h),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP)
def sdf(m): m=(G(m,.8)>.5).astype(np.uint8); d=np.where(m>0,dt(m)-.5,.5-dt(1-m) if (m==0).any() else 0); return G(d,.7)
SD={}
for v in MASK: SD[v]=sdf(canvas(MASK[v],v,NY if v.startswith('side') else NX,NY if v in ('top','bottom') else NZ))
def region(q,v):   # polygon or ellipse of a config entry -> soft mask on that view's canvas (rows, columns)
    turned=v=='top' and TURN is not None; b=MASK[v].shape; b=b[::-1] if turned and TURN!=cv2.ROTATE_180 else b; m=np.zeros(b,np.uint8)
    if 'poly' in q: [cv2.fillPoly(m,[np.array(p,np.int32)],255) for p in (q['poly'] if isinstance(q['poly'][0][0],(list,tuple)) else [q['poly']])]
    elif 'at' in q: r=q['r'] if isinstance(q['r'],(list,tuple)) else [q['r']]*2; cv2.ellipse(m,(int(q['at'][0]*8),int(q['at'][1]*8)),(int(r[0]*8),int(r[1]*8)),0,0,360,255,-1,cv2.LINE_AA,3)
    elif 'box' in q: x0,y0,x1,y1=q['box']; m[int(y0):int(y1),int(x0):int(x1)]=255
    m=cv2.rotate(m,TURN) if turned else m
    M=matrix(v); h,w=SD[v].shape if v in SD else (NZ,NX); iu=1 if v.startswith('side') else 0; iw=1 if v in ('top','bottom') else 2; A=np.array([[M[0,iu],0,M[0,3]],[0,M[1,iw],M[1,3]]],np.float32); r=cv2.warpAffine(m,A,(w,h),flags=cv2.INTER_AREA|cv2.WARP_INVERSE_MAP)/255.
    if q.get('mirror') and not v.startswith('side'): r=np.maximum(r,r[:,::-1])
    return G(r,.8)
if '--preview' in sys.argv:
    tiles=[]
    for v in PIC:
        g=PIC[v].copy(); g[MASK[v]==0]=235; b=BOX[v]
        if v=='top' and TURN is not None: back={cv2.ROTATE_180:cv2.ROTATE_180,cv2.ROTATE_90_CLOCKWISE:cv2.ROTATE_90_COUNTERCLOCKWISE,cv2.ROTATE_90_COUNTERCLOCKWISE:cv2.ROTATE_90_CLOCKWISE}[TURN]; g=np.ascontiguousarray(cv2.rotate(g,back)); b=box(cv2.rotate(MASK[v],back))
        for key,col in (('limits',(255,0,255)),('carve',(0,140,255)),('hide',(255,120,0)),('hard_parts',(0,200,0)),('soft_parts',(200,200,0))):
            for q in C.get(key,[]):
                if q['view']!=v: continue
                if 'poly' in q: [cv2.polylines(g,[np.array(p,np.int32)],True,col,3) for p in (q['poly'] if isinstance(q['poly'][0][0],(list,tuple)) else [q['poly']])]
                elif 'at' in q: r=q['r'] if isinstance(q['r'],(list,tuple)) else [q['r']]*2; cv2.ellipse(g,tuple(int(a) for a in q['at']),tuple(int(a) for a in r),0,0,360,col,3)
                elif 'box' in q: cv2.rectangle(g,tuple(int(a) for a in q['box'][:2]),tuple(int(a) for a in q['box'][2:]),col,3)
                if key=='limits': ax,vs=RNG[v]; w=first(*vs); q.setdefault('_draw',w)
        for q in C.get('limits',[]):
            if q.get('view')!=v and first(*RNG[q['view']][1])==v:
                for a in q['range']: cv2.line(g,(int(a),b[2]),(int(a),b[3]),(255,0,255),1) if RNG[q['view']][0]!=2 else cv2.line(g,(b[0],int(a)),(b[1],int(a)),(255,0,255),1)
        for q in C.get('tubes',[]):
            for i,p in enumerate(q['pts']): (cv2.circle(g,(int(p[0]),int(p[1])),max(2,int(p[3])),(0,0,255),2) if v=='front' else v.startswith('side') and cv2.circle(g,(int(p[2]),int(p[1]-BOX['front'][2]+b[2])),max(2,int(p[3])),(0,0,255),2))
        g=g[max(0,b[2]-20):b[3]+20,max(0,b[0]-20):b[1]+20]; s=760/g.shape[0]; tiles.append(cv2.resize(g,None,fx=s,fy=s,interpolation=cv2.INTER_AREA))
    cv2.imwrite(o_('preview.png'),np.hstack(tiles)); say('preview written'); sys.exit()
# ---------------------------------------------------------------- volume
so=f'/tmp/_views_{os.getuid()}.so'; src=os.path.join(HERE,'views.c'); (not os.path.exists(so) or os.path.getmtime(so)<os.path.getmtime(src)) and subprocess.check_call(['gcc','-O3','-march=native','-ffast-math','-fopenmp','-shared','-fPIC',src,'-o',so,'-lm']); lib=ctypes.CDLL(so); pt=lambda a: a.ctypes.data_as(ctypes.c_void_p); fl=ctypes.c_float
ROUND=C.get('round',{'soft':.7}.get(KIND,0)); SLICE=C.get('slice',2.6 if KIND=='soft' and not tv else 0); tT=.004*ROUND*max(Xk,Yk,Zk)**2; LIM=C.get('limits',[]); lm=lambda a,st: np.clip(a/st+.5,0,1).astype(np.float32)
def runs(row):   # centre and half width of the stretch each pixel belongs to
    c=np.diff(np.r_[0,(row>0).astype(int),0]); a,b=np.flatnonzero(c==1),np.flatnonzero(c==-1); ce,h=np.zeros(len(row),np.float32),np.full(len(row),1e-3,np.float32)
    for i,j in zip(a,b): i2,j2=max(0,i-3),min(len(row),j+3); ce[i2:j2],h[i2:j2]=(i+j-1)/2,(j-i)/2
    return ce,h
def poisson(m,depth):   # smooth pillow: round where wide, thin at the outline, no ridges
    from scipy.sparse import coo_matrix; from scipy.sparse.linalg import spsolve
    s=min(1.,300/max(m.shape)); q=cv2.resize(m.astype(np.float32),None,fx=s,fy=s,interpolation=cv2.INTER_AREA)>.5; q[[0,-1]]=False; q[:,[0,-1]]=False; idx=np.full(q.shape,-1); idx[q]=np.arange(q.sum()); ys,xs=np.nonzero(q); I=idx[ys,xs]; r,c,dv=[I],[I],[np.full(len(I),4.)]
    for dy,dx in ((0,1),(0,-1),(1,0),(-1,0)): j=idx[ys+dy,xs+dx]; k=j>=0; r.append(I[k]); c.append(j[k]); dv.append(np.full(k.sum(),-1.))
    u=np.zeros(q.shape); u[q]=spsolve(coo_matrix((np.concatenate(dv),(np.concatenate(r),np.concatenate(c)))).tocsc(),np.ones(len(I))); h=np.sqrt(np.maximum(u,0)); h=cv2.resize((h/h.max()).astype(np.float32),m.shape[::-1],interpolation=cv2.INTER_LINEAR); return G(h,1.)*depth
def axes(st): return [np.arange(0,n+st,st,dtype=np.float32) for n in (NX,NZ,NY)]
smp2=lambda a,u,w: cv2.remap(np.asarray(a,np.float32),*np.meshgrid(u,w),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
def hull(st):   # what all outlines together allow; returns the volume and the projected masks
    xs,zs,ys=axes(st); M=[]; mF=mS=mT=None; cy=NY/2.
    if ALONE:
        d=SD['front']
        if KIND=='round':
            if C.get('axis','z')=='z': q=[runs(r) for r in d]; ce=G(np.array([c[np.argmax(h)] for c,h in q])[None],3)[0]; a=np.array([h.max() for c,h in q]); a=G(a[None],1.)[0]*(a>.01); r=np.hypot(xs[:,None,None]-np.interp(zs,range(NZ),ce)[None,:,None],ys[None,None]-cy); V=lm(np.interp(zs,range(NZ),a)[None,:,None]-r,st)
            else: q=[runs(r) for r in d.T]; ce=G(np.array([c[np.argmax(h)] for c,h in q])[None],3)[0]; a=np.array([h.max() for c,h in q]); a=G(a[None],1.)[0]*(a>.01); r=np.hypot(zs[None,:,None]-np.interp(xs,range(NX),ce)[:,None,None],ys[None,None]-cy); V=lm(np.interp(xs,range(NX),a)[:,None,None]-r,st)
            V=np.ascontiguousarray(V)
        else:
            if KIND=='puff': h=poisson(d>0,Yk/2)
            else: bv=C.get('bevel',.25)*Yk; h=Yk/2-bv+bv*np.sqrt(np.clip(1-(1-np.clip(d/max(bv,1e-3),0,1))**2,0,1))
            h=smp2(h,xs,zs).T; V=np.minimum(lm(h[...,None]-np.abs(ys[None,None]-cy),st),lm(smp2(d,xs,zs).T,st)[...,None])
        mF=lm(smp2(d,xs,zs).T,st); M=[(1,mF)]
    else:
        V=np.ones((len(xs),len(zs),len(ys)),np.float32)
        if fv: mF=lm(smp2(SD['front'] if 'front' in SD else SD['back'],xs,zs).T,st); V=np.minimum(V,mF[:,:,None]); M.append((1,mF))
        if sv: mS=lm(smp2(SD[sv],ys,zs),st); V=np.minimum(V,mS[None]); M.append((0,mS))
        if tv: mT=lm(smp2(SD[tv],xs,ys).T,st); V=np.minimum(V,mT[:,None,:]); M.append((2,mT))
        if SLICE and fv and sv:
            dF,dS=SD[fv],SD[sv]; ix,iy=np.clip(xs,0,NX-1).astype(int),np.clip(ys,0,NY-1).astype(int)
            for k,z in enumerate(np.clip(zs,0,NZ-1).astype(int)):
                c1,a1=runs(dF[z]); c2,a2=runs(dS[z]); u=np.minimum(np.abs(xs-c1[ix])/a1[ix],9); w=np.minimum(np.abs(ys-c2[iy])/a2[iy],9); rho=(u[:,None]**SLICE+w[None]**SLICE)**(1/SLICE); V[:,k]=np.minimum(V[:,k],lm((1-rho)*np.minimum(a1[ix][:,None],a2[iy][None]),st))
        if fv and sv:   # rows where the pictures disagree: keep the painted spot anyway, as a small round bit
            e=(mF>.5)&(V.max(2)<.5)
            if e.any(): rw=SD[sv]>0; hy=np.array([np.flatnonzero(r).mean() if r.any() else np.nan for r in rw]); ok=np.flatnonzero(~np.isnan(hy)); hy=np.interp(zs,ok,hy[ok]); i,k=np.nonzero(e); R=np.maximum(smp2(np.maximum(SD[fv],2),xs,zs).T[i,k],st); V[i,k]=np.maximum(V[i,k],lm(R[:,None]-np.abs(ys[None]-hy[k][:,None]),st))
    for q in LIM:
        v=q['view']; ax,vs=RNG[v]; r=np.sort(to_axis(first(*vs),ax,q['range'])); g=[xs,ys,zs][ax]; b=lm(np.minimum(g-r[0],r[1]-g),st); b=np.maximum(b,lm(np.minimum(NX-1-g-r[0],r[1]-(NX-1-g)),st)) if q.get('mirror') and ax==0 else b; R=region(q,v)
        if ax==1: V=np.minimum(V,np.maximum(1-smp2(R,xs,zs).T[:,:,None],b[None,None]))
        elif ax==0: V=np.minimum(V,np.maximum(1-smp2(R,ys,zs)[None],b[:,None,None]))
        else: V=np.minimum(V,np.maximum(1-smp2(R,xs,ys).T[:,None,:],b[None,:,None]))
    V[[0,-1]]=0; V[:,[0,-1]]=0; V[:,:,[0,-1]]=0; return np.ascontiguousarray(V,np.float32),M,(xs,zs,ys)
def bits(row):
    c=np.diff(np.r_[0,(row>0).astype(int),0]); return [((i+j-1)/2,max((j-i)/2,.6)) for i,j in zip(np.flatnonzero(c==1),np.flatnonzero(c==-1))]
def opened(v,r,_c={}):   # that outline without anything thinner than 2r (a nose, a fringe), at a few fixed sizes
    r=max((q for q in (3,6,10,16,25,40,64,100) if q<=r),default=0)
    if r and (v,r) not in _c: m=SD[v]>0; e=SD[v]>=r; _c[v,r]=(cv2.distanceTransform((~e).astype(np.uint8),cv2.DIST_L2,5)<r).astype(np.uint8)&m if e.any() else np.zeros(m.shape,np.uint8)
    return _c[v,r] if r else SD[v]>0
def core(H,ax_,st):   # what must survive the rounding: a round rod wherever two outlines cross. The widest stretch takes the full depth, thinner ones are limbs
    xs,zs,ys=ax_; Q=np.zeros_like(H); kp=C.get('limb',1.15); sh=C.get('core',.88)
    def stretches(h,w):   # filled stretches of one line through the hull, with sub-cell ends
        f=np.r_[0,h,0]>.5; c=np.diff(f.astype(int)); i,j=np.flatnonzero(c==1),np.flatnonzero(c==-1)-1; lo=[w[a]-(st*(h[a]-.5)/max(h[a]-(h[a-1] if a else 0),1e-3) if h[a]<1.01 else 0) for a in i]; hi=[w[b]+(st*(h[b]-.5)/max(h[b]-(h[b+1] if b+1<len(h) else 0),1e-3)) for b in j]; return [((a+b)/2,max((b-a)/2,.6)) for a,b in zip(lo,hi)]
    def rod(A,Hs,u,w,v1,v2,t1,t2,ears):   # A[u,w]: one slice, Hs the same slice of the hull. t: picks the matching line out of a view's canvas
        p1,p2=bits(t1(SD[v1])),bits(t2(SD[v2]))
        if not p1 or not p2: return
        m1,m2=max(q[1] for q in p1),max(q[1] for q in p2); mid=[q for q in p1 if abs(q[0]-NX/2)<q[1]] if ears else []
        def slim(v,t,q,r):   # the same stretch without thin bits that would be far too wide or deep there
            n=[k for k in bits(t(opened(v,r))) if min(k[0]+k[1],q[0]+q[1])>max(k[0]-k[1],q[0]-q[1])]; return max(n,key=lambda k: k[1]) if n else q
        for q1 in p1:
            for q2 in stretches(Hs[int(np.clip(np.searchsorted(u,q1[0]),0,len(u)-1))],w):
                if mid and q1 not in mid and q2[1]<.5*m2 and len(p2)>1: continue    # ears belong to the head, not to the tail
                a=q1[1] if q2[1]>.8*m2 else min(q1[1],kp*q2[1]); b=q2[1] if q1[1]>.8*m1 or q2[1]<1.7*q1[1] else min(q2[1],kp*q1[1]); s1,s2=slim(v1,t1,q1,.35*b),slim(v2,t2,q2,.35*a); s2=q2 if abs(s2[0]-q2[0])+s2[1]>1.6*q2[1] else s2; a2,b2=min(a,s1[1])*sh,min(b,s2[1])*sh; c1,c2=s1[0],s2[0]; i0,i1=np.searchsorted(u,[c1-a2-st,c1+a2+st]); j0,j1=np.searchsorted(w,[c2-b2-st,c2+b2+st])
                if i1<=i0 or j1<=j0: continue
                r=np.sqrt(((u[i0:i1,None]-c1)/a2)**2+((w[None,j0:j1]-c2)/b2)**2); A[i0:i1,j0:j1]=np.maximum(A[i0:i1,j0:j1],lm((1-r)*min(a2,b2),st))
    cl=lambda a,n: np.clip(a,0,n-1).astype(int)
    if fv and sv: [rod(Q[:,k],H[:,k],xs,ys,fv,sv,lambda m,z=z: m[z],lambda m,z=z: m[z],not tv) for k,z in enumerate(cl(zs,NZ))]
    if tv and sv: [rod(Q[:,:,j],H[:,:,j],xs,zs,tv,sv,lambda m,y=y: m[y],lambda m,y=y: m[:,y],False) for j,y in enumerate(cl(ys,NY))]
    if tv and fv: [rod(Q[i].T,H[i].T,ys,zs,tv,fv,lambda m,x=x: m[:,x],lambda m,x=x: m[:,x],False) for i,x in enumerate(cl(xs,NX))]
    Q=np.ascontiguousarray(np.minimum(Q,H)); lib.blur3(pt(Q),*Q.shape,fl(1.1)); return np.minimum(np.clip((Q-.5)*2+.5,0,1),H)
def flow(V,H,M,st,t,s=1.15,n=None,Q=None):   # rounds corners and thins slabs into limbs while every outline stays covered
    n=n or max(1,int(round(t/st**2/(s*s/2)))); a,b,c=V.shape
    for _ in range(n): lib.blur3(pt(V),a,b,c,fl(s)); lib.sharpen(pt(V),pt(H),ctypes.c_long(V.size),fl(2.507*s)); (Q is not None) and np.maximum(V,Q,out=V); [lib.cover(pt(V),pt(H),a,b,c,pt(np.ascontiguousarray(m)),ax) for ax,m in M]
    return n
def up(V,o,n):   # resample a volume onto a finer grid
    for i in range(3): q=np.clip(np.interp(n[i],o[i],np.arange(len(o[i]))),0,len(o[i])-1.001); j=q.astype(int); w=(q-j).astype(np.float32).reshape([-1 if k==i else 1 for k in range(3)]); V=np.take(V,j,i)*(1-w)+np.take(V,j+1,i)*w
    return np.ascontiguousarray(V,np.float32)
def viewed(V,v):   # the same volume with the viewer at index 0 of the last axis (writes through)
    return {'front':V,'back':V[:,:,::-1],'side+':V.transpose(1,2,0)[:,:,::-1],'side-':V.transpose(1,2,0),'top':V.transpose(0,2,1),'bottom':V.transpose(0,2,1)[:,:,::-1]}[v]
SIDES={'side':['side-','side+'] if 'side2' not in PIC else (['side+'] if FACES=='left' else ['side-']),'side2':['side-'] if FACES=='left' else ['side+']}
def carve(V,ax_,st):
    xs,zs,ys=ax_
    for q in C.get('carve',[]):
        v=q['view']; R=region(q,v); us,ws=(ys,zs) if v.startswith('side') else (xs,ys) if v in ('top','bottom') else (xs,zs); w=smp2(R,us,ws); w=w if v.startswith('side') else w.T; b=BOX[v]; dp=q['depth']*(UV_[v][0]/(b[1]-b[0]))
        if q.get('dome'): d=smp2(np.sqrt(np.clip(1-(1-np.clip(sdf(R>.5)/max(1.,sdf(R>.5).max()),0,1))**2,0,1)),us,ws); w=w*(d if v.startswith('side') else d.T)
        for s in SIDES.get(v,[v]):
            A=viewed(V,s); n=A.shape[2]; hit=A.max(2)>.5; f0=np.argmax(A>.5,2).astype(np.float32); i=np.maximum(f0.astype(int)-1,0); a0,a1=np.take_along_axis(A,i[...,None],2)[...,0],np.take_along_axis(A,np.minimum(i+1,n-1)[...,None],2)[...,0]; f0=i+np.clip((.5-a0)/np.maximum(a1-a0,1e-3),0,1); act=hit&(w>.02); I,J=np.nonzero(act)
            if not len(I): continue
            t=f0[I,J]+dp*w[I,J]/st; g=np.arange(n)[None]; line=np.clip(g-t[:,None]+.5,0,1)
            A[I,J]=np.minimum(A[I,J],np.where(g<t[:,None]+2,line,1)) if dp>0 else np.maximum(A[I,J],np.where(g<f0[I,J][:,None]+1,line,0))
def tubes(V,ax_,st):
    xs,zs,ys=ax_
    for q in C.get('tubes',[]):
        p=np.array([[to_axis('front',0,a[0]),to_axis('front',2,a[1]),to_axis(sv,1,a[2]) if sv else NY/2,a[3]*K] for a in q['pts']],np.float32); L=max(2,int(np.linalg.norm(np.diff(p[:,:3],axis=0),axis=1).sum()/2)); t=np.linspace(0,len(p)-1,L); p=np.stack([np.interp(t,range(len(p)),p[:,i]) for i in range(4)],1)
        for sgn in ((0,1) if q.get('mirror') else (0,)):
            for a in p:
                c=(NX-1-a[0] if sgn else a[0],a[1],a[2]); s=tuple(slice(max(0,int((c[i]-a[3])/st)-2),int((c[i]+a[3])/st)+3) for i in range(3)); r=np.sqrt((xs[s[0]][:,None,None]-c[0])**2+(zs[s[1]][None,:,None]-c[1])**2+(ys[s[2]][None,None]-c[2])**2); V[s]=np.maximum(V[s],lm(a[3]-r,st))
from skimage.measure import marching_cubes
Lm=max(NX,NY,NZ); need_flow=tT>0 or C.get('soft_parts')
if need_flow:
    st=Lm/72; H0,M,ax=hull(st); V=H0.copy(); n=flow(V,H0,M,st,tT if tT>0 else .004*.7*max(Xk,Yk,Zk)**2,Q=core(H0,ax,st)); say('rounding steps',n,'grid',V.shape); st1=Lm/144; H1,M,ax1=hull(st1); V=np.minimum(up(V,ax,ax1),H1); flow(V,H1,M,st1,0,n=3,Q=core(H1,ax1,st1)); flow(V,H1,M,st1,0,n=3); COARSE=(V,ax1)
def volume(st):
    H,M,ax=hull(st)
    if not need_flow: V=H
    else:
        V=np.minimum(up(COARSE[0],COARSE[1],ax),H); flow(V,H,M,st,0,s=1.1,n=4); lib.blur3(pt(V),*V.shape,fl(.95)); lib.sharpen(pt(V),pt(H),ctypes.c_long(V.size),fl(2.2))   # last pass without covering: no hair-thin needles
        parts=C.get('hard_parts' if tT>0 else 'soft_parts',[])
        w3=np.zeros_like(V) if tT>0 else np.ones_like(V)
        for q in parts: r=region(q,q['view']); v=q['view']; m=smp2(r,ax[2],ax[1])[None] if v.startswith('side') else smp2(r,ax[0],ax[2]).T[:,None,:] if v in ('top','bottom') else smp2(r,ax[0],ax[1]).T[:,:,None]; w3=np.maximum(w3,m) if tT>0 else np.minimum(w3,1-m)
        if parts or tT<=0: V=V*(1-w3)+H*w3
    V=np.ascontiguousarray(V,np.float32); tubes(V,ax,st); carve(V,ax,st); V[[0,-1]]=0; V[:,[0,-1]]=0; V[:,:,[0,-1]]=0; return V,ax
TARGET=C.get('tris',200000); st=Lm/110; V,ax=volume(st); n0=len(marching_cubes(V,.5)[1]); st=max(Lm/420,st*math.sqrt(n0/TARGET)); V,ax=volume(st); v,f,_,_=marching_cubes(V,.5); shape=V.shape; del V; v=(v*st)[:,[0,2,1]].astype(np.float64)   # x, depth y, row z
from scipy.sparse import coo_matrix, diags
from scipy.sparse.csgraph import connected_components
def lap(f,n): A=coo_matrix((np.ones(len(f)*3),(f.ravel(),np.roll(f,-1,1).ravel())),shape=(n,n)); return ((A+A.T)>0).astype(np.float32).tocsr()
A=lap(f,len(v)); nc,lb=connected_components(A); big=np.bincount(lb); kv=np.isin(lb,np.flatnonzero(big>C.get('speck',.004)*len(v))); idx=np.cumsum(kv)-1; f=idx[f[kv[f].all(1)]]; v=v[kv]; A=A[kv][:,kv]; Lp=diags(1/np.maximum(np.asarray(A.sum(1)).ravel(),1))@A
for _ in range(C.get('relax',5 if tT>0 or KIND in('puff','round') else 1)): v=v+.5*(Lp@v-v); v=v-.52*(Lp@v-v)
def nrm(v):
    n=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]); N=np.stack([np.bincount(f.ravel(),np.repeat(n[:,i],3),len(v)) for i in range(3)],1); return N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9)
if np.einsum('ij,ij',v[f[:,0]]-v.mean(0),np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]))<0: f=f[:,::-1]
N=nrm(v); Ns=N.copy()
for _ in range(8 if tT>0 or KIND=='puff' else 2): Ns=Lp@Ns
Ns/=np.maximum(np.linalg.norm(Ns,axis=1,keepdims=True),1e-9); say('skin',len(f),'tris, grid',shape)
# ---------------------------------------------------------------- which picture sees which spot
def S2(a,x,y):
    r=[]; x=np.asarray(x,np.float32); y=np.asarray(y,np.float32); a=a.astype(np.float32)
    for i in range(0,len(x),30000): q=cv2.remap(a,x[i:i+30000][None],y[i:i+30000][None],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); r.append(q.reshape(-1,*a.shape[2:]))
    return np.concatenate(r)
def seen(a,b,dep,tol):   # nearest surface per small cell (small = near)
    k=max(3.,st*1.5); w,h=int(max(NX,NY)/k)+3,int(max(NZ,NY)/k)+3; i=np.clip(b/k,0,h-1).astype(int)*w+np.clip(a/k,0,w-1).astype(int); z=np.full(h*w,1e9); np.minimum.at(z,i,dep); z=cv2.erode(z.reshape(h,w).astype(np.float32),np.ones((3,3))); return np.clip(1-(dep-z.ravel()[i]-tol)/(tol*.9),0,1)
def clean(I,M,k): c=cv2.erode(M,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*k+1,)*2))>0; c=c if c.any() else M>0; return I[nearest(~c)]
def derim(I,M,k):   # generated art often has a pale glow line on the outline: use the colour just inside instead
    if k<=0: return I
    d=dt(M); I2=clean(I,M,k); q=np.clip((G(I,1).max(2)-G(I2,2).max(2)-5)/14,0,1)*(d<k+3); q=G(cv2.dilate(q.astype(np.float32),np.ones((3,3))),1.)[...,None]; return (I*(1-q)+I2*q).astype(np.uint8)
def plain(I,M):   # unseen back of a single picture: outline colours spread inward, so a face does not show up twice
    d=dt(M); z=max(BOX['front'][1]-BOX['front'][0],BOX['front'][3]-BOX['front'][2]); r=.022*z; ring=(d>.006*z)&(d<r); q=I[nearest(~ring)]; w=np.clip((d-r*.5)/(r*.5),0,1)[...,None]; return (I*(1-w)+G(q,.02*z)*w).astype(np.uint8)
RIM,EDGE=C.get('rim',7 if KIND in('soft','puff') else 3),C.get('edge',3); ENT=[]    # (view name, picture, mask, matrix, direction to the viewer)
DIR={'front':(0,-1,0),'back':(0,1,0),'side+':(1,0,0),'side-':(-1,0,0),'top':(0,0,-1),'bottom':(0,0,1)}
def add(v,I,M,m,dirs):
    b=box(M); p=12; x0,y0,x1,y1=max(0,b[0]-p),max(0,b[2]-p),b[1]+p+1,b[3]+p+1; I,M=I[y0:y1,x0:x1],M[y0:y1,x0:x1]; m=m.copy(); m[0,3]-=x0; m[1,3]-=y0; I=np.ascontiguousarray(clean(derim(I,M,RIM),M,EDGE)); [ENT.append((v,I,M,m,np.array(DIR[d],np.float32),d)) for d in dirs]
for vw in PIC: add(vw,PIC[vw],MASK[vw],matrix(vw),SIDES.get(vw,[vw]))
if 'back' not in PIC and 'front' in PIC:
    bk=C.get('back','mirror' if KIND in ('flat','round') else 'plain'); m=matrix('front'); add('back',PIC['front'] if bk=='mirror' else plain(PIC['front'],MASK['front']),MASK['front'],m,['back'])
if 'front' not in PIC and 'back' in PIC: add('front',plain(PIC['back'],MASK['back']) if 0 else PIC['back'],MASK['back'],matrix('back'),['front'])
for d,(vw,b) in C.get('patch',{}).items():   # no picture of the top (or bottom): cover it with a clean piece of another picture, mirrored back and forth
    x0,y0,x1,y1=[int(a) for a in b]; q=PIC[vw][y0:y1,x0:x1]; q=np.vstack([np.hstack([q,q[:,::-1]]),np.hstack([q,q[:,::-1]])[::-1]]); s=C.get('patch_scale',1.)*(BOX[vw][3]-BOX[vw][2])/Zk; w,h=int(NX*s)+2,int(NY*s)+2; T=np.tile(q,(h//q.shape[0]+1,w//q.shape[1]+1,1))[:h,:w]; m=np.zeros((2,4),np.float32); m[0,0]=m[1,1]=s; ENT.append((d,np.ascontiguousarray(T),np.ones((h,w),np.uint8),m,np.array(DIR[d],np.float32),d))
nv=len(ENT); PW=C.get('sharp',3 if KIND in('soft','puff','round') else 6); upw=C.get('up',.12 if KIND in('soft','puff') else 0)
def proj(m,v): return v@m[0,:3]+m[0,3],v@m[1,:3]+m[1,3]
VIS=[]
for v_,I,M,m,d,dn in ENT: i=int(np.argmax(np.abs(d))); o=[j for j in range(3) if j!=i]; VIS.append(seen(v[:,o[0]],v[:,o[1]],-d[i]*v[:,i],max(9.,2.2*st)))
def weights():
    w=[]
    for (v_,I,M,m,d,dn),vis in zip(ENT,VIS):
        q=Ns@d+(upw*np.clip(-Ns[:,2],0,1) if d[1]!=0 else 0); q=np.clip(q,0,1)**PW*vis*C.get('gain',{}).get(v_,1.1 if v_=='front' else 1.)
        for h in C.get('hide',[]):
            if h['view']!=v_: continue
            R=region(h,v_); u,b=(v[:,1],v[:,2]) if v_.startswith('side') else (v[:,0],v[:,1]) if v_ in('top','bottom') else (v[:,0],v[:,2]); k=np.clip(S2(R,u,b)*1.3,0,1); k=k*(np.abs(v[:,0]-NX/2)<abs(to_axis('front',0,h['inside'])-NX/2)) if 'inside' in h and 'front' in PIC else k; q=q*(1-k)
        w.append(q)
    return np.stack(w,1)
w=weights()
for _ in range(5 if tT>0 or KIND=='puff' else 2): w=.4*w+.6*(Lp@w)
ws=w.sum(1,keepdims=True); wn=w/np.maximum(ws,.05); RL=C.get('relief',[3.,2.5] if KIND in('soft','puff') else [1.2,0])
def reliefmap(I,M,s):   # painted light and dark -> small bumps
    g=np.log1p(cv2.cvtColor(I,cv2.COLOR_BGR2GRAY).astype(np.float32)); a=G(g,1.3*s)-G(g,9*s); b=G(g,4*s)-G(g,24*s); m=M>0; return (np.tanh(a/(1.6*a[m].std()+1e-6))*RL[0]+np.tanh(b/(1.6*b[m].std()+1e-6))*RL[1])*np.clip(dt(M)/(10*s),0,1)
v0=v.copy()
if any(RL): 
    disp=0
    for i,(v_,I,M,m,d,dn) in enumerate(ENT): s=float(np.abs(m[:,:3]).max()); disp=disp+wn[:,i]*S2(reliefmap(I,M,s),*proj(m,v))
    for _ in range(2): disp=.5*disp+.5*(Lp@disp)
    v=v+Ns*disp[:,None]
# ---------------------------------------------------------------- to Blender: unwrap, paint, export
import bpy
TALL=C.get('height'); LEN=C.get('length'); sc=(LEN/max(Xk,Yk) if LEN else (TALL or 1.)/Zk); toB=lambda v: np.c_[v[:,0]-NX/2,v[:,1]-NY/2,(NZ-P)-v[:,2]]*sc; XB=toB(v)
if ALONE and ALONE.startswith('side'): XB=np.c_[XB[:,1],XB[:,0],XB[:,2]]*[-1,1,1] if FACES=='left' else np.c_[XB[:,1],-XB[:,0],XB[:,2]]
if ALONE=='top': XB=np.c_[XB[:,0],XB[:,2]-XB[:,2].mean(),-XB[:,1]]; XB[:,2]-=XB[:,2].min()
bpy.ops.wm.read_factory_settings(use_empty=True); me=bpy.data.meshes.new(NAME); me.from_pydata((v0*[1,1,-1]).tolist(),[],f[:,::-1].tolist()); ob=bpy.data.objects.new(NAME,me); bpy.context.collection.objects.link(ob); bpy.context.view_layer.objects.active=ob; ob.select_set(True)
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(70),island_margin=.0012,area_weight=.3); bpy.ops.object.mode_set(mode='OBJECT'); nl=len(me.loops); uv=np.zeros(nl*2,np.float32); me.uv_layers.active.data.foreach_get('uv',uv); uv=uv.reshape(-1,3,2); li=np.zeros(nl,np.int32); me.loops.foreach_get('vertex_index',li); FF=np.ascontiguousarray(li.reshape(-1,3)); me.vertices.foreach_set('co',XB.astype(np.float32).ravel()); me.update(); say('unwrapped')
TS=C.get('texture',4096); conf=np.clip(ws[:,0]/.05,0,1); base=sum(wn[:,i:i+1]*S2(I,*proj(m,v0)) for i,(v_,I,M,m,d,dn) in enumerate(ENT))/np.maximum(conf[:,None],1e-3); good=conf>.5; fc=np.where(good[:,None],base,0); fw=good[:,None].astype(np.float32); bad=~good; Lb=Lp[bad]   # spots no picture shows take the colour of their surroundings
for _ in range(500 if bad.any() else 0): fc[bad],fw[bad]=Lb@fc,Lb@fw
fill=fc/np.maximum(fw,1e-4); fill[fw[:,0]<1e-4]=np.median(base[good],0); fill=.5*fill+.5*(Lp@fill)
at=np.ascontiguousarray(np.c_[v0,w,fill],np.float32); tex=np.zeros((TS,TS,3),np.uint8); cov=np.zeros((TS,TS),np.uint8); sh=lambda I: np.ascontiguousarray(np.clip(I.astype(np.float32)*1.3-.3*G(I,1.3),0,255).astype(np.uint8)); IS=[sh(e[1]) for e in ENT]; arr=(ctypes.c_void_p*nv)(*[i.ctypes.data for i in IS]); WHs=np.array([[i.shape[1],i.shape[0]] for i in IS],np.int32); MM=np.stack([e[3] for e in ENT]).astype(np.float32); uvp=np.ascontiguousarray((uv*[1,-1]+[0,1])*TS,np.float32)
lib.bake(len(FF),pt(FF),pt(uvp),pt(at),nv,arr,pt(WHs),pt(MM),TS,pt(tex),pt(cov)); tex=np.ascontiguousarray(tex[nearest(cov==0)]); cv2.imwrite(o_(NAME+'_color.jpg'),tex,[1,94]); say('painted; spots no picture shows:',f'{100*bad.mean():.0f}%')
def sharp_edges(m):   # flat faces with crisp edges for hard things, smooth for soft ones
    m.shade_smooth()
    if KIND in ('hard','flat'): m.set_sharp_from_angle(angle=math.radians(C.get('crease',38)))
sharp_edges(me); mt=bpy.data.materials.new(NAME); mt.use_nodes=True; nt=mt.node_tree; bs=nt.nodes['Principled BSDF']; t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(o_(NAME+'_color.jpg')); t.image.pack(); nt.links.new(t.outputs[0],bs.inputs['Base Color']); bs.inputs['Roughness'].default_value=C.get('rough',.65); bs.inputs['Metallic'].default_value=C.get('metal',0); bs.inputs['Specular IOR Level'].default_value=.3; me.materials.append(mt)
if C.get('glow'):
    g=C['glow']; hs=cv2.cvtColor(tex,cv2.COLOR_BGR2HSV); q=np.zeros((TS,TS),np.uint8)
    for a,b,s_,vv in g['hsv']: q|=cv2.inRange(hs,(a,s_,vv),(b,255,255))
    q=cv2.dilate(cv2.morphologyEx(q,cv2.MORPH_OPEN,np.ones((5,5),np.uint8)),np.ones((5,5),np.uint8)); em=cv2.resize((tex*(G(q/255.,2)[...,None])).astype(np.uint8),None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA); cv2.imwrite(o_(NAME+'_glow.jpg'),em,[1,90]); t2=nt.nodes.new('ShaderNodeTexImage'); t2.image=bpy.data.images.load(o_(NAME+'_glow.jpg')); t2.image.pack(); nt.links.new(t2.outputs[0],bs.inputs['Emission Color']); bs.inputs['Emission Strength'].default_value=g.get('strength',2)
def export(name,objs): bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in objs]; bpy.ops.export_scene.gltf(filepath=o_(name+'.glb'),export_format='GLB',use_selection=True,export_image_format='AUTO')
bpy.context.preferences.filepaths.save_version=0; export(NAME,[ob]); bpy.ops.wm.save_as_mainfile(filepath=o_(NAME+'.blend'),compress=True)
if C.get('light'):   # a low-triangle copy with the same texture, for games
    lo=ob.copy(); lo.data=me.copy(); bpy.context.collection.objects.link(lo); bpy.context.view_layer.objects.active=lo; md=lo.modifiers.new('d','DECIMATE'); md.ratio=min(1,C['light']/len(FF)); bpy.ops.object.select_all(action='DESELECT'); lo.select_set(True); bpy.ops.object.modifier_apply(modifier='d'); lo.name=NAME+'_light'; export(NAME+'_light',[lo]); say('light copy',len(lo.data.polygons),'tris'); bpy.data.objects.remove(lo)
SPL=C.get('split',19500)
if SPL and len(FF)>SPL:   # Roblox takes 20,000 triangles per mesh: same model in blocks, original normals kept so no seams show
    cen=XB[FF].mean(1); todo=[np.arange(len(FF))]; done=[]; vn=np.zeros(nl*3,np.float32); me.corner_normals.foreach_get('vector',vn); vn=vn.reshape(-1,3,3)
    while todo:
        q=todo.pop()
        if len(q)<=SPL: done.append(q); continue
        c=cen[q]; i=int(np.argmax(np.ptp(c,axis=0))); o=np.argsort(c[:,i]); n=math.ceil(len(q)/SPL); k=len(q)*(n//2)//n if n>1 else len(q)//2; todo+=[q[o[:k]],q[o[k:]]]
    ps=[]
    for i,q in enumerate(done): u,inv=np.unique(FF[q].ravel(),return_inverse=True); m2=bpy.data.meshes.new(f'{NAME}_{i+1:02d}'); m2.from_pydata(XB[u].tolist(),[],inv.reshape(-1,3).tolist()); l2=m2.uv_layers.new(name='UVMap'); l2.data.foreach_set('uv',uv[q].ravel()); m2.shade_smooth(); m2.normals_split_custom_set(vn[q].reshape(-1,3).tolist()); m2.materials.append(mt); o2=bpy.data.objects.new(m2.name,m2); bpy.context.collection.objects.link(o2); ps.append(o2)
    export(NAME+'_roblox',ps); say('Roblox copy in',len(ps),'blocks'); [bpy.data.objects.remove(o) for o in ps]
say('saved')
# ---------------------------------------------------------------- scores + sheets
def sil(a,b,w,h): m=np.zeros((h,w),np.uint8); q=np.round(np.stack([a,b],1)[FF]).astype(np.int32); [cv2.fillConvexPoly(m,t,1) for t in q]; return m
iou=lambda a,b: float((a&b).sum()/max(1,(a|b).sum())); SI={'x':sil(v[:,0],v[:,2],NX,NZ),'y':sil(v[:,1],v[:,2],NY,NZ),'z':sil(v[:,0],v[:,1],NX,NY)}; score={q:round(iou(SI['y' if q.startswith('side') else 'z' if q in('top','bottom') else 'x'],(SD[q]>0).astype(np.uint8)),3) for q in SD}
ed=np.sort(np.r_[FF[:,[0,1]],FF[:,[1,2]],FF[:,[2,0]]],1); _,cn=np.unique(ed,axis=0,return_counts=True); info=dict(name=NAME,kind=KIND,tris=len(FF),overlap=score,open_edges=int((cn!=2).sum()),unseen=round(float(bad.mean()),3),texture=TS); json.dump(info,open(o_('info.json'),'w')); say(info)
s=bpy.context.scene; s.render.engine='CYCLES'; s.cycles.samples=C.get('samples',10); s.cycles.use_denoising=True; s.render.use_persistent_data=True; s.view_settings.view_transform='Standard'; TW,TH=480,480; s.render.resolution_x,s.render.resolution_y=TW,TH; wd=bpy.data.worlds.new('w'); s.world=wd; wd.use_nodes=True; wd.node_tree.nodes['Background'].inputs[0].default_value=(.62,.62,.62,1); wd.node_tree.nodes['Background'].inputs[1].default_value=.8
from mathutils import Vector as Vv
lo_,hi_=XB.min(0),XB.max(0); mid=Vv((lo_+hi_)/2); span=float(max(hi_-lo_)); diag=float(np.linalg.norm(hi_-lo_)); cam=bpy.data.objects.new('c',bpy.data.cameras.new('c')); s.collection.objects.link(cam); s.camera=cam; cam.data.type='ORTHO'; cam.data.clip_end=1e5; sun=bpy.data.objects.new('s',bpy.data.lights.new('s','SUN')); s.collection.objects.link(sun); sun.data.energy=1.5; sun.data.angle=.4; sun.data.use_shadow=False
def shot(a,el,scale,roll=0):
    a,el=math.radians(a),math.radians(el); d=Vv((math.sin(a)*math.cos(el),-math.cos(a)*math.cos(el),math.sin(el))); cam.location=mid+d*4*diag; cam.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler(); cam.data.ortho_scale=scale; q=d+Vv((.35*math.cos(a),.35*math.sin(a),.8)); sun.rotation_euler=(-q).to_track_quat('-Z','Y').to_euler(); s.render.filepath=o_('_t.png'); bpy.ops.render.render(write_still=True); r=cv2.imread(s.render.filepath); os.remove(s.render.filepath); return r
shot_up=True; ANG={'front':(0,0),'back':(180,0),'side':(90 if FACES=='left' else -90,0),'side2':(-90 if FACES=='left' else 90,0),'top':(0,90),'bottom':(0,-90)}; SCL=span*1.1; vs=list(PIC) if not ALONE else [ALONE]
def ref(v):
    v2='front' if ALONE else v; b=BOX[v2]; q=PIC[v2].copy(); q[MASK[v2]==0]=170; q=q[b[2]:b[3]+1,b[0]:b[1]+1]; k=TH/SCL*sc; w,h=[max(1,int(a*k)) for a in UV_[v2]]; q=cv2.resize(q,(min(w,TW),min(h,TH)),interpolation=cv2.INTER_AREA); J=np.full((TH,TW,3),170,np.uint8); y,x=(TH-q.shape[0])//2,(TW-q.shape[1])//2; J[y:y+q.shape[0],x:x+q.shape[1]]=q; return J
r1,r2=[ref(q) for q in vs],[shot(*ANG[q],SCL)[::(-1 if q=='top' and shot_up else 1),::(-1 if q=='top' and shot_up else 1)] for q in vs]; r3=[shot(a,e,min(diag,span*1.35)) for a,e in ((-35,14),(145,20),(40,42),(-140,-12))]; nn=max(len(vs),4 if len(vs)!=3 else 3); blank=np.full((TH,TW,3),170,np.uint8); fit=lambda r: np.hstack((r+[blank]*nn)[:nn]); rows=[fit(r1),fit(r2),fit(r3)]; [cv2.putText(rows[i],t,(8,24),0,.7,(30,30,30),2) for i,t in enumerate(('pictures','model','other angles'))]; cv2.imwrite(o_(NAME+'_sheet.jpg'),np.vstack(rows),[1,92])
if C.get('check'):   # the picture the user really cares about, from any angle: find that camera and put the model beside it
    im,al=load(C['check']); q=C.get('original',{}); mk=rough_cut(im,C['check_outline']) if 'check_outline' in C else rough_cut(im,q['outline']) if q.get('image')==C['check'] and 'outline' in q else cut(im,al); n,l,sq,_=cv2.connectedComponentsWithStats(cv2.dilate(mk,np.ones((9,9),np.uint8))); mk=((l==1+int(np.argmax(sq[1:,4])))&(mk>0)).astype(np.uint8); b=box(mk); g=40; A=b[1]-b[0]+1,b[3]-b[2]+1; q=max(A); ox,oy=(q-A[0])/2,(q-A[1])/2; Mx=np.array([[q/g,0,b[0]-ox],[0,q/g,b[2]-oy]],np.float32); tm=cv2.warpAffine(G(mk*255.,q/g/2),Mx,(g,g),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP)>120; tc=cv2.warpAffine(G(im,q/g/2),Mx,(g,g),flags=cv2.WARP_INVERSE_MAP|cv2.INTER_LINEAR); pick=np.random.default_rng(1).choice(len(XB),min(len(XB),9000),False); Q=XB[pick]-np.array(mid); col=(base*good[:,None]+fill*bad[:,None])[pick]; NB=nrm(v)[pick]*[1,1,-1]; 
    if ALONE and ALONE!='front': NB=np.cross(np.eye(3)[0],NB)*0+1
    def axes_(a,e): a,e=math.radians(a),math.radians(e); d=np.array([math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e)]); r=np.array([math.cos(a),math.sin(a),0]); return d,r,np.cross(d,r)
    def score_(a,e,D):   # D: camera distance in object sizes (close photos bend the shape)
        d,r,u=axes_(a,e); z=Q@d; k=D*span/np.maximum(D*span-z,.05*span); x,y=Q@r*k,-(Q@u)*k; fr=((d*D*span-Q)*NB).sum(1)>-.05*span; w=max(np.ptp(x),np.ptp(y)); x=(x-(x.max()+x.min())/2)/w+.5; y=(y-(y.max()+y.min())/2)/w+.5; i=np.clip(y*g,0,g-1).astype(int)*g+np.clip(x*g,0,g-1).astype(int); o=np.argsort(z); m=np.zeros(g*g,bool); m[i]=True; m=cv2.morphologyEx(m.reshape(g,g).astype(np.uint8),cv2.MORPH_CLOSE,np.ones((3,3)))>0; c=np.zeros((g*g,3),np.float32); o=o[fr[o]]; c[i[o]]=col[o]; c=c.reshape(g,g,3); both=m&tm&(c.sum(2)>0); return (m&tm).sum()/max(1,(m|tm).sum())-.007*np.abs(c-tc)[both].mean()
    yw,yr=C.get('check_yaw',[0,180]); cand=sorted(((score_(a,e,D),a,e,D) for D in (50,2.2,1.2) for a in np.arange(yw-yr,yw+yr+.1,min(15,max(yr/3,3))) for e in range(-10,61,14)),reverse=True)[:10]   # check_yaw: [about this angle, give or take], 0 = front, 90 = side
    def tune(best,steps):
        for stp in steps: _,a0,e0,D0=best; best=max([best]+[(score_(a0+i*stp,e0+j*stp,D0*k),a0+i*stp,e0+j*stp,D0*k) for i in(-1,0,1) for j in(-1,0,1) for k in(1,1+.05*stp,1/(1+.05*stp))])
        return best
    best=tune(max(tune(q,(8,4)) for q in cand),(4,2,1,.5))
    _,a,e,D=best; d,r,u=axes_(a,e); P3=XB-np.array(mid); k_=1/np.maximum(D*span-P3@d,.05*span); ext=max(np.abs(P3@r*k_).max(),np.abs(P3@u*k_).max()); cam.data.type='PERSP'; cam.data.angle=2*math.atan(ext*1.04); cam.location=mid+Vv(d)*D*span; cam.rotation_euler=(-Vv(d)).to_track_quat('-Z','Y').to_euler(); s.render.film_transparent=True; s.render.resolution_x=s.render.resolution_y=1000; s.render.image_settings.color_mode='RGBA'; sun.rotation_euler=(-(Vv(d)+Vv((.35*math.cos(math.radians(a)),.35*math.sin(math.radians(a)),.8)))).to_track_quat('-Z','Y').to_euler(); s.render.filepath=o_('_t.png'); bpy.ops.render.render(write_still=True); R=cv2.imread(o_('_t.png'),-1); os.remove(o_('_t.png')); al2=R[...,3:]/255.; gm=(R[...,3]>127).astype(np.uint8); R=(R[...,:3]*al2+170*(1-al2)).astype(np.uint8); bb=box(gm); k=700/max(A); w,h=int(A[0]*k),int(A[1]*k); p=im.copy(); p[mk==0]=170; p,m1=[cv2.resize(t[b[2]:b[3]+1,b[0]:b[1]+1],(w,h),interpolation=cv2.INTER_AREA) for t in (p,mk)]; q2,m2=[cv2.resize(t[bb[2]:bb[3]+1,bb[0]:bb[1]+1],(w,h),interpolation=cv2.INTER_AREA) for t in (R,gm)]; cv2.imwrite(o_(NAME+'_check.jpg'),np.hstack([p,q2,cv2.addWeighted(p,.5,q2,.5,0)]),[1,92]); info['check']=dict(yaw=round(float(a),1),pitch=round(float(e),1),distance=round(float(D),2),overlap=round(iou(m1,m2),3)); json.dump(info,open(o_('info.json'),'w')); say('same angle as the original picture:',info['check'])
say('done',o_(NAME+'_sheet.jpg'))
