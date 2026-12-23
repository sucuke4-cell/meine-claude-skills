#!/usr/bin/env python3
"""fetch_textures.py <texture folder> <model.json> [more.json]: gets the pictures a model uses, for preview/play.mjs only (they belong to their makers; never commit them).
Full file from the official asset delivery (<id>), else the 700 px thumbnail (<id>.t). Prints the ones that stay missing."""
import json, sys, re, os, gzip, urllib.request, concurrent.futures as C
out = sys.argv[1]; os.makedirs(out, exist_ok=True); ids = set()
for f in sys.argv[2:]:
    for v in json.load(open(f))['inst'].values():
        if v['cls'] in ('ParticleEmitter', 'Beam', 'Decal', 'Trail', 'SpecialMesh', 'MeshPart'):
            for p in v['props'].values():
                if isinstance(p, str): ids |= set(re.findall(r'(?:rbxassetid://|id=)(\d+)', p))
def get(u): return urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Roblox/WinInet'}), timeout=20).read()
def full(i):
    if os.path.exists(f'{out}/{i}') or os.path.exists(f'{out}/{i}.t'): return
    try:
        b = get('https://assetdelivery.roblox.com/v1/asset/?id=' + i); b = gzip.decompress(b) if b[:2] == b'\x1f\x8b' else b
        if b[:4] == b'\x89PNG' or b[:2] == b'\xff\xd8' or b[:7] == b'version': open(f'{out}/{i}', 'wb').write(b); return
    except Exception: pass
    return i
pool = C.ThreadPoolExecutor(8); need = [i for i in pool.map(full, sorted(ids)) if i]; url = {}
for k in range(0, len(need), 40):
    for x in json.loads(get('https://thumbnails.roblox.com/v1/assets?assetIds=' + ','.join(need[k:k + 40]) + '&size=700x700&format=Png'))['data']:
        if x['state'] == 'Completed': url[str(x['targetId'])] = x['imageUrl']
def thumb(i):
    try: open(f'{out}/{i}.t', 'wb').write(get(url[i]))
    except Exception: return i
miss = [i for i in pool.map(thumb, need) if i]; print(len(ids), 'pictures,', len(need) - len(miss), 'as thumbnail, missing:', miss or 'none')
