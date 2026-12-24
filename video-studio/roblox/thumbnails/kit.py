import bpy,math,random,sys
from mathutils import Vector as V, Matrix, Quaternion
VA='/home/user/ai-roblox-games/'
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
_m={}
def mat(name,col,rough=.55,emit=0,metal=0,coat=0,trans=0,alpha=1,ior=1.33):
    if name in _m:
        try: _m[name].name; return _m[name]
        except ReferenceError: pass
    m=bpy.data.materials.new(name); m.use_nodes=True
    b=m.node_tree.nodes.get('Principled BSDF')
    c=[((x/255)/12.92 if x/255<=.04045 else ((x/255+.055)/1.055)**2.4) for x in bytes.fromhex(col)]+[1]
    b.inputs['Base Color'].default_value=c; b.inputs['Roughness'].default_value=rough
    b.inputs['Metallic'].default_value=metal; b.inputs['Coat Weight'].default_value=coat
    b.inputs['Transmission Weight'].default_value=trans; b.inputs['IOR'].default_value=ior; b.inputs['Alpha'].default_value=alpha
    if emit: b.inputs['Emission Color'].default_value=c; b.inputs['Emission Strength'].default_value=emit
    _m[name]=m; return m
def link(o): bpy.context.scene.collection.objects.link(o); return o
def mesh(name,vs,fs,m,smooth=True):
    d=bpy.data.meshes.new(name); d.from_pydata([tuple(v) for v in vs],[],fs); d.update()
    if smooth: d.polygons.foreach_set('use_smooth',[True]*len(d.polygons))
    d.materials.append(m); return link(bpy.data.objects.new(name,d))
def box(name,size,m,bev=.12,seg=4,loc=(0,0,0),M=None):
    x,y,z=[s/2 for s in size]
    vs=[(a*x,b*y,c*z) for a in(-1,1) for b in(-1,1) for c in(-1,1)]
    fs=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]
    o=mesh(name,vs,fs,m)
    if bev: 
        b=o.modifiers.new('b','BEVEL'); b.width=min(bev,.49*min(size)); b.segments=seg; b.limit_method='NONE'
        w=o.modifiers.new('w','WEIGHTED_NORMAL'); w.keep_sharp=False
    o.matrix_world=(M or Matrix())@Matrix.Translation(loc); return o
def lathe(name,prof,m,n=32,M=None,rfun=None):
    vs=[];fs=[]
    for r,z in prof:
        for i in range(n):
            a=i/n*math.tau; rr=r*(rfun(a) if rfun else 1); vs.append((rr*math.cos(a),rr*math.sin(a),z))
    for j in range(len(prof)-1):
        for i in range(n): k=(i+1)%n; fs.append((j*n+i,j*n+k,(j+1)*n+k,(j+1)*n+i))
    o=mesh(name,vs,fs,m)
    if M: o.matrix_world=M
    return o
def cyl(name,p,q,r,m,r2=None,n=16):
    p,q=V(p),V(q); d=q-p; r2=r if r2 is None else r2
    M=Matrix.Translation(p)@d.to_track_quat('Z','Y').to_matrix().to_4x4()
    L=d.length; e=min(r*.3,.05)
    return lathe(name,[(0,0),(r-e,0),(r,e),(r2,L-e),(max(r2-e,0),L),(0,L)],m,n,M)
def disc(name,pts,m,M,th=.03):
    n=len(pts); vs=[(x,0,z) for x,z in pts]+[(x,-th,z) for x,z in pts]
    fs=[tuple(range(n,2*n)),tuple(range(n))[::-1]]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
    o=mesh(name,vs,fs,m,False); o.matrix_world=M; return o
def ell(cx,cz,a,b,n=28,t0=0,t1=math.tau): return [(cx+a*math.cos(t0+(t1-t0)*i/n),cz+b*math.sin(t0+(t1-t0)*i/n)) for i in range(n)]
def rotto(d,up='Z'): return V(d).normalized().to_track_quat('Z','Y').to_matrix().to_4x4()

