-- MoveKit: our own building kit for moves you can play: attacks, spells, creatures. A move is a list of cues (see Moves.luau), a cue names a piece
-- (see the folder Pieces) and its settings. This file only opens the kit.
local Kit = {
	Score = require(script.Score),
	Stage = require(script.Stage),
	Judge = require(script.Judge),
	Lens = require(script.Lens),
	Easel = require(script.Easel),
	Pen = require(script.Pen),
	Tide = require(script.Tide), -- waves of night sky, a galaxy, rain that can stand still
	Aura = require(script.Aura), -- real energy: simulated flames, smoke, lightning
	Num = require(script.Num),
	Figures = require(script.Figures),
	Shapes = require(script.Shapes),
	Pictures = require(script.Pictures),
	Stuff = require(script.Stuff),
	Voice = require(script.Voice),
	Sounds = require(script.Sounds),
	Doll = require(script.Doll), -- clothes, face and hands for block people (a screen thing)
	Acting = require(script.Acting),
	Ground = require(script.Ground),
	Moves = require(script.Moves),
}
for _, m in script.Pieces:GetChildren() do
	Kit.Score.add((require :: any)(m))
end
-- o.shapes = the folder with our shapes, o.pictures = more { name = "rbxassetid://..." }
function Kit.setup(o: any)
	if o.shapes then
		Kit.Shapes.setup(o.shapes)
	end
	Kit.Pictures.use(require(script.PictureIds) :: any)
	if o.pictures then
		Kit.Pictures.use(o.pictures)
	end
	if o.sounds then -- the id of the uploaded MoveKit.ogg
		(Kit.Sounds :: any).id = o.sounds
	end
	Kit.Voice.preload()
	Kit.Judge.moves = Kit.Moves
	for name, move in Kit.Moves do
		for _, sentence in Kit.Score.check(name, move) do
			warn("[MoveKit] " .. sentence)
		end
	end
end
-- Gets all pictures and shapes ready in the background, so that nothing flashes white or has to be built in the middle of a fight. Client only: task.spawn(Kit.warm)
function Kit.warm()
	Kit.Pictures.warm()
	local open = 0
	for _, name in Kit.Shapes.names() do
		if Kit.Shapes.IDS[name] then -- it only has to come over the net: many at once
			open += 1
			task.spawn(function()
				Kit.Shapes.load(name)
				open -= 1
			end)
		else
			Kit.Shapes.load(name)
		end
		task.wait()
	end
	while open > 0 do
		task.wait()
	end
end
return Kit
