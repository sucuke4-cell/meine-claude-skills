#!/usr/bin/env python3
"""What is inside a .blend file, WITHOUT opening it in Blender (so nothing in it can run): python3 blend_inspect.py <file.blend or folder> [--text] [--json]
Reads the plan of the data that every .blend carries, so names, bones, points, picture paths, drivers and scripts are exact. Blender 2.8 to 5.x, also compressed (needs `pip install zstandard`; gzip works alone).
Warns (exit 1): scripts that start by themselves, scripts or drivers that touch files, the internet or other programs. --text prints the scripts. Shows also what is missing: pictures and linked files that lie outside and are not packed.
Checked against Blender itself with blend_inspect_test.py."""
import glob, gzip, io, json, os, re, struct, sys
KIND = dict(OB='objects', ME='meshes', AR='armatures', AC='actions', MA='materials', IM='pictures', CA='cameras', LA='lights', GR='collections', SC='scenes', NT='node groups', LI='linked files', SO='sounds', TX='scripts / texts')
BAD = re.compile(r'\b(subprocess|socket|urllib|requests|http|eval|exec|os\.system|os\.popen|os\.remove|shutil|base64|ctypes|winreg|powershell|marshal|__import__|getattr|load_post|persistent|timers)\b')
class Blend:
    def __init__(s, p):
        d = open(p, 'rb').read(); s.packed = 'no'
        if d[:4] == b'\x28\xb5\x2f\xfd':
            try: import zstandard
            except ImportError: raise ValueError('compressed file: pip install zstandard')
            d = zstandard.ZstdDecompressor().stream_reader(io.BytesIO(d), read_across_frames=True).read()
        elif d[:2] == b'\x1f\x8b': d = gzip.decompress(d)
        if d[:7] != b'BLENDER': raise ValueError('not a .blend file')
        if d[7:8].isdigit(): pos, new, v = int(d[7:9]), True, d[13:17].decode()   # BLENDER17-01v0500
        else: pos, new, v = 12, False, d[9:12].decode()
        s.version = f'{int(v) // 100}.{int(v) % 100}'; s.d = d; s.p8 = new or d[7:8] == b'-'; e = s.e = '<' if new or d[8:9] == b'v' else '>'; s.B = []; s.at = {}; end = False
        while pos < len(d) - 8:   # (code, start, length, old address, struct number, how many)
            c = d[pos:pos + 4].rstrip(b'\0').decode('latin1')
            if new: sd, old, n, cnt = struct.unpack('<iQqq', d[pos + 4:pos + 32]); h = 32
            elif s.p8: n, old, sd, cnt = struct.unpack(e + 'iQii', d[pos + 4:pos + 24]); h = 24
            else: n, old, sd, cnt = struct.unpack(e + 'iIii', d[pos + 4:pos + 20]); h = 20
            if c == 'ENDB': end = True; break
            if n < 0 or pos + h + n > len(d): raise ValueError(f'broken at byte {pos}')
            s.B.append((c, pos + h, n, old, sd, cnt)); s.at[old] = len(s.B) - 1; pos += h + n
        if not end: raise ValueError('file ends too early')
        s.dna(next(b for b in s.B if b[0] == 'DNA1'))
    def dna(s, b):
        d, p = s.d, b[1] + 4; u = lambda f, p: struct.unpack_from(s.e + f, d, p)
        def words(p):
            n = u('i', p + 4)[0]; p += 8; o = []
            for _ in range(n): q = d.index(b'\0', p); o.append(d[p:q].decode('latin1')); p = q + 1
            return o, p
        al = lambda p: b[1] + (p - b[1] + 3) // 4 * 4
        N, p = words(p); T, p = words(al(p)); p = al(p) + 4; L = u(f'{len(T)}h', p); p = al(p + 2 * len(T)); n = u('i', p + 4)[0]; p += 8; s.S = []; P = 8 if s.p8 else 4
        for _ in range(n):
            t, k = u('hh', p); p += 4; F, off = {}, 0
            for _ in range(k):
                a, m = u('hh', p); p += 4; nm = N[m]; c = 1
                for x in re.findall(r'\[(\d+)\]', nm): c *= int(x)
                z = (P if nm[0] in '*(' else L[a]) * c; F[re.sub(r'\[.*|[()*]', '', nm)] = (off, z, T[a], nm); off += z
            s.S.append((T[t], L[t], F))
        s.I = {x[0]: x for x in s.S}
    def items(s, name):   # every struct of this kind, wherever it lies
        for c, p, n, old, sd, cnt in s.B:
            if s.S[sd][0] == name and c != 'DNA1' and s.S[sd][1] and n >= s.S[sd][1]:
                for i in range(min(cnt, n // s.S[sd][1])): yield p + i * s.S[sd][1]
    def get(s, kind, p, f, *more):
        off, z, t, nm = s.I[kind][2][f]; q = p + off
        if more: return s.get(t, q, *more)
        if '*' in nm: return struct.unpack_from(s.e + ('Q' if s.p8 else 'I'), s.d, q)[0]
        if t == 'char' and '[' in nm: return s.d[q:q + z].split(b'\0')[0].decode('utf-8', 'replace')
        k = {'char': 'b', 'uchar': 'B', 'int8_t': 'b', 'short': 'h', 'ushort': 'H', 'int': 'i', 'float': 'f', 'double': 'd', 'int64_t': 'q', 'uint64_t': 'Q'}[t]; v = struct.unpack_from(f'{s.e}{z // struct.calcsize(k)}{k}', s.d, q); return v if '[' in nm else v[0]
    def has(s, kind, f): return kind in s.I and f in s.I[kind][2]
    def raw(s, old): i = s.at.get(old); return None if i is None else s.d[s.B[i][1]:s.B[i][1] + s.B[i][2]]
STRUCT = dict(OB='Object', ME='Mesh', AR='bArmature', AC='bAction', MA='Material', IM='Image', CA='Camera', LA='Lamp', GR='Collection', SC='Scene', NT='bNodeTree', LI='Library', SO='bSound', TX='Text')
def look(p):
    b = Blend(p); o = dict(file=p, blender=b.version, names={}, scripts=[], drivers=[], warnings=[], outside=[])
    nm = lambda k, q: b.get(k, q, 'id', 'name')[2:]
    for c, q, n, old, sd, cnt in b.B:
        if c in KIND and b.S[sd][0] in (STRUCT[c], 'Light'): o['names'].setdefault(c, []).append(nm(b.S[sd][0], q))
    v = 'totvert' if b.has('Mesh', 'totvert') else 'verts_num'; f = 'totpoly' if b.has('Mesh', 'totpoly') else 'faces_num'
    if b.has('Mesh', v): o['points'] = sum(b.get('Mesh', q, v) for q in b.items('Mesh')); o['faces'] = sum(b.get('Mesh', q, f) for q in b.items('Mesh'))
    o['bones'] = [b.get('Bone', q, 'name') for q in b.items('Bone')] if 'Bone' in b.I else []
    for q in b.items('Scene'): r = lambda x: b.get('Scene', q, 'r', x); o['frames'] = (r('sfra'), r('efra')); o['fps'] = round(r('frs_sec') / (r('frs_sec_base') or 1), 3)
    for k, field, pk in (('Image', 'name' if b.has('Image', 'name') else 'filepath', 'packedfiles'), ('bSound', 'name' if b.has('bSound', 'name') else 'filepath', 'packedfile'), ('Library', 'name' if b.has('Library', 'name') else 'filepath', 'packedfile')):
        for q in b.items(k) if b.has(k, field) else ():
            x = b.get(k, q, field); inside = b.get(k, q, pk, 'first') if pk == 'packedfiles' and b.has(k, pk) else b.get(k, q, pk) if b.has(k, pk) else 0
            if x and not inside: a = x.replace('\\', '/'); a = os.path.join(os.path.dirname(p), a[2:]) if a.startswith('//') else a; o['outside'].append((x, os.path.exists(a)))
    for q in b.items('ChannelDriver') if 'ChannelDriver' in b.I else ():
        if b.get('ChannelDriver', q, 'type') == 1: o['drivers'].append(b.get('ChannelDriver', q, 'expression'))
    for q in b.items('Text') if 'Text' in b.I else ():
        n, x, L = nm('Text', q), b.get('Text', q, 'lines', 'first'), []
        while x and (r := b.raw(x)): i = b.at[x]; p0 = b.B[i][1]; l = b.raw(b.get('TextLine', p0, 'line')) or b''; L.append(l.split(b'\0')[0].decode('utf-8', 'replace')); x = b.get('TextLine', p0, 'next')
        t = '\n'.join(L); w = sorted(set(BAD.findall(t))); auto = bool(b.get('Text', q, 'flags') & 16); o['scripts'].append(dict(name=n, lines=len(L), starts_itself=auto, uses=w, text=t))
        if auto: o['warnings'].append(f'script "{n}" starts by itself when the file is opened with scripts allowed')
        if w: o['warnings'].append(f'script "{n}" uses {", ".join(w)}')
    for x in sorted(set(o['drivers'])):
        if BAD.search(x) or 'bpy' in x or '__' in x: o['warnings'].append(f'driver does more than count: {x[:120]}')
    return o
def show(o, text):
    print(f"{o['file']}  (Blender {o['blender']}, {o.get('points', 0)} points, {o.get('faces', 0)} faces, frames {'-'.join(map(str, o.get('frames', '')))} at {o.get('fps')} a second)")
    cut = lambda v: ', '.join(v[:30]) + (' ..' if len(v) > 30 else '')
    for c, v in o['names'].items(): print(f'  {KIND[c]}: {len(v)}  {cut(v)}')
    if o['bones']: print(f"  bones: {len(o['bones'])}  {cut(o['bones'])}")
    if o['drivers']: print(f"  drivers with a formula: {len(o['drivers'])}  {cut(sorted(set(o['drivers']))[:8])}")
    for s in o['scripts']: print(f"  script \"{s['name']}\": {s['lines']} lines"); text and print(s['text'])
    for x, there in o['outside']: there or print(f'  MISSING, not packed: {x}')
    for w in o['warnings']: print('  LOOK AT IT: ' + w)
if __name__ == '__main__':
    P = [a for a in sys.argv[1:] if not a.startswith('--')][0]; bad = 0; J = []
    for f in sorted(glob.glob(P + '/**/*.blend', recursive=True)) if os.path.isdir(P) else [P]:
        try: o = look(f); bad |= bool(o['warnings'])
        except (ValueError, struct.error, StopIteration, OSError) as x: print(f'{f}: {x or "broken"}', file=sys.stderr if '--json' in sys.argv else sys.stdout); bad = 1; continue
        J.append(o); '--json' in sys.argv or show(o, '--text' in sys.argv)
    if '--json' in sys.argv: print(json.dumps(J, ensure_ascii=False))
    sys.exit(bad)
