"""film3d/film_tools.py - scene reset, camera, lights, render settings"""
import bpy, math, os
from mathutils import Vector
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'
    s.world = bpy.data.worlds.new('w'); s.world.use_nodes = True; return s
def world(color, strength): 
    b = bpy.context.scene.world.node_tree.nodes['Background']; b.inputs[0].default_value = (*color[:3], 1); b.inputs[1].default_value = strength
def aim(o, t): o.rotation_euler = (Vector(t) - Vector(o.location)).to_track_quat('-Z', 'Y').to_euler()
def light(kind, loc, target=None, energy=50, color=(1, 1, 1), size=.5, name='L', **kw):
    d = bpy.data.lights.new(name, kind); d.energy = energy; d.color = color[:3]
    if kind == 'AREA': d.size = size
    elif kind != 'SUN': d.shadow_soft_size = size
    for k, v in kw.items(): setattr(d, k, v)
    o = bpy.data.objects.new(name, d); bpy.context.scene.collection.objects.link(o); o.location = loc
    if target is not None: aim(o, target)
    return o
def camera(loc, target, lens=50, focus=None, fstop=2.8, roll=0):
    c = bpy.data.cameras.new('cam'); o = bpy.data.objects.new('cam', c); bpy.context.scene.collection.objects.link(o); bpy.context.scene.camera = o; o.location = loc; aim(o, target); c.lens = lens; c.sensor_fit = 'VERTICAL'; c.sensor_height = 36; c.clip_start = .01
    if roll: o.rotation_euler.rotate_axis('Z', math.radians(roll))
    if focus is not None: c.dof.use_dof = True; c.dof.focus_distance = (Vector(focus) - Vector(loc)).length; c.dof.aperture_fstop = fstop
    return o
def render(path, w=720, h=1280, spp=48, look='AgX - Medium High Contrast', exposure=0.):
    s = bpy.context.scene; s.render.resolution_x = w; s.render.resolution_y = h; s.cycles.samples = spp; s.cycles.use_adaptive_sampling = True; s.cycles.adaptive_threshold = .02; s.cycles.use_denoising = True; s.cycles.denoiser = 'OPENIMAGEDENOISE'
    s.cycles.max_bounces = 6; s.cycles.diffuse_bounces = 3; s.cycles.glossy_bounces = 3; s.cycles.transparent_max_bounces = 12; s.cycles.transmission_bounces = 4; s.cycles.sample_clamp_indirect = 4; s.cycles.blur_glossy = .5; s.cycles.caustics_reflective = False; s.cycles.caustics_refractive = False
    s.view_settings.view_transform = 'AgX'
    try: s.view_settings.look = look
    except Exception as e: print('look', e)
    s.view_settings.exposure = exposure; s.render.filepath = path; s.render.image_settings.file_format = 'PNG'; s.render.use_persistent_data = True
    import time; t = time.time(); bpy.ops.render.render(write_still=True); print('RENDER', os.path.basename(path), round(time.time() - t, 1), 's', flush=True)
