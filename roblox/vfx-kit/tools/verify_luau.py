#!/usr/bin/env python3
"""verify_luau.py <model.json> <module.luau> <luau binary>: runs the generated module in a mock Roblox and compares every
layer, property, curve and place with the model. Prints OK or the differences. (Not a Studio test: it proves the numbers, not the look.)"""
import json, sys, re, subprocess, tempfile, os, runpy, contextlib, io
M, F, L = sys.argv[1:4]; T = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'vfx_to_luau.py'); tmp = tempfile.mkdtemp()
sys.argv = [T, M, tmp + '/x.luau', *sys.argv[4:]]
with contextlib.redirect_stdout(io.StringIO()): G = runpy.run_path(T)
MOCK = r'''
local function show(v) if type(v)=="table" then if v.enum then return v.enum end local o={} for i,x in ipairs(v) do o[i]=show(x) end return "["..table.concat(o,",").."]" elseif type(v)=="number" then return string.format("%.17g",v) elseif type(v)=="boolean" then return tostring(v) else return string.format("%q",tostring(v)) end end
local cfm={} cfm.__index=cfm cfm.__mul=function(a,b) return b.one and a or a.one and b or setmetatable({a,b},cfm) end
local CFrame={new=function(...) return setmetatable({...},cfm) end}; CFrame.identity=setmetatable({one=true},cfm)
local pack=function(...) return {...} end
local Vector3,Vector2,NumberRange={new=pack},{new=pack},{new=pack}; local NumberSequenceKeypoint={new=pack}; local NumberSequence={new=function(k) return k end}; local ColorSequence=NumberSequence; local ColorSequenceKeypoint={new=function(t,c) return {t,c[1],c[2],c[3]} end}; local Color3={fromRGB=pack}
local Enum=setmetatable({},{__index=function(_,c) return setmetatable({},{__index=function(_,k) return {enum=string.format("%q",c.."."..k)} end}) end})
local ALL={}; local Instance={new=function(c) local o={Class=c,CFrame=CFrame.identity}; o.Destroy=function() end; table.insert(ALL,o); return o end}
local task={delay=function(_,f) f() end}; local warn=print; local bursts=0
'''
src = open(F).read(); nam = re.search(r'^return (\w+)', src, re.M)[1]; src = re.sub(r'^return \w+\s*$', '', src, flags=re.M); src = re.sub(r'^local PIC = require.*$', 'local PIC = setmetatable({}, { __index = function() return "" end })', src, flags=re.M)
END = f'''
local limbs={{}}; local root={{CFrame=CFrame.identity,Parent={{FindFirstChild=function(_,k) limbs[k]=limbs[k] or {{limb=k,CFrame=CFrame.identity}}; return limbs[k] end}}}}
local fx={nam}.new(root); local id={{}}; for i,o in ipairs(fx.objects) do id[o]=i end
for i,o in ipairs(fx.objects) do print("H\\t"..i.."\\t"..show(o.CFrame).."\\t"..tostring(o.Parent.limb)) end
for _,e in ipairs(fx.emitters) do local t={{}}; for k,v in pairs(e) do if type(v)~="function" and k~="Parent" and k~="Attachment0" and k~="Attachment1" and k~="CFrame" then table.insert(t,string.format("%q",k)..":"..show(v)) end end print("E\\t"..id[e.Parent].."\\t{{"..table.concat(t,",").."}}") end
for _,b in ipairs(fx.bursts) do b[1].Emit=function() bursts+=1 end end; fx:Emit(); print("B\\t"..bursts.."\\t"..#fx.bursts); fx:SetEnabled(false); fx:Destroy()
'''
open(tmp + '/t.luau', 'w').write(MOCK + src + END); r = subprocess.run([L, tmp + '/t.luau'], capture_output=True, text=True, timeout=60); bad = []
if r.returncode or not r.stdout: print('RUN FAILED', (r.stdout + r.stderr)[:600]); sys.exit(1)
rows = [l.split('\t') for l in r.stdout.splitlines()]; got = [json.loads(l[2]) for l in rows if l[0] == 'E']; H = {int(l[1]): (json.loads(l[2]), l[3]) for l in rows if l[0] == 'H'}; hid = [int(l[1]) for l in rows if l[0] == 'E']
I, E, CLS, DEF, new = G['I'], G['E'], G['CLS'], G['DEF'], G['new']; ids = [i for i in G['keep'] if I[i]['cls'] == 'ParticleEmitter' or all(I[i]['props'].get(a, {}).get('ref') in I for a in ('Attachment0', 'Attachment1'))]
if len(got) != len(ids): bad.append(f'{len(got)} layers instead of {len(ids)}')
near = lambda a, b, t=1e-4: abs(a - b) <= t * max(1, abs(a), abs(b)); vals = 0
def same(a, b, t=1e-4): return (len(a) == len(b) and all(same(x, y, t) for x, y in zip(a, b))) if isinstance(a, list) and isinstance(b, list) else near(float(a), float(b), t)
def cur(s, w):   # curve sampled at every key of both
    def at(k, t, c):
        for a, b in zip(k, k[1:]):
            if a[0] <= t <= b[0]: f = (t - a[0]) / (b[0] - a[0]) if b[0] > a[0] else 1; return (a[c] if c < len(a) else 0) * (1 - f) + (b[c] if c < len(b) else 0) * f
        return k[-1][c] if c < len(k[-1]) else 0
    return lambda t: [at(s, t, c) for c in range(1, w)]
