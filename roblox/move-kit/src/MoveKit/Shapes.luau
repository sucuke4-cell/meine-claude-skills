-- Shapes: our own meshes. An uploaded id is used first; without one the shape is built from its data (EditableMesh, works in Studio at once).
-- The ids below belong to the user's account (uploaded privately 28.12.2026). In somebody else's game Roblox does not hand them out: then every shape is built from its data.
local AssetService = game:GetService("AssetService")
local Shapes = {}
Shapes.IDS = {
	anchor = "rbxassetid://83776877969381",
	anvil = "rbxassetid://107108199581424",
	arrow = "rbxassetid://109321712335012",
	bathtub = "rbxassetid://101068845500066",
	bird = "rbxassetid://136909968233475",
	birdwing = "rbxassetid://77333717245159",
	blob = "rbxassetid://118298436039126",
	brolly = "rbxassetid://74021666764162",
	brolly_rim = "rbxassetid://122454580637961",
	cauldron = "rbxassetid://103379410144817",
	chainlink = "rbxassetid://78473771917726",
	claw = "rbxassetid://91478134071153",
	coin = "rbxassetid://121284386160362",
	crystal1 = "rbxassetid://76903201814368",
	crystal2 = "rbxassetid://75485041269616",
	crystal3 = "rbxassetid://130815420352602",
	d_belt = "rbxassetid://127435002825403",
	d_boot = "rbxassetid://101436578508236",
	d_boot_rim = "rbxassetid://82322898503037",
	d_brolly = "rbxassetid://96907667977428",
	d_brolly_rim = "rbxassetid://74002090769776",
	d_brow = "rbxassetid://110415214996849",
	d_buckle = "rbxassetid://106820359469677",
	d_chest = "rbxassetid://82174738932011",
	d_chest_rim = "rbxassetid://72246252266486",
	d_collar = "rbxassetid://79094576880360",
	d_collar_rim = "rbxassetid://101393720051777",
	d_cuff = "rbxassetid://134985794597695",
	d_cuff_rim = "rbxassetid://106670840634966",
	d_fist = "rbxassetid://92871233629936",
	d_fist_l = "rbxassetid://139653881676755",
	d_fist_l_rim = "rbxassetid://88780738593629",
	d_fist_rim = "rbxassetid://131622851471037",
	d_foot = "rbxassetid://102374547637745",
	d_foot_rim = "rbxassetid://95926983783874",
	d_grin = "rbxassetid://91999432272051",
	d_hair_a = "rbxassetid://107341282805524",
	d_hair_a_rim = "rbxassetid://75585492028526",
	d_hair_b = "rbxassetid://99856010746968",
	d_hair_b_rim = "rbxassetid://110728557332870",
	d_hair_c = "rbxassetid://90332787172767",
	d_hair_c_rim = "rbxassetid://118717239731334",
	d_hair_d = "rbxassetid://103852855162977",
	d_hair_d_rim = "rbxassetid://103423930749682",
	d_hand = "rbxassetid://115568525488259",
	d_hand_l = "rbxassetid://130498873866737",
	d_hand_l_rim = "rbxassetid://123099456989098",
	d_hand_rim = "rbxassetid://138748580432248",
	d_head = "rbxassetid://112438807833576",
	d_head_rim = "rbxassetid://94837482981767",
	d_hips = "rbxassetid://100057634202907",
	d_hips_rim = "rbxassetid://104312793062029",
	d_larm = "rbxassetid://99600479430913",
	d_larm_rim = "rbxassetid://94446795954331",
	d_lleg = "rbxassetid://71535665513248",
	d_lleg_rim = "rbxassetid://112428861797273",
	d_open = "rbxassetid://96568794856146",
	d_open_l = "rbxassetid://76881703542899",
	d_open_l_rim = "rbxassetid://72409594209620",
	d_open_rim = "rbxassetid://105854640644695",
	d_scarf = "rbxassetid://133239436503993",
	d_scarf_rim = "rbxassetid://120024795511708",
	d_scarfend = "rbxassetid://106289040583581",
	d_scarfend_rim = "rbxassetid://86608938775015",
	d_smile = "rbxassetid://140526829564562",
	d_sole = "rbxassetid://105544530030654",
	d_uarm = "rbxassetid://138813776724450",
	d_uarm_l = "rbxassetid://96056290528349",
	d_uarm_l_rim = "rbxassetid://95569105351042",
	d_uarm_rim = "rbxassetid://134624169195088",
	d_uleg = "rbxassetid://80136297645242",
	d_uleg_rim = "rbxassetid://119287365134373",
	eelhead = "rbxassetid://100116354450563",
	eeljaw = "rbxassetid://126898056999906",
	eellink = "rbxassetid://101958440264395",
	eye = "rbxassetid://135272068695251",
	finfan = "rbxassetid://81433687150332",
	finger = "rbxassetid://78506921148917",
	fingertip = "rbxassetid://113664865799639",
	flower = "rbxassetid://92560256108579",
	fold = "rbxassetid://95506012055370",
	forearm = "rbxassetid://105758841878801",
	froth = "rbxassetid://81095038095145",
	galaxy = "rbxassetid://118429178579319",
	galaxy_rim = "rbxassetid://78198701656688",
	galaxy_stars = "rbxassetid://121308023220182",
	galaxy_suns = "rbxassetid://113978549825237",
	h_band = "rbxassetid://119342684394297",
	h_boot = "rbxassetid://138060947404902",
	h_brow = "rbxassetid://100954561387266",
	h_chest = "rbxassetid://74039723002960",
	h_cuff = "rbxassetid://134332786318888",
	h_foot = "rbxassetid://122813249986932",
	h_hair = "rbxassetid://123181856849153",
	h_hand = "rbxassetid://119539733835567",
	h_head = "rbxassetid://133821943235411",
	h_hem = "rbxassetid://101275013455509",
	h_hips = "rbxassetid://80043423856035",
	h_larm = "rbxassetid://74522947094076",
	h_lash = "rbxassetid://125940327050089",
	h_lleg = "rbxassetid://104404124805272",
	h_mark = "rbxassetid://124653636545966",
	h_ribbon = "rbxassetid://129359863045471",
	h_ribbonend = "rbxassetid://116300308669833",
	h_scarf = "rbxassetid://93679942974808",
	h_shirt = "rbxassetid://83942574249045",
	h_sole = "rbxassetid://109557212555899",
	h_streak = "rbxassetid://100859031118441",
	h_trim = "rbxassetid://82747566090443",
	h_uarm = "rbxassetid://101930365451474",
	h_uleg = "rbxassetid://73059874794969",
	horn = "rbxassetid://126469479010099",
	iceblock = "rbxassetid://71485881806947",
	leaf = "rbxassetid://120627457896004",
	lid = "rbxassetid://79326971967123",
	mask = "rbxassetid://120792429212775",
	moon = "rbxassetid://93760757850943",
	note = "rbxassetid://78506190820061",
	palm = "rbxassetid://72790803743003",
	paper = "rbxassetid://109436630360491",
	petal = "rbxassetid://88695023814749",
	pillar = "rbxassetid://138298645613574",
	planet = "rbxassetid://93619567370195",
	planet_ring = "rbxassetid://132782865817172",
	rain_drops = "rbxassetid://120341589031497",
	rain_streaks = "rbxassetid://97982567500355",
	rock1 = "rbxassetid://115961254167287",
	rock2 = "rbxassetid://114666912593818",
	rock3 = "rbxassetid://112229505560143",
	shark = "rbxassetid://74925234522145",
	sickle = "rbxassetid://93160206109355",
	skull = "rbxassetid://78090194554016",
	slab = "rbxassetid://134015890492677",
	splashcrown = "rbxassetid://137365970465548",
	splinter = "rbxassetid://132059120753156",
	staff = "rbxassetid://74479068296599",
	star_shell1 = "rbxassetid://118439292637766",
	star_shell2 = "rbxassetid://86329897071440",
	stoneblock = "rbxassetid://76077110439374",
	stream = "rbxassetid://119132748421065",
	sucker = "rbxassetid://110727383921945",
	swell = "rbxassetid://140371515757884",
	sword = "rbxassetid://77328537041143",
	tide_a1 = "rbxassetid://110074568982622",
	tide_a1_rim = "rbxassetid://124084661401601",
	tide_a1_vein = "rbxassetid://83857955695799",
	tide_a2 = "rbxassetid://116309569996794",
	tide_a2_rim = "rbxassetid://88268685836447",
	tide_a2_vein = "rbxassetid://121393155231148",
	tide_a3 = "rbxassetid://122881256315216",
	tide_a3_rim = "rbxassetid://131978779172207",
	tide_a3_vein = "rbxassetid://84453123223778",
	tide_a4 = "rbxassetid://109620899591586",
	tide_a4_rim = "rbxassetid://87731150075194",
	tide_a4_vein = "rbxassetid://115495597176783",
	tide_a5 = "rbxassetid://99413279921122",
	tide_a5_rim = "rbxassetid://111100810653066",
	tide_a5_vein = "rbxassetid://91953189819939",
	tide_a6 = "rbxassetid://102851611354930",
	tide_a6_rim = "rbxassetid://73954215688388",
	tide_a6_vein = "rbxassetid://97856965426969",
	tide_a7 = "rbxassetid://96287922306117",
	tide_a7_rim = "rbxassetid://96892612445173",
	tide_a7_vein = "rbxassetid://111732702061918",
	tide_a8 = "rbxassetid://136039554813879",
	tide_a8_rim = "rbxassetid://71653334568758",
	tide_a8_vein = "rbxassetid://102577489945945",
	tide_b1 = "rbxassetid://140466119885333",
	tide_b1_rim = "rbxassetid://71803892454357",
	tide_b1_vein = "rbxassetid://75047159062681",
	tide_b2 = "rbxassetid://128806936378347",
	tide_b2_rim = "rbxassetid://86340562128997",
	tide_b2_vein = "rbxassetid://121795647865567",
	tide_b3 = "rbxassetid://71675283803941",
	tide_b3_rim = "rbxassetid://88598066888382",
	tide_b3_vein = "rbxassetid://123102722004112",
	tide_b4 = "rbxassetid://76735127469716",
	tide_b4_rim = "rbxassetid://99336212754822",
	tide_b4_vein = "rbxassetid://92938265753001",
	tide_b5 = "rbxassetid://138146671533489",
	tide_b5_rim = "rbxassetid://84520768593224",
	tide_b5_vein = "rbxassetid://138227011481532",
	tide_b6 = "rbxassetid://134294216242164",
	tide_b6_rim = "rbxassetid://107776468434538",
	tide_b6_vein = "rbxassetid://85506878393264",
	tide_b7 = "rbxassetid://108343701410569",
	tide_b7_rim = "rbxassetid://136683300702868",
	tide_b7_vein = "rbxassetid://119387264219327",
	tide_b8 = "rbxassetid://120835876942995",
	tide_b8_rim = "rbxassetid://136913448555481",
	tide_b8_vein = "rbxassetid://95116475294129",
	tide_pillar = "rbxassetid://107167457190144",
	tide_pillar_rim = "rbxassetid://84959892625378",
	tide_pillar_vein = "rbxassetid://76445251213800",
	tide_slash = "rbxassetid://78520900479069",
	tide_slash_rim = "rbxassetid://81953576355385",
	tide_slash_vein = "rbxassetid://128196048589845",
	tongue = "rbxassetid://84871256747619",
	wave = "rbxassetid://111434072638921",
	whirlfroth = "rbxassetid://80261319809849",
	whirlwall = "rbxassetid://105159643177186",
} :: { [string]: string } -- palm = "rbxassetid://123", ...
type Info = { size: Vector3, middle: Vector3, part: MeshPart? }
local ready: { [string]: Info } = {}
local folder: Instance? = nil

