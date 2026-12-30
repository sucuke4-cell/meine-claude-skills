#!/usr/bin/env python3
"""R6 animations out of Roblox files, without Studio: reads every KeyframeSequence, solves the joints at 60 pictures a second, measures and draws.
  python3 kfseq.py <file.rbxlx | file.json> [sheet.jpg] [--yaw 30] [--only text]
.rbxm first through rbxm_read.py (its JSON goes in here). Per move: length, keys, gap where a loop closes, fastest limb, lowest sole (floor = -3), still pictures, foot slide (idles only), markers.
Moves of other people: learn timing and craft, never copy them into a game."""
import itertools, json, os, sys, numpy as np
from lxml import etree
from PIL import Image, ImageDraw
def cf(v):
    m=np.eye(4)
    if isinstance(v,dict):
        p=v.get('pos') or v.get('p') or v.get('position'); r=v.get('rot') or v.get('r') or v.get('rotation'); v=list(p)+list(np.ravel(r))
    m[:3,3]=v[:3]; m[:3,:3]=np.reshape(v[3:12],(3,3)); return m
def from_json(f):
    I=json.load(open(f))['inst']; I=I if isinstance(I,list) else list(I.values()); by={o['id']:o for o in I}
    class N:
        def __init__(s,o): s.o=o; s.cls=o['cls']; s.name=o['props'].get('Name')
        def g(s,k): return s.o['props'].get(k)
        def ref(s,k): v=s.g(k); v=v.get('ref') if isinstance(v,dict) else v; return N(by[v]) if v in by else None
        def kids(s): return [N(by[k]) for k in s.o['kids'] if k in by]
        def cf(s,k): return cf(s.g(k))
        def size(s): return s.g('size') or s.g('Size')
        def up(s): return N(by[s.o['parent']]) if s.o['parent'] in by else None
    return [N(o) for o in I]
def from_xml(f):
    t=etree.parse(f,etree.XMLParser(huge_tree=True,resolve_entities=False,no_network=True)).getroot(); R={e.get('referent'):e for e in t.iter('Item')}
    class N:
        def __init__(s,e): s.e=e; s.cls=e.get('class'); s.name=s.g('Name')
        def el(s,k): return s.e.find(f"Properties/*[@name='{k}']")
        def g(s,k):
            e=s.el(k); 
            if e is None: return None
            if e.tag in('float','double'): return float(e.text)
            if e.tag=='bool': return e.text=='true'
            if e.tag=='token': return int(e.text)
            return e.text
        def ref(s,k): e=s.el(k); return N(R[e.text]) if e is not None and e.text in R else None
        def kids(s): return [N(x) for x in s.e.findall('Item')]
        def cf(s,k): e=s.el(k); return cf([float(e.find(n).text) for n in('X','Y','Z','R00','R01','R02','R10','R11','R12','R20','R21','R22')])
        def size(s): e=s.el('size'); return [float(e.find(n).text) for n in 'XYZ']
        def up(s): p=s.e.getparent(); return N(p) if p.tag=='Item' else None
    return [N(e) for e in t.iter('Item')]
def desc(n):
    for k in n.kids(): yield k; yield from desc(k)
def load(nodes):
    out=[]
    for n in nodes:
        if n.cls!='KeyframeSequence': continue
        rig=n.up()
        while rig and not any(k.cls=='Humanoid' for k in rig.kids()): rig=rig.up()
        D=list(desc(rig)); parts={k.name:(k.size(),k.cls) for k in D if k.cls in('Part','MeshPart','WedgePart')}
        J=[]; W=[]
        for k in D:
            if k.cls in('Motor6D','Weld','Snap','WeldConstraint'):
                a,b=k.ref('Part0'),k.ref('Part1')
                if a and b and k.cls!='WeldConstraint': J.append((a.name,b.name,k.cf('C0'),k.cf('C1'),k.cls))
        K=[]
        for k in n.kids():
            if k.cls!='Keyframe': continue
            P={}
            for p in desc(k):
                if p.cls=='Pose' and (p.g('Weight') is None or p.g('Weight')>0): P[p.name]=(p.cf('CFrame'),p.g('EasingStyle'))
            K.append((k.g('Time'),P,[m.name for m in k.kids() if m.cls=='KeyframeMarker'],k.name))
        K.sort(key=lambda k:k[0]); out.append(dict(name=n.name,rig=rig.name,loop=n.g('Loop'),prio=n.g('Priority'),parts=parts,J=J,K=K))
    return out
