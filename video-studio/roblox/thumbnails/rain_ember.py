import sys; sys.path.insert(0,sys.argv[0].rsplit('/',1)[0]); from kit import *
from mathutils import Euler
Q=sys.argv[1]=='hi'
bpy.ops.wm.open_mainfile(filepath=VA+'Modelle/Lava_Umbrella.blend'); rnd=random.Random(8)
bpy.context.view_layer.update()
keep=[]
for o in list(bpy.data.objects):
    if o.name.startswith(('Backdrop','Ember')) or o.type in('CAMERA','LIGHT') : bpy.data.objects.remove(o)
    else: keep.append(o)
bpy.context.view_layer.update()
bb=[o.matrix_world@V(c) for o in keep if o.type in('MESH','CURVE') for c in o.bound_box]
print('BB',[round(min(b[i] for b in bb),2) for i in range(3)],[round(max(b[i] for b in bb),2) for i in range(3)],[(o.name,o.type,o.hide_render) for o in keep][:60])
sky([(0,'5A3BA8'),(.35,'33237E'),(1,'150F42')],.55,cloud=(.03,.02,.10,1))
M=Matrix.Translation((-2.5,0,0))@Euler((-.05,0,.25)).to_matrix().to_4x4(); Mi=M.inverted().to_3x3()
dU=V((.30,-.30,.90)).normalized()
h=hero(M,armL=Mi@V((.55,-.62,.62)),armR=(-.55,-.35,-.75),head=(-.3,.0,-.1),mouth='wow',look=(.04,.05))
hand,_=h['L']
S0=.92; UM=Matrix.Translation(hand)@rotto(dU)@Matrix.Rotation(-.45,4,'Z')@Matrix.Scale(S0,4)@Matrix.Translation((0,0,3.0))
for o in keep:
    if o.parent is None: o.matrix_world=UM@o.matrix_world
gr=mat('moor','4A3A8C',.8); box('g',(300,300,1),gr,0,loc=(0,120,-.5))
pud=mat('puddle','4B3FB0',.05,coat=1); lathe('pud',[(0,.02),(1,.01),(1,0)],pud,40,Matrix.Translation((0,1,0))@Matrix.Diagonal((8,5,1,1)))
hl=mat('hill','5A45BE',.9,emit=.30)
for x,y,r in((-40,95,30),(5,120,36),(48,100,32),(-85,120,40),(95,130,44)): lathe('hill',[(1,-.1)]+[(math.cos(t),.42*math.sin(t)) for t in [i/14*math.pi/2 for i in range(1,14)]]+[(0,.42)],hl,40,Matrix.Translation((x,y,0))@Matrix.Scale(r,4))
def shroom(x,y,s,c):
    lathe('sm',[(.9,0),(.7,2.2),(.8,3.2)],mat('stem','D9CDF2',.6),20,Matrix.Translation((x,y,0))@Matrix.Scale(s,4))
    lathe('sc',[(0,2.9),(2.4,2.9),(2.6,3.2),(2.45,3.8),(2.05,4.4),(1.5,4.88),(.8,5.2),(0,5.3)],mat('cap'+c,c,.75),48,Matrix.Translation((x,y,0))@Matrix.Scale(s,4))
    box('sd',(.8,.2,1.3),mat('swin','FFD86B',.4,emit=3),.1,2,loc=(x,y-.85*s,1.1*s))
for a in((-15,20,1.5,'9A4FE0'),(15,22,1.7,'B44FD8'),(-25,36,2,'6E4FE0'),(26,38,2.1,'9A4FE0'),(5,46,1.6,'6E4FE0')): shroom(*a)
lathe('moon',[(0,-1)]+[(math.sin(t),-math.cos(t)) for t in [i/24*math.pi for i in range(1,24)]]+[(0,1)],mat('moon','A79BE8',.9,emit=.55),48,Matrix.Translation((-50,110,28))@Matrix.Scale(9,4))
dr=mat('rdrop','59B9FF',.03,trans=.5,coat=1,emit=.25)
for i in range(60):
    x=rnd.uniform(-15,15);y=rnd.uniform(-3,18);z=rnd.uniform(0,17)
    if y<7 and abs(x)<7.5: continue
    drop(V((x,y,z)),rnd.uniform(.1,.22),d=(-.15,0,-1),m=dr,stretch=2.8,n=14)
em=mat('ember','FF8A1E',.4,emit=9)
for i in range(0):
    a=rnd.uniform(0,math.tau); r=rnd.uniform(3,6.2); p=hand+dU*rnd.uniform(3,7)+V((r*math.cos(a),r*.6*math.sin(a),0)); box('e',(.1,.1,.1),em,.02,1,loc=p)
light('AREA',(-9,-14,8),(-1,0,5),2300,(1,.86,.8),5,soft=True); light('AREA',(12,9,11),(0,0,8),5200,(.45,.5,1),6,soft=True); light('AREA',(-11,9,12),(0,0,8),5200,(.75,.4,1),6,soft=True)
light('AREA',(0,30,26),(0,34,0),9000,(.6,.5,1),40); light('POINT',hand+dU*2.6,(0,0,0),420,(1,.5,.12),.6)
cam((.6,-19.2,8.6),(.25,0,7.95),36,dof=17,f=1.6)
render(sys.argv[2],*((1920,1080,64) if Q else (640,360,20)),look='AgX - High Contrast',exp=.35)
