import sys; sys.path.insert(0,sys.argv[0].rsplit('/',1)[0]); from kit import *
from mathutils import Euler
Q=sys.argv[1]=='hi'; reset(); rnd=random.Random(5)
sky([(0,'2FA6A8'),(.3,'1B5C86'),(1,'0B1E48')],.8,cloud=(.03,.10,.22,1))
P=glb('Modelle/Gulpmaw/Gulpmaw.glb'); by={o.name:o for o in P}
for o in P: o.rotation_mode='QUATERNION'
bpy.context.view_layer.update()
def turn(names,piv,axis,a):
    R=Matrix.Translation(piv)@Matrix.Rotation(a,4,axis)@Matrix.Translation(-V(piv))
    for n in names:
        if n in by: by[n].matrix_world=R@by[n].matrix_world
turn(['Jaw'],(0,3,8),'X',.36)
for m in bpy.data.materials:
    if 'Glow' in m.name:
        b=m.node_tree.nodes.get('Principled BSDF'); c={'Eye_Glow':(1,.95,.6,1),'Lantern_Glow':(1,.55,.12,1)}.get(m.name,(1,.6,.15,1))
        for l in list(b.inputs['Emission Color'].links)+list(b.inputs['Base Color'].links): m.node_tree.links.remove(l)
        b.inputs['Emission Color'].default_value=c; b.inputs['Base Color'].default_value=c; b.inputs['Emission Strength'].default_value=9 if 'Lan' in m.name else 5
B=Matrix.Translation((6.2,9.5,0))@Matrix.Rotation(-.38,4,'Z')@Matrix.Scale(.86,4)
for o in P: 
    if o.parent is None: o.matrix_world=B@o.matrix_world
# hero from behind, facing +Y
M=Matrix.Translation((-7.6,-5.4,0))@Euler((-.14,0,math.pi-.95)).to_matrix().to_4x4()
aim=(B@V((0,-4.6,8.3)))
hp=M@V((-1.47,0,3.6)); d=(aim-hp).normalized(); Mi=M.inverted().to_3x3()
h=hero(M,armL=Mi@V((-.7,.1,-.45)),armR=Mi@d,legL=(.22,-.3,-1),legR=(-.2,.42,-1),head=(-.12,0,.1),mouth='brave')
hand,_=h['R']
# closed umbrella
red=mat('ured','EE2B2F',.35,coat=.4); wh=mat('uwhite','FFF8EC',.35,coat=.4); hd=mat('uhandle','FFB31A',.3,coat=.5); st=mat('ustick','C9CED8',.25,metal=.9)
U=Matrix.Translation(hand)@rotto(d); L=4.6
for p in range(8):
    vs=[];fs=[]
    for j in range(13):
        t=j/12; r=.95*(1-t)**.75+.10
        for i in range(7):
            u=i/6; a=(p+u)/8*math.tau+t*.9; rr=r*(1-.28*4*u*(1-u)*(1-t*.6)); vs.append((rr*math.cos(a),rr*math.sin(a),.9+t*(L-.9)-.25*(1-t)*4*u*(1-u)))
    for j in range(12):
        for i in range(6): k=j*7+i; fs.append((k,k+1,k+8,k+7))
    mesh('cc',vs,fs,red if p%2 else wh).matrix_world=U
cyl('sk',U@V((0,0,-.9)),U@V((0,0,L+.3)),.09,st); cyl('gr',U@V((0,0,-1.1)),U@V((0,0,.6)),.19,hd); lathe('tp',[(0,L+.6),(.2,L+.35),(.2,L-.1),(0,L-.1)],hd,16,U)
pts=[U@V((.45-.45*math.cos(a),0,-1.1-.45*math.sin(a))) for a in [i/10*math.pi for i in range(11)]]
for a,b in zip(pts,pts[1:]): cyl('hk',a,b,.19,hd)
# water jet
jet=mat('jet','1E9BFF',.08,emit=.45,coat=1); core=mat('core','9BE4FF',.15,emit=.9,coat=1)
p0=U@V((0,0,L+.5)); D=(aim-p0).length; J=Matrix.Translation(p0)@rotto(d)
def tube(r0,r1,wob,m,ph,off=0):
    vs=[];fs=[];n=20;K=60
    for j in range(K+1):
        t=j/K; r=(r0+(r1-r0)*t)*(1+wob*math.sin(t*26+ph))*min(1,t*14+.25)
        for i in range(n):
            a=i/n*math.tau; q=r*(1+.16*math.sin(3*a+t*18+ph)); vs.append((q*math.cos(a)+off*math.sin(t*12+ph),q*math.sin(a)+off*math.cos(t*12+ph),t*D))
    for j in range(K):
        for i in range(n): k=(i+1)%n; fs.append((j*n+i,j*n+k,(j+1)*n+k,(j+1)*n+i))
    mesh('jet',vs,fs,m).matrix_world=J
