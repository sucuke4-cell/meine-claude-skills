"""Writes the files one opens or drags into Roblox Studio (nothing is uploaded):
    out/AuraKit_TestWorld.rbxlx   a whole place: open it, press Play, press G
    out/AuraKit.rbxmx             only the kit, for your own game (README: which folder goes where)
--map <file>: also the list of files for luau-lsp."""
import json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); MK = os.path.join(os.path.dirname(ROOT), "move-kit"); sys.dont_write_bytecode = True; sys.path.insert(0, os.path.join(MK, "tools"))
import build_place as b
# what the aura needs of MoveKit; the 39 moves, the target and the rest stay out
NEED = "Easel Pen Num Ground Pictures PictureIds Shapes Skins Stuff Aura Acting Recorded Doll Lens Voice Sounds".split(); SHAPES = "rock1 rock2 rock3 slab".split()
def read(p): return open(p, encoding="utf-8").read()
INIT = "-- Only the pieces AuraKit needs. If your game has the whole MoveKit already, use that one and leave this folder out.\nreturn {}\n"
def mods(d, names): return "".join(b.item("ModuleScript", n, read(f"{d}/{n}.luau")) for n in names)
def own(): return sorted(f[:-5] for f in os.listdir(ROOT + "/src/AuraKit") if f != "init.luau")
def kit():
    return (b.item("ModuleScript", "AuraKit", read(ROOT + "/src/AuraKit/init.luau"), mods(ROOT + "/src/AuraKit", own())) + b.item("ModuleScript", "MoveKit", INIT, mods(MK + "/src/MoveKit", NEED))
            + b.item("Folder", "MoveKit_Shapes", None, mods(MK + "/src/Shapes", SHAPES)))
def write(name, body):
    p = os.path.join(ROOT, "out", name); open(p, "w", encoding="utf-8").write('<roblox version="4">\n' + body + "</roblox>\n"); print(f"{name}: {os.path.getsize(p) / 1e6:.2f} MB")
if __name__ == "__main__":
    b.ids(); os.makedirs(ROOT + "/out", exist_ok=True)
    server = b.item("Script", "AuraServer", read(ROOT + "/src/Server/AuraServer.server.luau")); client = b.item("LocalScript", "AuraClient", read(ROOT + "/src/Client/AuraClient.client.luau"))
    world = b.item("Script", "AuraWorld", read(ROOT + "/src/Place/AuraWorld.server.luau"), b.item("ModuleScript", "Square", read(MK + "/src/Place/Square.luau")))
    spawn = b.item("SpawnLocation", "Spawn", None, "", '<bool name="Anchored">true</bool><CoordinateFrame name="CFrame"><X>0</X><Y>-0.5</Y><Z>14</Z><R00>1</R00><R01>0</R01><R02>0</R02><R10>0</R10><R11>1</R11><R12>0</R12><R20>0</R20><R21>0</R21><R22>1</R22></CoordinateFrame><Vector3 name="size"><X>10</X><Y>1</Y><Z>10</Z></Vector3><float name="Transparency">1</float>')
    write("AuraKit_TestWorld.rbxlx", b.item("Workspace", "Workspace", None, spawn) + b.item("ReplicatedStorage", "ReplicatedStorage", None, kit()) + b.item("ServerScriptService", "ServerScriptService", None, server + world)
          + b.surfaces()[0] + b.item("Lighting", "Lighting", None, "", b.LIGHT) + b.item("StarterPlayer", "StarterPlayer", None, b.item("StarterPlayerScripts", "StarterPlayerScripts", None, client)))
    write("AuraKit.rbxmx", b.item("Folder", "AuraKit_Package", None, b.item("Folder", "into ReplicatedStorage", None, kit()) + b.item("Folder", "into ServerScriptService", None, server) + b.item("Folder", "into StarterPlayerScripts", None, client)))
    if "--map" in sys.argv:
        def m(name, path, kids=None, cls="ModuleScript"): return dict(name=name, className=cls, filePaths=[path], **(dict(children=kids) if kids else {}))
        def f(name, kids, cls="Folder"): return dict(name=name, className=cls, children=kids)
        S, K = ROOT + "/src/", MK + "/src/"
        json.dump(f("Game", [f("ReplicatedStorage", [m("AuraKit", S + "AuraKit/init.luau", [m(n, f"{S}AuraKit/{n}.luau") for n in own()]), m("MoveKit", K + "MoveKit/init.luau", [m(n, f"{K}MoveKit/{n}.luau") for n in NEED]), f("MoveKit_Shapes", [m(n, f"{K}Shapes/{n}.luau") for n in SHAPES])], "ReplicatedStorage"),
            f("ServerScriptService", [m("AuraServer", S + "Server/AuraServer.server.luau", cls="Script"), m("AuraWorld", S + "Place/AuraWorld.server.luau", [m("Square", K + "Place/Square.luau")], "Script")], "ServerScriptService"),
            f("StarterPlayer", [f("StarterPlayerScripts", [m("AuraClient", S + "Client/AuraClient.client.luau", cls="LocalScript")], "StarterPlayerScripts")], "StarterPlayer")], "DataModel"), open(sys.argv[sys.argv.index("--map") + 1], "w"))
