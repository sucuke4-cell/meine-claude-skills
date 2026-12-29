#!/usr/bin/env python3
"""combat_luau.py <out.luau> <folder with model json> [more folders] [--name CombatPack]: puts many effects (combat_set.py, combat_moves.py) into ONE Roblox module.
  local Pack = require(module); Pack.Pictures.star_many = "123456" (asset ids after the upload; layers without a picture are left out and named once)
  local fx = Pack.play("NovaPop", CFrame.new(hit), {Scale = 1, Quality = 1, Parent = workspace})   -- look direction = -Z; loops run until fx:Stop()
options.SoundKit = require(the module of sfx_library.py) plays the matching sounds too (combat_sounds.py says which).
Quality .5 halves the counts and leaves the main shapes alone. No textures and no foreign ids inside."""
import json, sys, os, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from combat_sounds import row as sounds
args = [a for a in sys.argv[1:]]; NAME = args.pop(args.index('--name') + 1) if '--name' in args else 'CombatPack'; args = [a for a in args if a != '--name']
n = lambda x: '%.4g' % x
def val(v):
    if isinstance(v, bool): return 'true' if v else 'false'
    if isinstance(v, (int, float)): return n(v)
    if isinstance(v, str): return json.dumps(v)
    return '{' + ','.join(val(x) for x in v) + '}'
KEEP = dict(Brightness=1, LightEmission=0, ZOffset=0, Orientation=0, EmissionDirection=1, Drag=0, SpreadAngle=[0, 0], Acceleration=[0, 0, 0], Rotation=[0, 0], RotSpeed=[0, 0], FlipbookLayout=0, FlipbookMode=0, FlipbookStartRandom=False, Shape=0, ShapeStyle=0, ShapeInOut=0)
BEAM = dict(Width0=1, Width1=1, Brightness=1, LightEmission=0, CurveSize0=0, CurveSize1=0, TextureLength=1, TextureSpeed=0, ZOffset=0, Segments=10)
seq = lambda s: [[k[0], k[1]] for k in s]; same = lambda a, b: abs(a - b) < 1e-9 if isinstance(a, (int, float)) and not isinstance(a, bool) else list(a) == list(b) if isinstance(a, list) else a == b
def effect(I):
    root = next(k for k, v in I.items() if v['cls'] == 'Part' and v['props']['Name'] == 'Root'); hosts, layers, idx = [], [], {}
    for k, v in I.items():
        p = v['props']
        if v['cls'] == 'Attachment' or v['cls'] == 'Part' and k != root: idx[int(k)] = len(hosts) + 1; hosts.append([*p['CFrame']['pos'], *([] if p['CFrame']['rot'] == [1, 0, 0, 0, 1, 0, 0, 0, 1] else p['CFrame']['rot'])] if v['cls'] == 'Attachment' else dict(at=p['CFrame']['pos'], size=p['size']))
    for v in I.values():
        p = v['props']
        if v['cls'] == 'ParticleEmitter':
            a = p['AttributesSerialize']; q = {k: p[k] for k, d in KEEP.items() if k in p and not same(p[k], d)}; q.update(h=idx[v['parent']], t=p['Own'], L=p['Lifetime'], S=seq(p['Size']), T=seq(p['Transparency']), C=[[c[0], *[round(x * 255) for x in c[1:4]]] for c in p['Color']], V=p['Speed'])
            if any(s[1] for s in p['Squash']): q['Q'] = p['Squash'][0][1]
            if p['Enabled'] and p['Rate'] > 0: q['r'] = p['Rate']
            else: q['n'] = a['EmitCount']; q.update({'d': a['EmitDelay']} if a['EmitDelay'] else {})
            layers.append(q)
        elif v['cls'] == 'Beam': layers.append(dict({k: p[k] for k, d in BEAM.items() if k in p and not same(p[k], d)}, a=idx[p['Attachment0']['ref']], b=idx[p['Attachment1']['ref']], t=p['Own'], T=seq(p['Transparency']), C=[[c[0], *[round(x * 255) for x in c[1:4]]] for c in p['Color']]))
    row = lambda d: '{' + ','.join(f'{k}={val(x)}' for k, x in d.items()) + '}'
    return '{hosts={' + ','.join(row(h) if isinstance(h, dict) else val(h) for h in hosts) + '},layers={' + ','.join(row(q) for q in layers) + '}}', {q['t'] for q in layers}