def q(m):
    from math import sqrt
    w=sqrt(max(0,1+m[0,0]+m[1,1]+m[2,2]))/2; x=sqrt(max(0,1+m[0,0]-m[1,1]-m[2,2]))/2; y=sqrt(max(0,1-m[0,0]+m[1,1]-m[2,2]))/2; z=sqrt(max(0,1-m[0,0]-m[1,1]+m[2,2]))/2
    return np.array([w,np.copysign(x,m[2,1]-m[1,2]),np.copysign(y,m[0,2]-m[2,0]),np.copysign(z,m[1,0]-m[0,1])])
def mat(a):
    a=a/np.linalg.norm(a); w,x,y,z=a; return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
def lerp(A,B,u):
    a,b=q(A),q(B); d=a@b
    if d<0: b,d=-b,-d
    if d>.9995: r=a+(b-a)*u
    else: t=np.arccos(min(1,d)); r=(np.sin((1-u)*t)*a+np.sin(u*t)*b)/np.sin(t)
    m=np.eye(4); m[:3,:3]=mat(r); m[:3,3]=A[:3,3]*(1-u)+B[:3,3]*u; return m
def solve(s,fps=60):
    T=s['K'][-1][0]; names={n for k in s['K'] for n in k[1]}; n=max(2,int(round(T*fps))+1); tr={}
    for m in names:
        ks=[(k[0],)+k[1][m] for k in s['K'] if m in k[1]]; t=[k[0] for k in ks]; o=[]
        for f in range(n):
            x=f/fps; i=np.searchsorted(t,x+1e-6)-1
            if i<0: o.append(ks[0][1])
            elif i>=len(ks)-1: o.append(ks[-1][1])
            else: u=(x-t[i])/(t[i+1]-t[i]); u=0 if ks[i][2]==1 else min(max(u,0),1); o.append(lerp(ks[i][1],ks[i+1][1],u))
        tr[m]=o
    F=[]; root='HumanoidRootPart'
    for f in range(n):
        W={root:np.eye(4)}; todo=list(s['J']); ch=True
        while ch:
            ch=False
            for j in list(todo):
                a,b,c0,c1,c=j; X=tr[b][f] if b in tr and c=='Motor6D' else np.eye(4)
                if a in W and b not in W: W[b]=W[a]@c0@X@np.linalg.inv(c1); ch=True; todo.remove(j)
                elif b in W and a not in W and c!='Motor6D': W[a]=W[b]@c1@np.linalg.inv(c0); ch=True; todo.remove(j)
        F.append(W)
    return F
def measure(s, F):
    L=['Head','Torso','Left Arm','Right Arm','Left Leg','Right Leg']; L=[l for l in L if l in F[0]]; n=len(F)
    P={l:np.array([w[l] for w in F]) for l in L}
    ang=lambda M,N:np.degrees(np.arccos(np.clip((np.einsum('...ij,...ij->...',M[...,:3,:3],N[...,:3,:3])-1)/2,-1,1)))
    sp={l:ang(P[l][1:],P[l][:-1])*60 for l in L}
    gap=max(ang(P[l][:1],P[l][-1:])[0] for l in L); gp=max(np.linalg.norm(P[l][0,:3,3]-P[l][-1,:3,3]) for l in L)
    sole=np.array([[ (w[l]@np.array([x,-1,z,1]))[1] for l in L if 'Leg' in l for x in(-.5,.5) for z in(-.5,.5)] for w in F])
    still=max((sum(1 for _ in g) for k,g in itertools.groupby(np.max([sp[l] for l in L],0)<.2) if k),default=0)
    slide=[]
    for l in L:
        if 'Leg' in l:
            f=np.array([(w[l]@np.array([0,-1,0,1]))[:3] for w in F]); d=f[1:]-f[:-1]; pl=(f[1:,1]<-2.9); slide.append((np.linalg.norm(d[:,[0,2]],axis=1)[pl]).sum() if s['name'].find('Idle')>=0 else -1)
    print(f"{s['name'][:18]:18} {s['K'][-1][0]:5.2f}s keys {len(s['K']):3} loop {str(s['loop'])[:5]:5} prio {s['prio']} loopgap {gap:5.1f} deg {gp:4.2f} st | fastest {max(v.max() for v in sp.values()):6.0f} deg/s by {max(sp,key=lambda l:sp[l].max()):9} | lowest sole {sole.min():5.2f} | still frames {still:3} | slide {max(slide):5.2f} | marks {sorted({m for k in s['K'] for m in k[2]})[:4]} joints {sorted(set(n for k in s['K'] for n in k[1])-set(L)-{'HumanoidRootPart'})[:6]}")
