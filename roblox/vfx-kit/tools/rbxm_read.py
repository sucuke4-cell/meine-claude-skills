#!/usr/bin/env python3
"""rbxm_read.py <file.rbxm> [--json out.json] [--tree] : reads a Roblox binary model (no Studio needed): every instance, every property,
script sources, referenced asset ids. Only reads bytes, never runs anything from the file. Needs: pip install lz4 zstandard."""
import struct, sys, json, re
import lz4.block, zstandard
ROT = {}
def _rot():
    N = [(1,0,0),(0,1,0),(0,0,1),(-1,0,0),(0,-1,0),(0,0,-1)]
    for i in range(36):
        x, y = N[i // 6], N[i % 6]
        if sum(a*b for a, b in zip(x, y)): continue
        z = (x[1]*y[2]-x[2]*y[1], x[2]*y[0]-x[0]*y[2], x[0]*y[1]-x[1]*y[0]); ROT[i+1] = [x[0],y[0],z[0],x[1],y[1],z[1],x[2],y[2],z[2]]
_rot()
class R:
    def __init__(s, b): s.b, s.p = b, 0
    def take(s, n): v = s.b[s.p:s.p+n]; s.p += n; assert len(v) == n, 'short'; return v
    def u8(s): return s.take(1)[0]
    def u32(s): return struct.unpack('<I', s.take(4))[0]
    def st(s): return s.take(s.u32())
    def f(s, k='<f'): return struct.unpack(k, s.take(struct.calcsize(k)))[0]
    def inter(s, n, w=4): d = s.take(n*w); return [int.from_bytes(bytes(d[i+n*j] for j in range(w)), 'big') for i in range(n)]
    def i32(s, n): return [(v >> 1) ^ -(v & 1) for v in s.inter(n)]
    def f32(s, n): return [struct.unpack('>f', struct.pack('>I', ((v >> 1) | ((v & 1) << 31))))[0] for v in s.inter(n)]
    def refs(s, n):
        a, o = 0, []
        for v in s.i32(n): a += v; o.append(a)
        return o
fin = lambda o: (o if abs(o) < 1e30 else 0) if isinstance(o, float) else [fin(x) for x in o] if isinstance(o, (list, tuple)) else {k: fin(x) for k, x in o.items()} if isinstance(o, dict) else o   # NaN and infinity are not valid JSON
r4 = lambda v: [round(x, 5) for x in v]
def values(r, t, n, strs):
    if t == 0x01:
        o = []
        for _ in range(n):
            b = r.st()
            try: o.append(b.decode())
            except UnicodeDecodeError: o.append({'bytes': b.hex()[:4000], 'len': len(b)})
        return o
    if t == 0x02: return [bool(r.u8()) for _ in range(n)]
    if t == 0x03: return r.i32(n)
    if t == 0x04: return r4(r.f32(n))
    if t == 0x05: return [round(r.f('<d'), 6) for _ in range(n)]
    if t == 0x06: a, b = r.f32(n), r.i32(n); return [[round(x, 5), y] for x, y in zip(a, b)]
    if t == 0x07: a, b, c, d = r.f32(n), r.f32(n), r.i32(n), r.i32(n); return [r4(x) for x in zip(a, b, c, d)]
    if t in (0x09, 0x0A): return [r.u8() for _ in range(n)]
    if t == 0x0B: return [{'BrickColor': v} for v in r.inter(n)]
    if t in (0x0C, 0x0E): a, b, c = r.f32(n), r.f32(n), r.f32(n); return [r4(x) for x in zip(a, b, c)]
    if t == 0x0D: a, b = r.f32(n), r.f32(n); return [r4(x) for x in zip(a, b)]
    if t in (0x10, 0x11):
        rot = []
        for _ in range(n):
            k = r.u8()
            if t == 0x11 and k == 0: rot.append(r4([r.f() for _ in range(9)]))
            elif k: rot.append(ROT.get(k, [1,0,0,0,1,0,0,0,1]))
            else: rot.append(r4([r.f() for _ in range(9)]))
        p = values(r, 0x0E, n, strs); return [{'pos': a, 'rot': b} for a, b in zip(p, rot)]
    if t == 0x12: return r.inter(n)
    if t == 0x13: return [{'ref': v} for v in r.refs(n)]
    if t == 0x15: return [[[round(r.f(), 5) for _ in range(3)] for _ in range(r.u32())] for _ in range(n)]
    if t == 0x16: return [[[round(r.f(), 5) for _ in range(5)][:4] for _ in range(r.u32())] for _ in range(n)]
    if t == 0x17: return [r4([r.f(), r.f()]) for _ in range(n)]
    if t == 0x18: a, b, c, d = r.f32(n), r.f32(n), r.f32(n), r.f32(n); return [r4(x) for x in zip(a, b, c, d)]
    if t == 0x19:
        o = []
        for _ in range(n): k = r.u8(); o.append(r4([r.f() for _ in range(5 + bool(k & 2))]) if k & 1 else None)
        return o
    if t == 0x1A: d = r.take(n*3); return [[round(d[i+n*j]/255, 4) for j in range(3)] for i in range(n)]
    if t == 0x1B: return [(v >> 1) ^ -(v & 1) for v in r.inter(n, 8)]
    if t == 0x1C: return [strs[i] if i < len(strs) else None for i in r.inter(n)]
    if t == 0x1E:
        ty = r.u8(); c = values(r, ty, n, strs); ty2 = r.u8(); ok = values(r, ty2, n, strs); return [v if k else None for v, k in zip(c, ok)]
    if t == 0x1F: return [r.take(16).hex() if False else v for v in r.inter(n, 16)]
    if t == 0x20: return [dict(family=r.st().decode(), weight=struct.unpack('<H', r.take(2))[0], style=r.u8(), cached=r.st().decode()) for _ in range(n)]
    if t == 0x21: return r.inter(n, 8)
    if t == 0x22:   # Content: source type, uri / object / external
        ty = r.i32(n); u = [r.st().decode('utf8', 'replace') for _ in range(r.u32())]; ob = r.refs(r.u32()); r.refs(r.u32()); iu = iter(u); io = iter(ob); return [next(iu) if k == 1 else {'ref': next(io)} if k == 2 else None for k in ty]
    raise ValueError(f'type {t:#x}')
def attrs(b):   # AttributesSerialize
    if not b: return {}
    r = R(b); o = {}
    try:
        for _ in range(r.u32()):
            k = r.st().decode(); t = r.u8()
            if t == 2: v = r.st().decode('utf8', 'replace')
            elif t == 3: v = bool(r.u8())
            elif t == 5: v = round(r.f(), 5)
            elif t == 6: v = round(r.f('<d'), 6)
            elif t == 9: v = r4([r.f(), r.f()])
            elif t == 0x0A: v = r4([r.f(), struct.unpack('<i', r.take(4))[0], r.f(), struct.unpack('<i', r.take(4))[0]])
            elif t == 0x0E: v = {'BrickColor': r.u32()}
            elif t in (0x0F, 0x11): v = r4([r.f() for _ in range(3)])
            elif t == 0x10: v = r4([r.f(), r.f()])
            elif t == 0x14: p = r4([r.f() for _ in range(3)]); i = r.u8(); v = {'pos': p, 'rot': ROT.get(i) if i else r4([r.f() for _ in range(9)])}
            elif t == 0x15: e = r.st().decode(); v = {'enum': e, 'v': r.u32()}
            elif t == 0x17: v = [r4([r.f() for _ in range(3)]) for _ in range(r.u32())]
            elif t == 0x19: v = [r4([r.f() for _ in range(5)]) for _ in range(r.u32())]
            elif t == 0x1B: v = r4([r.f(), r.f()])
            else: o['?'] = f'attr type {t:#x} at {k}'; break
            o[k] = v
    except Exception as e: o['?'] = str(e)
    return o
def read(path):
    r = R(open(path, 'rb').read()); assert r.take(14) == b'<roblox!\x89\xff\r\n\x1a\n', 'not a binary model'; r.take(2); r.take(16)
    cls, inst, strs, warn = {}, {}, [], []
    while True:
        name = r.take(4); c, u = r.u32(), r.u32(); r.take(4); d = r.take(c if c else u)
        if c: d = zstandard.ZstdDecompressor().decompress(d, max_output_size=u) if d[:4] == b'\x28\xb5\x2f\xfd' else lz4.block.decompress(d, uncompressed_size=u)
        q = R(d)
        if name == b'END\0': break
        if name == b'SSTR':
            q.u32()
            for _ in range(q.u32()): q.take(16); b = q.st(); strs.append({'shared': len(b), 'data': b.hex() if len(b) < 200000 else ''})
        elif name == b'INST':
            i = q.u32(); cn = q.st().decode(); q.u8(); n = q.u32(); ids = q.refs(n); cls[i] = (cn, ids)
            for x in ids: inst[x] = dict(id=x, cls=cn, props={}, parent=-1, kids=[])
        elif name == b'PROP':
            i = q.u32(); pn = q.st().decode(); t = q.u8(); cn, ids = cls[i]
            try:
                if pn == 'AttributesSerialize': vs = [attrs(q.st()) for _ in ids]
                elif pn == 'Tags' and t == 1: vs = [q.st().decode('utf8', 'replace').split('\0') for _ in ids]
                else: vs = values(q, t, len(ids), strs)
                for x, v in zip(ids, vs):
                    inst[x]['props'][pn] = v
                    if pn.endswith('Content') and isinstance(v, str): inst[x]['props'].setdefault({'TextureContent': 'Texture', 'MeshContent': 'MeshId'}.get(pn, pn[:-7]), v)
            except Exception as e: warn.append(f'{cn}.{pn}: {e}')
        elif name == b'PRNT':
            q.u8(); n = q.u32(); a, b = q.refs(n), q.refs(n)
            for x, y in zip(a, b): inst[x]['parent'] = y; (inst[y]['kids'].append(x) if y in inst else None)
    return inst, warn
def path_of(I, x):
    o = []
    while x in I: o.append(str(I[x]['props'].get('Name', I[x]['cls']))); x = I[x]['parent']
    return '/'.join(reversed(o))
if __name__ == '__main__':
    I, W = read(sys.argv[1]); roots = [x for x in I if I[x]['parent'] not in I]
    if '--json' in sys.argv: json.dump(fin(dict(roots=roots, inst=I)), open(sys.argv[sys.argv.index('--json') + 1], 'w'))
    from collections import Counter
    print(len(I), 'instances', dict(Counter(v['cls'] for v in I.values()).most_common())); W and print('not read:', W)
    ids = Counter(m for v in I.values() for m in re.findall(r'(?:rbxassetid://|id=)(\d+)', json.dumps(v['props']))); print(len(ids), 'asset ids')
    if '--tree' in sys.argv:
        def t(x, d):
            v = I[x]; print('  ' * d + f"{v['props'].get('Name')} [{v['cls']}]" + (f" {v['props']['AttributesSerialize']}" if v['props'].get('AttributesSerialize') else '')); [t(k, d + 1) for k in v['kids']]
        [t(x, 0) for x in roots]
