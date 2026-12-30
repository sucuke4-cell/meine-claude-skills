#!/usr/bin/env python3
"""What is inside a .blend file, WITHOUT opening it in Blender (so nothing in it can run): python3 blend_inspect.py <file.blend or folder> [--text]
Names of objects, meshes, armatures, actions, materials, pictures; every built-in script with a warning if it touches files, the internet or other programs (--text prints the scripts).
Reads Blender 2.5 to 5.x, also compressed (needs `pip install zstandard`, gzip works alone). Drivers are not read: open strange files only with use_scripts=False."""
import glob, gzip, os, re, struct, sys
KIND = dict(OB='objects', ME='meshes', AR='armatures', AC='actions', MA='materials', IM='pictures', CA='cameras', LA='lights', GR='collections', SC='scenes', NT='node groups', LI='linked files', SO='sounds', TX='SCRIPTS / TEXTS')
BAD = re.compile(r'\b(subprocess|socket|urllib|requests|http|eval|exec|os\.system|os\.popen|shutil|base64|ctypes|winreg|powershell|__import__)\b')
def load(p):
    d = open(p, 'rb').read()
    if d[:4] == b'\x28\xb5\x2f\xfd':
        try: import zstandard, io
        except ImportError: sys.exit('compressed file: pip install zstandard')
        d = zstandard.ZstdDecompressor().stream_reader(io.BytesIO(d), read_across_frames=True).read()
    elif d[:2] == b'\x1f\x8b': d = gzip.decompress(d)
    if d[:7] != b'BLENDER': raise ValueError('not a .blend file')
    return d
def blocks(d):
    if d[7:8].isdigit(): pos, new, ver = int(d[7:9]), True, d[13:17].decode()   # BLENDER17-01v0500
    else: pos, new, ver = 12, False, d[9:12].decode()
    yield 'VER', ver
    p8 = new or d[7:8] == b'-'; e = '<' if new or d[8:9] == b'v' else '>'
    while pos < len(d) - 8:
        c = d[pos:pos + 4].rstrip(b'\0').decode('latin1')
        if new: n = struct.unpack('<q', d[pos + 16:pos + 24])[0]; h = 32
        else: n = struct.unpack(e + 'i', d[pos + 4:pos + 8])[0]; h = 24 if p8 else 20
        if c == 'ENDB': yield c, b''; return
        if n < 0 or pos + h + n > len(d): raise ValueError(f'broken at byte {pos}')
        yield c, d[pos + h:pos + h + n]; pos += h + n
    raise ValueError('file ends too early')
P = [a for a in sys.argv[1:] if not a.startswith('--')][0]; bad = 0
for f in sorted(glob.glob(P + '/**/*.blend', recursive=True)) if os.path.isdir(P) else [P]:
    I, src, cur, ver = {}, {}, None, ''
    try:
        for c, b in blocks(load(f)):
            if c == 'VER': ver = b
            elif c == 'DATA':
                if cur is not None and b and re.fullmatch(rb'[\t\x20-\x7e\x80-\xff]*\0', b): src[cur].append(b[:-1].decode('utf-8', 'replace'))
            else:
                m = re.search(rb'(?<![A-Za-z])' + c.encode('latin1') + rb'([\x20-\x7e\x80-\xff]{1,250})\0', b[:400]) if c in KIND else None; cur = None
                if m: n = m[1].decode('utf-8', 'replace'); I.setdefault(c, []).append(n)
                if m and c == 'TX': cur = n; src[n] = []
    except ValueError as x: print(f'{f}: {x}'); bad = 1; continue
    print(f'{f}  (Blender {ver})'); [print(f'  {KIND[c]}: {len(v)}  ' + ', '.join(v[:30]) + (' ..' if len(v) > 30 else '')) for c, v in I.items()]
    for n, l in src.items():
        t = '\n'.join(l); w = sorted(set(BAD.findall(t))); bad |= bool(w); print(f'  script "{n}": {len(l)} lines' + (f'  LOOK AT IT: uses {", ".join(w)}' if w else '')); '--text' in sys.argv and print(t)
sys.exit(bad)