tube(.36,.95,.05,jet,0); 
for ph in(0,2.1,4.2): tube(.07,.13,.1,core,ph,.60)
F=rotto(d).to_3x3()
for i in range(64):
    a=i/64*math.tau*5; e=rnd.random(); v=(F@V((math.cos(a),math.sin(a),-.25-.9*e))).normalized()
    drop(aim-d*1.6+v*(1.0+2.3*rnd.random()),rnd.uniform(.09,.25),d=-v,m=jet if i%4 else core,stretch=2.3,n=18)
for i in range(26):
    t=rnd.random(); a=rnd.uniform(0,math.tau); v=rotto(d).to_3x3()@V((math.cos(a),math.sin(a),0))
    drop(p0+d*t*D+v*rnd.uniform(.7,1.3),rnd.uniform(.08,.2),d=-(d+v*.3),m=jet,stretch=2,n=14)
# arena
deck=mat('deck','3E6E78',.35,coat=.5); dk=mat('deckd','2B4F63',.35,coat=.5); ed=mat('edge','C98A3A',.4,metal=.4)
for r0,r1,n in((0,5,8),(5,10,16),(10,15,24),(15,20.5,32)):
    for i in range(n):
        a0=i/n*math.tau+.012/(r0/20+.2); a1=(i+1)/n*math.tau-.012/(r0/20+.2); vs=[];K=4
        for z in(0,-.5):
            for r in(max(r0+.08,.1),r1-.08):
                for k in range(K+1): a=a0+(a1-a0)*k/K; vs.append((r*math.cos(a),r*math.sin(a)+4,z+ .0))
        m=K+1; fs=[]
        for k in range(K): fs+= [(k,m+k,m+k+1,k+1)]
        for k in range(K): fs+=[(m+k,3*m+k,3*m+k+1,m+k+1),(k,k+1,2*m+k+1,2*m+k)]
        mesh('t',vs,fs,deck if (i+int(r0))%2 else dk,False)
lathe('und',[(0,-.2),(20.5,-.2),(21,-4)],mat('und','18303F',.6),64,Matrix.Translation((0,4,0)))
lathe('rim',[(20.5,-.4),(20.5,.35),(21.3,.35),(21.3,-.6)],ed,64,Matrix.Translation((0,4,0)))
sea=mat('sea','0F4F74',.12,coat=.5); box('sea',(900,900,1),sea,0,loc=(0,300,-4))
rock=mat('rock','1D3B57',.9)
for x,y,sc in((-34,70,20),(-58,90,28),(40,80,24),(64,100,34),(-14,120,18),(20,130,22)):
    lathe('ro',[(1.1,0),(.95,.35),(.6,.8),(.3,1.05),(0,1.1)],rock,7,Matrix.Translation((x,y,-5))@Matrix.Rotation(x,4,'Z')@Matrix.Scale(sc*.62,4)).data.polygons.foreach_set('use_smooth',[False]*28)
rn=mat('rain','BFE9FF',.2,emit=.6,alpha=.55)
for i in range(120):
    x=rnd.uniform(-22,24);y=rnd.uniform(-12,34);z=rnd.uniform(0,24); l=rnd.uniform(.7,1.5); cyl('r',(x,y,z),(x-.25*l,y,z-l),.022,rn,n=5)
light('SUN',(-18,-20,26),(0,6,4),2.3,(.78,.92,1),angle=.1)
light('AREA',(-14,-13,8),(3,8,9),2600,(.85,.93,1),8); light('AREA',(-2,-14,6),(-7.4,-5,5),500,(1,.88,.75),4); light('AREA',(17,24,17),(3,9,9),5200,(1,.5,.75),8); light('AREA',(-13,10,12),(-7,-5,4),450,(.6,.95,1),5)
lan=B@V((0,-8,17.4)); light('POINT',lan,(0,0,0),900,(1,.6,.2),1)
light('POINT',aim-d*2.2,(0,0,0),700,(.4,.8,1),1)
cam((.1,-22.6,2.2),(.1,2,8.1),29,roll=.05)
render(sys.argv[2],*((1920,1080,64) if Q else (640,360,20)),look='AgX - High Contrast',exp=.45)
