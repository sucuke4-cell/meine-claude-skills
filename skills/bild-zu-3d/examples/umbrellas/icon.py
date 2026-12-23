import bpy, sys
n, out = sys.argv[-2:]; S = bpy.context.scene
for o in S.objects:
    if o.name.startswith(("Backdrop", "Shadow", "Floor")): o.hide_render = True
S.render.film_transparent = True; S.render.resolution_x = S.render.resolution_y = 512; S.cycles.samples = 24; S.render.image_settings.file_format = "PNG"; S.render.image_settings.color_mode = "RGBA"; S.render.filepath = out; bpy.ops.render.render(write_still=True); print("ICON", n, [o.name for o in S.objects if o.type == "MESH"][-3:])
