"""Example for kit/studio: ChatGPT's original build of the lava umbrella. studio.py übernimmt jetzt das Speichern, die Kameratests und das Rendern."""
import bpy, bmesh, sys, os, random
from math import *
from mathutils import Vector as V, Matrix
from pathlib import Path
random.seed(77)
final='final' in sys.argv
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.name='Glutflügel • Atelier'
sc.render.engine='CYCLES'
sc.cycles.samples=12 if final else 3
sc.cycles.max_bounces=3
sc.cycles.diffuse_bounces=1
sc.cycles.glossy_bounces=2
sc.cycles.use_denoising=True
sc.cycles.sample_clamp_indirect=3.5
sc.cycles.use_light_tree=True
sc.render.resolution_x=sc.render.resolution_y=2400 if final else 800
sc.render.resolution_percentage=100
sc.render.image_settings.file_format='PNG'
sc.render.image_settings.color_mode='RGB'
sc.view_settings.view_transform='Standard'
sc.world=bpy.data.worlds.new('Dämmerung')
sc.world.color=(.115,.133,.195)
def group(name):
    global col
    col=bpy.data.collections.new(name)
    sc.collection.children.link(col)
def place(name,data):
    o=bpy.data.objects.new(name,data)
    col.objects.link(o)
    return o
a=.14
def P(x,h,d=0):
    return V((x*.01,-d*.01,(627-h+sin(a)*d)*.01/cos(a)))
def color(c):
    if not isinstance(c,str):return tuple(c)
    return tuple(((int(c[i:i+2],16)/255+.055)/1.055)**2.4 for i in [0,2,4])
def mul(c,r):return tuple(x*r for x in color(c))
def mix(c,e,t):return tuple(x+(y-x)*t for x,y in zip(color(c),color(e)))
def ramp(seq,t):
    for (x,c),(y,e) in zip(seq,seq[1:]):
        if t<=y:return mix(c,e,max(0,(t-x)/(y-x)))
    return color(seq[-1][1])
def mat(n,c,met=.0,rough=.4,glow=None):
    m=bpy.data.materials.new(n)
    m.use_nodes=True
    m.diffuse_color=(*color(c),1)
    nt=m.node_tree
    b=nt.nodes.get('Principled BSDF')
    b.inputs['Base Color'].default_value=m.diffuse_color
    b.inputs['Metallic'].default_value=met
    b.inputs['Roughness'].default_value=rough
    if glow:
        b.inputs['Emission Strength'].default_value=1
        if glow=='attr':
            k=nt.nodes.new('ShaderNodeAttribute')
            k.attribute_name='Fire'
            k.location=(-330,-260)
            nt.links.new(k.outputs['Color'],b.inputs['Emission Color'])
        else:b.inputs['Emission Color'].default_value=(*glow,1)
        if hasattr(m.cycles,'emission_sampling'):m.cycles.emission_sampling='NONE'
    return m
iron=mat('Obsidian • poliert','312a34',.67,.31)
deep=mat('Obsidian • Schatten','171520',.55,.36)
edge=mat('Brünierter Stahl','504656',.68,.275)
silver=mat('Silbergraue Schneide','847c87',.8,.26)
grip=mat('Drachenleder','291b20',.31,.43)
bronze=mat('Antikgold','c16b25',.72,.29)
gold=mat('Sonnengold','ffb138',.67,.235)
hot=mat('Magmakern','ed4b02',.1,.42,(4,.29,.001))
ember=mat('Lava • Lichtkante','ff9218',.25,.25,(5,1.42,.015))
hide=mat('Drachenhaut • Glutverlauf','480800',.01,.68,'attr')
hide.node_tree.nodes.get('Principled BSDF').inputs['Specular IOR Level'].default_value=.045
horn=mat('Basalt • Magmaadern','201822',.62,.35,'attr')
def mesh(n,vs,fs,m,ids=None,cols=None,bv=0,recalc=True):
    me=bpy.data.meshes.new(n)
    me.from_pydata(vs,[],fs)
    ob=place(n,me)
    for ma in ([m] if not isinstance(m,list) else m):me.materials.append(ma)
    if ids:
        for f,i in zip(me.polygons,ids):f.material_index=i
    if cols:
        attr=me.color_attributes.new(name='Fire',type='FLOAT_COLOR',domain='POINT')
        for d,c in zip(attr.data,cols):d.color=(*c,1)
    if recalc:
        bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free()
    if bv:
        b=ob.modifiers.new('Kantenlicht','BEVEL');b.width=bv*.01;b.segments=2;b.harden_normals=True
        ob.modifiers.new('Flächennormalen','WEIGHTED_NORMAL')
    return ob
