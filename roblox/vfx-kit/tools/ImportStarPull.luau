-- Studio command bar, in Edit mode, once for each file, after importing Modelle/StarPull.glb or Modelle/StarEye.glb (Home > Import 3D, default settings;
-- the imported model must be the selected thing in the Explorer): puts the model where the effects look for it and sets what the importer cannot know.
-- Changes nothing else in the place. StarPull is enough for the scene "Star Pull", the whole film "Star Eye" needs both.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local model = game:GetService("Selection"):Get()[1]
assert(model and model:FindFirstChild("MarkO", true), "Select the imported model first")
local name, expected = "StarPull", 94
if model:FindFirstChild("Pic_eye_whole", true) then
	name, expected = "StarEye", 266
else
	assert(model:FindFirstChild("StarSmall", true), "This is neither StarPull nor StarEye")
end
local folder = ReplicatedStorage:FindFirstChild("VfxAssets") or Instance.new("Folder")
folder.Name, folder.Parent = "VfxAssets", ReplicatedStorage
assert(not folder:FindFirstChild(name), "VfxAssets." .. name .. " is already there")
model.Name = name
local meshes = 0
for _, d in model:GetDescendants() do
	if d:IsA("MeshPart") then
		meshes += 1
		d.Anchored, d.CanCollide = true, false
		d.RenderFidelity = Enum.RenderFidelity.Precise -- otherwise Studio thins out the stars from far away
		d.CollisionFidelity = Enum.CollisionFidelity.Box
	end
end
model.Parent = folder
print(("%s ready: %d meshes (%d expected)"):format(name, meshes, expected))
