-- Shapes.load the way Roblox does it (SHAPE_MODULES: the data files; an imitated EditableMesh that refuses wrong numbers).
local made, tris = 0, 0
local online, came = true, 0 -- the uploaded shapes: they come, or Roblox refuses them
local open, most = 0, 0 -- editable copies that are alive at the same time: Roblox has little room for them
local function mesh()
	open += 1
	most = math.max(most, open)
	local v, n, c = 0, 0, 0
	return { AddVertex = function(_, p) assert(p == p and p.Magnitude < 100) v += 1 return v end, AddNormal = function(_, p) assert(math.abs(p.Magnitude - 1) < 0.08, "normal " .. p.Magnitude) n += 1 return 1000000 + n end,
		AddColor = function(_, k, a) assert(k.R >= 0 and k.R <= 1 and a == 1) c += 1 return 2000000 + c end,
		AddTriangle = function(_, a, b, d) assert(a ~= b and b ~= d and a ~= d and math.max(a, b, d) <= v, "face") tris += 1 return tris end,
		SetFaceNormals = function(_, _, t) for _, x in t do assert(x > 1000000 and x <= 1000000 + n) end end, SetFaceColors = function(_, _, t) for _, x in t do assert(x > 2000000) end end, Destroy = function() open -= 1 end }
end
W.services.AssetService = { CreateEditableMesh = mesh, CreateDataModelContentAsync = function(_, content) assert(content) return env.Enum.CreateContentResult.Success, { fixed = true } end, CreateMeshPartAsync = function(_, content)
	if type(content) == "string" then assert(online, "Roblox does not hand it out") came += 1 return { ClassName = "MeshPart" } end
	assert(content.fixed, "an editable copy stays in memory") made += 1 return { ClassName = "MeshPart" } end }
env.Content = { fromObject = function(o) return o end, fromUri = function(s) return s end }
local module = setmetatable({}, { __index = M })
local f = assert(loadstring(SOURCES["MoveKit/Shapes"], "Shapes")) setfenv(f, setmetatable({ require = function(m) return m.data end, game = env.game }, { __index = env }))
local Real
local data = { FindFirstChild = function(_, n) return SHAPE_MODULES[n] and { data = SHAPE_MODULES[n], IsA = function() return true end } end, GetChildren = function() return {} end }
Real = f() Real.setup(data)
local ids = 0 for name in SHAPE_MODULES do if Real.IDS[name] then ids += 1 assert(Real.load(name).part, name .. " did not come") local a, b = Real.load(name), Real.info(name) assert((a.size - b.size).Magnitude < 1e-6) end end
assert(came == ids and made == 0 and tris == 0, "an uploaded shape was calculated")
online = false Real = f() Real.setup(data) -- a stranger's game: nothing is handed out, everything has to be built here
local t0, n = os.clock(), 0
for name in SHAPE_MODULES do n += 1 local i = Real.load(name) assert(i.part, name .. " was not built") end
assert(open == 0 and most == 1, open .. " editable copies left, " .. most .. " at once")
say("SHAPES LOAD (" .. made .. " of " .. n .. ", " .. tris .. " triangles, " .. came .. " from Roblox, " .. string.format("%.2f", os.clock() - t0) .. " s)")
