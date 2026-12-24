import sys; sys.path.insert(0,sys.argv[0].rsplit('/',1)[0]); from kit import *
import numpy as np
Q=sys.argv[1]=='hi'; reset(); rnd=random.Random(3)
sky([(0,'5CE0D2'),(.5,'25A3D0'),(1,'1766B4')],1.0,axis_lo=-.3,axis_hi=.5)
def ramp(name,stops,axis=2,lo=-4,hi=5,rough=.42,coat=.25):
    m=mat(name,'FFFFFF',rough,coat=coat); nt=m.node_tree;N=nt.nodes;L=nt.links
    g=N.new('ShaderNodeNewGeometry'); s=N.new('ShaderNodeSeparateXYZ'); r=N.new('ShaderNodeMapRange'); c=N.new('ShaderNodeValToRGB')
    L.new(g.outputs['Position'],s.inputs[0]); L.new(s.outputs[axis],r.inputs[0]); r.inputs[1].default_value=lo; r.inputs[2].default_value=hi; L.new(r.outputs[0],c.inputs[0])
    e=c.color_ramp.elements
    while len(e)<len(stops): e.new(.5)
    for el,(p,h) in zip(e,stops): el.position=p; el.color=tuple(((x/255)/12.92 if x/255<=.04045 else ((x/255+.055)/1.055)**2.4) for x in bytes.fromhex(h))+(1,)
    L.new(c.outputs[0],N['Principled BSDF'].inputs['Base Color']); return m
skin=ramp('gskin',[(0,'C24B86'),(.38,'9A3AA0'),(.7,'6A2CA6'),(1,'4A1F86')],lo=-1,hi=5.5)
jawm=ramp('gjaw',[(0,'FF8A6A'),(1,'E45C86')],lo=-6.5,hi=-2)
lipm=mat('glip','FF7F92',.35,coat=.4); inn=mat('ginn','6E0F2E',.6); browm=mat('gbrow','43197C',.4,coat=.3); tooth=mat('gtooth','FFF6DE',.3,coat=.5)
gold=mat('ggold','FFC24A',.4,coat=.3); iron=mat('giron','33405F',.35,metal=.4,coat=.3); tong=mat('gtong','F2386A',.35,coat=.5)
A,BB,HT,JD=5.6,5.0,5.2,3.7; HY=4.6; OP=math.radians(27)
def jr(v): # jaw rotation about hinge
    v=V(v)-V((0,HY,0)); return Matrix.Rotation(OP,3,'X')@v+V((0,HY,0))
def shell(h,sgn,sc,m,f=lambda v:v,nu=96,nv=28,flip=False):
    vs=[];fs=[]
    for j in range(nv+1):
        t=j/nv*math.pi/2; r=math.cos(t)**.86; z=sgn*h*math.sin(t)**1.0
        for i in range(nu): a=i/nu*math.tau; vs.append(f(V((A*r*math.cos(a),BB*r*math.sin(a),z))*sc))
    for j in range(nv):
        for i in range(nu): k=(i+1)%nu; fs.append((j*nu+i,j*nu+k,(j+1)*nu+k,(j+1)*nu+i))
    return mesh('sh',vs,fs,m)
shell(HT,1,1,skin); shell(HT*.62,1,.95,inn); shell(JD,-1,1,jawm,jr); shell(JD,-1,.93,inn,lambda v:jr(v))
def cheek(sc,m):
    vs=[];fs=[];n=64;K=8
    for i in range(n+1):
        a=-.10+i/n*(math.pi+.20); p=V((A*math.cos(a),BB*math.sin(a),0))*sc; q=jr(p)
        for k in range(K+1): t=k/K; b=1+.03*math.sin(math.pi*t); w=p.lerp(q,t); vs.append(V((w.x*b,w.y,w.z)))
    for i in range(n):
        for k in range(K): o=i*(K+1)+k; fs.append((o,o+1,o+K+2,o+K+1))
    mesh('ck',vs,fs,m)
cheek(1,skin); cheek(.94,inn)
def tube(pts,rad,m,closed=False,n=20,cap=True):
    P=[V(p) for p in pts]; N=len(P); R=rad if callable(rad) else (lambda t:rad); vs=[];fs=[]; up=None
    for i,p in enumerate(P):
        a=P[(i-1)%N] if closed or i else p; b=P[(i+1)%N] if closed or i<N-1 else p; t=(b-a).normalized()
        if up is None: up=t.orthogonal().normalized()
        up=(up-t*up.dot(t)).normalized(); s=t.cross(up); r=R(i/(N-1))
        for k in range(n): c=k/n*math.tau; vs.append(p+(up*math.cos(c)+s*math.sin(c))*r)
    for i in range(N if closed else N-1):
        for k in range(n): l=(k+1)%n; j=(i+1)%N; fs.append((i*n+k,i*n+l,j*n+l,j*n+k))
    o=mesh('tube',vs,fs,m)
    if cap and not closed:
        for p,r in((P[0],R(0)),(P[-1],R(1))): ball(p,(r,r,r),m)
    return o