function Shapes.setup(data: Instance)
	folder = data
end

local CODE = {}
do
	local s = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/"
	for i = 1, 64 do
		CODE[string.byte(s, i)] = i - 1
	end
end
local function decode(s: string): buffer
	local pad = if string.sub(s, -2) == "==" then 2 elseif string.sub(s, -1) == "=" then 1 else 0
	local out, o = buffer.create(#s // 4 * 3 - pad), 0
	for i = 1, #s, 4 do
		local a, b, c, d = string.byte(s, i, i + 3)
		local v = CODE[a] * 262144 + CODE[b] * 4096 + (CODE[c] or 0) * 64 + (CODE[d] or 0)
		for k = 0, 2 do
			if o < buffer.len(out) then
				buffer.writeu8(out, o, bit32.extract(v, 16 - 8 * k, 8))
				o += 1
			end
		end
	end
	return out
end

-- Reads one shape: positions, normals, shade 0..1 and faces (numbers start at 1).
function Shapes.read(d: any): (Info, { Vector3 }, { Vector3 }, { number }, { { number } })
	local b = decode(d.d)
	local lo, hi = Vector3.new(d.lo[1], d.lo[2], d.lo[3]), Vector3.new(d.hi[1], d.hi[2], d.hi[3])
	local size, V, N, C, F = hi - lo, {}, {}, {}, {}
	for i = 0, d.v - 1 do
		local o = i * 10
		V[i + 1] = lo + Vector3.new(buffer.readu16(b, o) / 65535 * size.X, buffer.readu16(b, o + 2) / 65535 * size.Y, buffer.readu16(b, o + 4) / 65535 * size.Z)
		N[i + 1] = Vector3.new(buffer.readi8(b, o + 6), buffer.readi8(b, o + 7), buffer.readi8(b, o + 8)) / 127
		C[i + 1] = buffer.readu8(b, o + 9) / 255
	end
	for i = 0, d.f - 1 do
		local o = d.v * 10 + i * 6
		F[i + 1] = { buffer.readu16(b, o) + 1, buffer.readu16(b, o + 2) + 1, buffer.readu16(b, o + 4) + 1 }
	end
	return { size = size, middle = (lo + hi) / 2 }, V, N, C, F
end

-- Hard work is cut into slices, so that no picture of the game has to wait for it.
local sliceAt = 0
local function breathe()
	if os.clock() - sliceAt > 0.004 then
		task.wait()
		sliceAt = os.clock()
	end
end
local function box(d: any): Info -- how big it is, without its corners and faces
	local lo, hi = Vector3.new(d.lo[1], d.lo[2], d.lo[3]), Vector3.new(d.hi[1], d.hi[2], d.hi[3])
	return { size = hi - lo, middle = (lo + hi) / 2 }
end
local busy = false
local function build(name: string, d: any): Info
	local id = Shapes.IDS[name]
	if id then -- it comes finished from Roblox, nothing has to be calculated
		local came, mesh = pcall(function(): MeshPart
			return AssetService:CreateMeshPartAsync(Content.fromUri(id), { CollisionFidelity = Enum.CollisionFidelity.Box })
		end)
		if came then
			local r = box(d)
			mesh.Name = name
			r.part = mesh
			return r
		end
		warn("[MoveKit] shape " .. name .. " did not come from Roblox, it is built here instead: " .. tostring(mesh))
	end
	while busy do -- one after the other: there is little room for shapes that can be edited
		task.wait()
	end
	busy = true
	breathe()
	local info, V, N, C, F = Shapes.read(d)
	local em: any = nil
	local ok, part = pcall(function(): MeshPart
		em = AssetService:CreateEditableMesh()
		assert(em, "no memory left for shapes that can be edited")
		local v, n, c = {}, {}, {}
		for i, p in V do
			v[i] = em:AddVertex(p - info.middle)
			n[i] = em:AddNormal(N[i])
			c[i] = em:AddColor(Color3.new(C[i], C[i], C[i]), 1)
			if i % 64 == 0 then
				breathe()
			end
		end
		for i, f in F do
			local face = em:AddTriangle(v[f[1]], v[f[2]], v[f[3]])
			em:SetFaceNormals(face, { n[f[1]], n[f[2]], n[f[3]] })
			em:SetFaceColors(face, { c[f[1]], c[f[2]], c[f[3]] })
			if i % 64 == 0 then
				breathe()
			end
		end
		-- An editable mesh is dear, and all of them together have a small budget: in Studio (28.12.2026) most of our 201 shapes got nothing.
		-- So the finished shape becomes fixed data and the editable copy goes at once.
		local result, fixed = AssetService:CreateDataModelContentAsync(Content.fromObject(em))
		assert(result == Enum.CreateContentResult.Success, tostring(result))
		return AssetService:CreateMeshPartAsync(fixed, { CollisionFidelity = Enum.CollisionFidelity.Box })
	end)
	if em then
		em:Destroy()
	end
	busy = false
	if ok then
		part.Name = name
		info.part = part
	else
		warn("[MoveKit] shape " .. name .. " could not be built: " .. tostring(part))
	end
	return info
end

local function source(name: string): any
	local m = folder and folder:FindFirstChild(name)
	assert(m and m:IsA("ModuleScript"), "[MoveKit] no shape called " .. name)
	return (require :: any)(m)
end
local asked: { [string]: boolean } = {}
function Shapes.load(name: string): Info -- waits until the shape is there (MoveKit.warm, Doll); never call it while a picture is drawn
	while asked[name] and not ready[name] do -- somebody else is building it right now
		task.wait()
	end
	local r = ready[name]
	if not r then
		local d = source(name)
		asked[name] = true
		r = build(name, d)
		ready[name] = r
	end
	return r
end
function Shapes.now(name: string): Info? -- for drawing: the shape if it is there, else nil, and it is built in the background
	if not ready[name] and not asked[name] then
		task.spawn(Shapes.load, name)
	end
	local r = ready[name]
	return if r and r.part then r else nil
end
local sizes: { [string]: Info } = {}
function Shapes.info(name: string): Info -- only how big it is, at once
	local r = sizes[name]
	if not r then
		r = box(source(name))
		sizes[name] = r
	end
	return r
end
function Shapes.names(): { string }
	local out = {}
	if folder then
		for _, m in folder:GetChildren() do
			table.insert(out, m.Name)
		end
	end
	table.sort(out)
	return out
end
return Shapes
