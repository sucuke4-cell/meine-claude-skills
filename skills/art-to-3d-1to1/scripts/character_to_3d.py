#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Front + side + back turnaround picture -> one watertight, textured character mesh (100-300k tris).
  python3 character_to_3d.py cfg.json --grid      cut-outs with a coordinate grid
  python3 character_to_3d.py cfg.json --preview   part outlines on the front and side views (seconds)
  python3 character_to_3d.py cfg.json             full build: .blend .glb sheet.png + overlap scores
Config: see references/characters.md. Front coordinates are picture pixels; side coordinates are picture x minus "side_dx"."""
import cv2, numpy as np, json, sys, os, time, subprocess, ctypes, math
from scipy.spatial import cKDTree
T0=time.time(); say=lambda *a: print(f'[{time.time()-T0:5.0f}s]',*a,flush=True)
C=json.load(open(sys.argv[1])); BASE=os.path.dirname(os.path.abspath(sys.argv[1])); NAME=C['name']; HERE=os.path.dirname(os.path.abspath(__file__))
OUT=os.path.join(C.get('out',BASE),NAME); os.makedirs(OUT,exist_ok=True); o_=lambda f: os.path.join(OUT,f)
IM=cv2.imread(os.path.join(BASE,C['image'])); H,W=IM.shape[:2]; SDX=C.get('side_dx',0)
G=lambda a,s: cv2.GaussianBlur(np.asarray(a,np.float32),(0,0),s)
G1=lambda v,s: cv2.GaussianBlur(np.asarray(v,np.float32).reshape(1,-1),(0,0),s,borderType=cv2.BORDER_REPLICATE).ravel()
dt=lambda m: cv2.distanceTransform(np.pad(m.astype(np.uint8),1),cv2.DIST_L2,5)[1:-1,1:-1]
dto=lambda m: cv2.distanceTransform(np.pad((m==0).astype(np.uint8),1,constant_values=1),cv2.DIST_L2,5)[1:-1,1:-1] if m.any() else np.full(m.shape,1e3,np.float32)
def nearest(bad):
    _,lab=cv2.distanceTransformWithLabels(bad.astype(np.uint8),cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL); ys,xs=np.nonzero(~bad); t=np.zeros((lab.max()+1,2),int); t[lab[ys,xs]]=np.c_[ys,xs]; q=t[lab]; return q[...,0],q[...,1]
# ---------------------------------------------------------------- cut-outs
def cutout():
    b=8; e=np.concatenate([IM[:b].reshape(-1,3),IM[:,:b].reshape(-1,3),IM[:,-b:].reshape(-1,3)]); bg=np.median(e,0)
    row=np.median(np.concatenate([IM[:,:14],IM[:,-14:]],1),1).astype(np.float32); row=cv2.GaussianBlur(row.reshape(-1,1,3),(1,0+1),0) if 0 else row.reshape(-1,1,3)   # background can be a soft vertical gradient
    d=np.abs(IM.astype(np.float32)-row).max(2); tol=C.get('bg_tolerance',14); m=np.full((H,W),cv2.GC_PR_FGD,np.uint8); bg0=(d<tol).astype(np.uint8); n,l,st,_=cv2.connectedComponentsWithStats(bg0,connectivity=4); keep=np.isin(l,1+np.flatnonzero(st[1:,4]>C.get('hole_min',90))); m[keep]=cv2.GC_PR_BGD
    m[cv2.erode(keep.astype(np.uint8),np.ones((9,9)))>0]=cv2.GC_BGD; m[cv2.erode((~keep).astype(np.uint8),np.ones((13,13)))>0]=cv2.GC_FGD
    main=l==1+int(np.argmax(st[1:,4])); m[main&(d<tol*.8)]=cv2.GC_BGD      # thin gaps between arm and body stay open
    for gx,gy in C.get('gaps',[]):   # a pinched-off bit of background: give one point inside it
        q=np.zeros((H+2,W+2),np.uint8); cv2.floodFill((d<tol*1.6).astype(np.uint8),q,(gx,gy),1,flags=4|cv2.FLOODFILL_MASK_ONLY|(1<<8)); m[q[1:-1,1:-1]>0]=cv2.GC_BGD
    for p in C.get('holes',[]): cv2.fillPoly(m,[np.array(p,np.int32)],cv2.GC_BGD)
    if C.get('ground'): m[C['ground']:]=cv2.GC_BGD
    cv2.grabCut(IM,m,None,np.zeros((1,65)),np.zeros((1,65)),3,cv2.GC_INIT_WITH_MASK); s=np.isin(m,(1,3)).astype(np.uint8)
    n,l,st,ce=cv2.connectedComponentsWithStats(s); big=[i for i in 1+np.argsort(-st[1:,4])[:3]]; big.sort(key=lambda i: ce[i][0]); V=[]
    for i in big: q=(l==i).astype(np.uint8); fl=1-q; k,l2,s2,_=cv2.connectedComponentsWithStats(fl,connectivity=4); q[np.isin(l2,[j for j in range(1,k) if s2[j,4]<C.get('hole_min',90)])]=1; V.append((G(q,1.)>.5).astype(np.uint8))
    return V
MF,MS,MB=cutout(); box=lambda m: (lambda y,x: (x.min(),x.max(),y.min(),y.max()))(*np.nonzero(m))
if '--grid' in sys.argv:
    v=IM.copy(); a=(MF|MS|MB)==0; v[a]=v[a]//2+np.array([90,0,90],np.uint8)
    for q in range(0,W,50): cv2.line(v,(q,0),(q,H),(0,0,255) if q%100==0 else (170,170,255),1); q%100==0 and cv2.putText(v,str(q),(q+2,12),0,.42,(0,0,0),1)
    for q in range(0,H,50): cv2.line(v,(0,q),(W,q),(0,0,255) if q%100==0 else (170,170,255),1); q%100==0 and cv2.putText(v,str(q),(2,q-2),0,.42,(0,0,0),1)
    cv2.imwrite(o_('grid.png'),v); print('views',box(MF),box(MS),box(MB)); sys.exit()
if C.get('erase_drips'): MF[C['body_bottom']+3:C['body_bottom']+110,C['erase_drips'][0]:C['erase_drips'][1]]=0
# every view -> its own canvas in FRONT pixels: x right / depth y (front = small) / same rows
bf,bs,bb=box(MF),box(MS),box(MB); CX=C.get('cx',(bf[0]+bf[1])/2); PW=int(max(bf[1]-CX,CX-bf[0]))+24; NX=2*PW
def warp(img,b,x0,w,flip,mask=False):   # b: that view's box; rows are matched head-top to head-top and ground to ground
    s=(b[3]-b[2])/(bf[3]-bf[2]); M=np.array([[s*(-1 if flip else 1),0,x0],[0,s,b[2]-s*bf[2]]],np.float32); return cv2.warpAffine(img,M,(w,H),flags=(cv2.INTER_LINEAR if not mask else cv2.INTER_NEAREST)|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE if not mask else cv2.BORDER_CONSTANT)
sB=(bb[3]-bb[2])/(bf[3]-bf[2]); sS=(bs[3]-bs[2])/(bf[3]-bf[2]); cxB=C.get('cx_back',(bb[0]+bb[1])/2)
wb=((bb[1]-bb[0])/sB)/(bf[1]-bf[0])     # back view drawn slightly wider or narrower: fit its width too
def warpB(img,mask=False): M=np.array([[-sB*wb,0,cxB+sB*wb*PW],[0,sB,bb[2]-sB*bf[2]]],np.float32); return cv2.warpAffine(img,M,(NX,H),flags=(cv2.INTER_LINEAR if not mask else cv2.INTER_NEAREST)|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE if not mask else cv2.BORDER_CONSTANT)
def warpF(img,mask=False): M=np.array([[1,0,CX-PW],[0,1,0]],np.float32); return cv2.warpAffine(img,M,(NX,H),flags=(cv2.INTER_LINEAR if not mask else cv2.INTER_NEAREST)|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE if not mask else cv2.BORDER_CONSTANT)
YP=24; NY=int((bs[1]-bs[0])/sS)+2*YP; y_of=lambda x: (np.asarray(x,float)+SDX-bs[0])/sS+YP       # config side x -> depth coordinate
z_side=lambda z: (np.asarray(z,float)-bs[2])/sS+bf[2]
F,FM=warpF(IM),warpF(MF,1); B,BM=warpB(IM),warpB(MB,1); S,SM=warp(IM,bs,bs[0]-YP*sS,NY,False),warp(MS,bs,bs[0]-YP*sS,NY,False,True); zz=np.arange(H); xx=np.arange(NX)-PW
ZT,ZG=bf[2],bf[3]
yfm=np.array([np.flatnonzero(r)[0] if r.any() else np.nan for r in SM]); ybm=np.array([np.flatnonzero(r)[-1] if r.any() else np.nan for r in SM])
curve=lambda v: np.interp(zz,[p[0] for p in v],[p[1] for p in v]).astype(np.float32)
el=lambda q: cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*q+1,2*q+1))
def edges(m): return np.array([np.flatnonzero(q)[0] if q.any() else np.nan for q in m]),np.array([np.flatnonzero(q)[-1] if q.any() else np.nan for q in m])
SMo=cv2.morphologyEx(np.pad(SM,60),cv2.MORPH_OPEN,el(C.get('despike',26)))[60:-60,60:-60]; ybo=edges(SMo)[1]
def side(v,snf=None,above=None,sm=11.):   # [[z, front, back], ...] in side-view pixels; snapped to the drawn outline where close to it
    v=np.array(v,float); z=z_side(v[:,0]); a=np.interp(zz,z,y_of(v[:,1])); b=np.interp(zz,z,y_of(v[:,2])); sn=C.get('snap',32); snf=sn if snf is None else snf; bk=ybo if v is not None and C.get('open_back',1) else ybm
    A=np.where(np.abs(yfm-a)<snf,yfm,a); D=np.where(np.abs(bk-b)<sn,bk,b)
    if above is not None: A,D=np.where(zz<above,a,A),np.where(zz<above,b,D)
    return G1(A,sm*.7),G1(D,sm)
# ---------------------------------------------------------------- parts: outline in the front view + depth range from the side view
P=[]
def part(name,mask,ya,yb,p=2.2,k=12,Rs=13,flat=False):
    mask=(mask>0).astype(np.uint8); d=dt(mask)-dto(mask); R=np.where(mask.any(1),(d*mask).max(1),np.nan); ok=np.flatnonzero(~np.isnan(R)); R=np.interp(zz,ok,R[ok]); R=np.maximum(G1(R,Rs),2.) if not flat else np.full(H,max(6.,np.percentile(d[mask>0],flat)),np.float32); R=R if not name.startswith('arm') else np.maximum(R,.75*np.percentile(R[ok[0]+40:ok[0]+220],60)*np.clip(1-(zz-ok[0]-60)/60,0,1)); ds=G(d,1.1); q=np.clip((d-6)/12,0,1); d=ds*(1-q)+G(d,5)*q; P.append(dict(plan=hand_plan(mask) if name.startswith('arm') else None,name=name,m=mask,d=d,R=R,ya=ya,yb=yb,p=p,k=k))
def tuft_part(name,mask,ya,yb,p,k):   # fur spikes on the outline: thin tufts on a smooth limb, not ridges running all the way round
    q=C.get('tufts',11); hz=int(ZG-C['arm'].get('hand',.13)*(ZG-ZT))-8
    if not q: return part(name,mask,ya,yb,p,k)
    m=(mask>0).astype(np.uint8); core=cv2.morphologyEx(np.pad(m,60),cv2.MORPH_OPEN,el(q))[60:-60,60:-60]; core=(G(core,6)>.5).astype(np.uint8)&m
    if name.startswith('arm'): w=np.clip((zz-hz)/1.,0,1)[:,None]>.5; core=np.where(w,m,core).astype(np.uint8)
    n,l,st,_=cv2.connectedComponentsWithStats(core); core=(l==1+int(np.argmax(st[1:,4]))).astype(np.uint8) if name.startswith('arm') else core
    part(name,core,ya,yb,p,k); tip=(m&(1-core)); tip=cv2.dilate(tip,np.ones((13,13),np.uint8))&m
    if tip.any(): c=(ya+yb)/2; t=np.minimum((yb-ya)*.3,C.get('tuft_depth',26)); part('tuft',tip,c-t,c+t,2.,12,flat=90)
def hand_plan(m):
    hz=ZG-C['arm'].get('hand',.13)*(ZG-ZT); q=np.ones((H,NX),np.float32); r=np.flatnonzero(m.any(1)); a=np.interp(zz,r,[np.flatnonzero(m[z])[0] for z in r]); b=np.interp(zz,r,[np.flatnonzero(m[z])[-1] for z in r]); a,b=G1(a,4),G1(b,4); t=np.abs((np.arange(NX)[None]-((a+b)/2)[:,None])/((b-a)/2*1.04)[:,None]); e=np.sqrt(np.clip(1-t**2.6,.05,1)); w=np.clip((zz-hz)/14,0,1)[:,None]; return 1-w+w*e
def hwmask(v): w=curve(v); z0,z1=v[0][0],v[-1][0]; return ((np.abs(xx)[None]<w[:,None])&(zz[:,None]>=z0)&(zz[:,None]<=z1)).astype(np.uint8)
def ell(at,r): return (np.hypot((xx[None]+CX-at[0])/r[0],(zz[:,None]-at[1])/r[1])<1).astype(np.uint8)
# arms: everything outside the armpit line. The armpit is where the empty gap between arm and body ends
mid=PW; tor_b=np.flatnonzero(FM[:,mid]*(zz<C.get('body_max',1e9)))[-1] if 'body_bottom' not in C else C['body_bottom']; Lx,Rx=np.full(H,np.nan),np.full(H,np.nan); bl,br=np.full(H,np.nan),np.full(H,np.nan)
for z in range(ZT,ZG+1):
    c=np.diff(np.r_[0,FM[z].astype(int),0]); a,b=np.flatnonzero(c==1),np.flatnonzero(c==-1)-1
    j=[i for i in range(len(a)) if a[i]<=mid<=b[i]]
    if z>tor_b+3 or (not j and z>tor_b): 
        l=b[b<mid]; r=a[a>mid]
        if len(l) and len(r): Lx[z],Rx[z]=l.max(),r.min()
    elif j and z>C.get('armpit_min',ZT+(tor_b-ZT)*.5):
        i=j[0]; gl=i>0 and a[i]-b[i-1]>1; gr=i<len(a)-1 and a[i+1]-b[i]>1
        if gl: Lx[z],bl[z]=b[i-1],a[i]
        if gr: Rx[z],br[z]=a[i+1],b[i]
arm=C['arm']; az=arm['side'][0][0]; lean=arm.get('lean',.12); sl=curve(arm['inner']) if 'inner' in arm else None
def armline(L,s):
    ok=np.flatnonzero(~np.isnan(L)); L=np.interp(zz,ok,L[ok]); z0=ok[0]; up=zz<z0; L[up]=np.median(L[z0:z0+12])+s*lean*(z0-zz[up]); return L
Lx,Rx=armline(Lx,1),armline(Rx,-1)
top_ok=np.ones(H,bool); hx=hwmask([[max(ZT,0),C['head']['hw'][0][1]+6]]+[[a,b+4] for a,b in C['head']['hw'][1:]])>0
amL=(np.arange(NX)[None]<=Lx[:,None]+.5)&top_ok[:,None]&(FM>0)&~hx&(zz[:,None]>az-arm.get('rise',90)); amR=(np.arange(NX)[None]>=Rx[:,None]-.5)&top_ok[:,None]&(FM>0)&~hx&(zz[:,None]>az-arm.get('rise',90))
ya,yb=side(arm['side'],12,tor_b+12); 
rq=arm.get('round',34); k_=el(rq); low=(zz[:,None]>az+150)
amL,amR=[((cv2.morphologyEx(np.pad(m.astype(np.uint8),60),cv2.MORPH_OPEN,k_)[60:-60,60:-60]>0)|(m&low)) for m in (amL,amR)]
hd=C['head']; hm=hwmask(hd['hw'])*FM; tm=hwmask(C['torso']['hw'])
TB=np.zeros((H,NX),np.uint8); x_=np.arange(NX)[None]; blI=np.where(np.isnan(bl),0,bl); brI=np.where(np.isnan(br),NX,br); vis=(~np.isnan(bl)|~np.isnan(br)); 
if vis.any():   # exposed belly: the real outline
    z0=np.flatnonzero(vis)[0]; w=curve(C['torso']['hw']); lo=np.where(np.isnan(bl),PW-w,bl); hi=np.where(np.isnan(br),PW+w,br); inside=(x_>=lo[:,None])&(x_<=hi[:,None]); keep=zz[:,None]<z0; tm=np.where(keep,tm,(inside&(FM>0)&(zz[:,None]<=tor_b+C.get('drip',0))).astype(np.uint8))
tm=tm*FM*(zz[:,None]<=tor_b+C.get('drip',0)); tm=(G(tm,2.)>.5).astype(np.uint8)*FM
extra=C.get('extras'); used=np.zeros((H,NX),np.uint8)
for q in C.get('tubes',[]):   # keep stalks out of the traced outline: they are built as real tubes
    for a,b in zip(q['pts'][:-1],q['pts'][1:]): cv2.line(used,(int(a[0]-CX+PW),int(a[1])),(int(b[0]-CX+PW),int(b[1])),1,int(2*max(a[3],b[3]))+12)
used[C['head']['hw'][0][0]+14:]=0 if C.get('tubes') else used[C['head']['hw'][0][0]+14:]
ears=[]
for q in C.get('ears',[]):
    e=(ell(q['at'],q['r'])*FM); e2=e[:,::-1]*FM; ears.append((q,e|e2))
# leftovers of the outline (fur spikes, mushrooms, candles) join the nearest part, or become their own slab
lab=[tm,hm&~tm if 0 else hm,amL.astype(np.uint8),amR.astype(np.uint8)]; un=(tm|hm|lab[2]|lab[3]|used); 
for _,e in ears: un|=e
rest=(FM>0)&(un==0)
if extra:
    r_=extra.get('rows',[0,H]); er=rest&(zz[:,None]>=r_[0])&(zz[:,None]<=r_[1]); ex=(cv2.dilate(er.astype(np.uint8),np.ones((extra.get('grow',15),)*2,np.uint8))&FM&~used); rest=rest&~er
if rest.any():
    D=np.stack([cv2.distanceTransform(1-m,cv2.DIST_L2,5) if m.any() else np.full(m.shape,1e6,np.float32) for m in lab]); D[1]=D[1]*C.get('head_rest',2.5)+4; w=D.argmin(0)
    for i in range(4): lab[i]=lab[i]|(rest&(w==i)).astype(np.uint8)
    lab=[ (G(m,1.5)>.5).astype(np.uint8)*FM for m in lab]
ta,tb=side(C['torso']['side'],sm=13.); part('torso',lab[0],ta,tb,2.1,C.get('blend',16)); ha,hb=side(hd['side']); tuft_part('head',lab[1],ha,hb,hd.get('p',2.2),14)
for n,m in (('armL',lab[2]),('armR',lab[3])): tuft_part(n,m,ya,yb,2.2,arm.get('blend',30))
for q in C.get('lumps',[]):   # muzzle, brow, jaw, beard: front ellipse, front depth = the drawn side profile
    zc,rz=q['at'][1],q['r'][1]; a=np.where((zz>=zc-rz)&(zz<=zc+rz),yfm+q.get('back',0),np.nan); ok=np.flatnonzero(~np.isnan(a)); a=G1(np.interp(zz,ok,a[ok]),4.5); dp=q.get('len',110); part(q.get('name','lump'),ell(q['at'],q['r'])*FM,a,a+dp,q.get('p',2.3),q.get('k',14),flat=97)
for q,e in ears: 
    a,b=y_of(q['side']); 
    for hlf in (x_<PW,x_>=PW): part('ear',e*hlf,np.full(H,a),np.full(H,b),2.4,6)
if extra: a,b=side(extra['side']); part('extra',ex,a,b,2.2,8,flat=85)
if '--preview' in sys.argv:
    v=F.copy(); v[FM==0]=235; s=S.copy(); s[SM==0]=235; col=[(255,0,255),(0,255,255),(0,255,0),(0,255,0),(255,120,0),(0,120,255),(255,0,0)]
    for i,p in enumerate(P):
        cs,_=cv2.findContours(p['m'],cv2.RETR_LIST,cv2.CHAIN_APPROX_NONE); cv2.drawContours(v,cs,-1,col[min(i,6)],2); r=np.flatnonzero(p['m'].any(1)); 
        for k in ('ya','yb'): cv2.polylines(s,[np.c_[p[k][r],r].astype(np.int32)],False,col[min(i,6)],2)
    b=B.copy(); b[BM==0]=235; cv2.imwrite(o_('preview.png'),np.hstack([v,s,b])); say('preview',[(p['name'],int(p['m'].sum())) for p in P]); sys.exit()
# ---------------------------------------------------------------- volume -> one watertight skin
from skimage.measure import marching_cubes
def smax(a,b,k): h=np.maximum(k-np.abs(a-b),0)/k; return np.maximum(a,b)+h*h*k*.25
SMs=G(SM,3)
finw=C.get('fin',0)
def field(st):
    xs=np.arange(0,NX,st); zs=np.arange(max(0,ZT-14),min(H-1,ZG+12),st); ys=np.arange(0,NY,st,dtype=np.float32); V=np.full((len(xs),len(zs),len(ys)),-30.,np.float32); xi,zi=xs.astype(int),zs.astype(int)
    for p in P:
        d=cv2.remap(p['d'],*np.meshgrid(xs.astype(np.float32),zs.astype(np.float32)),cv2.INTER_LINEAR).T; R=p['R'][zi][None]; u=np.clip(1-d/R,0,None).astype(np.float32); cy=((p['ya']+p['yb'])/2)[zi]; b=np.maximum((p['yb']-p['ya'])/2,2.)[zi]; r=np.where(p['m'].any(1))[0]; act=(zs>r[0]-12)&(zs<r[-1]+12); ax=np.flatnonzero((d>-14).any(1)); a0,a1=ax[0],ax[-1]+1; j=np.flatnonzero(act); j0,j1=j[0],j[-1]+1
        v=np.abs((ys[None]-cy[j0:j1,None])/b[j0:j1,None]).astype(np.float32); v3=v[None] if p['plan'] is None else (np.abs(ys[None,None]-(cy[j0:j1]+.35*b[j0:j1]*(1-(PL:=p['plan'][np.ix_(zi[j0:j1],xi[a0:a1])].T)))[...,None])/(b[j0:j1]*PL)[...,None]).astype(np.float32); q=(u[a0:a1,j0:j1]**p['p'])[...,None]+(v3**p['p']); f=np.minimum(R,b[None])[:,j0:j1,None].astype(np.float32)*(1-q**(1/p['p'])); V[a0:a1,j0:j1]=smax(V[a0:a1,j0:j1],np.maximum(f,-30),p['k']/2)
    for q in C.get('tubes',[]):
        X,Z,Y=np.meshgrid(xs,zs,ys,indexing='ij',sparse=True); pt=np.array([[a[0]-CX+PW,a[1],float(y_of(a[2])),a[3]] for a in q['pts']],np.float32); t=np.linspace(0,len(pt)-1,60); pt=np.stack([np.interp(t,range(len(pt)),pt[:,i]) for i in range(4)],1)
        for a in pt: 
            sl=tuple(slice(max(0,int((a[i]-a[3]-16)/st-o/st)),int((a[i]+a[3]+16-o)/st)+2) for i,o in ((0,0),(1,zs[0]),(2,0))); r=np.sqrt((X[sl[0]]-a[0])**2+(Z[:,sl[1]]-a[1])**2+(Y[:,:,sl[2]]-a[2])**2); V[sl]=np.maximum(V[sl],a[3]-r)
    if finw:   # crest, spines, back fins: whatever sticks out of the body in the side view becomes a blade on the centre line
        pr=(V.max(0)>0).astype(np.uint8); pr=cv2.resize(pr,(len(ys)*1,len(zs))); sm=cv2.remap(SM.astype(np.float32),*np.meshgrid(ys,zs.astype(np.float32)),cv2.INTER_LINEAR); cyb=np.interp(zs,zz,(P[0]['ya']+P[0]['yb'])/2); zr=C.get('fin_rows',[0,tor_b]); reg=(sm>.5)&(pr==0)&((ys[None]>cyb[:,None])|(zs[:,None]<C.get('fin_top',-1)))&(zs[:,None]>zr[0])&(zs[:,None]<zr[1]); n,l,s_,_=cv2.connectedComponentsWithStats(reg.astype(np.uint8)); reg=np.isin(l,1+np.flatnonzero(s_[1:,4]*st*st>60)); reg=cv2.morphologyEx((reg|(pr>0)).astype(np.uint8),cv2.MORPH_CLOSE,np.ones((2*int(9/st)+1,)*2,np.uint8))*(pr==0)*reg.any(); reg=(reg>0)&(sm>.2)&(zs[:,None]>zr[0])&(zs[:,None]<zr[1])&((ys[None]>cyb[:,None])|(zs[:,None]<C.get('fin_top',-1))); g=max(3,int(26/st)); fm=cv2.dilate(reg.astype(np.uint8),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*g+1,2*g+1)))&(sm>.3); d=G((dt(fm)-dto(fm))*st,max(.6,1.2/st)); w=np.clip(d*.9+1,0.5,finw); f=np.minimum(d,(w[None]-np.abs(xs-PW)[:,None,None])); V=np.maximum(V,np.maximum(f,-30).astype(np.float32))
    return V,xs,zs,ys
V,xs,zs,ys=field(6.); V[[0,-1]]=-9; V[:,[0,-1]]=-9; V[:,:,[0,-1]]=-9; n0=len(marching_cubes(V,0)[1]); TARGET=C.get('tris',200000); st=6*math.sqrt(n0/TARGET); V,xs,zs,ys=field(st); V[[0,-1]]=-9; V[:,[0,-1]]=-9; V[:,:,[0,-1]]=-9; v,f,_,_=marching_cubes(V,0); del V
v=v*st; v[:,1]+=zs[0]; v=v[:,[0,2,1]].astype(np.float64)     # x, depth y, row z
from scipy.sparse import coo_matrix, diags
from scipy.sparse.csgraph import connected_components
A=coo_matrix((np.ones(len(f)*3),(f.ravel(),np.roll(f,-1,1).ravel())),shape=(len(v),)*2); A=((A+A.T)>0).astype(np.float32).tocsr(); nc,lb=connected_components(A); big=np.bincount(lb); keepc=np.flatnonzero(big>.02*len(v)); kv=np.isin(lb,keepc); idx=np.cumsum(kv)-1; f=idx[f[kv[f].all(1)]]; v=v[kv]; A=A[kv][:,kv]; D=diags(1/np.asarray(A.sum(1)).ravel()); Lp=D@A
for i in range(C.get('relax',6)): v=v+.5*(Lp@v-v); v=v-.52*(Lp@v-v)
def nrm(v): n=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]); N=np.zeros_like(v); [np.add.at(N,f[:,j],n) for j in range(3)]; return N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9)
N=nrm(v); ctr=v.mean(0)
if np.einsum('ij,ij',v[f[:,0]]-ctr,np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]))<0: f=f[:,::-1]; N=-N
Ns=N.copy()
for _ in range(10): Ns=Lp@Ns
Ns/=np.maximum(np.linalg.norm(Ns,axis=1,keepdims=True),1e-9); say('skin',len(f),'tris, step',round(st,2))
# ---------------------------------------------------------------- which picture sees which spot
smp=lambda a,x,y: cv2.remap(a.astype(np.float32),np.asarray(x,np.float32).reshape(-1,1)[:30000] if 0 else np.asarray(x,np.float32).reshape(1,-1)[:,:],np.asarray(y,np.float32).reshape(1,-1),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
def S2(a,x,y):
    r=[]; x=np.asarray(x,np.float32); y=np.asarray(y,np.float32)
    for i in range(0,len(x),30000): q=smp(a,x[i:i+30000],y[i:i+30000]); r.append(q.reshape(-1,*a.shape[2:]))
    return np.concatenate(r)
def zbuf(px,py,dep,w,h):   # nearest surface per pixel (small = near)
    k=3; b=np.full((h//k+2)*(w//k+2),1e9); i=(np.clip(py,0,h-1)//k).astype(int)*(w//k+2)+(np.clip(px,0,w-1)//k).astype(int); np.minimum.at(b,i,dep); b=b.reshape(h//k+2,w//k+2).astype(np.float32); return cv2.erode(b,np.ones((3,3))),k
def seen(px,py,dep,w,h,tol=15): b,k=zbuf(px,py,dep,w,h); b=cv2.erode(b,np.ones((3,3))); q=b[(np.clip(py,0,h-1)//k).astype(int),(np.clip(px,0,w-1)//k).astype(int)]; return np.clip(1-(dep-q-tol)/14,0,1)
ARMX=np.stack([Lx,Rx])
def views(v,Ns):
    zi=np.clip(v[:,2],0,H-1).astype(int); isarm=(v[:,0]<ARMX[0][zi]+2)|(v[:,0]>ARMX[1][zi]-2); isarm&=v[:,2]>az+60
    hz=ZG-C['arm'].get('hand',.13)*(ZG-ZT); hand=np.clip((v[:,2]-hz)/12,0,1)*isarm
    x,y,z=v.T; r=x>=PW; visF=seen(x,z,y,NX,H); visB=seen(x,z,-y,NX,H); visS=np.where(r,seen(y,z,np.where(r,-x,1e6),NY,H),seen(y,z,np.where(~r,x,1e6),NY,H)); e=C.get('side_weight',1.)
    out=np.where(r,Ns[:,0],-Ns[:,0]); sw=np.clip(out,0,1)**3*visS*e+np.clip(-out,0,1)**3*isarm*.6; sw*=1-.9*hand*np.clip(-Ns[:,2]*2.5,0,1)
    for q in C.get('side_hide',[]): zc=float(z_side(q[1])); sw*=1-np.clip(2.2-1.6*np.hypot((y-float(y_of(q[0])))/q[2],(z-zc)/q[3]),0,1)*(np.abs(x-PW)<C.get('face_w',160))
    for q in C.get('lumps',[]): sw*=1-np.clip((1.45-np.hypot((x-PW+CX-q['at'][0])/q['r'][0],(z-q['at'][1])/q['r'][1]))/.2,0,1)*(visF>.5)
    hr=v[:,2]<C['head']['hw'][-1][0]; sw*=1-.85*np.clip((-Ns[:,1]-.3)/.25,0,1)*visF*hr*(np.abs(x-PW)<C.get('face_w',160))
    if C.get('tubes'):   # the stalk hides what is behind it in the front and back pictures
        th=S2(cv2.dilate(used,np.ones((9,9),np.uint8)).astype(np.float32),x,z); tp=np.concatenate([[[a[0]-CX+PW,float(y_of(a[2])),a[1]] for a in q['pts']] for q in C['tubes']]); near_=cKDTree(tp).query(v)[0]<30; hid=1-np.clip(th,0,1)*(~near_)*(v[:,1]>tp[:,1].max()-25); visF=visF*hid; visB=visB*hid
    up=np.clip(-Ns[:,2],0,1)*.12; f_=np.clip(-Ns[:,1]+up,0,1); b_=np.clip(Ns[:,1]+up,0,1); return np.stack([f_**3*visF*1.15,b_**3*visB,sw],1)
def clean(I,M,k):   # push the colours outward so the background never bleeds in
    c=cv2.erode(M,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*k+1,)*2))>0; return I[nearest(~c)]
def derim(I,M,k=9):   # generated art often has a pale glow line on the outline: replace it with the colour just inside
    d=dt(M); I2=clean(I,M,k); q=np.clip((G(I,1).max(2)-G(I2,2).max(2)-5)/14,0,1)*(d<k+3); q=G(cv2.dilate(q.astype(np.float32),np.ones((3,3))),1.)[...,None]; return (I*(1-q)+I2*q).astype(np.uint8)
ek=C.get('edge',4); FI,BI,SI=[clean(derim(I,M,C.get('rim',9)),M,ek) for I,M in ((F,FM),(B,BM),(S,SM))]
if C.get('thin_lines',1):   # pale rim-light lines inside the side picture (arm edge over belly, finger edges)
    op=cv2.morphologyEx(SI,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(9,9))); q=np.clip((SI.astype(int).max(2)-op.max(2)-20)/20,0,1).astype(np.float32); q[:int(C['head']['hw'][-1][0])]*=0; q=G(cv2.dilate(q,np.ones((3,3))),1.)[...,None]; SI=np.ascontiguousarray((SI*(1-q)+cv2.GaussianBlur(op,(0,0),1.5)*q).astype(np.uint8))
def reliefmap(I,M):   # painted light and dark -> small bumps
    g=np.log1p(cv2.cvtColor(I,cv2.COLOR_BGR2GRAY).astype(np.float32)); a=G(g,1.3)-G(g,9); b=G(g,4)-G(g,24); m=M>0; f_=np.clip(dt(M)/10,0,1); return (np.tanh(a/(1.6*a[m].std()+1e-6))*C.get('relief',[3.2,3.])[0]+np.tanh(b/(1.6*b[m].std()+1e-6))*C.get('relief',[3.2,3.])[1])*f_
w=views(v,Ns)
for _ in range(5): w=.4*w+.6*(Lp@w)
ws=w.sum(1,keepdims=True); wn=w/np.maximum(ws,.04); rf=[reliefmap(*q) for q in ((FI,FM),(BI,BM),(SI,SM))]; disp=wn[:,0]*S2(rf[0],v[:,0],v[:,2])+wn[:,1]*S2(rf[1],v[:,0],v[:,2])+wn[:,2]*S2(rf[2],v[:,1],v[:,2])
for _ in range(2): disp=.5*disp+.5*(Lp@disp)
v0=v.copy(); v=v+Ns*disp[:,None]
for q in C.get('dents',[]):   # open mouths, sockets, chest slits (negative depth = bulge, e.g. eyes)
    e=np.hypot((v0[:,0]-PW+CX-q['at'][0])/q['r'][0],(v0[:,2]-q['at'][1])/q['r'][1]); fr=np.clip(-Ns[:,1]*2,0,1)*(seen(v0[:,0],v0[:,2],v0[:,1],NX,H)>.5); v[:,1]+=q['depth']*np.clip(1-e**2,0,1)**.6*fr
wd=C.get('snap_side',1); v0=v0
# ---------------------------------------------------------------- to Blender: unwrap, paint, export
import bpy
sc=C.get('height',1.0)/(ZG-ZT); X=np.c_[(v[:,0]-PW),(v[:,1]-(np.nanmean([ya[int(ZG-30)],yb[int(ZG-30)]]))),(ZG-v[:,2])]*sc
bpy.ops.wm.read_factory_settings(use_empty=True); me=bpy.data.meshes.new(NAME); me.from_pydata((v0*[1,1,-1]).tolist(),[],f[:,::-1].tolist()); ob=bpy.data.objects.new(NAME,me); bpy.context.collection.objects.link(ob); bpy.context.view_layer.objects.active=ob; ob.select_set(True)
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(72),island_margin=.0012,area_weight=.3); bpy.ops.object.mode_set(mode='OBJECT'); nl=len(me.loops); uv=np.zeros(nl*2,np.float32); me.uv_layers.active.data.foreach_get('uv',uv); uv=uv.reshape(-1,3,2); li=np.zeros(nl,np.int32); me.loops.foreach_get('vertex_index',li); FF=li.reshape(-1,3); me.vertices.foreach_set('co',X.astype(np.float32).ravel()); me.update(); say('unwrapped')
so='/tmp/_c3d.so'; src=os.path.join(HERE,'bake.c'); (not os.path.exists(so) or os.path.getmtime(so)<os.path.getmtime(src)) and subprocess.check_call(['gcc','-O3','-march=native','-ffast-math','-shared','-fPIC',src,'-o',so,'-lm']); lib=ctypes.CDLL(so)
TS=C.get('texture',4096); vc=np.zeros((len(v0),3),np.float32); cols=[S2(FI,v0[:,0],v0[:,2]),S2(BI,v0[:,0],v0[:,2]),S2(SI,v0[:,1],v0[:,2])]; vc=sum(wn[:,i:i+1]*cols[i] for i in range(3)); conf=np.clip(ws[:,0]/.04,0,1); fix=conf[:,None]; base=vc/np.maximum(conf[:,None],1e-3); fc=np.where(fix>.5,base,0); fw=(fix>.5).astype(np.float32)   # spots no picture shows take the colour of their surroundings
for _ in range(400):
    nc_=Lp@fc; nw=Lp@fw; upd=(conf<=.5); fc[upd]=nc_[upd]; fw[upd]=nw[upd]
fill=fc/np.maximum(fw,1e-4); fill[fw[:,0]<1e-4]=np.median(base[conf>.5],0); fill=.5*fill+.5*(Lp@fill)
at=np.c_[v0,w,fill].astype(np.float32); tex=np.zeros((TS,TS,3),np.uint8); cov=np.zeros((TS,TS),np.uint8); pt=lambda a: a.ctypes.data_as(ctypes.c_void_p); sh=lambda I: (lambda J: np.ascontiguousarray(np.clip(J+.35*(J-G(J,1.4)),0,255).astype(np.uint8)))(I.astype(np.float32)); fi,bi,si=sh(FI),sh(BI),sh(SI); uvp=(uv*[1,-1]+[0,1]).astype(np.float32); FF=np.ascontiguousarray(FF.astype(np.int32)); uvp=np.ascontiguousarray(uvp*TS)
lib.bake(len(FF),pt(FF),pt(uvp),pt(at),pt(fi),pt(bi),NX,H,pt(si),NY,TS,pt(tex),pt(cov)); tex=tex[nearest(cov==0)]; tex=np.ascontiguousarray(tex); cv2.imwrite(o_(NAME+'_color.jpg'),tex,[1,93]); say('painted, texture use',round(float(cov.mean()),2))
me.shade_smooth(); mt=bpy.data.materials.new(NAME); mt.use_nodes=True; nt=mt.node_tree; bs_=nt.nodes['Principled BSDF']; t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(o_(NAME+'_color.jpg')); t.image.pack(); nt.links.new(t.outputs[0],bs_.inputs['Base Color']); bs_.inputs['Roughness'].default_value=C.get('rough',.7); bs_.inputs['Specular IOR Level'].default_value=.3; me.materials.append(mt)
if C.get('glow'):   # eyes, bulbs, embers: same art used as light, only where it is bright and saturated
    g=C['glow']; hs=cv2.cvtColor(tex,cv2.COLOR_BGR2HSV); q=np.zeros((TS,TS),np.uint8)
    for a,b,s_,vv in g['hsv']: q|=cv2.inRange(hs,(a,s_,vv),(b,255,255))
    q=cv2.dilate(cv2.morphologyEx(q,cv2.MORPH_OPEN,np.ones((5,5),np.uint8)),np.ones((5,5),np.uint8)); em=(tex*(G(q/255.,2)[...,None])).astype(np.uint8); em=cv2.resize(em,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA); cv2.imwrite(o_(NAME+'_glow.jpg'),em,[1,90]); t2=nt.nodes.new('ShaderNodeTexImage'); t2.image=bpy.data.images.load(o_(NAME+'_glow.jpg')); t2.image.pack(); nt.links.new(t2.outputs[0],bs_.inputs['Emission Color']); bs_.inputs['Emission Strength'].default_value=g.get('strength',2)
bpy.context.preferences.filepaths.save_version=0; bpy.ops.export_scene.gltf(filepath=o_(NAME+'.glb'),export_format='GLB',use_selection=True,export_image_format='AUTO'); bpy.ops.wm.save_as_mainfile(filepath=o_(NAME+'.blend'),compress=True); say('saved')
# ---------------------------------------------------------------- scores + sheet
def sil(px,py,w,h): m=np.zeros((h,w),np.uint8); q=np.stack([px,py],1); [cv2.fillConvexPoly(m,t,1) for t in np.round(q[FF]).astype(np.int32)]; return m
iou=lambda a,b: float((a&b).sum()/((a|b).sum())); sf,ss=sil(v[:,0],v[:,2],NX,H),sil(v[:,1],v[:,2],NY,H); sc_={'front':iou(sf,FM),'side':iou(ss,SM),'back':iou(sf,BM)}; ed=np.sort(np.r_[FF[:,[0,1]],FF[:,[1,2]],FF[:,[2,0]]],1); _,cn=np.unique(ed,axis=0,return_counts=True); info=dict(name=NAME,tris=len(FF),overlap={k:round(x,3) for k,x in sc_.items()},open_edges=int((cn!=2).sum()),texture=TS); json.dump(info,open(o_('info.json'),'w')); say(info)
s=bpy.context.scene; s.render.engine='CYCLES'; s.cycles.samples=C.get('samples',10); s.cycles.use_denoising=True; s.view_settings.view_transform='Standard'; s.render.resolution_x,s.render.resolution_y=560,620; wd=bpy.data.worlds.new('w'); s.world=wd; wd.use_nodes=True; wd.node_tree.nodes['Background'].inputs[0].default_value=(.62,.62,.62,1); wd.node_tree.nodes['Background'].inputs[1].default_value=.75; from mathutils import Vector as Vv; Hh=C.get('height',1.); cam=bpy.data.objects.new('c',bpy.data.cameras.new('c')); s.collection.objects.link(cam); s.camera=cam; cam.data.type='ORTHO'; cam.data.ortho_scale=Hh*1.12; sun=bpy.data.objects.new('s',bpy.data.lights.new('s','SUN')); s.collection.objects.link(sun); sun.data.energy=1.5; sun.data.angle=.4; sun.data.use_shadow=False; mid_=Vv((0,(X[:,1].min()+X[:,1].max())/2,Hh/2)); shots=[]
for nme,a,el in (('front',0,0),('side',90,0),('back',180,0),('f34',-38,10),('b34',145,18),('top',35,38)):
    a,el=math.radians(a),math.radians(el); d=Vv((math.sin(a)*math.cos(el),-math.cos(a)*math.cos(el),math.sin(el))); cam.location=mid_+d*6*Hh; cam.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler(); q=(d+Vv((.35*math.cos(a),.35*math.sin(a),.8))); sun.rotation_euler=(-q).to_track_quat('-Z','Y').to_euler(); s.render.filepath=o_(f'_{nme}.png'); bpy.ops.render.render(write_still=True); shots.append(cv2.imread(s.render.filepath)); os.remove(s.render.filepath)
k=620/(1.12*(ZG-ZT))
def ref(I,M,cx): J=np.full((620,560,3),shots[0][5,5],np.uint8); A_=np.array([[k,0,280-k*cx],[0,k,310-k*(ZT+ZG)/2]],np.float32); q=cv2.warpAffine(I,A_,(560,620),flags=cv2.INTER_AREA); m=cv2.warpAffine(M.astype(np.float32),A_,(560,620)); return np.where(m[...,None]>.5,q,J)
cyv=(v[:,1].min()+v[:,1].max())/2; top=[ref(F,FM,PW),ref(S,SM,cyv),ref(B[:,::-1],BM[:,::-1],NX-1-PW)]; cv2.imwrite(o_(NAME+'_sheet.jpg'),np.vstack([np.hstack(top),np.hstack(shots[:3]),np.hstack(shots[3:])]),[1,90]); say('done')
if '--debug' in sys.argv: cv2.imwrite(o_('dbg.png'),np.hstack([FI,BI,SI]))
