#!/usr/bin/env python3
"""vfx_to_luau.py <model.json> <out.luau> [--name Aura] [--only regex] [--hue "#ff3030"] [--scale 1.5] [--mobile] [--pictures] [--json out.json]
Turns the effect of a model (json from rbxm_read.py, or one written by vfx_recipe.py) into ONE Luau module that rebuilds it 1:1:
  local fx = require(module).new(parentPart, offsetCFrame)   fx:Emit()  fx:SetEnabled(false)  fx:Destroy()
--hue keeps every light/dark step and only turns the colour; --mobile halves rates and drops layers nobody sees. --json writes the changed model for preview/play.mjs.
--pictures: a picture that is not uploaded yet is not left empty but taken by its name from a module Pictures (script.Parent.Parent.Pictures), so the id has to be written down only once.
Layers on body parts follow the same limb (R6 and R15). A KeyframeSequence in the model is written to <out>_Anim.luau. Prove it with verify_luau.py."""
import os, json, sys, re, colorsys, copy, math, collections
A = sys.argv; opt = lambda k, d=None: A[A.index(k) + 1] if k in A else d
D = json.load(open(A[1])); I = {int(k): {**v, 'id': int(k), 'parent': int(v['parent'] or 0)} for k, v in D['inst'].items()}; only = opt('--only'); hue = opt('--hue'); sc = float(opt('--scale', 1)); mob = '--mobile' in A
n = lambda x: ('%.5g' % x) if abs(x) < 1e6 else ('%d' % x)
E = dict(Orientation=['FacingCamera', 'FacingCameraWorldUp', 'VelocityParallel', 'VelocityPerpendicular'], EmissionDirection=['Right', 'Top', 'Back', 'Left', 'Bottom', 'Front'], FlipbookLayout=['None', 'Grid2x2', 'Grid4x4', 'Grid8x8', 'Custom'], FlipbookMode=['Loop', 'OneShot', 'PingPong', 'Random'], Shape=['Box', 'Sphere', 'Cylinder', 'Disc'], ShapeStyle=['Volume', 'Surface'], ShapeInOut=['Outward', 'Inward', 'InAndOut'], TextureMode=['Stretch', 'Wrap', 'Static'])
CLS = dict(Orientation='ParticleOrientation', EmissionDirection='NormalId', FlipbookLayout='ParticleFlipbookLayout', FlipbookMode='ParticleFlipbookMode', Shape='ParticleEmitterShape', ShapeStyle='ParticleEmitterShapeStyle', ShapeInOut='ParticleEmitterShapeInOut', TextureMode='TextureMode')
DEF = dict(Orientation=0, EmissionDirection=1, FlipbookLayout=0, FlipbookMode=0, Shape=0, ShapeStyle=0, ShapeInOut=0, LightEmission=0, LightInfluence=0, Brightness=1, ZOffset=0, Drag=0, VelocityInheritance=0, TimeScale=1, LockedToPart=False, Enabled=True, RotSpeed=[0, 0], Rotation=[0, 0], SpreadAngle=[0, 0], Acceleration=[0, 0, 0], FlipbookFramerate=[1, 1], FlipbookStartRandom=False, WindAffectsDrag=False, ShapePartial=1, FlipbookBlendFrames=False, FlipbookSizeX=1, FlipbookSizeY=1)
def turn(c):
    if not hue: return c
    t = [int(hue[i:i + 2], 16) / 255 for i in (1, 3, 5)]; th, ts, _ = colorsys.rgb_to_hsv(*t); h, s, v = colorsys.rgb_to_hsv(*[min(1, max(0, x)) for x in c]); return list(colorsys.hsv_to_rgb(th, min(1, s * (.35 + .65 * ts) if s > .02 else 0), v ** .55 if .02 < th < .2 else v))   # dark orange would look brown
def change(p, beam=False):
    p = copy.deepcopy(p); p['Color'] = [[k[0], *[round(x, 4) for x in turn(k[1:4])]] for k in p['Color']]
    if sc != 1:
        if beam:
            for k in ('Width0', 'Width1', 'CurveSize0', 'CurveSize1'): p[k] = p.get(k, 0) * sc
            if p.get('TextureMode'): p['TextureLength'] = p.get('TextureLength', 1) * sc
        else:
            p['Size'] = [[k[0], k[1] * sc, (k[2] if len(k) > 2 else 0) * sc] for k in p['Size']]; p['Speed'] = [x * sc for x in p['Speed']]; p['Acceleration'] = [x * sc for x in p.get('Acceleration', [0, 0, 0])]
    if mob and not beam: p['Rate'] = min(100, p['Rate'] * (.5 if p['Rate'] > 4 else 1))
    return p