def cubic(ctrl,t):
    p,q,r,s=ctrl
    u=1-t
    return p*u**3+q*(3*u*u*t)+r*(3*u*t*t)+s*t**3
def rings(n,rows,m,ids=None,cols=None,bv=0):
    k=len(rows[0]);f=[];ii=[]
    for i in range(len(rows)-1):
        for j in range(k):
            l=i*k+j;r=i*k+(j+1)%k
            f.append((l,r,r+k,l+k))
            ii.append(ids(i,j) if ids else 0)
    f.extend([tuple(reversed(range(k))),tuple(range((len(rows)-1)*k,len(rows)*k))])
    return mesh(n,[v for row in rows for v in row],f,m,ii+[0,0],cols,bv)
def pipe(n,pts,rs,m,N=8,bv=0,ids=None):
    rows=[]
    for i,pt in enumerate(pts):
        tangent=(pts[min(len(pts)-1,i+1)]-pts[max(i-1,0)]).normalized()
        u=tangent.cross(V((0,-1,0))).normalized()
        v=tangent.cross(u)
        rows.append([pt+(u*cos(j*tau/N)+v*sin(j*tau/N))*(rs[i]*.01) for j in range(N)])
    return rings(n,rows,m,ids,bv=bv)
def lathe(n,data,m,N=16,bv=0):
    rows=[[P(0,h)+V((r*cos(t*tau/N)*.01,r*sin(t*tau/N)*.01,0)) for t in range(N)] for h,r,*_ in data]
    return rings(n,rows,m,lambda i,j:data[i][2] if len(data[i])>2 else 0,bv=bv)
group('01   •   Drachenflügel')
# Eight sculpted scallops on either side. Each panel is curved in three dimensions.
ends=[(0,570,503),(177,569,488),(405,655,405),(477,565,223),(557,548,0)]
arches=[(74,446,475),(320,388,414),(435,381,308),(478,409,125)]
def profile(k,t):
    if k==4:return V(ends[4])
    return V(ends[k])*(1-t)**2+V(arches[k])*(2*t*(1-t))+V(ends[k+1])*t*t
def wing(s,back,k,v,t):
    x,h,d=profile(k,v)
    f=(k+v)/4
    b=sin(pi*v)
    z=cubic([226,235+45*(1-f),301+7*(1-f),h],t)
    z-=(b*5+21*f**7)*sin(pi*t)**2
    r=cubic([0,.47,.875,1],t)
    pt=P(s*x*r,z,d*r)
    if back:pt.y=-pt.y
    return pt
glowmap=[(0,'210508'),(.25,'390309'),(.44,'480404'),(.60,'951704'),(.76,'e93301'),(.88,(1.1,.144,.001)),(.97,(1.38,.36,.002)),(1,(1.65,.53,.002))]
for back in (False,True):
 for s in (-1,1):
    for k in range(4):
        vs=[];fs=[];cc=[];M=14;N=14
        for i in range(M+1):
            t=.025+.975*i/M
            for j in range(N+1):
                u=j/N
                vs.append(wing(s,back,k,u,t))
                w=min(u if k%2==0 else 1-u,1)
                shade=(.26+.74*min(1,w*4.4))*(.74+.26*min(1,(1-w)*9))
                shade=shade+(1-shade)*t**10
                cc.append(mul(ramp(glowmap,t),shade*(.96+.07*random.random())))
                if i*j:
                    q=len(vs)-1
                    face=(q-N-2,q-N-1,q,q-1)
                    if (s==1)^back:face=face[::-1]
                    fs.extend([face[:3],(face[2],face[3],face[0])])
        ob=mesh('Flughaut • Bogen %d'%(k+1),vs,fs,hide,cols=cc,recalc=False)
        sol=ob.modifiers.new('Doppelte Membran','SOLIDIFY');sol.thickness=.018
        pts=[wing(s,back,k,j/28,1) for j in range(29)]
        # curved fine piping
        cu=bpy.data.curves.new('Keder','CURVE');cu.dimensions='3D';cu.bevel_depth=.009;cu.bevel_resolution=1
        sp=cu.splines.new('POLY');sp.points.add(len(pts)-1)
        for q,p in zip(sp.points,pts):q.co=(*p,1)
        cu.materials.append(ember);place('Glutkante',cu)
    for k in range(5):
        if k==0 and s<0 or k==4 and back:continue
        major=k%2==0
        data=[(.02,12),(.25,26),(.46,30),(.63,30),(.78,22),(.91,10),(1.005,.65)] if major else [(.03,4),(.16,4),(.28,5),(.38,5),(.49,5),(.57,5),(.65,5),(.72,4),(.8,3.7),(.87,3.3),(.93,2.4),(.97,1.9),(1,.42)]
        rows=[]
        for t,w in data:
            pt=wing(s,back,k,0,t)
            axis=(wing(s,back,k,0,t+.001)-wing(s,back,k,0,t-.001)).normalized()
            side=V((-pt.y,pt.x,0)).normalized()
            up=axis.cross(side).normalized()
            if up.z<0:up=-up
            if not major:pt+=.021*up
            if major and k:pt+=up*.062*sin(pi*t)
            rows.append([pt+(side*u+up*v)*(.01*w) for u,v in [(-1,-.38),(-1,.37),(-.78,.6),(0,.93),(.78,.6),(1,.37),(1,-.38),(0,-.55)]])
        rings('Flügelspange' if major else 'Membranader',rows,[iron,deep,edge,silver] if major else [mat('Weinrot','5c1607',.23,.52,(.13,.008,0))],lambda i,j: [1,2,0,0,2,1,1,1][j] if major else 0,bv=.84 if major else .16)

