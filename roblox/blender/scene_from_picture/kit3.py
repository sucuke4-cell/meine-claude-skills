import bpy, math, random, sys, numpy as np
from mathutils import Vector as V, Matrix as M, noise
bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene; C=S.collection
def lin(h): return tuple((x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4) for x in [int(h[i:i+2],16)/255 for i in (1,3,5)])+(1,)
MC={}
def mat(c, rough=.6, emit=0, metal=0, c2=None, scale=1, bump=0, kind='noise', stretch=(1,1,1), alpha=1, detail=6, lo=.35, hi=.65, spec=.5, bscale=None):
    k=(c,rough,emit,metal,c2,scale,bump,kind,stretch,alpha,detail,lo,hi,spec,bscale)
    if k in MC: return MC[k]
    m=bpy.data.materials.new('m%d'%len(MC)); m.use_nodes=True; n=m.node_tree.nodes; L=m.node_tree.links.new; p=n.get('Principled BSDF'); I=p.inputs
    I['Base Color'].default_value=lin(c); I['Roughness'].default_value=rough; I['Metallic'].default_value=metal; I['Specular IOR Level'].default_value=spec; I['Alpha'].default_value=alpha
    if emit: I['Emission Color'].default_value=lin(c); I['Emission Strength'].default_value=emit
    if c2 or bump:
        g=n.new('ShaderNodeNewGeometry'); mp=n.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=stretch; L(g.outputs['Position'],mp.inputs[0])
        def tex(sc):
            if kind=='vor': t=n.new('ShaderNodeTexVoronoi'); t.inputs['Scale'].default_value=sc; o=t.outputs['Color']; h=t.outputs['Distance']
            else: t=n.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=sc; t.inputs['Detail'].default_value=detail; o=h=t.outputs[0]
            L(mp.outputs[0],t.inputs['Vector']); return o,h
        o,h=tex(scale)
        if c2:
            r=n.new('ShaderNodeValToRGB'); e=r.color_ramp.elements; e[0].position=lo; e[1].position=hi; e[0].color=lin(c); e[1].color=lin(c2); L(o,r.inputs[0]); L(r.outputs[0],I['Base Color'])
            if emit: L(r.outputs[0],I['Emission Color'])
        if bump:
            if bscale: o,h=tex(bscale)
            b=n.new('ShaderNodeBump'); b.inputs['Strength'].default_value=min(1,bump); b.inputs['Distance'].default_value=bump*.4; L(h,b.inputs['Height']); L(b.outputs[0],I['Normal'])
    MC[k]=m; return m
def mesh(v,f,m,mx=M(),smooth=False,bev=0,name='o'):
    d=bpy.data.meshes.new(name); d.from_pydata([tuple(q) for q in v],[],f); d.materials.append(m); o=bpy.data.objects.new(name,d); C.objects.link(o); o.matrix_world=mx
    if smooth: d.polygons.foreach_set('use_smooth',[True]*len(d.polygons))
    if bev: b=o.modifiers.new('b','BEVEL'); b.width=bev; b.segments=2
    return o
BF=[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
def box(c,s,m,rz=0,rx=0,ry=0,bev=.03,top=1):
    a,b,h=[q/2 for q in s]; v=[(-a,-b,-h),(a,-b,-h),(a,b,-h),(-a,b,-h)]+[(x*top,y*top,h) for x,y in((-a,-b),(a,-b),(a,b),(-a,b))]
    return mesh(v,BF,m,M.Translation(c)@M.Rotation(math.radians(rz),4,'Z')@M.Rotation(math.radians(rx),4,'X')@M.Rotation(math.radians(ry),4,'Y'),bev=min(bev,min(s)*.2))
def stick(a,b,r,m,r2=None,n=8,smooth=True):
    a,b=V(a),V(b); d=b-a; q=d.to_track_quat('Z','Y').to_matrix().to_4x4(); r2=r if r2 is None else r2; L=d.length
    v=[(math.cos(6.2832*i/n)*r,math.sin(6.2832*i/n)*r,0) for i in range(n)]+[(math.cos(6.2832*i/n)*r2,math.sin(6.2832*i/n)*r2,L) for i in range(n)]
    return mesh(v,[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]+[tuple(range(n-1,-1,-1)),tuple(range(n,2*n))],m,M.Translation(a)@q,smooth and n>8)
def lathe(c,prof,m,n=48,smooth=True):
    v=[(math.cos(6.2832*i/n)*r,math.sin(6.2832*i/n)*r,z) for r,z in prof for i in range(n)]
    return mesh(v,[(k*n+i,k*n+(i+1)%n,(k+1)*n+(i+1)%n,(k+1)*n+i) for k in range(len(prof)-1) for i in range(n)],m,M.Translation(c),smooth)
def blob(c,s,m,sd=0,amp=.18,sub=4,smooth=True,sc=1.1):
    import bmesh; b=bmesh.new(); bmesh.ops.create_icosphere(b,subdivisions=sub,radius=1); v=[]
    for q in b.verts: p=q.co*(1+amp*noise.noise(q.co*sc*1.5+V((sd*7.1,0,0)))+amp*.35*noise.noise(q.co*5+V((sd,3,0)))); v.append((p.x*s[0],p.y*s[1],p.z*s[2]))
    f=[[x.index for x in q.verts] for q in b.faces]; b.free(); return mesh(v,f,m,M.Translation(c),smooth)
def lamp(p,c,e,r=.3,kind='POINT',spec=1): l=bpy.data.lights.new('l',kind); l.color=lin(c)[:3]; l.energy=e; l.specular_factor=spec; o=bpy.data.objects.new('l',l); C.objects.link(o); o.location=p; (setattr(l,'shadow_soft_size',r) if kind!='SUN' else setattr(l,'angle',r)); return o
def cam(pos,to=None,lens=35,rotx=None):
    d=bpy.data.cameras.new('c'); o=bpy.data.objects.new('c',d); C.objects.link(o); S.camera=o; d.sensor_fit='HORIZONTAL'; d.lens=lens; d.clip_end=3000; o.location=pos
    o.rotation_euler=(rotx,0,0) if to is None else (V(to)-V(pos)).to_track_quat('-Z','Y').to_euler(); return o
def render(path,w,h,sm):
    r=S.render; r.engine='CYCLES'; r.resolution_x,r.resolution_y=w,h; c=S.cycles; c.samples=sm; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.max_bounces=5; c.sample_clamp_indirect=4; r.image_settings.file_format='OPEN_EXR'; r.image_settings.color_mode='RGB'; r.use_persistent_data=True
    S.view_settings.view_transform='Standard'; r.filepath=path; bpy.ops.render.render(write_still=True)