C={'Head':(236,196,150),'Torso':(58,84,150),'Left Arm':(236,196,150),'Right Arm':(214,170,120),'Left Leg':(70,74,88),'Right Leg':(96,100,116)}
def shot(s,W,wd=300,h=300,yaw=30,sc=34):
    im=Image.new('RGB',(wd,h),(226,229,234)); d=ImageDraw.Draw(im); a=np.radians(yaw); f=np.array([-np.sin(a),.22,-np.cos(a)]); f/=np.linalg.norm(f); r=np.cross([0,1,0],f); r/=np.linalg.norm(r); u=np.cross(f,r); L=np.array([.35,.8,-.45]); L/=np.linalg.norm(L)
    pr=lambda p:(wd/2+(p@r)*sc,h*.5-(p@u)*sc-8)
    g=[pr(np.array([x,-3,z])) for x,z in((-4,-4),(4,-4),(4,4),(-4,4))]; d.polygon(g,fill=(204,208,214))
    q=[]
    for n,(z,c) in s['parts'].items():
        if n not in W or n in('HumanoidRootPart',): continue
        M=W[n]; z=np.array(z)/2
        if n=='Head': z=np.array([.6,.6,.6])
        col=C.get(n,(190,60,60) if 'Leaf' in n or 'Orb' in n else (70,150,150))
        for ax in range(3):
            for sg in(-1,1):
                nn=M[:3,ax]*sg
                if nn@f<=0: continue
                b,c2=[i for i in range(3) if i!=ax]; pts=[]
                for i,j in((-1,-1),(1,-1),(1,1),(-1,1)):
                    v=np.zeros(3); v[ax]=sg*z[ax]; v[b]=i*z[b]; v[c2]=j*z[c2]; pts.append(M[:3,:3]@v+M[:3,3])
                k=.55+.45*max(0,nn@L); fc=tuple(int(x*k) for x in col)
                if n=='Head' and ax==2 and sg==-1: fc=tuple(int(x*k) for x in (250,226,190))
                q.append((np.mean(pts,0)@f,pts,fc))
    for _,p,c in sorted(q,key=lambda t:t[0]): d.polygon([pr(x) for x in p],fill=c,outline=(30,32,38))
    return im
def sheet(s,F,n=8,yaw=30):
    k=[int(round(i*(len(F)-1)/(n if s['loop'] else n-1))) for i in range(n)]; o=Image.new('RGB',(300*n,322),(255,255,255)); ImageDraw.Draw(o).text((6,4),f"{s['rig']} / {s['name']}  {s['K'][-1][0]:.2f}s",fill=(0,0,0))
    for i,f in enumerate(k): o.paste(shot(s,F[f],yaw=yaw),(300*i,22))
    return o
if __name__=='__main__':
    a=sys.argv[1:]; opt=lambda k,v:(a.pop(a.index(k)),a.pop(a.index(v2)))[1] if k in a and (v2:=a[a.index(k)+1]) else v
    yaw=float(opt('--yaw',30)); only=opt('--only',''); I=[]
    for s in load(from_json(a[0]) if a[0].endswith('.json') else from_xml(a[0])):
        if only.lower() not in s['name'].lower(): continue
        if not s['K'] or not any(k[1] for k in s['K']): print(s['name'],'is empty'); continue
        F=solve(s); measure(s,F); len(a)>1 and I.append(sheet(s,F,yaw=yaw))
    if I:
        o=Image.new('RGB',(I[0].width,322*len(I)))
        for i,x in enumerate(I): o.paste(x,(0,322*i))
        q=min(1,12000/o.height); o.resize((int(o.width*q),int(o.height*q)),Image.LANCZOS).save(a[1],quality=88)