numseq = lambda s: f'N{{{",".join("{" + ",".join(n(x) for x in (k[:3] if len(k) > 2 and k[2] else k[:2])) + "}" for k in s)}}}' if len({(k[1], k[2] if len(k) > 2 else 0) for k in s}) > 1 or (len(s[0]) > 2 and s[0][2]) else f'N{{{{0,{n(s[0][1])}}},{{1,{n(s[0][1])}}}}}'
colseq = lambda s: 'C{' + ','.join('{%s,%d,%d,%d}' % (n(k[0]), *[round(min(1, max(0, x)) * 255) for x in k[1:4]]) for k in (s if len({tuple(k[1:4]) for k in s}) > 1 else [[0, *s[0][1:4]], [1, *s[0][1:4]]])) + '}'
NAMES = re.findall(r'^\t(\w+) = "(?:rbxassetid://\d+)?"', open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'src', 'VfxKit', 'Textures.luau')).read(), re.M) if '--pictures' in A else []; asked = set()
def picture(p):
    if not NAMES: return '""'
    q = NAMES[int(p['Texture'].split('//')[1])]; asked.add(q); return f'PIC.{q}'
def props(p, beam=False):
    o = []; add = lambda k, v: o.append(f'{k}={v}'); add('Texture', picture(p) if str(p.get('Texture')).startswith('vfxkit://') else json.dumps('rbxassetid://' + (re.findall(r'\d+', str(p.get('Texture')) or '') or ['0'])[-1])); add('Color', colseq(p['Color'])); add('Transparency', numseq(p['Transparency']))
    if beam:
        for k in ('Width0', 'Width1', 'CurveSize0', 'CurveSize1', 'TextureLength', 'TextureSpeed', 'LightEmission', 'LightInfluence', 'Brightness', 'ZOffset', 'Segments'): add(k, n(p.get(k, 1 if k == 'Brightness' else 0)))
        add('TextureMode', 'Enum.TextureMode.' + E['TextureMode'][p.get('TextureMode', 0)]); add('FaceCamera', str(bool(p.get('FaceCamera'))).lower()); return ','.join(o)
    add('Size', numseq(p['Size'])); add('Lifetime', f'R({n(p["Lifetime"][0])},{n(p["Lifetime"][1])})'); add('Speed', f'R({n(p["Speed"][0])},{n(p["Speed"][1])})'); add('Rate', n(p['Rate']))
    if any(k[1] or (len(k) > 2 and k[2]) for k in p.get('Squash', [])): add('Squash', numseq(p['Squash']))
    for k, d in DEF.items():
        v = p.get(k, d)
        if v == d or v is None: continue
        if k in E: v < len(E[k]) and add(k, f'Enum.{CLS[k]}.{E[k][v]}')
        elif k in ('RotSpeed', 'Rotation', 'FlipbookFramerate'): add(k, f'R({n(v[0])},{n(v[1])})')
        elif k == 'SpreadAngle': add(k, f'Vector2.new({n(v[0])},{n(v[1])})')
        elif k == 'Acceleration': add(k, f'Vector3.new({",".join(map(n, v))})')
        elif isinstance(v, bool): add(k, str(v).lower())
        else: add(k, n(v))
    return ','.join(o)
def mul(a, b):
    R, S = a['rot'], b['rot']; return dict(pos=[a['pos'][i] + sum(R[i*3+j] * b['pos'][j] for j in range(3)) for i in range(3)], rot=[sum(R[i*3+k] * S[k*3+j] for k in range(3)) for i in range(3) for j in range(3)])