group('02   •   Helm und Krone')
lathe('Krönung',[(65,1),(130,35,1),(165,19),(180,23,2),(191,42),(207,84),(234,116,1),(258,100)],[iron,deep,edge],8,1.3)
def plate(name,outline,mid,d,depth,ms,r=.79,bevel=1.5,delta=0):
    x,h=mid
    def pos(X,H,D):return P(X,H,D+(H-h)*delta)
    rows=[[pos(x+(xx-x)*u,h+(hh-h)*u,d+z) for xx,hh in outline] for u,z in [(1,-depth*.55),(1,0),(r,depth*.44),(.035,depth)]]
    return rings(name,rows,ms,lambda i,j:0 if i==0 else (1 if i==1 else 2+j%2),bv=bevel)
steel=[deep,edge,iron,edge]
for s in [-1,1]:
    plate('Schläfenpanzer',[(s*x,y) for x,y in [(15,186),(120,145),(160,162),(130,241),(70,274)]],(s*95,206),128,53,steel,delta=.45)
    plate('Wangenklinge',[(s*x,y) for x,y in [(13,244),(73,238),(137,353),(75,338),(12,376)]],(s*64,300),314,54,[deep,iron,deep,iron],delta=.61)
    plate('Flügelschuppe',[(s*x,y) for x,y in [(19,190),(111,159),(74,221),(35,232)]],(s*61,201),176,25,[deep,edge,iron,edge],delta=.6)
plate('Brust • Klinge',[(0,345),(61,418),(0,572),(-61,418)],(0,431),458,44,[deep,iron,iron,deep],delta=.66)
plate('Kehlplatte',[(0,367),(64,419),(0,459),(-64,419)],(0,397),491,42,[iron,edge,iron,edge],delta=.63)
plate('Sternschild',[(0,167),(86,215),(69,284),(91,314),(0,411),(-91,314),(-69,284),(-86,215)],(0,285),314,95,[deep,iron,edge,iron],r=.94,delta=1.16)
def diamond(x,h,w,t):return [(x,h-t),(x+w,h),(x,h+t),(x-w,h)]
plate('Fassung • Schatten',diamond(0,290,59,79),(0,290),423,22,[deep,deep,grip,iron],.86,.8,1.1)
plate('Fassung • Gold',diamond(0,290,51,66),(0,290),447,12,[bronze,gold,bronze,gold],.86,.8,1.05)
gems=[mat('Sonnenstein %02d'%j,'b02801',.3,.28,c) for j,c in enumerate([(2.2,.085,.0001),(3,.22,.0002),(3.6,.7,.004),(2,.47,.001),(2.6,.2,.001),(3,.57,.001)])]
def jewel(n,x,h,d,w,hh,skew,tilt):
    def val(u,v,z):return P(x+w*u+v*skew,h+hh*v,d+z+hh*v*tilt)
    pts=[val(u,v,z) for u,v,z in [(0,-1,0),(1,0,0),(0,1,0),(-1,0,0),(0,-.7,w*.35),(.68,0,w*.35),(0,.7,w*.35),(-.68,0,w*.35),(0,0,w*.8),(0,0,-w*.55)]]
    fs=[];ids=[]
    for j in range(4):
        k=(j+1)%4;fs += [(j,k,k+4,j+4),(j+4,k+4,8),(k,j,9)];ids += [j%2,[2,3,4,5][j],0]
    mesh(n,pts,fs,gems,ids,bv=.15)
