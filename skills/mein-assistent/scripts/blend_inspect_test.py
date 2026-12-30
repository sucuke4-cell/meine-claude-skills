#!/usr/bin/env python3
"""Compares blend_inspect.py with Blender itself: <python with bpy> blend_inspect_test.py [folder with .blend files]   (python3 -m venv v && v/bin/pip install bpy zstandard; about 20 s for 25 files)
Also builds its own bad files (script that starts by itself, driver that calls the system, harmless driver; packed and unpacked) and one that is cut off."""
import glob, os, sys, tempfile
import bpy
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from blend_inspect import look
T = dict(OB='objects', ME='meshes', AR='armatures', AC='actions', MA='materials', IM='images', CA='cameras', LA='lights', GR='collections', SC='scenes', NT='node_groups', SO='sounds', TX='texts'); D = tempfile.mkdtemp(); bad = 0
def say(ok, *a):
    global bad; bad += not ok; print('ok  ' if ok else 'FAIL', *a)
for comp in (False, True):
    bpy.ops.wm.read_factory_settings(use_empty=False); t = bpy.data.texts.new('evil.py'); t.write('import subprocess\nsubprocess.run(["ls"])\n# äöü'); t.use_module = True; bpy.data.texts.new('note').write('buy milk')
    c = bpy.data.objects['Cube']; c.driver_add('location', 0).driver.expression = '__import__("os").getcwd() and 1'; c.driver_add('location', 1).driver.expression = 'frame * 0.1'
    i = bpy.data.images.new('gone', 8, 8); i.source = 'FILE'; i.use_fake_user = True; i.filepath = '//pictures/gone.png'; f = f'{D}/bad{comp}.blend'; bpy.ops.wm.save_as_mainfile(filepath=f, compress=comp, relative_remap=False); o = look(f); w = ' | '.join(o['warnings'])
    say('"evil.py" starts by itself' in w and 'uses subprocess' in w, 'script that starts itself, compressed', comp); say('__import__' in w and 'frame * 0.1' in o['drivers'] and 'frame *' not in w, 'bad driver found, harmless one left alone'); say('"note"' not in w, 'harmless note left alone')
    say(('//pictures/gone.png', False) in o['outside'], 'missing picture'); say(o['scripts'][0]['text'].endswith('# äöü'), 'text exact')
open(D + '/cut.blend', 'wb').write(open(D + '/badFalse.blend', 'rb').read()[:90000])
try: look(D + '/cut.blend'); say(False, 'cut file')
except ValueError as e: say(True, 'cut file:', e)
for f in sorted(glob.glob((sys.argv[1] if len(sys.argv) > 1 else D) + '/**/*.blend', recursive=True)):
    if f.startswith(D): continue
    try: bpy.ops.wm.open_mainfile(filepath=f, use_scripts=False, load_ui=False)
    except RuntimeError as e: print('Blender cannot open', f, str(e)[:80]); continue
    o = look(f); d = []; no_scene = not o['names'].get('SC')   # parts libraries have no scene, Blender then makes one of its own
    for c, a in T.items():
        if c == 'SC' and no_scene: continue
        x, y = sorted(q.name for q in getattr(bpy.data, a) if not q.library and q.name not in ('Render Result', 'Viewer Node', 'Compositing Node Tree')), sorted(n for n in o['names'].get(c, []) if n not in ('Render Result', 'Viewer Node', 'Compositing Node Tree'))
        if x != y: d.append((a, len(x), len(y), sorted(set(x) ^ set(y))[:4]))
    pts = sum(len(m.vertices) for m in bpy.data.meshes if not m.library)
    if pts != o.get('points'): d.append(('points', pts, o.get('points')))
    bn = sorted(b.name for a in bpy.data.armatures if not a.library for b in a.bones)
    if bn != sorted(o['bones']): d.append(('bones', len(bn), len(o['bones'])))
    dr = sorted(q.driver.expression for k in dir(bpy.data) if k != 'all_ids' and isinstance(getattr(bpy.data, k), bpy.types.bpy_prop_collection) for x in getattr(bpy.data, k) for y in (x, getattr(x, 'node_tree', None)) if y and getattr(y, 'animation_data', None) and not (y is not x and k == 'node_groups') for q in y.animation_data.drivers if q.driver.type == 'SCRIPTED')
    if dr != sorted(o['drivers']): d.append(('drivers', len(dr), len(o['drivers'])))
    s = bpy.context.scene
    if not no_scene and len(bpy.data.scenes) == 1 and (s.frame_start, s.frame_end) != o.get('frames'): d.append(('frames', (s.frame_start, s.frame_end), o.get('frames')))
    say(not d, os.path.basename(f), 'Blender', o['blender'], *d)
print('all right' if not bad else f'{bad} wrong'); sys.exit(bool(bad))
