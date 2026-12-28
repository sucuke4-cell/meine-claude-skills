"""Tells luau-lsp where the files live in the game: python tools/sourcemap.py <out.json>"""
import json, os, sys
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(R)
def mod(name, path, kids=None, cls="ModuleScript"): return {"name": name, "className": cls, "filePaths": [os.path.join(R, path)], **({"children": kids} if kids else {})}
def folder(d): return [mod(f[:-5], f"{d}/{f}") for f in sorted(os.listdir(d)) if f.endswith(".luau") and f != "init.luau"]
def fold(name, kids, cls="Folder"): return {"name": name, "className": cls, "children": kids}
kit = mod("MoveKit", "src/MoveKit/init.luau", folder("src/MoveKit") + [fold("Pieces", folder("src/MoveKit/Pieces"))])
json.dump({"name": "Game", "className": "DataModel", "children": [fold("ReplicatedStorage", [kit, fold("MoveKit_Shapes", folder("src/Shapes"))], "ReplicatedStorage"),
    fold("ServerScriptService", [mod("MoveKitServer", "src/Server/MoveKitServer.server.luau", cls="Script"), mod("TestWorld", "src/Place/TestWorld.server.luau", [mod("Square", "src/Place/Square.luau")], cls="Script")], "ServerScriptService"),
    fold("StarterPlayer", [fold("StarterPlayerScripts", [mod("MoveKitClient", "src/Client/MoveKitClient.client.luau", cls="LocalScript"), mod("TestPanel", "src/Place/TestPanel.client.luau", cls="LocalScript")], "StarterPlayerScripts")], "StarterPlayer")]}, open(sys.argv[1], "w"))
