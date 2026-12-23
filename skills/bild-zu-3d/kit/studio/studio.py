"""Finds camera and light by itself, renders the 8 check views, then the final files. Made by ChatGPT (Codex) for the user, merged 2026-12-23.
Launch in a fresh Blender background process only. See ../../SKILL.md."""
import bpy, math, sys, json, runpy, argparse
from mathutils import Vector
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import viewer
if not bpy.app.background or bpy.data.filepath:
    raise RuntimeError('Mit Blender -b --factory-startup in einem neuen Prozess starten')
parser=argparse.ArgumentParser()
parser.add_argument('--model',type=Path,required=True)
parser.add_argument('--out',type=Path,required=True)
parser.add_argument('--name',default='Modell')
parser.add_argument('--phase',choices=['preview','final'],default='preview')
parser.add_argument('--size',type=int)
parser.add_argument('--samples',type=int)
parser.add_argument('--tilt',type=float,default=10)
parser.add_argument('--yaw',type=float,default=0)
parser.add_argument('--no-html',action='store_true')
parser.add_argument('--views',default='0,1,2,3,4,5,6,7',help='preview only: which check views, so that several runs can share the work')
args=parser.parse_args(sys.argv[sys.argv.index('--')+1:])
src=args.model.resolve(strict=True)
out=args.out.resolve()
if not src.is_file() or src.suffix!='.py':raise ValueError('Erwarte eigenen Python-Modellcode')
final=args.phase=='final'
# name, yaw, tilt: the same 8 views as kit/photo3d.py. 0 = the view of the picture (the model's own camera, if it has one)
VIEWS=[('front',0,8),('side',90,8),('back',180,8),('top',0,89.9),('under',0,-89.9),('front34',40,28),('back34',145,28),('low34',35,-30)]
wanted=[] if final else sorted({int(v) for v in args.views.split(',')})
if any(v not in range(8) for v in wanted):raise ValueError('--views: 0 bis 7')
results=['Modell.blend','Ansicht.png','Drehbar.html','Pruefung.json'] if final else ['ansicht_%d.png'%v for v in wanted]
if any((out/f).exists() for f in results):raise FileExistsError('Für jede Iteration einen neuen Ausgabeordner verwenden')
out.mkdir(parents=True,exist_ok=True)
sys.path.insert(0,str(src.parent))
bpy.ops.wm.read_factory_settings(use_empty=True)
runpy.run_path(str(src),run_name='__main__')
sc=bpy.context.scene
bpy.context.view_layer.update()
dg=bpy.context.evaluated_depsgraph_get()
points=[]
for obj in viewer.objects():
    e=obj.evaluated_get(dg)
    points.extend(e.matrix_world@Vector(c) for c in e.bound_box)
if not points:raise ValueError('Die Szene enthält kein Modell')
lo=Vector([min(p[j] for p in points) for j in range(3)])
hi=Vector([max(p[j] for p in points) for j in range(3)])
center=(lo+hi)*.5
extent=max(hi-lo)
if extent<1e-6 or not math.isfinite(extent):raise ValueError('Ausdehnung prüfen')
def put(name,data):
    o=bpy.data.objects.new(name,data)
    sc.collection.objects.link(o)
    return o
def aim(cam,yaw,tilt):
    ang=math.radians(yaw);e=math.radians(tilt)
    cam.location=center+Vector((math.sin(ang)*math.cos(e),-math.cos(ang)*math.cos(e),math.sin(e)))*(extent*3.4)
    cam.rotation_euler=(center-cam.location).to_track_quat('-Z','Y').to_euler()
    rot=cam.rotation_euler.to_matrix().transposed()
    size=2*max(abs((rot@(p-center))[i]) for p in points for i in [0,1])
    cam.data.type='ORTHO';cam.data.ortho_scale=size*1.12
    cam.data.clip_start=extent*.003;cam.data.clip_end=extent*20
custom=bool(sc.camera)
cam=sc.camera or put('Referenz',bpy.data.cameras.new('Studio'))
sc.camera=cam
if not custom:aim(cam,args.yaw,args.tilt)
if not sc.world:
    sc.world=bpy.data.worlds.new('Studio');sc.world.color=(.031,.048,.077)
if not any(o.type=='LIGHT' for o in sc.objects):
    for name,pos,col,power,diam in [('Hauptlicht',(-.76,-.8,1.08),(1,.9,.79),28,.85),('Aufheller',(.9,-.6,.38),(.65,.8,1),13,.78),('Saum',(.5,.8,.85),(.84,.9,1),34,.62)]:
        d=bpy.data.lights.new(name,'AREA');d.shape='DISK';d.energy=power*extent**2;d.size=diam*extent;d.color=col
        o=put(name,d);o.location=center+Vector(pos)*extent
        o.rotation_euler=(center-o.location).to_track_quat('-Z','Y').to_euler()
sc.render.engine='CYCLES'
sc.cycles.samples=args.samples or (24 if final else 3)
sc.cycles.use_denoising=True
sc.cycles.max_bounces=4
if not custom:sc.view_settings.view_transform='AgX'
sc.render.resolution_x=sc.render.resolution_y=args.size or (2400 if final else 704)
sc.render.resolution_percentage=100
sc.render.image_settings.file_format='PNG'
sc.render.image_settings.color_mode='RGB'
sc.render.filepath='//Ansicht.png'
bpy.context.view_layer.update()
for area in bpy.context.screen.areas if bpy.context.screen else []:
    if area.type=='VIEW_3D':
        space=area.spaces.active
        space.region_3d.view_location=center
        space.region_3d.view_distance=extent*1.58
        space.region_3d.view_rotation=cam.matrix_world.to_quaternion()
        space.region_3d.view_perspective='ORTHO'
        space.overlay.show_overlays=False
        space.shading.color_type='MATERIAL'
        space.clip_start=extent*.001;space.clip_end=extent*50
if final:bpy.ops.wm.save_as_mainfile(filepath=str(out/'Modell.blend'),compress=True)
def render(label):
    sc.render.filepath=str(out/(label+'.png'))
    bpy.ops.render.render(write_still=True)
    if not (out/(label+'.png')).is_file():raise RuntimeError('Bild fehlt')
if not final:
    if 0 in wanted:render('ansicht_0')
    # A backdrop hangs on the camera and would cut through the model in the other views: hide it.
    for o in sc.objects:
        if o.get('studio_only'):o.hide_render=True
    # The model's lights stand still, so back and underside would be too dark to judge: one soft lamp follows the camera.
    d=bpy.data.lights.new('Prueflicht','AREA');d.shape='DISK';d.size=extent*1.5;d.energy=22*extent**2
    lamp=put('Prueflicht',d);lamp.visible_camera=False
    for v in wanted:
        if v==0:continue
        aim(cam,VIEWS[v][1],VIEWS[v][2])
        bpy.context.view_layer.update()
        lamp.matrix_world=cam.matrix_world.copy()
        lamp.location=center+(cam.location-center).normalized()*extent*1.6+cam.matrix_world.to_3x3()@Vector((-.5,.6,0))*extent
        lamp.rotation_euler=(center-lamp.location).to_track_quat('-Z','Y').to_euler()
        render('ansicht_%d'%v)
else:
    render('Ansicht')
    if not args.no_html:
        result=viewer.make(out/'Drehbar.html',args.name)
        print(result)
        (out/'Pruefung.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print('Studio OK',out)
