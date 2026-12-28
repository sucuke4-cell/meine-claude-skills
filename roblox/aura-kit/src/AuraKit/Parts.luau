-- Parts: the tested pieces of MoveKit this aura is built with (drawing without leftovers, floor, body, camera, sound). MoveKit lies beside AuraKit.
local Kit = script.Parent.Parent:WaitForChild("MoveKit") :: any
return {
	Easel = require(Kit.Easel) :: any,
	Pen = require(Kit.Pen) :: any,
	Num = require(Kit.Num) :: any,
	Ground = require(Kit.Ground) :: any,
	Pictures = require(Kit.Pictures) :: any,
	Ids = require(Kit.PictureIds) :: any,
	Shapes = require(Kit.Shapes) :: any,
	Aura = require(Kit.Aura) :: any,
	Acting = require(Kit.Acting) :: any,
	Doll = require(Kit.Doll) :: any,
	Lens = require(Kit.Lens) :: any,
	Voice = require(Kit.Voice) :: any,
	Sounds = require(Kit.Sounds) :: any,
}