def hero(M,armL,armR,legL=(0,0,-1),legR=(0,0,-1),head=(0,0,0),mouth='grin',look=(0,0),scale_head=1.0):
    """faces -Y, feet z=0. arm/leg directions in body space. returns hand world positions"""
    skin=mat('skin','F2B98C',.5); jac=mat('jacket','12B5A6',.5,coat=.2); jd=mat('jacketd','0B8A85',.5); wh=mat('white','F7F5EF',.5)
    pant=mat('pant','2B3566',.6); boot=mat('boot','FFC21F',.3,coat=.5); sole=mat('sole','C98A10',.5); hair=mat('hair','6A3A1E',.5); blk=mat('ink','17131C',.25,coat=.5)
    hip=2.0
    T=lambda x,y,z:M@Matrix.Translation((x,y,z))
    box('torso',(2,1.02,2),jac,.16,loc=(0,0,hip+1),M=M)
    box('stripe',(2.03,1.05,.26),wh,.05,loc=(0,0,hip+1.02),M=M)
    box('hem',(2.05,1.07,.24),jd,.08,loc=(0,0,hip+.14),M=M)
    box('zip',(.07,.06,1.8),wh,.02,loc=(0,-.52,hip+1),M=M)
    box('hood',(1.75,.7,.6),jd,.25,loc=(0,.42,hip+1.95),M=M)
    box('collar',(1.5,1.0,.3),jd,.12,loc=(0,-.05,hip+2.02),M=M)
    out=[]
    for s,d,nm in((1,armL,'L'),(-1,armR,'R')):
        sh=V((s*1.47,0,hip+1.62)); d=V(d).normalized()
        # limb local: -Z along d
        q=V((0,0,-1)).rotation_difference(d).to_matrix().to_4x4()
        A=M@Matrix.Translation(sh)@q
        box('arm'+nm,(.94,.94,1.75),jac,.2,loc=(0,0,-.5),M=A)
        box('cuff'+nm,(1.02,1.02,.26),jd,.09,loc=(0,0,-1.3),M=A)
        box('hand'+nm,(.8,.8,.55),skin,.2,loc=(0,0,-1.58),M=A)
        out.append((A@V((0,0,-1.62)),(A.to_3x3()@V((0,0,-1))).normalized()))
    for s,d,nm in((1,legL,'L'),(-1,legR,'R')):
        q=V((0,0,-1)).rotation_difference(V(d).normalized()).to_matrix().to_4x4()
        A=M@Matrix.Translation((s*.5,0,hip+.05))@q
        box('leg'+nm,(.96,.98,1.5),pant,.14,loc=(0,0,-.65),M=A)
        box('boot'+nm,(1.04,1.1,.95),boot,.16,loc=(0,-.03,-1.5),M=A)
        box('toe'+nm,(1.04,.55,.5),boot,.2,loc=(0,-.62,-1.74),M=A)
        box('sole'+nm,(1.1,1.62,.16),sole,.05,loc=(0,-.3,-1.99),M=A)
        box('rim'+nm,(1.1,1.14,.16),wh,.05,loc=(0,-.03,-1.03),M=A)
    from mathutils import Euler
    H=M@Matrix.Translation((0,0,hip+2.0))@Euler(head).to_matrix().to_4x4()@Matrix.Scale(scale_head,4)
    hw=1.72; hh=1.55; hd=1.5
    box('head',(hw,hd,hh),skin,.42,8,loc=(0,0,hh/2+.05),M=H)
    F=H@Matrix.Translation((0,-hd/2-.005,hh/2+.02))
    for s in(1,-1):
        disc('eye',ell(s*.37,.1,.15,.25),blk,F); 
        disc('gl',ell(s*.37+.05+look[0],.2+look[1],.055,.08),wh,F@Matrix.Translation((0,-.012,0)))
        disc('gl2',ell(s*.37-.05,.0,.03,.04),wh,F@Matrix.Translation((0,-.012,0)))
        by=.47 if mouth!='brave' else .40; tilt=.05 if mouth!='brave' else -.11
        disc('brow',[(s*.2,by-.0+(-.0 if mouth!='brave' else -.06)),(s*.55,by+(-.05 if mouth!='brave' else .07)),(s*.55,by+.08+(-.05 if mouth!='brave' else .07)),(s*.2,by+.09+(0 if mouth!='brave' else -.06))][::s],hair,F)
        disc('blush',ell(s*.6,-.2,.1,.06),mat('blush','F08A78',.6),F@Matrix.Translation((0,.012,0)))
    red=mat('mouth','7A1526',.5); ton=mat('tongue','F0647A',.5)
    if mouth=='grin':
        disc('mouth',ell(0,-.18,.3,.36,28,math.pi,math.tau),red,F); disc('teeth',[(-.27,-.185),(-.24,-.27),(.24,-.27),(.27,-.185)],wh,F@Matrix.Translation((0,-.012,0)))
        disc('tong',ell(0,-.47,.14,.055),ton,F@Matrix.Translation((0,-.012,0)))
    elif mouth=='wow':
        disc('mouth',ell(0,-.36,.17,.22),red,F); disc('tong',ell(0,-.5,.1,.06),ton,F@Matrix.Translation((0,-.012,0)))
    else: disc('mouth',ell(0,-.3,.2,.04),red,F)
    # hair
    box('hcap',(hw+.16,hd+.02,.62),hair,.3,6,loc=(0,.1,hh-.08),M=H)
    box('hback',(hw+.14,.5,1.2),hair,.24,6,loc=(0,hd/2-.12,hh/2+.25),M=H)
    for s in(1,-1): box('hside',(.2,.8,.75),hair,.09,4,loc=(s*(hw/2+.02),.2,hh-.45),M=H)
    rnd=random.Random(4)
    for x,l,a in((-.62,.55,.35),(-.25,.62,.2),(.15,.6,-.15),(.55,.5,-.4)):
        E1=H@Matrix.Translation((x,-hd/2+.06,hh-.02))@Euler((.12,a,0)).to_matrix().to_4x4()
        lathe('fr',[(0,.2),(.2,.14),(.27,0),(.2,-l*.55),(0,-l)],hair,10,E1@Matrix.Diagonal((1,.5,1,1)))
    for i in range(9):
        a=i/9*math.tau; E1=H@Matrix.Translation((.5*math.cos(a),.12+.42*math.sin(a),hh+.12))@Euler((-.75*math.sin(a),.75*math.cos(a),0)).to_matrix().to_4x4()
        lathe('sp',[(0,-.15),(.3,-.05),(.26,.12),(0,.55+.12*rnd.random())],hair,10,E1)
    lathe('sp',[(0,-.15),(.35,-.05),(.28,.15),(0,.6)],hair,10,H@Matrix.Translation((0,.1,hh+.15)))
    return dict(L=out[0],R=out[1],H=H)