RUN = r'''--!strict
-- %s: %d own effects, written by tools/combat_luau.py. Fill Pictures with your asset ids, then Pack.play(name, cframe, options).
local Debris = game:GetService("Debris")
local Pack = {}
Pack.Pictures = {
%s
} :: { [string]: string }
local Data: { [string]: any } = {
%s
}
local ENUMS: { [string]: any } = {
	Orientation = { [0] = Enum.ParticleOrientation.FacingCamera, Enum.ParticleOrientation.FacingCameraWorldUp, Enum.ParticleOrientation.VelocityParallel, Enum.ParticleOrientation.VelocityPerpendicular },
	EmissionDirection = { [0] = Enum.NormalId.Right, Enum.NormalId.Top, Enum.NormalId.Back, Enum.NormalId.Left, Enum.NormalId.Bottom, Enum.NormalId.Front },
	FlipbookLayout = { [0] = Enum.ParticleFlipbookLayout.None, Enum.ParticleFlipbookLayout.Grid2x2, Enum.ParticleFlipbookLayout.Grid4x4, Enum.ParticleFlipbookLayout.Grid8x8 },
	FlipbookMode = { [0] = Enum.ParticleFlipbookMode.Loop, Enum.ParticleFlipbookMode.OneShot, Enum.ParticleFlipbookMode.PingPong, Enum.ParticleFlipbookMode.Random },
	Shape = { [0] = Enum.ParticleEmitterShape.Box, Enum.ParticleEmitterShape.Sphere, Enum.ParticleEmitterShape.Cylinder, Enum.ParticleEmitterShape.Disc },
	ShapeStyle = { [0] = Enum.ParticleEmitterShapeStyle.Volume, Enum.ParticleEmitterShapeStyle.Surface },
	ShapeInOut = { [0] = Enum.ParticleEmitterShapeInOut.Outward, Enum.ParticleEmitterShapeInOut.Inward, Enum.ParticleEmitterShapeInOut.InAndOut },
}
local PLAIN = { "Brightness", "LightEmission", "ZOffset", "Drag", "FlipbookStartRandom" }
local BEAM = { "Brightness", "LightEmission", "ZOffset", "TextureSpeed", "Segments" }
local BEAM_SIZE = { "Width0", "Width1", "CurveSize0", "CurveSize1", "TextureLength" }
local warned: { [string]: boolean } = {}
local function numbers(rows: any, k: number): NumberSequence
	local keys: { NumberSequenceKeypoint } = {}
	for i, r in rows do keys[i] = NumberSequenceKeypoint.new(r[1], r[2] * k) end
	return NumberSequence.new(keys)
end
local function colours(rows: any): ColorSequence
	local keys: { ColorSequenceKeypoint } = {}
	for i, r in rows do keys[i] = ColorSequenceKeypoint.new(r[1], Color3.fromRGB(r[2], r[3], r[4])) end
	return ColorSequence.new(keys)
end
local function picture(name: string): string?
	local id = Pack.Pictures[name]
	if id and id ~= "" then return if string.find(id, "://", 1, true) then id else "rbxassetid://" .. id end
	if not warned[name] then warned[name] = true; warn("%s: picture missing: " .. name) end
	return nil
end
export type Options = { Scale: number?, Quality: number?, Parent: Instance?, SoundKit: any?, Volume: number? }
export type Running = { Part: BasePart, Stop: (self: Running) -> () }
function Pack.names(): { string }
	local list = {}
	for name in Data do table.insert(list, name) end
	table.sort(list)
	return list
end
function Pack.play(name: string, where: CFrame, options: Options?): Running?
	local data = Data[name]
	if not data then warn("%s: no effect called " .. tostring(name)); return nil end
	local o: Options = options or {}
	local scale, quality = o.Scale or 1, math.clamp(o.Quality or 1, 0.1, 1)
	local function holder(size: Vector3, cframe: CFrame): Part
		local part = Instance.new("Part")
		part.Anchored, part.CanCollide, part.CanTouch, part.CanQuery, part.CastShadow, part.Transparency = true, false, false, false, false, 1
		part.Size, part.CFrame, part.Name = size, cframe, name
		return part
	end
	local root = holder(Vector3.one * 0.2, where)
	local hosts: { Instance } = {}
	for i, h in data.hosts do
		if h.size then
			local area = holder(Vector3.new(h.size[1], h.size[2], h.size[3]) * scale, where * CFrame.new(h.at[1] * scale, h.at[2] * scale, h.at[3] * scale))
			area.Parent = root
			hosts[i] = area
		else
			local at = Instance.new("Attachment")
			local x, y, z = h[1] * scale, h[2] * scale, h[3] * scale
			at.CFrame = if h[4] then CFrame.new(x, y, z, h[4], h[5], h[6], h[7], h[8], h[9], h[10], h[11], h[12]) else CFrame.new(x, y, z)
			at.Parent = root
			hosts[i] = at
		end
	end
	local bursts: { { emitter: ParticleEmitter, count: number, delay: number } } = {}
	local loops: { ParticleEmitter | Beam } = {}
	local last = 0
	for _, q in data.layers do
		local texture = picture(q.t)
		if not texture then continue end
		if q.a then
			local beam = Instance.new("Beam")
			for _, k in BEAM do if q[k] ~= nil then (beam :: any)[k] = q[k] end end
			for _, k in BEAM_SIZE do (beam :: any)[k] = (q[k] or if k == "CurveSize0" or k == "CurveSize1" then 0 else 1) * scale end
			beam.Texture, beam.Color, beam.Transparency, beam.LightInfluence, beam.FaceCamera, beam.TextureMode = texture, colours(q.C), numbers(q.T, 1), 0, true, Enum.TextureMode.Stretch
			beam.Attachment0, beam.Attachment1 = hosts[q.a] :: Attachment, hosts[q.b] :: Attachment
			beam.Parent = root
			table.insert(loops, beam)
			continue
		end
		local e = Instance.new("ParticleEmitter")
		e.Enabled = false
		for _, k in PLAIN do if q[k] ~= nil then (e :: any)[k] = q[k] end end
		for k, list in ENUMS do if q[k] then (e :: any)[k] = list[q[k]] end end
		e.Texture, e.LightInfluence, e.LockedToPart = texture, 0, false
		e.Color, e.Transparency, e.Size = colours(q.C), numbers(q.T, 1), numbers(q.S, scale)
		e.Lifetime, e.Speed = NumberRange.new(q.L[1], q.L[2]), NumberRange.new(q.V[1] * scale, q.V[2] * scale)
		if q.Q then e.Squash = NumberSequence.new(q.Q :: number) end
		if q.SpreadAngle then e.SpreadAngle = Vector2.new(q.SpreadAngle[1], q.SpreadAngle[2]) end
		if q.Acceleration then e.Acceleration = Vector3.new(q.Acceleration[1], q.Acceleration[2], q.Acceleration[3]) * scale end
		if q.Rotation then e.Rotation = NumberRange.new(q.Rotation[1], q.Rotation[2]) end
		if q.RotSpeed then e.RotSpeed = NumberRange.new(q.RotSpeed[1], q.RotSpeed[2]) end
		e.Parent = hosts[q.h]
		if q.r then
			e.Rate, e.Enabled = q.r * quality, true
			table.insert(loops, e)
		else
			e.Rate = 0
			local count = if q.n > 3 then math.max(2, math.round(q.n * quality)) else q.n
			table.insert(bursts, { emitter = e, count = count, delay = q.d or 0 })
		end
		last = math.max(last, (q.d or 0) + q.L[2])
	end
	root.Parent = o.Parent or workspace
	local kit, playing, stopped = o.SoundKit, {} :: { any }, false
	if kit and data.sounds then
		last = math.max(last, 3) -- a sound needs longer than the picture
		for _, s in data.sounds do
			task.delay(s[2], function()
				if stopped or not root.Parent then return end
				local sound = kit.play(s[1], root, s[3] * (o.Volume or 1), s[4])
				if sound and sound.Looped then table.insert(playing, sound) end
			end)
		end
	end
	for _, b in bursts do
		if b.delay > 0 then task.delay(b.delay, function() if b.emitter.Parent then b.emitter:Emit(b.count) end end) else b.emitter:Emit(b.count) end
	end
	local running = { Part = root } :: any
	function running.Stop()
		stopped = true
		if kit then for _, sound in playing do kit.stop(sound) end end
		for _, l in loops do l.Enabled = false end
		Debris:AddItem(root, last + 0.2)
	end
	if #loops == 0 then Debris:AddItem(root, last + 0.3) end
	return running :: Running
end
return Pack
'''
if __name__ == '__main__':
    out, rows, pics = args[0], [], set()
    for d in args[1:]:
        for f in sorted(glob.glob(d + '/*.json')): r, t = effect(json.load(open(f))['inst']); nm = os.path.basename(f)[:-5]; z = sounds(nm); rows.append(f'\t{nm}={r[:-1]}' + (',sounds={' + ','.join('{"%s",%s,%s,%s}' % (a, n(b), n(c), val(d)) for a, b, c, d in z) + '}' if z else '') + '},'); pics |= t
    s = RUN.replace('%s', '\x01').replace('%d', '\x02'); s = s.replace('\x01', NAME, 1).replace('\x02', str(len(rows)), 1).replace('\x01', '\n'.join(f'\t{p} = "",' for p in sorted(pics)), 1).replace('\x01', '\n'.join(rows), 1).replace('\x01', NAME)
    open(out, 'w').write(s); print(len(rows), 'effects,', len(pics), 'pictures,', len(s) // 1024, 'KB')
