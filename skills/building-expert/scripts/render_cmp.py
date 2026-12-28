# Set camera to the solved reference view and viewport-render (solid + wireframe + grid) to OUT at RES.
import bpy, math
SC = bpy.data.scenes["Shrine"]
bpy.context.window.scene = SC
for n in ("TestCube",):
    ob = bpy.data.objects.get(n)
    if ob: bpy.data.objects.remove(ob, do_unlink=True)
cam = bpy.data.objects["ShrineCam"]
cam.location = (6.0797, -18.5604, 3.0)
cam.rotation_euler = (math.radians(90), 0.0, math.radians(15.705))
cd = cam.data
cd.sensor_fit = 'HORIZONTAL'; cd.sensor_width = 36.0
cd.lens = 1054.982 / 677 * 36.0
cd.shift_x = -(359.244 - 338.5) / 677; cd.shift_y = (315.0 - 284.5) / 677
cd.clip_start = 0.1; cd.clip_end = 300
SC.camera = cam
SC.render.resolution_x, SC.render.resolution_y = RES
SC.render.resolution_percentage = 100
area = next(a for a in bpy.context.window.screen.areas if a.type == 'VIEW_3D')
sp = area.spaces.active
sh, ov = sp.shading, sp.overlay
sh.type = 'SOLID'; sh.light = 'STUDIO'; sh.color_type = 'SINGLE'; sh.single_color = CLAY
sh.background_type = 'VIEWPORT'; sh.background_color = BG
sh.show_cavity = False; sh.show_shadows = False; sh.show_xray = False
ov.show_overlays = True; ov.show_wireframes = True; ov.wireframe_threshold = 1.0; ov.wireframe_opacity = 1.0
ov.show_floor = True; ov.show_axis_x = True; ov.show_axis_y = True; ov.show_axis_z = False
ov.show_cursor = False; ov.show_extras = False; ov.show_text = False; ov.show_stats = False
ov.show_outline_selected = False; ov.show_object_origins = False
sp.show_gizmo = False
for o in SC.objects: o.select_set(False)
sp.region_3d.view_perspective = 'CAMERA'
region = next(r for r in area.regions if r.type == 'WINDOW')
with bpy.context.temp_override(window=bpy.context.window, area=area, region=region, scene=SC):
    bpy.ops.render.opengl(write_still=False, view_context=True)
bpy.data.images['Render Result'].save_render(OUT, scene=SC)
result = {"saved": OUT}
