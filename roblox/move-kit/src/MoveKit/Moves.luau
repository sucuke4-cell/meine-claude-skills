-- Moves: our own scores, all thought up by us. Copy one, change words and numbers, done.
-- say = one sentence for the player, key = key in the test world, range in studs, cooldown in seconds, stuff = what it is made of (see Stuff),
-- aim = "place" (never jumps to a person) or nothing (jumps to the nearest person near the cursor), tool = needs no enemy (bridge, shield, garden).
local C = Color3.fromRGB
return {
	-- storm and umbrella ----------------------------------------------------------------------------------------------------------------------
	StormUmbrella = {
		say = "Open the umbrella and the sky answers: rain, a ring of bolts, and one that means you.",
		key = "One", range = 60, cooldown = 9, stuff = "storm",
		cues = {
			{ piece = "act", pose = "raise", hold = 0.9 },
			{ piece = "carry", what = "brolly", size = 0.9, time = 2.2, stuff = "ink", color = C(52, 58, 96) },
			{ piece = "weather", place = "aim", radius = 20, time = 3, stuff = "water", rate = 0.8 },
			{ piece = "bolt", as = "ring", at = 0.7, place = "aim", count = 6, gap = 0.12, spread = 12, size = 7, damage = 8 },
			{ piece = "bolt", as = "last", when = "ring.last", at = 0.25, place = "aim", judge = true, size = 17, damage = 30, push = 40 },
			{ piece = "feel", when = "ring.last", at = 0.05, place = "aim", dark = 0.5, time = 0.35 },
		},
	},
	PuddleShield = {
		say = "A soap-thin dome of rain. Nothing gets in, and it bursts in your favour.",
		key = "Two", range = 1, cooldown = 10, stuff = "water", aim = "place", tool = true,
		cues = {
			{ piece = "act", pose = "raise" },
			{ piece = "bubble", mode = "shield", place = "self", at = 0.3, time = 3, size = 9 },
			{ piece = "splash", when = "bubble.pop", place = "self", size = 13, damage = 10, push = 40 },
		},
	},
	EelCall = {
		say = "The clouds tear, and something long and electric comes through to bite.",
		key = "Three", range = 65, cooldown = 14, stuff = "storm",
		cues = {
			{ piece = "act", pose = "raise", hold = 0.4 },
			{ piece = "weather", place = "aim", radius = 22, time = 3.4, stuff = "water", rate = 0.5 },
			{ piece = "serpent", at = 0.35 },
			{ piece = "bolt", when = "serpent.bite", count = 4, gap = 0.08, spread = 9, size = 8, damage = 5 },
			{ piece = "surge", when = "serpent.bite", radius = 18, damage = 6, push = 20, burn = 0.3 },
		},
	},
	RainCuts = {
		say = "Gone in the rain. Then the rain cuts.",
		key = "Four", range = 45, cooldown = 9, stuff = "water", color = C(130, 214, 255),
		cues = {
			{ piece = "act", pose = "draw" },
			{ piece = "dash", at = 0.35, away = 0.85, time = 0.18, stuff = "water" },
			{ piece = "cuts", at = 0.6, count = 11, time = 0.6 },
			{ piece = "splash", when = "cuts.last", size = 15 },
			{ piece = "act", as = "end", pose = "sweep", at = 1.4 },
		},
	},
	StormHarp = {
		say = "Pluck the lightning: a ball that hangs in the air, then runs through you like a string.",
		key = "Five", range = 60, cooldown = 6, stuff = "storm",
		cues = {
			{ piece = "act", pose = "hold" },
			{ piece = "ray", at = 0.1, width = 3.4, time = 1.2 },
			{ piece = "bolt", when = "ray.hit", at = 0.5, count = 3, gap = 0.16, spread = 6, size = 8, damage = 7 },
			{ piece = "scatter", when = "ray.done", what = "note", rainbow = true, count = 14, way = "burst", stuff = "flower" },
		},
	},
	-- sea and harbour -------------------------------------------------------------------------------------------------------------------------
	AnchorDrop = {
		say = "Whistle for a ship that is not there. Its anchor is.",
		key = "Six", range = 60, cooldown = 11, stuff = "iron",
		cues = {
			{ piece = "act", pose = "slam", at = 0.15 },
			{ piece = "warn", place = "aim", radius = 8, time = 0.85, color = C(255, 90, 60) },
			{ piece = "fall", what = "anchor", stuff = "stone", size = 4.2 },
			{ piece = "splash", when = "fall.hit", size = 17, stuff = "water" },
			{ piece = "pool", when = "fall.hit", stuff = "water", radius = 11, time = 2.5, damage = 0 },
		},
	},
	HarbourSwing = {
		say = "Take the anchor by its chain. Swing. Swing harder. Let go.",
		key = "Seven", range = 50, cooldown = 13, stuff = "iron",
		cues = {
			{ piece = "act", pose = "pull" },
			{ piece = "swing", at = 0.3 },
			{ piece = "rip", when = "swing.hit", place = "aim", stuff = "stone", wide = 4, damage = 10 },
			{ piece = "blow", when = "swing.hit", stuff = "stone", size = 24, damage = 14 },
		},
	},
	HighTide = {
		say = "The sea stands up behind you, has a look, and lies down on everybody.",
		key = "Eight", range = 55, cooldown = 14, stuff = "water",
		cues = {
			{ piece = "act", pose = "raise" },
			{ piece = "wave", at = 0.35, wide = 38, tall = 17 },
			{ piece = "splash", when = "wave.crash", size = 20 },
			{ piece = "scatter", when = "wave.crash", what = "leaf", way = "burst", count = 18, stuff = "leaf" },
		},
	},
	FloorShark = {
		say = "A puddle is all it needs.",
		key = "Nine", range = 55, cooldown = 12, stuff = "water",
		cues = {
			{ piece = "act", pose = "point" },
			{ piece = "pool", at = 0.2, place = "aim", radius = 13, time = 3, damage = 0 },
			{ piece = "shark", at = 0.45, size = 6 },
			{ piece = "splash", when = "shark.jump", size = 15 },
		},
	},
	PullThePlug = {
		say = "There is a plug in the floor of every arena. You found it.",
		key = "Zero", range = 45, cooldown = 15, stuff = "water",
		cues = {
			{ piece = "act", pose = "pull" },
			{ piece = "drain", at = 0.35, plug = true, radius = 15 },
			{ piece = "fall", when = "drain.shut", at = 0.1, what = "bathtub", size = 6, time = 0.45, stuff = "stone", chain = false, damage = 16 },
		},
	},
	-- heavy things ----------------------------------------------------------------------------------------------------------------------------
	SmallProblem = {
		say = "A hand the size of a house, one finger, one flick.",
		key = "Q", range = 45, cooldown = 9, stuff = "stone",
		cues = {
			{ piece = "act", pose = "point" },
			{ piece = "warn", shape = "line", wide = 8, time = 0.7, color = C(255, 120, 70) },
			{ piece = "fist", mode = "flick", at = 0.2, size = 10, push = 95 },
			{ piece = "blow", when = "fist.hit", stuff = "stone", size = 14, damage = 0, push = 0 },
		},
	},
	PuppetTheatre = {
		say = "Picked up, shaken, dropped.",
		key = "E", range = 50, cooldown = 13, stuff = "ink",
		cues = {
			{ piece = "act", pose = "raise", hold = 1.2 },
			{ piece = "feel", as = "night", at = 0, hour = 0.5, time = 3.4, reach = 200 },
			{ piece = "hunt", at = 0.15, show = "hand", time = 1.5, speed = 20, size = 9, radius = 6, color = C(150, 92, 255) },
			{ piece = "fist", mode = "snatch", when = "hunt.lock", size = 9, wait = 0.12 },
			{ piece = "feel", when = "fist.hit", dark = 0.35, time = 1.2 },
		},
	},
	LongFall = {
		say = "Push the small stone. Wait.",
		key = "R", range = 50, cooldown = 10, stuff = "stone",
		cues = {
			{ piece = "act", pose = "push" },
			{ piece = "topple", at = 0.05, size = 16, wide = 8 },
			{ piece = "blow", when = "topple.last", stuff = "stone", size = 20, damage = 0, push = 0 },
		},
	},
	OldKing = {
		say = "A king of stone stands up behind you and copies your worst idea.",
		key = "T", range = 45, cooldown = 16, stuff = "lava",
		cues = {
			{ piece = "act", pose = "slam", hold = 0.6 },
			{ piece = "giant", size = 5.4, horns = true },
			{ piece = "rip", when = "giant.hit", at = 0.05, place = "aim", stuff = "lava", damage = 10, lift = 30 },
			{ piece = "pool", when = "giant.hit", at = 0.2, radius = 9, time = 2.5, damage = 3 },
		},
	},
	HouseOfMe = {
		say = "You, but as tall as a house.",
		key = "Y", range = 45, cooldown = 14, stuff = "light",
		cues = {
			{ piece = "act", pose = "slam", at = 0.5 },
			{ piece = "aura", time = 1.2, size = 5 },
			{ piece = "twin", mode = "giant", size = 5.5, skin = true, clear = 0.1, damage = 34, push = 60 },
			{ piece = "blow", when = "twin.strike", stuff = "stone", size = 26, damage = 0, push = 0 },
		},
	},
	-- fire and metal --------------------------------------------------------------------------------------------------------------------------
	EmberHeel = {
		say = "Up in one jump, down on one heel.",
		key = "U", range = 45, cooldown = 8, stuff = "fire",
		cues = {
			{ piece = "dash", goal = "over", high = 16, at = 0.1, time = 0.22 },
			{ piece = "act", pose = "slam", at = 0.2 },
			{ piece = "dash", as = "down", goal = "behind", at = 0.55, time = 0.14 },
			{ piece = "blow", when = "down.there", place = "aim", size = 24, damage = 30 },
			{ piece = "surge", when = "down.there", place = "aim", radius = 16, tall = 5, damage = 6 },
		},
	},
	KettleBreath = {
		say = "Hot soup, no spoon.",
		key = "F", range = 30, cooldown = 7, stuff = "fire",
		cues = {
			{ piece = "act", pose = "roar", at = -0.1 },
			{ piece = "breath", at = 0.35, far = 28, wide = 11 },
			{ piece = "afire", at = 0.8, place = "target", time = 2.6 },
		},
	},
	GoldRush = {
		say = "Everybody wants gold. Nobody wants this much of it.",
		key = "G", range = 50, cooldown = 14, stuff = "gold",
		cues = {
			{ piece = "act", pose = "raise", hold = 0.5 },
			{ piece = "pour", at = 0.1, stuff = "melt", size = 6.5 },
			{ piece = "change", when = "pour.land", at = 0.3, place = "target", stuff = "gold", time = 2 },
			{ piece = "scatter", when = "pour.done", at = 0.5, what = "coin", way = "fountain", count = 30 },
			{ piece = "harm", when = "pour.done", at = 0.5, radius = 7, damage = 16, push = 24 },
		},
	},
	SparrowFire = {
		say = "Five little birds of fire, and each of them knows your name.",
		key = "H", range = 65, cooldown = 6, stuff = "fire",
		cues = {
			{ piece = "act", pose = "sweep" },
			{ piece = "shot", at = 0.15, what = "bird", path = "ring", count = 5, gap = 0.1, size = 2.4, damage = 9, burst = 6, trail = true },
			{ piece = "blow", when = "shot.last", size = 14, damage = 8 },
		},
	},
	FallingHearth = {
		say = "First the sparks. Then the stove.",
		key = "J", range = 65, cooldown = 15, stuff = "fire",
		cues = {
			{ piece = "act", pose = "raise", hold = 0.8 },
			{ piece = "shot", at = 0.35, path = "rain", stuff = "lava", what = "rock1", count = 9, gap = 0.11, size = 2.6, spread = 14, damage = 7 },
			{ piece = "fall", at = 1.3, what = "rock3", stuff = "lava", size = 8, fire = true, chain = false, damage = 34 },
			{ piece = "surge", when = "fall.hit", radius = 24, damage = 8 },
		},
	},
	-- ice, glass, light -----------------------------------------------------------------------------------------------------------------------
	GlassGarden = {
		say = "It is beautiful, and it is all points.",
		key = "K", range = 45, cooldown = 9, stuff = "crystal",
		cues = {
			{ piece = "act", pose = "stomp" },
			{ piece = "erupt", as = "path", form = "row", at = 0.4, size = 6, damage = 10 },
			{ piece = "erupt", as = "crown", when = "path.up", form = "crown", size = 13, place = "aim", damage = 20 },
			{ piece = "scatter", when = "crown.down", what = "splinter", count = 26, way = "burst" },
		},
	},
	DeepFreeze = {
		say = "Breathe out slowly. Count to three. Knock.",
		key = "L", range = 40, cooldown = 12, stuff = "ice",
		cues = {
			{ piece = "act", pose = "roar", at = -0.1 },
			{ piece = "breath", at = 0.35, far = 38, wide = 10, time = 0.8, damage = 2, push = 0 },
			{ piece = "block", at = 1, hold = 2 },
			{ piece = "act", as = "knock", pose = "point", when = "block.crack", at = -0.3 },
			{ piece = "erupt", when = "block.crack", form = "crown", size = 8, damage = 10 },
			{ piece = "weather", at = 0.8, place = "aim", kind = "snow", radius = 16, time = 3, stuff = "frost", sky = false },
		},
	},
	SkyLibrary = {
		say = "Twenty swords, filed by size, returned at once.",
		key = "Z", range = 60, cooldown = 12, stuff = "light",
		cues = {
			{ piece = "act", pose = "raise", hold = 0.6 },
			{ piece = "swarm", what = "sword", mode = "volley", at = 0.25, size = 1.5, count = 20, radius = 10, time = 1.1 },
			{ piece = "fall", when = "swarm.last", at = -0.15, what = "sword", stuff = "light", size = 5.5, chain = false, damage = 28 },
		},
	},
	Watcher = {
		say = "Something above the clouds opens one eye. Do not be the interesting one.",
		key = "X", range = 60, cooldown = 15, stuff = "crystal",
		cues = {
			{ piece = "act", pose = "raise", hold = 0.6 },
			{ piece = "feel", hour = 1, time = 3, reach = 200 },
			{ piece = "eye", at = 0.2 },
			{ piece = "blow", when = "eye.shut", place = "aim", stuff = "stone", size = 18, damage = 14 },
		},
	},
	MoonSickles = {
		say = "Three thin moons, one after the other.",
		key = "C", range = 55, cooldown = 5, stuff = "light", color = C(150, 190, 255),
		cues = {
			{ piece = "act", pose = "sweep" },
			{ piece = "crescent", at = 0.28, count = 3, gap = 0.2, size = 11, damage = 12 },
		},
	},
	-- shadow, bone, spirits -------------------------------------------------------------------------------------------------------------------
	BlackStar = {
		say = "A star that forgot how to shine and wants yours.",
		key = "V", range = 55, cooldown = 15, stuff = "shadow",
		cues = {
			{ piece = "act", pose = "pull", hold = 0.8 },
			{ piece = "well", at = 0.35, size = 6 },
			{ piece = "surge", when = "well.burst", place = "aim", stuff = "shadow", radius = 26, damage = 6, burn = 0.3 },
		},
	},
	LanternWalk = {
		say = "Blue fire runs along the ground. Whoever it touches learns to float, for a moment.",
		key = "B", range = 1, cooldown = 13, stuff = "fire", color = C(86, 170, 255), aim = "place",
		cues = {
			{ piece = "act", pose = "slam" },
			{ piece = "carry", what = "staff", size = 1, time = 1.3, stuff = "wood", color = C(126, 190, 255) },
			{ piece = "surge", at = 0.5, place = "self", radius = 32, float = 1.9, burn = 0.5, damage = 14 },
			{ piece = "blow", at = 0.5, place = "self", stuff = "stone", size = 13, damage = 0, push = 0 },
			{ piece = "bolt", when = "surge.caught", each = true, at = 1.7, stuff = "storm", size = 6, damage = 6 },
		},
	},
	UnderTheFloor = {
		say = "They have been down there a long time. They would like company.",
		key = "N", range = 45, cooldown = 12, stuff = "shadow",
		cues = {
			{ piece = "act", pose = "slam" },
			{ piece = "pool", at = 0.35, place = "aim", stuff = "ink", radius = 11, time = 2.6, damage = 0 },
			{ piece = "grasp", at = 0.5, mode = "many", radius = 9, count = 10, hold = 1.8 },
			{ piece = "erupt", when = "grasp.drop", place = "aim", form = "blades", stuff = "bone", size = 11, damage = 16 },
		},
	},
	InkWell = {
		say = "Six arms and no patience.",
		key = "M", range = 50, cooldown = 13, stuff = "ink",
		cues = {
			{ piece = "act", pose = "raise", hold = 0.6 },
			{ piece = "arms", at = 0.35 },
			{ piece = "splash", when = "arms.strike", stuff = "ink", size = 12 },
		},
	},
	MirrorMob = {
		say = "Six of you, one opinion.",
		key = "P", range = 50, cooldown = 12, stuff = "shadow",
		cues = {
			{ piece = "act", pose = "kick", at = 0.68 },
			{ piece = "twin", mode = "round", count = 6, damage = 18 },
			{ piece = "cuts", when = "twin.strike", count = 6, time = 0.35, damage = 2, last = 12, color = C(190, 130, 255) },
		},
	},
	ShadowGuard = {
		say = "Old soldiers, new orders.",
		key = "Period", range = 50, cooldown = 14, stuff = "bone",
		cues = {
			{ piece = "act", pose = "point" },
			{ piece = "guards", at = 0.2, count = 5, stuff = "bone" },
			{ piece = "cage", at = 0.5, stuff = "iron", radius = 6, hold = 1.9, damage = 0, last = 4 },
		},
	},
	CrowPost = {
		say = "A letter for you. And another. And four hundred more.",
		key = "BackSlash", range = 55, cooldown = 9, stuff = "shadow",
		cues = {
			{ piece = "act", pose = "push" },
			{ piece = "swarm", at = 0.25, what = "bird", mode = "stream", count = 30, size = 1.8, damage = 6 },
			{ piece = "swarm", as = "mail", at = 0.6, what = "paper", mode = "gather", count = 26, size = 1.2, stuff = "paper", damage = 0, time = 1.4 },
			{ piece = "scatter", when = "mail.full", at = 0.15, what = "paper", stuff = "paper", count = 34, speed = 34 },
			{ piece = "harm", when = "mail.full", at = 0.15, radius = 9, damage = 18, push = 44, lift = 26 },
		},
	},
	-- garden, wind, everyday magic ------------------------------------------------------------------------------------------------------------
	VineWaltz = {
		say = "The garden asks for a dance and does not wait for the answer.",
		key = "Minus", range = 50, cooldown = 11, stuff = "leaf",
		cues = {
			{ piece = "act", pose = "raise", hold = 0.5 },
			{ piece = "tether", kind = "vine", roots = 4, pull = false, at = 0.35, hold = 1.7 },
			{ piece = "erupt", at = 0.9, form = "field", stuff = "flower", size = 5.5, damage = 0, push = 0, lift = 0, stay = 1.8, place = "aim" },
			{ piece = "blow", at = 2.35, place = "aim", stuff = "flower", size = 15, damage = 16, pure = true },
			{ piece = "scatter", at = 2.35, place = "aim", what = "petal", count = 40 },
		},
	},
	QuietMeadow = {
		say = "Sit down. It will be all right.",
		key = "Equals", range = 1, cooldown = 16, stuff = "flower", aim = "place", tool = true,
		cues = {
			{ piece = "act", pose = "raise" },
			{ piece = "erupt", form = "field", place = "self", at = 0.35, size = 5, count = 16, radius = 11, damage = 0, push = 0, lift = 0, stay = 3.4 },
			{ piece = "weather", kind = "petals", place = "self", at = 0.5, radius = 13, time = 3.6, sky = false, rate = 0.7 },
			{ piece = "harm", place = "self", at = 0.6, time = 3, every = 0.6, radius = 12, damage = -6, caster = true },
		},
	},
	KiteWeather = {
		say = "One turn on your heel and the wind takes everything that is not tied down.",
		key = "LeftBracket", range = 50, cooldown = 12, stuff = "stone",
		cues = {
			{ piece = "act", pose = "sweep" },
			{ piece = "vortex", at = 0.3 },
			{ piece = "scatter", at = 0.7, place = "aim", what = "leaf", way = "whirl", stuff = "leaf", radius = 9, count = 26, time = 2.4 },
		},
	},
	RopeAndHook = {
		say = "Come here.",
		key = "RightBracket", range = 50, cooldown = 6, stuff = "iron",
		cues = {
			{ piece = "act", pose = "pull" },
			{ piece = "tether", at = 0.2, hold = 1 },
			{ piece = "act", as = "boot", pose = "kick", when = "tether.back", at = -0.36 },
			{ piece = "blow", when = "tether.back", stuff = "stone", size = 11, damage = 12, push = 60 },
		},
	},
	-- things to walk on -----------------------------------------------------------------------------------------------------------------------
	PlankWalk = {
		say = "A bridge, where you point.",
		key = "Semicolon", range = 60, cooldown = 6, stuff = "wood", aim = "place", tool = true,
		cues = { { piece = "act", pose = "push" }, { piece = "topple", mode = "bridge", at = 0.25, stay = 9, damage = 0, push = 0 } },
	},
	GiantStairs = {
		say = "Steps out of the floor, up to where you look.",
		key = "Quote", range = 40, cooldown = 6, stuff = "stone", aim = "place", tool = true,
		cues = { { piece = "act", pose = "raise" }, { piece = "erupt", form = "stairs", at = 0.35, stay = 9, damage = 0, push = 0, lift = 0 } },
	},
	StandHere = {
		say = "A wall. Between you and them. Now.",
		key = "Comma", range = 35, cooldown = 8, stuff = "stone", aim = "place", tool = true,
		cues = { { piece = "act", pose = "stomp" }, { piece = "erupt", form = "wall", at = 0.42, size = 10, radius = 11, stay = 6, damage = 12 } },
	},
}