def inv(a): R = a['rot']; T = [R[j*3+i] for i in range(3) for j in range(3)]; return dict(pos=[-sum(T[i*3+j] * a['pos'][j] for j in range(3)) for i in range(3)], rot=T)
def quat(r):
    t = r[0] + r[4] + r[8]
    if t > 0: s = math.sqrt(t + 1) * 2; q = [(r[7] - r[5]) / s, (r[2] - r[6]) / s, (r[3] - r[1]) / s, s / 4]
    else:
        i = max(range(3), key=lambda k: r[k * 4]); j, k = (i + 1) % 3, (i + 2) % 3; s = math.sqrt(max(1e-12, r[i*4] - r[j*4] - r[k*4] + 1)) * 2; q = [0] * 4
        q[i] = s / 4; q[j] = (r[j*3+i] + r[i*3+j]) / s; q[k] = (r[k*3+i] + r[i*3+k]) / s; q[3] = (r[k*3+j] - r[j*3+k]) / s
    return q
cf = lambda c: ','.join(n(round(x, 5) + 0.0) for x in c['pos'] + quat(c['rot']))
ONE = dict(pos=[0, 0, 0], rot=[1, 0, 0, 0, 1, 0, 0, 0, 1])
def world(i):
    if i not in I: return ONE
    v = I[i]; c = v['props'].get('CFrame'); return mul(world(v['parent']), c) if v['cls'] == 'Attachment' else c if c else world(v['parent'])
def name(i): return '/'.join(str(I[x]['props'].get('Name')) for x in (I[i]['parent'], i) if x in I)
em = [i for i, v in I.items() if v['cls'] in ('ParticleEmitter', 'Beam') and (not only or re.search(only, name(i) + '/' + name(I[i]['parent'])))]; seen = set(); keep = []
for i in em:   # mobile: skip exact doubles and layers with almost no opacity
    p = I[i]['props']
    if mob and I[i]['cls'] == 'ParticleEmitter':
        le = p.get('LightEmission', 0); s = (I[i]['parent'], p.get('Texture'), p.get('Orientation'), p.get('ZOffset', 0) < 0, le < 0, le >= .95, p.get('Brightness', 1) > .5, round(math.log2(max(.01, max(k[1] for k in p['Size'])))))
        if s in seen or (1 - min(k[1] for k in p['Transparency'])) * max(1, p.get('Brightness', 1)) < .15: continue
        seen.add(s)
    keep.append(i)
roots = [v for v in I.values() if v['props'].get('Name') == 'HumanoidRootPart'] or [I[I[i]['parent']] for i in keep[:1]]; O = inv(world(roots[0]['id'])); hosts, out, new = {}, [], {}
LIMB = ('Head', 'Torso', 'Left Arm', 'Right Arm', 'Left Leg', 'Right Leg')
def limb(i):   # nearest body part this place hangs on
    while i in I and I[i]['cls'] != 'Model':
        if I[i]['props'].get('Name') in LIMB and I[i]['props'].get('CFrame'): return i
        i = I[i]['parent']
def host(i):   # an emitter lives in an attachment (point) or a part (volume)
    if i in hosts: return hosts[i]
    v = I[i]; b = limb(i); b = b if b and any(I[k]['props'].get('Name') == 'HumanoidRootPart' for k in I.get(I[b]['parent'], {}).get('kids', [])) else None
    def scaled(w): return dict(pos=[x * sc for x in w['pos']], rot=w['rot'])
    w = scaled(mul(inv(world(b)) if b else O, world(i))); s = None if v['cls'] == 'Attachment' else [x * sc for x in (v['props'].get('size') or v['props'].get('Size') or [1, 1, 1])]
    if b and b not in limbs: limbs[b] = f'L[{json.dumps(I[b]["props"]["Name"])}] = L[{json.dumps(I[b]["props"]["Name"])}] or CFrame.new({cf(scaled(mul(O, world(b))))})'
    hosts[i] = len(hosts) + 1; out.append(f"H({'nil' if not s else 'Vector3.new(' + ','.join(map(n, s)) + ')'},{json.dumps(I[b]['props']['Name']) if b else 'nil'},{cf(w)})  -- {hosts[i]} {str(v['props'].get('Name'))[:40]}"); return hosts[i]
limbs = {}
body = []
for i in keep:
    v = I[i]; b = v['cls'] == 'Beam'; p = change(v['props'], b); at = v['props'].get('AttributesSerialize') or {}; new[i] = p; nm = json.dumps(str(p.get('Name'))[:40])
    if b:
        a0, a1 = p.get('Attachment0', {}).get('ref'), p.get('Attachment1', {}).get('ref')
        if a0 in I and a1 in I: body.append(f'B({host(a0)},{host(a1)},{nm},{{{props(p, True)}}})')
    else: body.append(f'P({host(v["parent"])},{nm},{n(at.get("EmitCount") or 0)},{n(at.get("EmitDelay") or 0)},{{{props(p)}}})')
