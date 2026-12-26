"""Effects for films rendered with Blender Cycles in code (bpy, no GPU). Every effect is a function of film time: nothing is simulated
while rendering, so any single picture can be rendered alone and in any order. World: z up, 1 unit = 1 stud.
  fx = {k: Fx(k, k) for k in ('spark', 'trail', 'dust', 'bolt')}          one mesh per kind, rebuilt for every picture
  hits = [Burst(9.45, point, (0, 0, 1), 90, 17, seed=1)]; dust = [Puffs(9.45, point, 5, .8, 1.2, seed=2)]
  per picture t:  F.clear();  b.draw(fx['spark'], t, eye);  p.draw(fx['dust'], t, camera_matrix);  F.push()
Cycles: scene.cycles.transparent_max_bounces = 96, else stacked dust turns into black lumps.
Glow is added afterwards in 2D (post.py). fogged(material) gives every material haze by distance, without a volume."""
import bpy, math, numpy as np
from mathutils import Matrix, Vector as V
S=lambda h:tuple(((c/12.92) if c<=.04045 else ((c+.055)/1.055)**2.4) for c in (int(h[i:i+2],16)/255 for i in(0,2,4)))+(1,)
FOG=S('6b6f8e'); FOGD=190.
def fogged(m):
    """aerial haze inside every material: far things sink into the evening air"""
    nt=m.node_tree; out=next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL' and n.is_active_output)
    if not out.inputs[0].links: return
    src=out.inputs[0].links[0].from_socket
    cam=nt.nodes.new('ShaderNodeCameraData'); ma=nt.nodes.new('ShaderNodeMath'); ma.operation='MULTIPLY'; ma.inputs[1].default_value=-1/FOGD
    ex=nt.nodes.new('ShaderNodeMath'); ex.operation='EXPONENT'; iv=nt.nodes.new('ShaderNodeMath'); iv.operation='SUBTRACT'; iv.inputs[0].default_value=1
    lp=nt.nodes.new('ShaderNodeLightPath'); mu=nt.nodes.new('ShaderNodeMath'); mu.operation='MULTIPLY'
    em=nt.nodes.new('ShaderNodeEmission'); em.inputs[0].default_value=FOG; em.inputs[1].default_value=.55; mx=nt.nodes.new('ShaderNodeMixShader'); L=nt.links.new
    L(cam.outputs['View Distance'],ma.inputs[0]); L(ma.outputs[0],ex.inputs[0]); L(ex.outputs[0],iv.inputs[1]); L(iv.outputs[0],mu.inputs[0]); L(lp.outputs['Is Camera Ray'],mu.inputs[1])
    L(mu.outputs[0],mx.inputs[0]); L(src,mx.inputs[1]); L(em.outputs[0],mx.inputs[2]); L(mx.outputs[0],out.inputs[0])
def fxmat(name,kind):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); L=nt.links.new; o=nt.nodes.new('ShaderNodeOutputMaterial'); mx=nt.nodes.new('ShaderNodeMixShader'); tr=nt.nodes.new('ShaderNodeBsdfTransparent'); em=nt.nodes.new('ShaderNodeEmission'); vc=nt.nodes.new('ShaderNodeVertexColor'); vc.layer_name='Col'
    L(vc.outputs[0],em.inputs[0]); L(tr.outputs[0],mx.inputs[1]); L(em.outputs[0],mx.inputs[2]); L(mx.outputs[0],o.inputs[0])
    if kind=='dust':
        im=bpy.data.images.new('puff',256,256,alpha=True); rs=np.random.RandomState(3); y,x=np.mgrid[-1:1:256j,-1:1:256j]; n=np.zeros((256,256))
        import cv2
        for k,a in((4,1),(8,.6),(16,.35),(32,.2)): n+=a*cv2.resize(rs.rand(k,k).astype('f4'),(256,256),interpolation=cv2.INTER_CUBIC)
        n=(n-n.min())/(n.max()-n.min()); r=np.hypot(x,y); al=np.clip(1-r**1.6-.85*(n-.35),0,1)**1.4*np.clip((1-r)*5,0,1); px=np.ones((256,256,4),'f4'); px[...,3]=al; px[...,:3]=(.80+.45*n)[...,None]; im.pixels.foreach_set(px.ravel()); im.pack()
        tx=nt.nodes.new('ShaderNodeTexImage'); tx.image=im; mu=nt.nodes.new('ShaderNodeMath'); mu.operation='MULTIPLY'; L(tx.outputs[1],mu.inputs[0]); L(vc.outputs[1],mu.inputs[1]); L(mu.outputs[0],mx.inputs[0]); mc=nt.nodes.new('ShaderNodeMix'); mc.data_type='RGBA'; mc.blend_type='MULTIPLY'; mc.inputs[0].default_value=1; L(tx.outputs[0],mc.inputs[6]); L(vc.outputs[0],mc.inputs[7]); L(mc.outputs[2],em.inputs[0]); em.inputs[1].default_value=1.
    else: L(vc.outputs[1],mx.inputs[0]); em.inputs[1].default_value={'spark':5.5,'trail':2.6,'bolt':11}[kind]
    return m