for g, i, h in zip(got, ids, hid):
    p, beam = new[i], I[i]['cls'] == 'Beam'
    keys = ['Width0', 'Width1', 'CurveSize0', 'CurveSize1', 'TextureLength', 'TextureSpeed', 'LightEmission', 'LightInfluence', 'Brightness', 'ZOffset', 'Segments', 'FaceCamera', 'TextureMode'] if beam else ['Lifetime', 'Speed', 'Rate', *DEF]
    for k in keys:
        v = p.get(k, DEF.get(k)); w = g.get(k, DEF.get(k)); vals += 1
        if v is None: continue
        if k in E: ok = v >= len(E[k]) or (w == v if isinstance(w, int) else w == f'{CLS[k]}.{E[k][v]}')
        else: ok = same(v, w) if not isinstance(v, bool) else v == w
        if not ok: bad.append(f'{G["name"](i)} {k}: {v} != {w}')
    for k, w, t in (('Transparency', 3, 1e-3), ('Color', 4, .003), *(() if beam else (('Size', 3, 1e-3), ('Squash', 3, 1e-3)))):
        a = p.get(k); b = g.get(k) or [[0, 0, 0], [1, 0, 0]]; vals += 1
        if not a: continue
        if k == 'Color': a = [[x[0], *[min(1, max(0, y)) for y in x[1:4]]] for x in a]; b = [[x[0], *[y / 255 for y in x[1:]]] for x in b]
        fa, fb = cur(a, w), cur(b, w)
        if len({x[0] for x in a}) < len(a): ok = len(a) == len(b) and same([x[1] for x in a], [x[1] for x in b], t) or len({x[1] for x in a}) == 1   # doubled keys: compare them directly
        else: ok = all(same(fa(x[0]), fb(x[0]), t) for x in a)
        if not ok: bad.append(f'{G["name"](i)} curve {k}')
    if str(re.findall(r'\d+', str(p.get('Texture')))[-1:]) != str(re.findall(r'\d+', g['Texture'])[-1:]) and p.get('Texture') and not p['Texture'].startswith('vfxkit://'): bad.append('texture ' + G['name'](i))
mat = lambda c: [1-2*(c[4]**2+c[5]**2), 2*(c[3]*c[4]-c[5]*c[6]), 2*(c[3]*c[5]+c[4]*c[6]), 2*(c[3]*c[4]+c[5]*c[6]), 1-2*(c[3]**2+c[5]**2), 2*(c[4]*c[5]-c[3]*c[6]), 2*(c[3]*c[5]-c[4]*c[6]), 2*(c[4]*c[5]+c[3]*c[6]), 1-2*(c[3]**2+c[4]**2)]
flat = lambda c: c if len(c) == 7 else flat(c[-1]) if isinstance(c[-1], list) else c
for i, h in G['hosts'].items():
    b = G['limb'](i) if H[h][1] != 'nil' else None; w = G['mul'](G['inv'](G['world'](b)) if b else G['O'], G['world'](i)); c = flat(H[h][0])
    if len(c) != 7 or not all(near(x * G['sc'], y, 2e-3) for x, y in zip(w['pos'], c)) or not all(abs(x - y) < 2e-3 for x, y in zip(w['rot'], mat(c))): bad.append(f'place {h}')
ani = F.replace('.luau', '_Anim.luau'); poses = 0
if os.path.exists(ani):
    ks = next(x for x in I.values() if x['cls'] == 'KeyframeSequence'); under = lambda x: [(I[y]['props'], x['props']['Name']) for y in x['kids'] if I[y]['cls'] == 'Pose'] ; A = {}
    for k in ks['kids']:
        todo = [I[k]]
        while todo:
            x = todo.pop()
            for y in x['kids']:
                if I[y]['cls'] == 'Pose': A.setdefault((float('%.5g' % I[k]['props'].get('Time', 0)), I[y]['props']['Name']), []).append(I[y]['props']['CFrame']); todo.append(I[y])
    for row in re.findall(r'^\t\{([\d.e-]+),\{(.*)\}\}', open(ani).read(), re.M):
        for nm, c in re.findall(r'\{"([^"]*)","[^"]*",[^,]+,\d+,\d+,([^{}]*)\}', row[1]):
            c = [float(x) for x in c.split(',')]; poses += 1
            if not any(all(near(x, y, 1e-3) for x, y in zip(w['pos'], c)) and all(abs(x - y) < 2e-3 for x, y in zip(w['rot'], mat(c))) for w in A.get((float(row[0]), nm), [])): bad.append(f'pose {row[0]} {nm}')
    if poses != sum(map(len, A.values())): bad.append(f'{poses} poses instead of {sum(map(len, A.values()))}')
B = next(l for l in rows if l[0] == 'B'); print(os.path.basename(F), 'OK' if not bad else 'DIFFERENT', f'{len(got)} layers, {vals} values compared, {len(H)} places ({sum(1 for h in H.values() if h[1] != "nil")} on limbs), bursts {B[1]}/{B[2]}, {poses} poses'); [print('  ', b) for b in bad[:12]]; sys.exit(bool(bad))
