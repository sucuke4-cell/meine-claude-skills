-- Pieces that draw little themselves: the caster's body, what he carries, warnings, invisible harm, camera and air.
local Kit = script.Parent.Parent
local Acting = require(Kit.Acting)
local Ground = require(Kit.Ground)
local Num = require(Kit.Num)
local Figures = require(Kit.Figures)
local V3, WHITE, BLACK = Vector3.new, Color3.new(1, 1, 1), Color3.new(0, 0, 0)
local pieces: { [string]: any } = {
	act = {
		say = "The caster's body does something; `go` is the moment of the blow.",
		set = { pose = "throw", hold = 0 },
		marks = { "go", "done" },
		plan = function(c)
			local p = Acting.poses[c.pose]
			assert(p, "[MoveKit] no pose called " .. tostring(c.pose))
			c.stop = p.stop + c.hold
			c.marks = { go = p.go, done = c.stop }
		end,
	},
	carry = {
		say = "Puts one of our shapes into the caster's hand for a while: sword, umbrella (brolly), a lantern staff (staff), an anvil on a stick.",
		set = { what = "sword", size = 1, time = 2, glow = false },
		marks = { "off" },
		plan = function(c)
			c.stop = c.time
			c.marks = { off = c.time }
		end,
		draw = function(p, c, t, s)
			local hand = s.caster and (s.caster:FindFirstChild("RightHand") or s.caster:FindFirstChild("Right Arm"))
			if not hand then
				return
			end
			local k = c.size * Num.over(Num.part(t, 0, 0.16), 0.1) * (1 - Num.into(Num.part(t, c.time - 0.18, c.time)))
			local grip = hand.CFrame * CFrame.new(0, -0.15, 0) * (if c.what == "brolly" then CFrame.new(0, 2.4 * k, 0) else CFrame.Angles(0, 0, 0))
			if c.what == "staff" then -- a staff stays upright, wherever the arm goes
				local up = (Vector3.yAxis + s.dir * 0.22 + hand.CFrame.UpVector * -0.18).Unit
				local x = s.dir:Cross(up).Unit
				grip = CFrame.fromMatrix(grip.Position, x, up, x:Cross(up))
			end
			p.e:shape(c.what, grip, k, c.stuff.color, c.stuff.mat, 0)
			if c.what == "staff" then -- the light in the lantern
				local pos = (grip * CFrame.new(0.05 * k, 2.7 * k, 0)).Position
				p.e:part("Ball", CFrame.new(pos), V3(0.32, 0.4, 0.32) * k, c.color:Lerp(WHITE, 0.6), Enum.Material.Neon, 0)
				p.e:lamp(pos, c.color, 3, 18)
				p:embers("lamp", 14, CFrame.new(pos), V3(0.4, 0.4, 0.4), c.color, 4)
			end
			if c.glow then
				local tip = (grip * CFrame.new(0, 0, -4 * k)).Position
				p.e:band("glow_soft", { grip.Position, tip }, 1.8 * k, c.color, 0.35, { glow = 1, bright = 1.4 })
				p:embers("blade", 26, grip * CFrame.new(0, 0, -2 * k), V3(0.3, 0.3, 4 * k), c.color, 4)
			end
		end,
	},
	warn = {
		say = "Shows on the floor where it will hurt, from the first frame, and fills up until it does.",
		set = { radius = 10, time = 0.7, shape = "circle", wide = 8, follow = false },
		marks = { "full" },
		plan = function(c)
			c.stop = c.time
			c.marks, c.spots = { full = c.time }, { full = c.at }
			c.spot = Ground.under(c.at)
		end,
		draw = function(p, c, t)
			local k = Num.part(t, 0, c.time)
			local pop = Num.over(Num.part(t, 0, 0.12), 0.12)
			local beat = 0.5 + 0.5 * math.sin(t * (10 + 16 * k))
			if c.shape == "line" then
				local a, b = Ground.under(c.feet), c.spot
				local d = b.p - a.p
				local mid = Ground.under((a.p + b.p) / 2)
				local cf = Ground.frame(mid, d)
				p.e:flat("disc_solid", cf, c.wide * pop, c.color, 0.86 - 0.1 * beat, { long = d.Magnitude * 1.1, glow = 0.3 })
				for side = -1, 1, 2 do
					local x = cf.XVector * side * c.wide / 2 * pop
					p.e:band("spark_streak", { a.p + x + V3(0, 0.1, 0), mid.p + x + V3(0, 0.1, 0), b.p + x + V3(0, 0.1, 0) }, 0.5, c.color, 0.1, { up = mid.n, glow = 0.7, bright = 1.6 })
				end
				p.e:flat("ring_wave", cf * CFrame.new(0, 0, d.Magnitude * (0.5 - k)), c.wide * 1.1, c.color, 0.3, { long = c.wide * 0.6, glow = 0.6 })
				return
			end
			local sp = c.spot
			if c.follow and c.person and c.person.Parent and k < 0.75 then
				local root = c.person:FindFirstChild("HumanoidRootPart")
				if root then
					sp = Ground.under(root.Position)
					c.spot = sp
				end
			end
			local cf = Ground.frame(sp, Vector3.zAxis, 0.12)
			p.e:flat("disc_solid", cf, 2 * c.radius * pop, c.color, 0.88 - 0.08 * beat, { glow = 0.2 })
			p.e:flat("disc_solid", cf, 2 * c.radius * k, c.color, 0.72, { glow = 0.3, z = 0.25 })
			p.e:flat("ring_thin", cf, 2 * c.radius * 1.06 * pop, c.color:Lerp(WHITE, 0.25 * beat), 0.05, { glow = 0.6, bright = 1.8, z = 0.3 })
			p.e:flat("rays_burst", cf * CFrame.Angles(0, t * 0.9, 0), 2 * c.radius * (1.5 - 0.5 * k), c.color, 0.72, { glow = 0.8, z = 0.28 })
		end,
	},
	hunt = {
		say = "A mark on the floor runs after the person one aimed at, for `time` seconds, no faster than `speed`, and then bites into the floor (mark lock, with the place). Let the big thing follow with when = \"hunt.lock\". show: ring, shadow, eye, or hand (a giant hand hangs above it).",
		set = { time = 1.4, speed = 22, radius = 7, show = "ring", size = 8 },
		stuff = "stone",
		marks = { "lock" },
		plan = function(c, s)
			c.stop = c.time + 0.7
			c.chase = { pos = c.at, t = 0, speed = c.speed, time = c.time, who = s.target } -- the Judge runs the true one and sends the lock
		end,
		draw = function(p, c, t, s)
			local dt = math.clamp(t - (c.seen or 0), 0, 0.1)
			c.seen = t
			local spots = c.spots.lock
			local root = s.target and s.target.Parent and s.target:FindFirstChild("HumanoidRootPart")
			c.mine = c.mine or c.at
			if spots then
				c.mine = c.mine:Lerp(spots[1], math.min(1, dt * 26))
				c.shut = c.shut or t
			elseif root then
				local d = V3(root.Position.X - c.mine.X, 0, root.Position.Z - c.mine.Z)
				c.mine += if d.Magnitude > c.speed * dt then d.Unit * c.speed * dt else d
			end
			local g = Ground.under(V3(c.mine.X, c.at.Y, c.mine.Z))
			local R = c.radius
			local near = Num.part(t, 0, c.time)
			local shut = if c.shut then Num.part(t, c.shut, c.shut + 0.35) else 0
			local pop = Num.over(Num.part(t, 0, 0.18), 0.12) * (1 - 0.25 * near)
			local base = Ground.frame(g, Vector3.zAxis, 0.12)
			local beat = 0.5 + 0.5 * math.sin(t * (9 + 22 * near))
			if shut < 1 then
				p.e:flat("glow_soft", Ground.frame(g, Vector3.zAxis, 0.07), R * 3 * pop, BLACK, 0.45 + 0.55 * shut, { glow = 0, z = 0.1 })
				if c.show ~= "shadow" then
					p.e:flat("ring_thin", base, R * 2.3 * pop * (1 - 0.3 * shut), c.color:Lerp(WHITE, 0.3 * beat), 0.05 + shut, { glow = 0.7, bright = 1.8, z = 0.3 })
					for i = 0, 3 do -- four teeth that turn and close
						local cf = base * CFrame.Angles(0, i * math.pi / 2 + t * 2.4 * (1 - shut), 0) * CFrame.new(0, 0.02, -R * (1.5 - 0.55 * near - 0.5 * shut) * pop)
						p.e:flat("spark_streak", cf * CFrame.Angles(0, math.pi / 2, 0), R * 0.3, c.color:Lerp(WHITE, 0.4), 0.05 + shut, { long = R * 0.9, glow = 0.8, bright = 2, z = 0.32 })
					end
				end
			end
			if c.show == "eye" then
				local up = g.p + V3(0, 8 + math.sin(t * 3) * 0.5, 0) - c.dir * 6
				p.e:shape("eye", CFrame.lookAt(up, g.p + V3(0, 1, 0)), 1.7 * pop * (1 - shut), Color3.fromRGB(238, 232, 218), Enum.Material.SmoothPlastic, 0)
			elseif c.show == "hand" and shut < 1 then
				local K = c.size
				local sway = V3(math.sin(t * 2.3), 0.5 * math.sin(t * 3.1), math.cos(t * 1.9)) * 0.7
				local down = (V3(0, -1, 0) - c.dir * 0.4).Unit
				local mid = g.p + V3(0, K * 3 * (1 + 0.5 * (1 - math.min(1, t * 3))), 0) + sway
				local curl = 0.12 + 0.1 * math.sin(t * 6)
				local cf = Num.face(mid - down * K * 0.95 + c.dir * K * 0.33, down, c.dir)
				if not c.shut then
					Figures.hand(p.e, cf, K, { curl, 0.1 + curl, curl, 0.05 + curl, 0.12 + curl }, c.stuff, {})
					Figures.arm(p.e, cf.Position, cf.Position - down * K * 2.2 + c.dir * K * 0.6, K * 0.42, c.stuff, { up = c.dir })
				end
			end
			p:mist("run", if c.shut then 0 else 10, CFrame.new(g.p + V3(0, 0.4, 0)), V3(R, 0.3, R), 2, g.color:Lerp(WHITE, 0.25), 3, 0.5)
			if c.shut then
				p:ring(c.shut, g, R * 1.3, c.color, 0.3)
				p:cracks(c.shut, g, R * 0.7, nil, 0.5)
			end
		end,
	},
	harm = {
		say = "Nothing you see: who stands there loses health or gets some back (damage below 0), once or every few moments.",
		set = { radius = 8, damage = 10, push = 0, lift = 0, every = 0, time = 0, high = 12, caster = false },
		marks = { "touch" },
		plan = function(c)
			c.stop = c.time
			c.zones = { { t0 = 0, t1 = if c.time > 0 then c.time else nil, every = if c.every > 0 then c.every else nil, at = c.at, r = c.radius, high = c.high, damage = c.damage, push = if c.push > 0 then c.push else nil, lift = if c.lift > 0 then c.lift else nil, mark = "touch", self = c.caster } }
		end,
	},
	feel = {
		say = "Camera and air for everybody near: shake, back/up/side, wide (lens), dark (held breath), tint. hour = 0 to 24: the sky goes to that time of day and comes back.",
		set = { shake = 0, back = 0, up = 0, side = 0, wide = 0, dark = 0, time = 0.4, tint = false, hour = false, reach = 80 },
		plan = function(c)
			c.stop = c.time
			c.wishes = { { t = 0, life = c.time, shake = if c.shake > 0 then c.shake else nil, back = c.back, up = c.up, side = c.side, wide = c.wide, dark = if c.dark > 0 then c.dark else nil, tint = if c.tint then c.color:Lerp(WHITE, 0.55) else nil, hour = c.hour or nil, at = c.at, reach = c.reach } }
		end,
	},
	sound = {
		say = "One of your own sounds, heard from the place of the cue. id = \"rbxassetid://...\"; use when = \"blow.hit\" to put it exactly on the blow. wild = how much the pitch differs from time to time.",
		set = { id = "", volume = 0.8, speed = 1, wild = 0.06, time = 3, reach = 160 },
		plan = function(c)
			c.stop = if c.id == "" then 0.05 else c.time
		end,
		draw = function(p, c, t)
			if c.id == "" then
				return
			end
			if not c.voice then
				local at, voice = Instance.new("Attachment"), Instance.new("Sound")
				at.CFrame = CFrame.new(c.at) -- the host part stands at 0, 0, 0
				voice.SoundId, voice.Volume, voice.PlaybackSpeed = c.id, c.volume, c.speed * (1 + (Num.hash(1, p.seed) - 0.5) * 2 * c.wild)
				voice.RollOffMinDistance, voice.RollOffMaxDistance = 14, c.reach
				at.Parent = p.e.host
				voice.Parent = at
				voice:Play()
				c.voice = voice
			end
			c.voice.Volume = c.volume * (1 - Num.part(t, c.time - 0.3, c.time))
		end,
	},
	film = {
		say = "One short film shot (1 to 1.6 s) of the big moment; the camera stands still and lets things rise or fall. Only for moves one waits long for.",
		set = { angle = 60, far = 34, high = 9, look = 8, time = 1.3 },
		plan = function(c, s)
			c.stop = c.time
			local a = math.atan2(-s.dir.Z, -s.dir.X) + math.rad(c.angle)
			local from = c.at + V3(math.cos(a), 0, math.sin(a)) * c.far + V3(0, c.high, 0)
			-- never behind a wall
			local d = from - c.at
			local free = Ground.free(c.at, Num.flat(d), c.far)
			if free < c.far then
				from = c.at + Num.flat(d) * math.max(8, free - 2) + V3(0, c.high, 0)
			end
			c.wishes = { { t = 0, life = c.time, shot = { from = from, to = c.at + V3(0, c.look, 0) }, at = c.at, reach = 120 } }
		end,
	},
}
return pieces
