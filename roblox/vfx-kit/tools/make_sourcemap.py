"""Write sourcemap.json for luau-lsp type checks (ReplicatedStorage.VfxKit, VfxKitNet, VfxEffects, VfxDemo)."""
import json, os
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
def mod(name, path, children=None, cls="ModuleScript"):
    d = {"name": name, "className": cls, "filePaths": [path]}
    if children:
        d["children"] = children
    return d
def folder_mods(folder):
    if not os.path.isdir(folder):
        return []
    return [mod(n[:-5], f"{folder}/{n}") for n in sorted(os.listdir(folder)) if n.endswith(".luau") and n != "init.luau"]
rs = {"name": "ReplicatedStorage", "className": "ReplicatedStorage", "children": [
    mod("VfxKit", "src/VfxKit/init.luau", folder_mods("src/VfxKit")),
    mod("VfxKitNet", "src/VfxKitNet.luau"),
    {"name": "VfxEffects", "className": "Folder", "children": folder_mods("src/Effects")},
    {"name": "VfxAnims", "className": "Folder", "children": folder_mods("src/VfxAnims")}]}
sp = {"name": "StarterPlayer", "className": "StarterPlayer", "children": [{"name": "StarterPlayerScripts", "className": "StarterPlayerScripts", "children": [mod("VfxShowcase", "demos/VfxShowcase.client.luau", cls="LocalScript")]}]}
sss = {"name": "ServerScriptService", "className": "ServerScriptService", "children": [mod("VfxServer", "demos/VfxServer.server.luau", cls="Script")]}
json.dump({"name": "Game", "className": "DataModel", "children": [rs, sp, sss]}, open("sourcemap.json", "w"), indent=1)
print("sourcemap.json written")