nam = re.sub(r'\W', '', opt('--name', 'Effect'))
nl = len(body); tabs = collections.Counter(b[b.index(',{') + 1:-1] for b in body); tabs = [t for t, c in tabs.items() if c > 1]; tix = {t: k + 1 for k, t in enumerate(tabs)}
body = '\n\t'.join(b[:b.index(',{') + 1] + (f'T[{tix[b[b.index(",{") + 1:-1]]}]' if b[b.index(',{') + 1:-1] in tix else b[b.index(',{') + 1:-1]) + ')' for b in body); body = '\n\t'.join(tabs) + '\0' + body; cnt = collections.Counter(re.findall(r'[NC]\{(?:\{[^{}]*\},?)+\}', body)); sh = [q for q, c in cnt.items() if c > 1 and len(q) > 14]
ix = {q: f'S[{k + 1}]' for k, q in enumerate(sh)}; body = re.sub(r'[NC]\{(?:\{[^{}]*\},?)+\}', lambda m: ix.get(m[0], m[0]), body)
tabs, body = body.split('\0'); tabs = tabs.replace('\n\t', ',\n\t')
pic = 'local PIC = require(script.Parent.Parent.Pictures) :: { [string]: string } -- pictures: ' + ', '.join(sorted(asked)) + '\n' if asked else ''
src = f'''--!nonstrict
-- {nam}: written by vfx_to_luau.py ({nl} layers). Usage: local fx = require(script).new(rootPart); fx:Emit(); fx:SetEnabled(false); fx:Destroy()
{pic}local {nam} = {{}}
{nam}.__index = {nam}
local R = NumberRange.new
local function N(t) local k = {{}}; for i, v in ipairs(t) do k[i] = NumberSequenceKeypoint.new(v[1], v[2], v[3] or 0) end; return NumberSequence.new(k) end
local function C(t) local k = {{}}; for i, v in ipairs(t) do k[i] = ColorSequenceKeypoint.new(v[1], Color3.fromRGB(v[2], v[3], v[4])) end; return ColorSequence.new(k) end
local function set(o, t) for k, v in pairs(t) do local ok, e = pcall(function() o[k] = v end); if not ok then warn("{nam}", o.Name, k, e) end end end
local S = {{ -- shared curves
	''' + ',\n\t'.join(sh) + f'''
}}
local T = {{ -- layers used more than once
	{tabs}
}}
local R15 = {{ Torso = "UpperTorso", ["Left Arm"] = "LeftUpperArm", ["Right Arm"] = "RightUpperArm", ["Left Leg"] = "LeftUpperLeg", ["Right Leg"] = "RightUpperLeg" }}
local L: {{ [string]: CFrame }} = {{}} -- where the limbs were in the original
''' + '\n'.join(limbs.values()) + f'''
function {nam}.new(root: BasePart, offset: CFrame?)
	local self = setmetatable({{ emitters = {{}}, bursts = {{}}, objects = {{}}, alive = true }}, {nam})
	local base = offset or CFrame.identity
	local hosts: {{ any }} = {{}}
	local function H(size: Vector3?, limb: string?, ...)
		local cf, o, to = CFrame.new(...), nil, root
		local part = limb and root.Parent and (root.Parent:FindFirstChild(limb) or root.Parent:FindFirstChild(R15[limb] or limb))
		if part then to = part elseif limb then cf = base * L[limb] * cf else cf = base * cf end
		if size then
			o = Instance.new("Part"); o.Size = size; o.Transparency = 1; o.CanCollide = false; o.CanQuery = false; o.CanTouch = false; o.Massless = true; o.CFrame = to.CFrame * cf
			local w = Instance.new("WeldConstraint"); w.Part0 = to; w.Part1 = o; w.Parent = o
		else o = Instance.new("Attachment"); o.CFrame = cf end
		o.Name = "{nam}Host"; o.Parent = to; table.insert(hosts, o); table.insert(self.objects, o)
	end
	local function P(h: number, name: string, count: number, delay: number, t)
		local e = Instance.new("ParticleEmitter"); e.Name = name; set(e, t); e.Parent = hosts[h]
		table.insert(self.emitters, e); if count > 0 then table.insert(self.bursts, {{ e, count, delay }}) end
	end
	local function B(a: number, b: number, name: string, t)
		local e = Instance.new("Beam"); e.Name = name; set(e, t); e.Attachment0 = hosts[a]; e.Attachment1 = hosts[b]; e.Parent = hosts[a]; table.insert(self.emitters, e)
	end
	-- places
	''' + '\n\t'.join(out) + '\n\t-- layers\n\t' + body + f'''
	return self
end
function {nam}:SetEnabled(on: boolean) for _, e in ipairs(self.emitters) do e.Enabled = on end end
function {nam}:Emit() for _, b in ipairs(self.bursts) do task.delay(b[3], function() if self.alive then b[1]:Emit(b[2]) end end) end end
function {nam}:Destroy() self.alive = false; for _, o in ipairs(self.objects) do o:Destroy() end end
return {nam}
'''
open(A[2], 'w').write(src); any(str(p.get('Texture')).startswith('vfxkit://') for p in new.values()) and not NAMES and print('NOTE: pictures without an id are empty in the module; upload them, paste the ids into Textures.luau, run vfx_recipe.py and this again')
print(nl, 'layers of', len(em), len(src) // 1024, 'KB; particles alive about', round(sum(p['Rate'] * p['Lifetime'][1] / (p.get('TimeScale') or 1) for p in new.values() if 'Rate' in p and p.get('Enabled') is not False)))
if '--json' in A:
    J = {k: v for k, v in I.items() if v['cls'] not in ('ParticleEmitter', 'Beam') or k in new}
    for k, p in new.items(): J[k] = {**I[k], 'props': p}
    json.dump(dict(roots=D['roots'], inst=J), open(opt('--json'), 'w'))
for v in I.values():
    if v['cls'] != 'KeyframeSequence': continue
    rows = []
    for k in sorted((I[x] for x in v['kids'] if I[x]['cls'] == 'Keyframe'), key=lambda k: k['props'].get('Time', 0)):
        P = []
        def walk(x, par):
            for y in x['kids']:
                if I[y]['cls'] == 'Pose': p = I[y]['props']; P.append('{%s,%s,%s,%s,%s,%s}' % (json.dumps(p['Name']), json.dumps(par), n(p.get('Weight', 1)), p.get('EasingStyle', 0), p.get('EasingDirection', 0), cf(p['CFrame']))); walk(I[y], p['Name'])
        walk(k, ''); rows.append('{%s,{%s}}' % (n(k['props'].get('Time', 0)), ','.join(P)))
    f = A[2].replace('.luau', '_Anim.luau'); open(f, "w").write("""--!nocheck
-- %s: written by vfx_to_luau.py. In Studio: local track = require(script)(humanoid.Animator); track:Play(). In a live game publish the KeyframeSequence first.
local K: { any } = {
	%s
}
return function(animator: Animator?)
	local seq = Instance.new("KeyframeSequence"); seq.Name = %s; seq.Loop = %s; seq.Priority = Enum.AnimationPriority.Action
	for _, k in ipairs(K) do
		local frame, made = Instance.new("Keyframe"), {}; frame.Time = k[1]
		for _, p in ipairs(k[2]) do
			local pose = Instance.new("Pose"); pose.Name = p[1]; pose.Weight = p[3]; pose.CFrame = CFrame.new(p[6], p[7], p[8], p[9], p[10], p[11], p[12])
			for _, e in ipairs(Enum.PoseEasingStyle:GetEnumItems()) do if e.Value == p[4] then pose.EasingStyle = e end end
			for _, e in ipairs(Enum.PoseEasingDirection:GetEnumItems()) do if e.Value == p[5] then pose.EasingDirection = e end end
			pose.Parent = made[p[2]] or frame; made[p[1]] = pose
		end
		frame.Parent = seq
	end
	if not animator then return seq end
	local a = Instance.new("Animation"); a.AnimationId = game:GetService("AnimationClipProvider"):RegisterAnimationClip(seq); return animator:LoadAnimation(a), seq
end
""" % (v['props']['Name'], ',\n\t'.join(rows), json.dumps(v['props']['Name']), str(bool(v['props'].get('Loop'))).lower())); print('animation', v['props']['Name'], len(rows), 'keyframes ->', f); break
