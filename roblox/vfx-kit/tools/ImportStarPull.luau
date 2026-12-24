-- Studio command bar, once, in Edit mode, after importing Modelle/StarPull.glb (Home > Import 3D, default settings; it must be the selected thing in the Explorer):
-- puts the models where the effect looks for them and sets what the importer cannot know. Changes nothing else in the place.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local model = game:GetService("Selection"):Get()[1]
assert(model and model:FindFirstChild("MarkO", true) and model:FindFirstChild("StarSmall", true), "Select the imported StarPull model first")
local folder = ReplicatedStorage:FindFirstChild("VfxAssets") or Instance.new("Folder")
folder.Name, folder.Parent = "VfxAssets", ReplicatedStorage
assert(not folder:FindFirstChild("StarPull"), "VfxAssets.StarPull is already there")
model.Name = "StarPull"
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
print(("StarPull ready: %d meshes (67 expected)"):format(meshes))
