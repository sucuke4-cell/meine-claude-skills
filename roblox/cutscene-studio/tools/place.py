"""Writes out/<Scene>.rbxlx (a whole place: open it in Studio, press Play) and out/CutsceneStudio.rbxmx (the kit alone). Nothing leaves this computer. Called by studio.py place <Scene>."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); MK = os.path.join(os.path.dirname(ROOT), "move-kit"); sys.path.insert(0, os.path.join(MK, "tools"))
import build_place as bp
def read(p): return open(p, encoding="utf-8").read()
def mod(name, path, kids="", cls="ModuleScript"): return bp.item(cls, name, read(path), kids)
def write(name, scene, stage, modules):
    out = os.path.join(ROOT, "out"); os.makedirs(out, exist_ok=True); a, b = bp.ids(); print(f"pictures: {a} of {b} have an id"); service, _ = bp.surfaces(); name = os.path.basename(name).replace(".luau", ""); src = os.path.join(ROOT, "src")
    def kit(k): return mod(k, modules[k], "".join(mod(m.split("/")[1], p) for m, p in modules.items() if m.startswith(k + "/")))
    ours = kit("CutsceneStudio"); scenes = bp.item("Folder", "Cutscenes", None, mod(name, scene)); shared = ours + kit("SceneKit") + bp.kit(); vfx = kit("VfxKit") + bp.item("Folder", "VfxEffects", None, "".join(mod(m.split("/")[1], p) for m, p in modules.items() if m.startswith("Effects/"))) if "VfxKit" in modules else ""; server, client = mod("CutsceneServer", src + "/Server/CutsceneServer.luau"), mod("CutsceneClient", src + "/Client/CutsceneClient.client.luau", cls="LocalScript")
    demo = read(src + "/Server/Demo.server.luau").replace('"MoonCatch", 33', f'"{name}", {length(scene)}')
    spawn = bp.item("SpawnLocation", "Spawn", None, "", '<bool name="Anchored">true</bool><CoordinateFrame name="CFrame"><X>30</X><Y>0.5</Y><Z>26</Z><R00>1</R00><R01>0</R01><R02>0</R02><R10>0</R10><R11>1</R11><R12>0</R12><R20>0</R20><R21>0</R21><R22>1</R22></CoordinateFrame><Vector3 name="size"><X>8</X><Y>1</Y><Z>8</Z></Vector3>')
    stage = mod("Set", stage) if stage else bp.item("ModuleScript", "Set", "return { build = function() end, air = function() end }")
    def save(f, body):
        p = os.path.join(out, f); open(p, "w", encoding="utf-8").write('<roblox version="4">\n' + body + "</roblox>\n"); print(f"{p}: {os.path.getsize(p) / 1e6:.2f} MB")
    save(name + ".rbxlx", bp.item("Workspace", "Workspace", None, spawn) + bp.item("ReplicatedStorage", "ReplicatedStorage", None, shared + vfx + scenes) + bp.item("ServerScriptService", "ServerScriptService", None, server + bp.item("Script", "Demo", demo, stage)) + service + bp.item("StarterPlayer", "StarterPlayer", None, bp.item("StarterPlayerScripts", "StarterPlayerScripts", None, client)))
    save("CutsceneStudio.rbxmx", bp.item("Folder", "CutsceneStudio_Package", None, bp.item("Folder", "into ReplicatedStorage", None, shared + bp.item("Folder", "Cutscenes")) + bp.item("Folder", "into ServerScriptService", None, server) + bp.item("Folder", "into StarterPlayerScripts", None, client)))
def length(scene):
    import re; t = read(scene); m = re.search(r"length = ([\d.]+)", t); return int(float(m[1]) * 1.3 + 3) if m else 60