def ball(p,r,m,M=None,n=40):
    return lathe('ball',[(max(0,math.sin(i/24*math.pi)),-math.cos(i/24*math.pi)) for i in range(25)],m,n,Matrix.Translation(p)@(M or Matrix())@Matrix.Diagonal((*r,1)))
def cat(P,n=12,closed=False):
    P=[V(p) for p in P]; N=len(P); o=[]
    for i in range(N if closed else N-1):
        g=(lambda k:P[k%N]) if closed else (lambda k:P[max(0,min(N-1,k))])
        a,b,c,d=g(i-1),g(i),g(i+1),g(i+2)
        for k in range(n): t=k/n; o.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    if not closed: o.append(P[-1])
    return o
rim=lambda a,s=1.0:V((A*s*math.cos(a),BB*s*math.sin(a),0))
up=[rim(a) for a in np.linspace(math.pi+.12,math.tau-.12,15)]; lo=[jr(rim(a)) for a in np.linspace(math.tau-.12,math.pi+.12,15)]
def smooth(P,n=300,it=70):
    P=[V(p) for p in P]; d=[0]
    for a,b in zip(P,P[1:]+P[:1]): d.append(d[-1]+(b-a).length)
    Pc=P+[P[0]]; o=[]
    for i in range(n):
        x=d[-1]*i/n; k=max(j for j in range(len(P)) if d[j]<=x); o.append(Pc[k].lerp(Pc[k+1],(x-d[k])/max(1e-6,d[k+1]-d[k])))
    for _ in range(it): o=[(o[i-1]+o[i]*2+o[(i+1)%n])/4 for i in range(n)]
    return o
tube(smooth(cat(up+lo,8,True)),.40,lipm,True,28)
def tooth_(p,d,l,r,bend):
    d=V(d).normalized(); b=V(bend); pts=[V(p)-d*.25+ (d*l*t+b*t*t*l*.22) for t in [i/14 for i in range(15)]]
    tube(pts,lambda t:max(.015,r*(1-t**1.6)**.8*(1 if t>.02 else .9)),tooth,n=24,cap=False)
S2=.965
for deg,l,r in((203,1.1,.31),(217,1.75,.43),(236,1.25,.37),(254,1.9,.47),(271,1.3,.38),(288,1.9,.47),(306,1.25,.37),(323,1.75,.43),(337,1.1,.31)):
    a=math.radians(deg); p=rim(a,S2)+V((0,0,-.1)); tooth_(p,(0,0,-1),l,r,(-.25*math.cos(a),-.25*math.sin(a),0))
J3=Matrix.Rotation(OP,3,'X')
for deg,l,r in((208,1.35,.36),(226.5,1.7,.42),(245,1.35,.38),(262.5,1.55,.42),(279.5,1.55,.42),(297,1.35,.38),(314.5,1.7,.42),(332,1.35,.36)):
    a=math.radians(deg); p=jr(rim(a,S2)+V((0,0,.1))); tooth_(p,J3@V((0,0,1)),l,r,(-.25*math.cos(a),-.25*math.sin(a),0))
# tongue
ball(jr(V((0,-1.5,-2.75))),(2.35,2.6,1.25),tong,Matrix.Rotation(OP+.1,4,'X'),64)
# eyes, brows
def surf(x,z,k=1.0): # point on dome
    s=math.asin(min(.99,z/HT)); r=math.cos(s)**.86; y=-BB*r*math.sqrt(max(0,1-(x/(A*r))**2)); return V((x,y,z))*k
blk=mat('gblk','150B22',.25,coat=.6); glow=mat('gglow','FFC400',.3,emit=.55)
for s in(1,-1):
    e=surf(s*2.25,2.15); n=V((e.x/A**2,e.y/BB**2,e.z/HT**2)).normalized()
    ball(e-n*.25,(1.12,1.12,1.12),blk); ball(e+n*.42,(.78,.78,.78),glow)
    ball(e+n*1.12+V((0,0,-.05)),(.17,.12,.36),blk)
    B0=[surf(s*.55,2.0)+V((0,-1.15,.15)),surf(s*1.6,2.75)+V((0,-1.25,.15)),surf(s*2.9,3.35)+V((s*.15,-1.1,.2)),surf(s*4.0,3.5)+V((s*.35,-.5,.25))]
    tube(cat(B0,26),lambda t:.012+.80*max(0,1-abs(2*t-1)**3.2)**.5,browm,n=32,cap=False)
# warts
for x,z,r in((4.75,1.0,.36),(-4.8,1.1,.36),(1.0,4.3,.3),(-3.4,3.95,.0)): 
    if r: ball(surf(x,z),(r,r,r),gold)
