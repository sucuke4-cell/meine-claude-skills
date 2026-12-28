-- Skins: which surface a thing wears. Every surface is a MaterialVariant called "MK_<name>" (made from surfaces/ by tools/build_place.py, sits in
-- MaterialService). Without uploaded pictures Roblox shows the plain material below it, so nothing breaks.
local MaterialService = game:GetService("MaterialService")
local M = Enum.Material
local Skins = {}
-- name = material below it (a variant only works on its own material)
local BASE: { [string]: Enum.Material } = {
	stone = M.Slate, earth = M.Ground, lava = M.Basalt, ice = M.Ice, iron = M.Metal, gold = M.Metal, wood = M.Wood, planks = M.WoodPlanks, scales = M.SmoothPlastic, hide = M.SmoothPlastic,
	bone = M.SmoothPlastic, cloth = M.Fabric, jersey = M.Fabric, leather = M.Leather, flesh = M.Rubber, cobble = M.Cobblestone, brick = M.Brick, rooftile = M.CeramicTiles, plaster = M.Plaster, leaf = M.Grass,
}
Skins.base = BASE
local BY_MATERIAL = { Slate = "stone", Ground = "earth", Basalt = "lava", Ice = "ice", Metal = "iron", Wood = "wood", WoodPlanks = "planks", Fabric = "cloth", Leather = "leather", Rubber = "flesh", Cobblestone = "cobble", Brick = "brick", CeramicTiles = "rooftile", Plaster = "plaster", Grass = "leaf", Limestone = "bone" }
-- Creatures keep their skin whatever stuff the move has, as long as they are not made of light, glass or metal.
local BY_SHAPE: { [string]: string } = { h_chest = "jersey", h_shirt = "jersey", h_hem = "jersey", h_band = "jersey", h_hips = "jersey", h_uarm = "jersey", h_larm = "jersey", h_cuff = "jersey", h_uleg = "jersey", h_lleg = "jersey", h_scarf = "jersey", h_ribbon = "jersey", h_ribbonend = "jersey", eelhead = "scales", eeljaw = "scales", eellink = "scales", shark = "hide", claw = "bone", horn = "bone", fingertip = "flesh", finger = "flesh", palm = "flesh", forearm = "flesh", sucker = "flesh", leaf = "leaf", giantchest = "leather", cauldron = "iron", anvil = "iron", anchor = "iron", chainlink = "iron", bathtub = "" }
local SOFT = { SmoothPlastic = true, Plastic = true, Rubber = true, Leather = true, Limestone = true }
-- Roblox' own Fabric and Leather swallow half of the light (seen in Studio: a blue coat turns black at night). Without our surface clothes are plain.
local DARK = { cloth = true, jersey = true, leather = true }
local bare: { [string]: boolean } = {}
function Skins.pick(kind: string, mat: Enum.Material, color: Color3): (Enum.Material, string)
	local own: string? = if string.byte(kind, 1) == 64 then BY_SHAPE[string.sub(kind, 2)] else nil
	local name = if own and (SOFT[mat.Name] or own == "jersey" and mat == M.Fabric or own == "iron" and mat == M.Metal) then own else BY_MATERIAL[mat.Name]
	if not name or name == "" then
		return mat, ""
	end
	if name == "iron" and color.R > color.B * 1.7 then
		name = "gold"
	end
	if DARK[name] then
		if bare[name] == nil then
			bare[name] = MaterialService:FindFirstChild("MK_" .. name) == nil
		end
		if bare[name] then
			return M.SmoothPlastic, ""
		end
	end
	return BASE[name], "MK_" .. name
end
return Skins
