import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from kit3 import *; HERE=os.environ.get('OUT','.')
# own stud tile: one raised square with soft light and dark edge, drawn with numbers
n=128; y,x=np.mgrid[0:n,0:n]/n-.5; q=np.maximum(abs(x),abs(y)); h=np.clip((.31-q)/.035,0,1); gyy,gxx=np.gradient(h); edge=(-gxx*.0+gyy)*4
al=np.clip(abs(edge)*1.2+.0,0,.55); rgb=np.where(edge>0,1.,0.)
def image(nm,a,data):
    im=bpy.data.images.new(nm,n,n,alpha=True,is_data=data); im.pixels.foreach_set(np.ascontiguousarray(a,'f').ravel()); im.pack(); return im
nx,ny=-gxx*5,-gyy*5; l=np.sqrt(nx*nx+ny*ny+1); NI=image('n',np.stack([nx/l*.5+.5,ny/l*.5+.5,1/l*.5+.5,np.ones_like(l)],-1),True); AI=image('a',np.stack([rgb]*3+[al],-1),False)
SM={}
def sm(c,emit=0,rough=.38,studs=True):
    k=(c,emit,rough,studs)
    if k in SM: return SM[k]
    m=bpy.data.materials.new('s'); m.use_nodes=True; N=m.node_tree.nodes; L=m.node_tree.links.new; p=N['Principled BSDF']; p.inputs['Roughness'].default_value=rough
    if studs:
        a=N.new('ShaderNodeTexImage'); a.image=AI; b=N.new('ShaderNodeTexImage'); b.image=NI; mx=N.new('ShaderNodeMixRGB'); mx.inputs[1].default_value=lin(c); L(a.outputs['Alpha'],mx.inputs[0]); L(a.outputs['Color'],mx.inputs[2]); L(mx.outputs[0],p.inputs['Base Color']); nm=N.new('ShaderNodeNormalMap'); nm.inputs[0].default_value=1; L(b.outputs[0],nm.inputs['Color']); L(nm.outputs[0],p.inputs['Normal'])
    else: p.inputs['Base Color'].default_value=lin(c)
    if emit: p.inputs['Emission Color'].default_value=lin(c); p.inputs['Emission Strength'].default_value=emit
    SM[k]=m; return m
def b(x0,x1,y0,y1,z0,z1,c,T=M(),studs=True,emit=0):
    X,Y,Z=(x0+x1)/2,(y0+y1)/2,(z0+z1)/2; a,d,h=(x1-x0)/2,(y1-y0)/2,(z1-z0)/2; v=[(-a,-d,-h),(a,-d,-h),(a,d,-h),(-a,d,-h),(-a,-d,h),(a,-d,h),(a,d,h),(-a,d,h)]
    o=mesh(v,BF,sm(c,emit,studs=studs),T@M.Translation((X,Y,Z))); u=o.data.uv_layers.new(); dims=[(2*d,2*a),(2*a,2*d),(2*a,2*h),(2*d,2*h),(2*a,2*h),(2*d,2*h)]
    uv=[]
    for i,(w,g) in enumerate(dims): uv+=[(0,0),(w,0),(w,g),(0,g)] if i else [(0,0),(w,0),(w,g),(0,g)]
    u.data.foreach_set('uv',np.array(uv,'f').ravel()); return o
