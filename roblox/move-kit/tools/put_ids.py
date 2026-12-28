"""Writes Roblox numbers to the right place after an upload, then builds the two Studio files again.
  python3 tools/put_ids.py ids.json      ids.json = { "band_fire": 123, "stone_c": 456, "palm": 789, "MoveKit": 1011 }   (name of the file or of the mesh, without ending)
  python3 tools/put_ids.py               lists what is still missing"""
import json, os, re, subprocess, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); at = lambda p: os.path.join(ROOT, p)
def read(p): return open(at(p), encoding='utf-8').read()
def write(p, s): open(at(p), 'w', encoding='utf-8', newline='\n').write(s)
PIC, SHP, SND, SUR = 'src/MoveKit/PictureIds.luau', 'src/MoveKit/Shapes.luau', 'src/MoveKit/Sounds.luau', 'surfaces/ids.json'
pics = dict(re.findall(r'^\t(\w+) = "(.*?)"', read(PIC), re.M)); faces = {f[:-4] for f in os.listdir(at('surfaces')) if f.endswith('.jpg')}; meshes = set(json.loads(read('out/sizes.json')))
known = json.loads(read(SUR)) if os.path.exists(at(SUR)) else {}
m = re.search(r'^Shapes\.IDS = \{(.*?)\}', read(SHP), re.M | re.S); shapes = dict(re.findall(r'(\w+) = "(.*?)"', m.group(1))); sound = re.search(r'\bid = "(.*?)"', read(SND)).group(1)
if len(sys.argv) > 1:
    new = {k: re.sub(r'\D', '', str(v)) for k, v in json.load(open(sys.argv[1], encoding='utf-8')).items()}; strange = [k for k in new if k not in pics and k not in faces and k not in meshes and k != 'MoveKit']; empty = [k for k, v in new.items() if not v]
    if strange or empty: sys.exit(f'nothing written. Unknown names: {strange}. Without a number: {empty}')
    for k, v in new.items():
        v = 'rbxassetid://' + v
        if k in pics: pics[k] = v; write(PIC, re.sub(rf'^\t{k} = ".*?",.*$', f'\t{k} = "{v}",', read(PIC), flags=re.M))
        elif k in faces: known[k] = v
        elif k == 'MoveKit': sound = v; write(SND, re.sub(r'\bid = ".*?"', f'id = "{v}"', read(SND), count=1))
        else: shapes[k] = v
    if known: write(SUR, json.dumps(known, indent=1, sort_keys=True) + '\n')
    if shapes: s = read(SHP); write(SHP, s.replace(re.search(r'^Shapes\.IDS = \{.*?\}', s, re.M | re.S).group(0), 'Shapes.IDS = {\n' + ''.join(f'\t{k} = "{v}",\n' for k, v in sorted(shapes.items())) + '}', 1))
    subprocess.run([sys.executable, '-B', at('tools/build_place.py')], check=True)
for what, gone in (('pictures', [k for k, v in pics.items() if not v]), ('surfaces', sorted(faces - set(known))), ('shapes', sorted(meshes - set(shapes))), ('sound', [] if sound else ['MoveKit'])): print(f'{what}: {len(gone)} still missing', *gone)