class Fx:
    def __init__(s,name,kind): s.me=bpy.data.meshes.new(name); s.o=bpy.data.objects.new(name,s.me); bpy.context.scene.collection.objects.link(s.o); s.me.materials.append(fxmat(name,kind)); s.o.visible_shadow=False; s.o.visible_diffuse=False; s.clear()
    def clear(s): s.v=[]; s.f=[]; s.c=[]; s.uv=[]
    def quad(s,pts,cols,uv=((0,0),(1,0),(1,1),(0,1))): n=len(s.v); s.v+=[tuple(p) for p in pts]; s.f.append((n,n+1,n+2,n+3)); s.c+=cols; s.uv+=uv
    def line(s,a,b,w0,w1,ca,cb,eye):
        d=(b-a); x=d.cross(eye-a); x=x.normalized() if x.length>1e-6 else V((1,0,0)); s.quad((a-x*w0,a+x*w0,b+x*w1,b-x*w1),[ca,ca,cb,cb])
    def push(s):
        s.me.clear_geometry(); s.me.from_pydata(s.v,[],s.f)
        for a in list(s.me.color_attributes): s.me.color_attributes.remove(a)
        if s.v:
            ca=s.me.color_attributes.new('Col','FLOAT_COLOR','POINT'); ca.data.foreach_set('color',np.array(s.c,'f4').ravel()); u=s.me.uv_layers.new(name='UV'); u.data.foreach_set('uv',np.array(s.uv,'f4').ravel())
        s.me.update(); s.o.hide_render=not s.v
def hx(h,a=1.): c=S(h); return (c[0],c[1],c[2],a)
class Burst:
    """sparks: thrown at full speed, braked by the air, they fall and bounce; white, yellow, orange, dark red"""
    def __init__(s,t,p,d,n,v,seed,cols=('fff6dc','ffcf6a','ff8a2a','b02408'),spread=.7,life=(.22,.75),g=20.):
        r=np.random.RandomState(seed); s.t=t; s.p=V(p); d=V(d).normalized(); s.cols=[S(c) for c in cols]; s.g=g; s.q=[]
        for i in range(n):
            u=V(r.normal(size=3)).normalized(); w=(d*(1-spread)+u*spread).normalized(); s.q.append((w*v*(.25+.95*r.rand()**1.5),life[0]+(life[1]-life[0])*r.rand()**1.4,.006+.013*r.rand()))
    def pos(s,v,a):
        k=(1-math.exp(-3.2*a))/3.2; p=s.p+v*k; p.z-=.5*s.g*a*a
        if p.z<.03: p.z=.03+abs(math.sin((a)*17))*.22*math.exp(-3*a)
        return p
    def draw(s,fx,t,eye):
        a=t-s.t
        if a<0 or a>.9: return
        for v,l,w in s.q:
            if a>=l: continue
            u=a/l*3; i=min(int(u),2); c=[s.cols[i][k]*(1-u+i)+s.cols[i+1][k]*(u-i) for k in range(3)]; al=min(1,(1-a/l)*2.2); w=w*max(1.,(eye-s.p).length/13)
            fx.line(s.pos(v,max(0,a-.018-.03*w/.019)),s.pos(v,a+.008),w*.25,w,(*c,al*.3),(*c,al),eye)
class Puffs:
    def __init__(s,t,p,n,size,life,seed,push=(0,0,0),spread=1.,col='f6d8b8',a=.55,rise=.5):
        r=np.random.RandomState(seed); s.t=t; s.col=S(col); s.q=[]
        for i in range(n):
            b=r.rand()*6.283; q=.3+.7*r.rand(); s.q.append((V(p)+V((math.cos(b)*.25*spread,math.sin(b)*.25*spread,0)),V((math.cos(b)*q*spread*1.7,math.sin(b)*q*spread*1.7,rise*(.4+r.rand())))+V(push)*(.4+.8*r.rand()),size*(.55+.8*r.rand()),life*(.6+.6*r.rand()),r.rand()*6.28,(r.rand()-.5)*1.2,a*(.6+.5*r.rand())))
    def draw(s,fx,t,cam):
        a=t-s.t
        if a<0 or a>s.q[0][3]*2.2+1: return
        x,y=cam.col[0].to_3d(),cam.col[1].to_3d()
        for p,v,sz,l,r0,rv,al in s.q:
            if a>=l: continue
            k=(1-math.exp(-3*a))/3; c=p+v*k; r=sz*(.35+.9*(1-math.exp(-4*a/l))); c.z=max(c.z,r*.42); u=a/l; A=al*min(1,a*18)*(1-u)**1.5; an=r0+rv*a; X=(x*math.cos(an)+y*math.sin(an))*r; Y=(y*math.cos(an)-x*math.sin(an))*r
            fx.quad((c-X-Y,c+X-Y,c+X+Y,c-X+Y),[(*s.col[:3],A)]*4)