G,G2,G3,BL,YL='#4fd04a','#38b23c','#c9f29a','#3aa8ff','#ffcf33'
def frog(T,hop=0,blink=0):
    B=lambda *a,**k: b(*a,T=T,**k)
    B(-3,3,-2,4,1,5,G); B(-2,2,-2.12,-2,1,4,G3)
    B(-4,4,-4,2,5,10,G); B(-3,3,-4.14,-4,5,6.6,G3); B(-2.6,2.6,-4.2,-4.1,6.6,6.85,'#1f5a2a',studs=False)          # head, light chin, smile
    for s in(-1,1):
        z=lambda a,c:(min(s*a,s*c),max(s*a,s*c))
        B(*z(2.6,2.85),-4.2,-4.1,6.6,7.25,'#1f5a2a',studs=False); B(*z(1.4,4.4),-3.4,-.4,10,12.6,G); B(*z(1.7,4.1),-3.56,-3.4,10.2,12.4,'#ffffff',studs=False); B(*z(1.95,3.3),-3.68,-3.56,10.4,12.1,'#14161d',studs=False); B(*z(2.05,2.6),-3.76,-3.68,11.3,11.9,'#ffffff',studs=False,emit=.6); B(*z(2.9,3.15),-3.76,-3.68,10.6,10.9,'#ffffff',studs=False,emit=.6)
        B(*z(2.7,3.7),-4.12,-4,7.2,7.9,'#ff8fae',studs=False); B(*z(3,5),-.6,4,.8,3.6,G2); B(*z(3.2,5.6),-2.6,2.2,0,.9,G2)                    # cheeks, thighs, feet
        for i in range(3): B(*z(3.3+i*.8,3.8+i*.8),-3.2,-2.6,0,.7,YL,studs=False)
    B(-3.1,-1.9,-3.2,-2,1.6,4.4,G2); B(-3.2,-1.8,-3.5,-2,.6,1.6,YL)
    for x0,y0 in((-2.4,-1),(.8,1),(-1,2.6)): B(x0,x0+1.4,y0-.6,y0+.6,9.96,10.12,G2)
    B(-1.4,.2,4,4.12,2.4,4,G2); B(.8,1.8,4,4.12,1.6,2.6,G2)
    U=T@M.Translation((4.4,-2.6,0))@M.Rotation(math.radians(9),4,'Y')@M.Rotation(math.radians(-13),4,'X'); Q=lambda *a,**k:b(*a,T=U,**k)
    b(3,4.6,-3.4,-1.8,3.2,4.6,G2,T=T); Q(-.3,.3,-.3,.3,1.4,21,'#8a5230'); Q(-.3,1.3,-.3,.3,.9,1.4,'#8a5230'); Q(-.4,.4,-.4,.4,22.9,23.8,YL)            # arm and brolly
    P=[(9,19.0),(8,20),(6,21),(3,22)]
    for i,(w,z0) in enumerate(P):
        for ix in range(4):
            for iy in range(4):
                x0=-w+ix*w/2; y0=-w+iy*w/2
                if ix in(0,3) and iy in(0,3) and i<2: cut=2 if i==0 else 1.5; cc=(x0+(cut if ix==0 else 0),x0+w/2-(cut if ix==3 else 0),y0+(cut if iy==0 else 0),y0+w/2-(cut if iy==3 else 0))
                else: cc=(x0,x0+w/2,y0,y0+w/2)
                Q(*cc,z0,z0+1,BL if (ix//1+iy)%2 else '#ffffff')
    for x0,y0,l in((-9,-7,1.2),(-9,3,1.2),(8,-7,1.2),(8,3,1.2),(-5,-9,1.2),(3,-9,1.2),(-5,8,1.2),(3,8,1.2)): Q(x0,x0+1,y0,y0+1,19-l,19,BL)
frog(M.Translation((0,0,2)))
W='#2f9df4'; b(-12,12,-10,10,-2,0,W); b(-12.5,12.5,-10.5,10.5,-5,-2,'#8a5230'); b(-12,12,-10,10,-3,-2,'#c9a066'); 
b(-6,6,-5,6,0,1,'#2fa84a'); b(-5,5,-6,7,0,1,'#2fa84a'); b(-5.5,5.5,-5.5,6.5,1,2,'#5cc85a'); b(6,8,5,7,0,1,'#2fa84a'); b(-10,-7,6,9,0,1,'#2fa84a'); b(-9.2,-7.8,6.8,8.2,1,2,'#ff8fc4'); b(-8.9,-8.1,7.1,7.9,2,2.7,YL)
for x0,y0,h_ in((10,8,8),(11,6.6,6),(9,9,5)): b(x0,x0+.7,y0,y0+.7,0,h_,'#2fa84a'); b(x0-.2,x0+.9,y0-.2,y0+.9,h_,h_+2,'#8a5230')
R=random.Random(3)
for i in range(46):
    x_,y_,z_=R.uniform(-13,13),R.uniform(-11,11),R.uniform(3,30)
    if z_<25 and (x_-4)**2+(y_-0)**2<130: continue
    b(x_-.14,x_+.14,y_-.14,y_+.14,z_,z_+1.1,'#8fdcff',studs=False,emit=.6)
for x_,y_,q in((-8.5,-7,1.1),(1.5,-8.4,.9),(8.5,-3,1.2),(-9,1,.8),(9.4,3.5,.8)):
    for u0,u1,v0,v1 in((-q,q,-q,-q+.18),(-q,q,q-.18,q),(-q,-q+.18,-q,q),(q-.18,q,-q,q)): b(x_+u0,x_+u1,y_+v0,y_+v1,0,.1,'#d6f2ff',studs=False)
    b(x_-.14,x_+.14,y_-.14,y_+.14,0,.9,'#8fdcff',studs=False,emit=.6)
w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=lin('#8fd0f5'); w.node_tree.nodes['Background'].inputs[1].default_value=.8
s=lamp((0,0,30),'#fff0d6',3.0,.03,'SUN'); s.rotation_euler=V((.35,.95,-.8)).to_track_quat('-Z','Y').to_euler()
v,pz,smp=sys.argv[-3],int(sys.argv[-2]),int(sys.argv[-1]); a=math.radians(float(v)); d=74; cam((d*math.sin(a),-d*math.cos(a),19),(1.5,0,11.2),58); render(f'{HERE}/f_{v}.exr',pz,pz,smp)