def starter(M,R=3.1,op=1.0):
    """origin at the grip, stick along +Z, canopy at z~5"""
    red=mat('ured','EE2B2F',.35,coat=.4); wh=mat('uwhite','FFF8EC',.35,coat=.4); st=mat('ustick','C9CED8',.25,metal=.9); hd=mat('uhandle','FFB31A',.3,coat=.5)
    n=8; seg=10; rings=14; H=1.55
    for p in range(n):
        vs=[];fs=[]
        for j in range(rings+1):
            t=j/rings; r=R*math.sin(t*1.42)/math.sin(1.42); z=H*(math.cos(t*1.42)-math.cos(1.42))/(1-math.cos(1.42))
            for i in range(seg+1):
                u=i/seg; a=(p+u)/n*math.tau; sag=4*u*(1-u)
                rr=r*(1-.075*sag*t); vs.append((rr*math.cos(a),rr*math.sin(a),4.2+z+.22*sag*t*t))
        for j in range(rings):
            for i in range(seg): k=j*(seg+1)+i; fs.append((k,k+1,k+seg+2,k+seg+1))
        o=mesh('can',vs,fs,red if p%2 else wh); s=o.modifiers.new('s','SOLIDIFY'); s.thickness=.07; o.matrix_world=M
        a=p/n*math.tau
        cyl('rib',M@V((0,0,3.3)),M@V((R*.6*math.cos(a),R*.6*math.sin(a),4.2+H*.62)),.035,st)
        lathe('bead',[(0,-.13),(.1,-.06),(.12,.02),(0,.13)],hd,10,M@Matrix.Translation((R*math.cos(a),R*math.sin(a),4.2)))
    cyl('stick',M@V((0,0,-.6)),M@V((0,0,5.75)),.08,st); lathe('tip',[(0,5.7),(.2,5.75),(.13,5.95),(0,6.3)],hd,16,M)
    cyl('grip',M@V((0,0,-.9)),M@V((0,0,.75)),.17,hd)
    pts=[V((.45-.45*math.cos(a),0,-.9-.45*math.sin(a))) for a in [i/10*math.pi for i in range(11)]]
    for a,b in zip(pts,pts[1:]): cyl('hook',M@a,M@b,.17,hd)
def drop(p,r,d=(0,0,-1),m=None,stretch=1.7,n=48):
    m=m or mat('water','8FDCFF',.02,trans=1,ior=1.33)
    M=Matrix.Translation(p)@rotto(-V(d))@Matrix.Scale(r,4)
    pr=[]
    for i in range(33):
        t=i/32*math.pi; z=-math.cos(t); rr=math.sin(t)*(math.sin(t/2+math.pi/2)**.0)
        if z>0: k=z; zz=k*stretch; rr=math.sin(t)*(1-.45*k**1.2) 
        else: zz=z
        pr.append((max(rr,0),zz))
    return lathe('drop',pr,m,n,M)
