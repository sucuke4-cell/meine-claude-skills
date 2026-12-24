import sys; sys.path.insert(0,sys.argv[0].rsplit('/',1)[0]); from kit import *
from mathutils import Euler
Q=sys.argv[1]=='hi'; reset(); rnd=random.Random(5)
sky([(0,'35D0C4'),(.45,'1C86B4'),(1,'123A78')],1.0,axis_lo=-.35,axis_hi=.55)
P=glb('Modelle/Gulpmaw/Gulpmaw.glb'); by={o.name:o for o in P}
for o in P: o.rotation_mode='QUATERNION'
bpy.context.view_layer.update()
def turn(names,piv,axis,a):
    R=Matrix.Translation(piv)@Matrix.Rotation(a,4,axis)@Matrix.Translation(-V(piv))
    for n in names:
        if n in by: by[n].matrix_world=R@by[n].matrix_world
turn(['Jaw'],(0,3,8),'X',.42)
for m in bpy.data.materials:
    if 'Glow' in m.name:
        b=m.node_tree.nodes.get('Principled BSDF'); c={'Eye_Glow':(1,.72,.08,1),'Lantern_Glow':(1,.42,.05,1)}.get(m.name,(1,.6,.15,1))
        for l in list(b.inputs['Emission Color'].links)+list(b.inputs['Base Color'].links): m.node_tree.links.remove(l)
        b.inputs['Emission Color'].default_value=c; b.inputs['Base Color'].default_value=c; b.inputs['Emission Strength'].default_value=2.2 if 'Lan' in m.name else 2.6
B=Matrix.Rotation(-.30,4,'Z')
for o in P: 
    if o.parent is None: o.matrix_world=B@o.matrix_world

mode=sys.argv[3]
# lantern lower and closer to the face
import os
al,be=float(os.environ.get('AL','.2')),float(os.environ.get('BE','-.75'))
Bi=B.inverted()
def tr(names,R):
    for n in names: by[n].matrix_world=B@R@Bi@by[n].matrix_world
pv=V((0,-2,14.0)); R=Matrix.Translation(pv)@Matrix.Rotation(be,4,'Y')@Matrix.Rotation(al,4,'X')@Matrix.Translation(-pv)
tr(['Lure1','Lure2'],R)
ring=V((0,-8.2,20.5)); tr(['Lantern','Lantern_Glow'],Matrix.Translation(R@ring-ring))
print('LAN',B@(R@ring))
if mode=='B':
    starter(Matrix.Translation((-3.4,-15.5,-1.2))@rotto((-.10,.62,.78))@Matrix.Rotation(.2,4,'Z')@Matrix.Scale(1.0,4),R=3.4)
rn=mat('rain','BFE9FF',.2,emit=.6)
for i in range(34):
    x=rnd.uniform(-13,13); y=9; z=rnd.uniform(4,24); cyl('r',(x,y+8,z),(x-.6,y+8,z-2.2),.09,rn,n=6)
light('SUN',(-16,-24,26),(0,0,8),2.6,(1,.95,.9),angle=.12)
light('AREA',(-12,-20,10),(0,-3,9),2300,(.95,.92,1),9); light('AREA',(16,10,17),(0,2,11),6000,(.85,.4,1),8); light('AREA',(-16,10,14),(0,2,11),7000,(.35,.95,1),8)
light('POINT',B@V((-1.2,-9.6,15.5)),(0,0,0),700,(1,.6,.2),1)
if mode=='B': cam((-1.2,-34,8.2),(-.3,0,9.6),50)
else: cam((-1.2,-34,8.4),(.3,0,10.9),float(os.environ.get('LE','59')))
render(sys.argv[2],*((1024,1024,80) if Q else (400,400,24)),look='AgX - High Contrast',exp=.4)