# side fins
def fin(s):
    base=V((s*5.25,1.2,-.2)); tips=[]; angs=[62,34,6,-22,-48]; Ls=[2.7,3.25,3.4,3.0,2.3]
    for a,l in zip(angs,Ls): a=math.radians(a); tips.append(base+V((s*l*math.cos(a),.5,l*math.sin(a))))
    m=mat('fin','FFFFFF',.4,coat=.2); nt=m.node_tree
    if not nt.nodes.get('AT'):
        at=nt.nodes.new('ShaderNodeVertexColor'); at.name='AT'; at.layer_name='c'; nt.links.new(at.outputs[0],nt.nodes['Principled BSDF'].inputs['Base Color'])
    vs=[];fs=[];cs=[];U=14;R=16
    def col(t):
        St=[(0,(.42,.05,.36)),(.45,(.95,.22,.12)),(1,(1,.60,.08))]
        for (a,ca),(b,cb) in zip(St,St[1:]):
            if t<=b: k=(t-a)/(b-a); return tuple(x+(y-x)*k for x,y in zip(ca,cb))+(1,)
        return St[-1][1]+(1,)
    for i in range(4):
        o=len(vs)
        for j in range(R+1):
            t=j/R
            for u in range(U+1):
                w=u/U; e=tips[i].lerp(tips[i+1],w); e=e+(base-e)*(.16*4*w*(1-w)); p=base.lerp(e,.08+.92*t); p=p+V((0,.22*math.sin(math.pi*w)*t,0)); vs.append(p); cs.append(col(t))
        for j in range(R):
            for u in range(U): k=o+j*(U+1)+u; fs.append((k,k+1,k+U+2,k+U+1))
    ob=mesh('fin',vs,fs,m); ca=ob.data.color_attributes.new('c','FLOAT_COLOR','POINT')
    for i,c in enumerate(cs): ca.data[i].color=c
    so=ob.modifiers.new('s','SOLIDIFY'); so.thickness=.08
    for tp in tips: tube([base.lerp(tp,k/12) for k in range(13)],lambda t:.24*(1-t)+.07,browm)
    ball(base,(.62,.62,.62),browm)
fin(1); fin(-1)
# lure + lantern
L0=cat([(-.2,-1.6,4.7),(-.7,-2.6,6.5),(-2.3,-3.3,8.05),(-4.3,-3.5,8.25),(-5.5,-3.6,7.75)],12)
tube(L0,lambda t:.46*(1-t)+.17,browm,n=24)
E0=V(L0[-1]); ringc=E0+V((0,0,-.42)); 
tube([ringc+V((.3*math.cos(a),0,.3*math.sin(a))) for a in np.linspace(0,math.tau,33)[:-1]],.075,iron,True)
LM=Matrix.Translation(ringc+V((0,0,-2.62)))
lathe('roof',[(0,2.36),(.14,2.34),(.2,2.2),(.95,1.72),(1.12,1.6),(1.1,1.48),(0,1.46)],iron,48,LM); lathe('bot',[(0,.05),(1.0,.05),(1.06,-.05),(1.0,-.22),(.35,-.42),(0,-.45)],iron,48,LM)
lathe('glass',[(0,.05),(.72,.06),(.82,.3),(.82,1.2),(.72,1.46),(0,1.47)],mat('gl','FF9A1A',.3,emit=1.0),48,LM)
for i in range(6): a=i/6*math.tau+.3; tube([LM@V((.93*math.cos(a),.93*math.sin(a),z)) for z in(.0,.75,1.5)],.07,iron)
# umbrella stuck in head
starter(Matrix.Translation((2.9,.6,3.3))@rotto((.50,-.08,.86))@Matrix.Rotation(.2,4,'Z')@Matrix.Scale(.62,4)@Matrix.Translation((0,0,.3)),R=2.9)
# water
wat=mat('gwater','1FA9D6',.12,coat=1); foam=mat('gfoam','E6FBFF',.5)
WZ=-6.0
def wave(x,y): r=math.hypot(x/1.12,y); return WZ+.16*math.sin(r*2.1)*math.exp(-abs(r-5)*.16)
n=160; vs=[(x,y,wave(x,y)) for y in np.linspace(-26,60,n) for x in np.linspace(-45,45,n)]; mesh('w',vs,[(j*n+i,j*n+i+1,(j+1)*n+i+1,(j+1)*n+i) for j in range(n-1) for i in range(n-1)],wat)
for x,z in((-10.3,5.2),(-10.0,9.6),(-2.6,6.6),(1.6,9.7),(2.6,7.3),(9.6,9.4),(9.9,5.6),(6.2,10.3)):
    tube([(x,9,z),(x-.3,9,z-1.1)],.06,mat('grain','DDF6FF',.3,emit=.5),n=8)
light('SUN',(-14,-24,24),(0,0,0),2.7,(1,.96,.9),angle=.15)
light('AREA',(-9,-22,7),(0,0,0),1500,(1,.96,.95),9); light('AREA',(14,9,12),(0,0,2),4200,(1,.5,.85),8,soft=True); light('AREA',(-14,9,11),(0,0,2),4200,(.4,.95,1),8,soft=True)
light('POINT',(0,-4.5,-1.6),(0,0,0),60,(1,.5,.5),1)
cam((-3.5,-36,4.6),(-.1,0,1.5),float(sys.argv[3]) if len(sys.argv)>3 else 75)
render(sys.argv[2],*((1024,1024,96) if Q else (560,560,28)),look='None',exp=-.22)