jewel('Sonnenherz',0,290,467,44,55,0,1)
group('03   •   Hörner aus Vulkanstein')
def basalt(n,path,radii,cracks,hotlength=.25,segments=10):
    rows=[];cl=[];idx=[];frames=[]
    last=len(path)-1
    for i,pt in enumerate(path):
        axis=(path[min(last,i+1)]-path[max(0,i-1)]).normalized()
        u=axis.cross(V((0,-1,0))).normalized()
        v=axis.cross(u)
        frames.append((u,v))
    for i,pt in enumerate(path):
        rr=radii[i]
        for offset in ([-1,0,1] if i in cracks else [0]):
            row=[]
            for j in range(segments):
                u,v=frames[i];theta=tau*(j+.16*sin(i*1.3))/segments
                rad=(u*cos(theta)+v*sin(theta))
                p=pt+rad*(rr*.01)
                if i in cracks:
                    tangent=(path[i+1]-path[i-1]).normalized()
                    p+=tangent*(.01*rr*(.21*sin(j*3.5+i*1.7)+.036*offset))
                row.append(p)
                b=max(0,(i/last-1+hotlength)/hotlength)
                c=(.018*b+3.8*b**2,.001+1.23*b**3,.002*b**5)
                if i in cracks:
                    c=mix(c,(.65,.074,0),.1) if offset else (3,.25,.001)
                cl.append(c)
            rows.append(row);idx.append((i,offset))
    rings(n,rows,[horn,hot,ember],lambda i,j:1 if idx[i][0]==idx[i+1][0] else 0,cols=cl)
    for i in sorted(cracks):
        if i+1>=last:continue
        j=(3*segments//4+i%2)%segments
        p=rows[idx.index((i,0))][j]
        end=rows[idx.index((i+1,0))][j]
        v=(p-path[i]).normalized()
        pipe('Haarriss',[p,v*.037+p.lerp(end,.53),end],[1.3,1,.28],hot,5)
for s in [-1,1]:
    hp=[(78,199,50,45),(125,195,66,44),(167,189,73,42),(201,170,76,38),(220,137,80,32),(215,106,89,25),(193,74,95,17),(165,50,104,10),(134,32,115,.45)]
    basalt('Lavasichel',[P(s*x,h,d) for x,h,d,r in hp],[r for x,h,d,r in hp],{2,4,5,6},.39,10)
group('04   •   Schaft und Klaue')
lathe('Schaft',[(224,19),(535,23),(572,26),(700,25),(720,24),(748,24),(835,24),(870,25),(933,26),(951,27)],[grip],24,1)
lathe('Leuchtring',[(702,24,0),(711,29,1),(715,32,2),(721,33,1),(732,33,0),(737,32,1),(740,28),(745,24)],[bronze,gold,ember],24,.72)
lathe('Knauf • Gold',[(839,25,0),(847,28,1),(853,35,0),(874,35,1),(881,29,0),(885,25)],[bronze,gold],20,1.3)
lathe('Griffzwinge',[(933,25),(946,30,1),(953,29),(960,26)],[iron,edge],12,1)
hook=[(0,949,0,27),(0,990,0,33),(10,1038,0,36),(38,1074,0,37),(77,1093,0,36),(119,1083,0,34),(150,1059,0,31),(166,1025,0,28),(169,997,0,23),(167,965,0,18),(153,933,0,10),(128,907,0,.4)]
basalt('Krallengriff',[P(x,h,d) for x,h,d,r in hook],[r for x,h,d,r in hook],{3,5,7,8},.33,12)
basalt('Afterkralle',[P(143,1023,9),P(135,995,9),P(131,968,9),P(112,941,9)],[17,14,9,.55],{1},.74,9)
group('05   •   Funkenflug')
gems=[mat('Flugfeuer %d'%i,'fb3300',.1,.38,mul(c,2.9)) for i,c in enumerate([(2,.08,.001),(3,.24,.001),(3,.85,.009),(3,.54,.001),(3,.31,.001),(3,.71,.003)])]
for x,h,w,hh,sk in [(-385,176,7,15,-9),(-317,209,5,9,-7),(-462,285,6,13,-8),(409,233,6,15,12),(353,128,3,6,-5),(-309,107,2.4,3,0),(468,314,2,3,0),(-540,310,1.5,2,1),(317,172,1.6,2,-1)]:
    jewel('Funke',x,h,random.uniform(55,200),w,hh,sk,0)

group('06   •   Fotostudio')
cam=place('Frontansicht',bpy.data.cameras.new('Porträt'))
cam.location=(0,-34*cos(a),34*sin(a));cam.rotation_euler=(pi/2-a,0,0)
sc.camera=cam;cam.data.type='ORTHO';cam.data.ortho_scale=12.54
def light(name,xyz,col,power,size,aim=(0,0,2),height=0):
    data=bpy.data.lights.new(name,'AREA');data.energy=power;data.color=color(col);data.shape='DISK';data.size=size
    if height:data.shape='RECTANGLE';data.size_y=height
    ob=place(name,data);ob.location=xyz;ob.rotation_euler=(V(aim)-V(xyz)).to_track_quat('-Z','Y').to_euler()
light('Schlüssel',(-5,-6,11),'fff1e0',1500,6)
light('Reflektor',(6,-7,7),'ffead9',1200,5)
light('Mondsaum',(-6,5,8),'a1caff',840,4)
light('Spitzlicht',(6,4,9),'c8dfff',740,5)
light('Griff links',(-4,-2,-2),'d5dfff',215,1.3,(0,0,-3),6)
light('Griff rechts',(4,-2,-3),'ffb770',220,1.5,(0,0,-4),4)
light('Füllung',(0,-10,2),'fff1ea',208,7)
def point(x,h,d,power,size):
    data=bpy.data.lights.new('Glut','POINT');data.energy=power;data.color=(1,.12,.008);data.shadow_soft_size=size
    ob=place('Glut',data);ob.location=P(x,h,d)
point(0,290,528,40,.58);point(0,576,66,100,.88);point(0,1065,0,24,.47)
for s in [-1,1]:point(s*188,100,129,15,.53)
# Camera-aligned studio sweep with a graduated blue backdrop and soft elliptical shadow
bg=bpy.data.materials.new('Studio • Mitternacht')
bg.use_nodes=True
nt=bg.node_tree;nt.nodes.clear()
def node(t,x,y):
    n=nt.nodes.new(t);n.location=(x,y);return n
def conn(a,b,k=0):nt.links.new(a.outputs[0],b.inputs[k])
uv=node('ShaderNodeTexCoord',-1240,50)
def falloff(x,y,w,h,level):
    m=node('ShaderNodeVectorMath',-1000,level);m.operation='SUBTRACT';m.inputs[1].default_value=(x,y,0)
    nt.links.new(uv.outputs['Window'],m.inputs[0])
    z=node('ShaderNodeVectorMath',-780,level);z.operation='MULTIPLY';z.inputs[1].default_value=(1/w,1/h,0);conn(m,z)
    q=node('ShaderNodeVectorMath',-560,level);q.operation='DOT_PRODUCT';conn(z,q);conn(z,q,1)
    u=node('ShaderNodeMath',-340,level);u.operation='POWER';u.inputs[0].default_value=.3679;nt.links.new(q.outputs['Value'],u.inputs[1])
    return u
last=None
for i,(x,y,w,h,c,b) in enumerate([(.5,.4,.55,.65,'394964','0b1120'),(.54,.084,.151,.02,'060b19',None),(.56,.092,.055,.006,'060813',None)]):
    f=falloff(x,y,w,h,-i*335)
    m=node('ShaderNodeMixRGB',-60+i*230,-115*i);conn(f,m)
    if last:conn(last,m,1)
    else:m.inputs[1].default_value=(*color(b),1)
    m.inputs[2].default_value=(*color(c),1)
    last=m
em=node('ShaderNodeEmission',610,60);conn(last,em)
out=node('ShaderNodeOutputMaterial',850,60);conn(em,out)
sky=mesh('Fond',[(-40,11,-40),(40,11,-40),(40,11,40),(-40,11,40)],[(0,1,2,3)],bg,recalc=False)
sky.visible_shadow=sky.visible_diffuse=sky.visible_glossy=False
sky.parent=cam;sky.rotation_euler=(pi/2,0,0);sky.location=(0,0,-57)
tree=bpy.data.node_groups.new('Glut • Lichtschein','CompositorNodeTree');sc.compositing_node_group=tree
tree.interface.new_socket(name='Image',in_out='OUTPUT',socket_type='NodeSocketColor')
rl=tree.nodes.new('CompositorNodeRLayers')
rl.location=(-410,0)
gl=tree.nodes.new('CompositorNodeGlare')
gl.inputs['Type'].default_value='Fog Glow'
gl.inputs['Quality'].default_value='High'
gl.inputs['Size'].default_value=.43
gl.inputs['Threshold'].default_value=.75
gl.inputs['Strength'].default_value=.51
tree.links.new(rl.outputs['Image'],gl.inputs['Image'])
out=tree.nodes.new('NodeGroupOutput');out.location=(330,0);tree.links.new(gl.outputs['Image'],out.inputs[0])

sky['studio_only']=True
