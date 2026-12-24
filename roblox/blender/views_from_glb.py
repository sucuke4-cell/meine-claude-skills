# Four straight pictures (front, side, back, top) of a .glb on a transparent background, input for skills/art-to-3d-1to1: python views_from_glb.py model.glb out_folder. Front looks to -Y.
import bpy, sys, math, mathutils
src, out = sys.argv[-2:]
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=src)
s=bpy.context.scene; ms=[o for o in s.objects if o.type=='MESH']; P=[o.matrix_world@mathutils.Vector(c) for o in ms for c in o.bound_box]
lo=[min(p[i] for p in P) for i in range(3)]; hi=[max(p[i] for p in P) for i in range(3)]; mid=mathutils.Vector([(a+b)/2 for a,b in zip(lo,hi)]); ext=max(b-a for a,b in zip(lo,hi)); print('SIZE',lo,hi,len(ms))
w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.75,.75,.75,1); w.node_tree.nodes['Background'].inputs[1].default_value=1.0
c=bpy.data.cameras.new('c'); c.type='ORTHO'; c.ortho_scale=ext*1.12; co=bpy.data.objects.new('c',c); s.collection.objects.link(co); s.camera=co
s.render.engine='CYCLES'; s.cycles.samples=12; s.render.resolution_x=s.render.resolution_y=900; s.view_settings.view_transform='Standard'; s.render.film_transparent=True
for n,d in dict(front=(0,-1,0),side=(-1,0,0),back=(0,1,0),top=(0,0,1)).items():
    d=mathutils.Vector(d); co.location=mid+d*ext*3; c.clip_end=ext*10; co.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler(); s.render.filepath=f'{out}/{n}.png'; bpy.ops.render.render(write_still=True)
