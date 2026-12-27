"""bpy: clips pickle -> .blend with an editable armature (one bone per part, rigid boxes), one Action per clip. usage: python build_blend.py clips.pkl out.blend [kind]"""
import bpy,sys,pickle,numpy as np; from mathutils import Matrix
sys.path.insert(0,'.')
try: import numba
except ImportError:
    import types; nb=types.ModuleType('numba'); nb.njit=lambda *a,**k:(a[0] if a and callable(a[0]) else (lambda f:f)); sys.modules['numba']=nb
from rig import Rig
import importlib
CONV=np.array([[1,0,0],[0,0,-1],[0,1,0]],float)   # roblox (x,y,z) -> blender (x,-z,y)
def m4(R,t): M=np.eye(4); M[:3,:3]=R; M[:3,3]=t; return M
C=np.array([[[1,1,1],[1,1,-1],[1,-1,-1],[1,-1,1]],[[-1,1,-1],[-1,1,1],[-1,-1,1],[-1,-1,-1]],[[-1,1,1],[-1,1,-1],[1,1,-1],[1,1,1]],[[1,-1,1],[1,-1,-1],[-1,-1,-1],[-1,-1,1]],[[-1,1,1],[1,1,1],[1,-1,1],[-1,-1,1]],[[1,1,-1],[-1,1,-1],[-1,-1,-1],[1,-1,-1]]],float)*.5
def build(kind,clips,x0=0.,name=None,plain=None):      # name: second figure of the same rig type; plain: one colour instead of the lettered atlas
    nm=name or kind
    r=Rig(kind); W,T=r.fk((0,0,0),np.repeat(np.eye(3)[None],r.n,0)); T=T.copy(); T[:,1]-=(T[:,1]-r.size[:,1]/2).min()
    arm=bpy.data.armatures.new(nm+'_Rig'); ob=bpy.data.objects.new(nm+'_Rig',arm); bpy.context.scene.collection.objects.link(ob); bpy.context.view_layer.objects.active=ob; ob.select_set(True); bpy.ops.object.mode_set(mode='EDIT'); eb={}
    piv=np.array([T[i]+(r.c1[i] if i else 0) for i in range(r.n)])
    b=arm.edit_bones.new('HumanoidRootPart'); b.head=(0,0,0); b.tail=(0,0,.6)
    for i,n in enumerate(r.names):
        b=arm.edit_bones.new(n); h=CONV@piv[i]; d=CONV@np.array([0,.8 if n in('Head','Torso','LowerTorso','UpperTorso') else -r.size[i,1]*.9,0]); b.head=h; b.tail=h+d; b.roll=0; b.parent=arm.edit_bones['HumanoidRootPart'] if i==0 else arm.edit_bones[r.names[r.par[i]]]
    bpy.ops.object.mode_set(mode='OBJECT'); img=bpy.data.images.load(__import__('os').path.abspath(f'fit/atlas_{kind}.png')); img.pack()
    mat=bpy.data.materials.new(nm+'_Blocks'); mat.use_nodes=True; nt=mat.node_tree; bs=[n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'][0]; tx=nt.nodes.new('ShaderNodeTexImage'); tx.image=img; tx.interpolation='Closest'; nt.links.new(tx.outputs[0],bs.inputs['Base Color']); bs.inputs['Roughness'].default_value=.75
    if plain is not None:
        for l in list(nt.links): nt.links.remove(l) if l.from_node==tx else None
        bs.inputs['Base Color'].default_value=(*plain,1); mat.diffuse_color=(*plain,1)
    V=[];F=[];UV=[];G=[]
    for i,n in enumerate(r.names):
        for k in range(6):
            q=len(V); 
            for j,(u,v) in enumerate(((0,0),(1,0),(1,1),(0,1))): V.append(CONV@(C[k,j]*r.size[i]+T[i])); UV.append(((k+u*.98+.01)/6,1-(i+v*.98+.01)/r.n)); G.append(n)
            F.append((q,q+1,q+2,q+3))
    me=bpy.data.meshes.new(nm+'_Body'); me.from_pydata([tuple(v) for v in V],[],F); uv=me.uv_layers.new(name='uv'); 
    for l in me.loops: uv.data[l.index].uv=UV[l.vertex_index]
    me.materials.append(mat); body=bpy.data.objects.new(nm+'_Body',me); bpy.context.scene.collection.objects.link(body); body.parent=ob; md=body.modifiers.new('Armature','ARMATURE'); md.object=ob
    for n in r.names: g=body.vertex_groups.new(name=n); g.add([i for i,x in enumerate(G) if x==n],1.,'REPLACE')
    ob.location=(x0,0,0); ob.animation_data_create(); C4=m4(CONV,[0,0,0]); C4i=np.linalg.inv(C4); rest={b.name:np.array(b.matrix_local) for b in arm.bones}; R0=[m4(np.eye(3),T[i]) for i in range(r.n)]
    for pb in ob.pose.bones: pb.rotation_mode='QUATERNION'
    first=None
    for c in clips:
        a=bpy.data.actions.new(c['name']); a.use_fake_user=True; ob.animation_data.action=a; F_=len(c['W']); 
        loc=np.zeros((F_,r.n,3));quat=np.zeros((F_,r.n,4)); prev=None
        for f in range(F_):
            P=[C4@m4(c['W'][f,i],c['T'][f,i])@np.linalg.inv(R0[i])@C4i@rest[r.names[i]] for i in range(r.n)]
            for i,n in enumerate(r.names):
                p=r.par[i]; Pp=P[p] if i else rest['HumanoidRootPart']; rp=rest[r.names[p]] if i else rest['HumanoidRootPart']; B=np.linalg.inv(np.linalg.inv(rp)@rest[n])@np.linalg.inv(Pp)@P[i]
                l,q,_=Matrix(B.tolist()).decompose(); loc[f,i]=l; quat[f,i]=q
            if f: s=(quat[f]*quat[f-1]).sum(-1)<0; quat[f][s]*=-1
        for i,n in enumerate(r.names):
            pb=ob.pose.bones[n]; pb.keyframe_insert('location',frame=0,group=n); pb.keyframe_insert('rotation_quaternion',frame=0,group=n)
        try: fcs=a.fcurves
        except AttributeError: fcs=a.layers[0].strips[0].channelbags[0].fcurves
        for fc in fcs:
            n=fc.data_path.split('"')[1]; i=r.idx[n]; d=(loc if fc.data_path.endswith('location') else quat)[:,i,fc.array_index]; fc.keyframe_points.clear() if hasattr(fc.keyframe_points,'clear') else None
            k=len(fc.keyframe_points); fc.keyframe_points.add(F_-k); co=np.empty(F_*2); co[::2]=np.arange(F_)*(60./c['fps']); co[1::2]=d; fc.keyframe_points.foreach_set('co',co); fc.keyframe_points.foreach_set('interpolation',np.ones(F_,int)); fc.update()
        if c.get('travel') is not None and len(np.atleast_1d(c['travel']))==F_ and np.ndim(c['travel'])==1:      # (loops carry a total way with two numbers under the same name) forward walk of the whole figure on the root bone
            pb=ob.pose.bones['HumanoidRootPart']; pb.keyframe_insert('location',frame=0,group='HumanoidRootPart'); Rb=rest['HumanoidRootPart'][:3,:3]; tv=np.array([Rb.T@(CONV@np.array([0,0,float(x)])) for x in c['travel']])
            try: f2=a.fcurves
            except AttributeError: f2=a.layers[0].strips[0].channelbags[0].fcurves
            for fc in f2:
                if 'HumanoidRootPart' not in fc.data_path: continue
                k=len(fc.keyframe_points); fc.keyframe_points.add(F_-k); co=np.empty(F_*2); co[::2]=np.arange(F_)*(60./c['fps']); co[1::2]=tv[:,fc.array_index]; fc.keyframe_points.foreach_set('co',co); fc.keyframe_points.foreach_set('interpolation',np.ones(F_,int)); fc.update()
        for a_,f in (c.get('markers') or {}).items(): mk=a.pose_markers.new(a_); mk.frame=int(f)
        first=first or a
    ob.animation_data.action=first
    if hasattr(ob.animation_data,'action_slot') and first and len(first.slots): ob.animation_data.action_slot=first.slots[0]
    return ob
if __name__=='__main__':
    clips=pickle.load(open(sys.argv[1],'rb')); bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; sc.render.fps=60; x=0
    for kind in(sys.argv[3:] or ['R15','R6']):
        cl=[c for c in clips if c['kind']==kind and not c.get('opponent')]; op=[c for c in clips if c['kind']==kind and c.get('opponent')]
        if op: build(kind,op,x,'Opponent_'+kind,(.62,.57,.5))
        if cl: ob=build(kind,cl,x); x+=8; sc.frame_end=max(sc.frame_end if x>8 else 1,len(cl[0]['W'])-1)
    bpy.ops.mesh.primitive_plane_add(size=80,location=(0,0,-.002)); g=bpy.context.object; g.name='Ground'; mt=bpy.data.materials.new('Ground'); mt.diffuse_color=(.05,.06,.1,1); g.data.materials.append(mt)
    l=bpy.data.lights.new('Sun','SUN'); l.energy=3; lo=bpy.data.objects.new('Sun',l); lo.rotation_euler=(.7,.3,.5); sc.collection.objects.link(lo); cam=bpy.data.cameras.new('Cam'); co=bpy.data.objects.new('Cam',cam); co.location=(4,-22,7); co.rotation_euler=(1.35,0,.1); sc.collection.objects.link(co); sc.camera=co
    # check: evaluated bone matrices against the clip
    e=0
    for o in[o for o in bpy.data.objects if o.type=='ARMATURE']:
        opp=o.name.startswith('Opponent_'); kind=o.name[:-4].replace('Opponent_',''); r=Rig(kind); c=[c for c in clips if c['kind']==kind and bool(c.get('opponent'))==opp][0]; a=np.array(o.matrix_world); C4=m4(CONV,[0,0,0])
        for f in(0,16,62,150):
            if f>=len(c['W']): continue
            sc.frame_set(f); 
            for i,n in enumerate(r.names): h=np.array(o.pose.bones[n].head); w=CONV@(c['T'][f,i]+(c['W'][f,i]@r.c1[i] if i else 0)+np.array([0,0,float(c['travel'][f]) if c.get('travel') is not None and np.ndim(c['travel'])==1 and len(c['travel'])==len(c['W']) else 0.])); e=max(e,abs(h-w).max())
    print('max pivot error',e); sc.frame_set(0); bpy.ops.wm.save_as_mainfile(filepath=__import__('os').path.abspath(sys.argv[2]),compress=True)