def glb(path,names=None):
    a=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=VA+path); n=[o for o in bpy.data.objects if o not in a]
    if names:
        for o in list(n):
            if o.name not in names: bpy.data.objects.remove(o); 
        n=[o for o in bpy.data.objects if o not in a]
    return n
def light(kind,loc,target,power,col=(1,1,1),size=4,angle=.1,soft=False):
    d=bpy.data.lights.new('L',kind); d.energy=power; d.color=col
    if kind=='AREA': d.size=size
    elif kind=='SUN': d.angle=angle
    else: d.shadow_soft_size=size
    o=link(bpy.data.objects.new('L',d)); o.location=loc; o.visible_glossy=(kind!='AREA' or soft); o.visible_transmission=False
    o.rotation_euler=(V(target)-V(loc)).to_track_quat('-Z','Y').to_euler(); return o
def cam(loc,target,lens,roll=0,dof=None,f=4):
    c=bpy.data.cameras.new('C'); c.lens=lens; o=link(bpy.data.objects.new('C',c)); o.location=loc
    q=(V(target)-V(loc)).to_track_quat('-Z','Y')@Quaternion((0,0,1),roll); o.rotation_mode='QUATERNION'; o.rotation_quaternion=q
    if dof: c.dof.use_dof=True; c.dof.focus_distance=dof; c.dof.aperture_fstop=f
    c.clip_end=2000; bpy.context.scene.camera=o; return o
def sky(stops,strength=1,cloud=None,axis_lo=-.1,axis_hi=.7):
    w=bpy.data.worlds.new('W'); bpy.context.scene.world=w; w.use_nodes=True; nt=w.node_tree; N=nt.nodes; L=nt.links
    tc=N.new('ShaderNodeTexCoord'); sx=N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Generated'],sx.inputs[0])
    mr=N.new('ShaderNodeMapRange'); mr.inputs[1].default_value=axis_lo; mr.inputs[2].default_value=axis_hi; L.new(sx.outputs[2],mr.inputs[0])
    cr=N.new('ShaderNodeValToRGB'); L.new(mr.outputs[0],cr.inputs[0]); e=cr.color_ramp.elements
    while len(e)<len(stops): e.new(.5)
    for el,(p,c) in zip(e,stops): el.position=p; el.color=tuple(((x/255)/12.92 if x/255<=.04045 else ((x/255+.055)/1.055)**2.4) for x in bytes.fromhex(c))+(1,)
    last=cr.outputs[0]
    if cloud:
        no=N.new('ShaderNodeTexNoise'); mp=N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1.6,1.6,4); L.new(tc.outputs['Generated'],mp.inputs[0]); L.new(mp.outputs[0],no.inputs[0])
        no.inputs['Scale'].default_value=2; no.inputs['Detail'].default_value=3
        c2=N.new('ShaderNodeValToRGB'); c2.color_ramp.elements[0].position=.48; c2.color_ramp.elements[1].position=.62; L.new(no.outputs[0],c2.inputs[0])
        mx=N.new('ShaderNodeMix'); mx.data_type='RGBA'; L.new(c2.outputs[0],mx.inputs[0]); L.new(last,mx.inputs[6]); mx.inputs[7].default_value=cloud; last=mx.outputs[2]
    bg=N['Background']; L.new(last,bg.inputs[0]); bg.inputs[1].default_value=strength
def render(out,w=640,h=360,spp=24,look='AgX - Medium High Contrast',exp=0,bloom=.0):
    s=bpy.context.scene; s.render.engine='CYCLES'; s.cycles.device='CPU'; s.cycles.samples=spp; s.cycles.use_denoising=True; s.cycles.use_adaptive_sampling=True
    s.cycles.max_bounces=8; s.cycles.transmission_bounces=8; s.cycles.caustics_refractive=False; s.cycles.caustics_reflective=False; s.cycles.sample_clamp_indirect=6
    s.render.use_compositing=False; s.render.use_sequencer=False; s.render.resolution_x=w; s.render.resolution_y=h; s.render.film_transparent=False
    s.view_settings.view_transform='AgX' if 'AgX' in look else 'Standard'
    try: s.view_settings.look=look
    except Exception as e: print(e)
    s.view_settings.exposure=exp; s.render.filepath=out; s.render.image_settings.file_format='PNG'; bpy.ops.render.render(write_still=True)
