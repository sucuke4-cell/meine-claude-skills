"""Writes the files one opens or drags into Roblox Studio (no upload, nothing leaves this computer):
    out/MoveKit_TestWorld.rbxlx   a whole place: open it, press Play
    out/MoveKit.rbxmx             only the kit, for your own game (see README: which folder goes where)
Also writes src/MoveKit/PictureIds.luau from the list of our uploaded pictures (vfx-kit/Textures.luau). Own ids typed in there are kept."""
import json, os, re, glob
from xml.sax.saxutils import escape
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); VFX = os.path.join(ROOT, "../vfx-kit")
def read(p): return open(os.path.join(ROOT, p), encoding="utf-8").read()
def ids():
    path = os.path.join(ROOT, "src/MoveKit/PictureIds.luau"); own = {f[:-4] for f in os.listdir(os.path.join(ROOT, "pictures")) if f.endswith(".png")}
    lists = [open(p, encoding="utf-8").read() for p in (os.path.join(VFX, "src/VfxKit/Textures.luau"), path) if os.path.exists(p)]
    known = {}
    for t in lists: known.update({k: v for k, v in re.findall(r'(\w+) = "(rbxassetid://\d+)"', t)})
    code = "".join(open(f, encoding="utf-8").read() for f in glob.glob(os.path.join(ROOT, "src/MoveKit/**/*.luau"), recursive=True) + glob.glob(os.path.join(os.path.dirname(ROOT), "aura-kit/src/AuraKit/*.luau")) if "PictureIds" not in f and not f.endswith("Pictures.luau"))
    have = own | {f[:-4] for f in os.listdir(os.path.join(VFX, "textures")) if f.endswith(".png")}
    said = set(re.findall(r'"([a-z0-9_]+)"', code)); used = sorted(n for n in have if n in said or (n[-1].isdigit() and "_8x8" not in n and "_4x4" not in n and n.rstrip("0123456789") in said))  # "sim_slash" .. 1
    s = "-- Every picture the kit uses, with its Roblox id. \"\" = not uploaded yet, a simpler one stands in. Written by tools/build_place.py, ids typed here are kept.\nreturn {\n"
    s += "".join(f'\t{n} = "{known.get(n, "")}",{"" if n in known else " -- upload " + ("move-kit/pictures/" if n in own else "vfx-kit/textures/") + n + ".png"}\n' for n in used) + "}\n"
    open(path, "w", encoding="utf-8").write(s); return sum(n in known for n in used), len(used)
n = 0
def item(cls, name, source=None, kids="", props=""):
    global n; n += 1
    src = f'<ProtectedString name="Source">{escape(source)}</ProtectedString>' if source is not None else ""
    return f'<Item class="{cls}" referent="R{n}"><Properties><string name="Name">{escape(name)}</string>{src}{props}</Properties>{kids}</Item>\n'
def kit():
    pieces = "".join(item("ModuleScript", f[:-5], read("src/MoveKit/Pieces/" + f)) for f in sorted(os.listdir(os.path.join(ROOT, "src/MoveKit/Pieces"))))
    mods = "".join(item("ModuleScript", f[:-5], read("src/MoveKit/" + f)) for f in sorted(os.listdir(os.path.join(ROOT, "src/MoveKit"))) if f.endswith(".luau") and f != "init.luau")
    shapes = "".join(item("ModuleScript", f[:-5], read("src/Shapes/" + f)) for f in sorted(os.listdir(os.path.join(ROOT, "src/Shapes"))))
    return item("ModuleScript", "MoveKit", read("src/MoveKit/init.luau"), mods + item("Folder", "Pieces", None, pieces)) + item("Folder", "MoveKit_Shapes", None, shapes)
def script(cls, f, kids=""): return item(cls, os.path.basename(f).split(".")[0], read(f), kids)
BASE = dict(Plastic=256, SmoothPlastic=272, Wood=512, WoodPlanks=528, Basalt=788, Slate=800, Brick=848, Cobblestone=880, Metal=1088, Grass=1280, Fabric=1312, Ground=1360, Ice=1536, CeramicTiles=2306, Leather=2309, Plaster=2310, Rubber=2311)
def surfaces():  # surfaces/ids.json = { "stone_c": "rbxassetid://123", ... }: only surfaces with an uploaded colour picture become a MaterialVariant
    rows = json.loads(read("surfaces/list.json")); path = os.path.join(ROOT, "surfaces/ids.json"); known = json.load(open(path)) if os.path.exists(path) else {}; out = ""
    for name, r in rows.items():
        if not known.get(name + "_c"): continue
        maps = "".join(f'<Content name="{k}"><url>{escape(known[f"{name}_{s}"])}</url></Content>' for k, s in (("ColorMap", "c"), ("NormalMap", "n"), ("RoughnessMap", "r"), ("MetalnessMap", "m")) if known.get(f"{name}_{s}"))
        out += item("MaterialVariant", "MK_" + name, None, "", f'<token name="BaseMaterial">{BASE[r["base"]]}</token><float name="StudsPerTile">{r["studs"]}</float>{maps}')
    print(f"surfaces: {out.count('class="MaterialVariant"')} of {len(rows)} are uploaded"); return item("MaterialService", "MaterialService", None, out), out
def write(name, body):
    p = os.path.join(ROOT, "out", name)
    open(p, "w", encoding="utf-8").write('<roblox version="4">\n' + body + "</roblox>\n"); print(f"{name}: {os.path.getsize(p) / 1e6:.2f} MB")
# Studio takes a file without the mark RBX_LightingTechnologyUnifiedMigration for an old place and turns its light into the flat Soft style while opening,
# whatever LightingStyle says (measured 2026-12-28 with a file Studio saved itself). The BinaryString below is that one attribute, true.
LIGHT = ('<token name="Technology">5</token><token name="LightingStyle">0</token><bool name="PrioritizeLightingQuality">true</bool><bool name="GlobalShadows">true</bool>'
         '<float name="EnvironmentDiffuseScale">1</float><float name="EnvironmentSpecularScale">1</float><float name="ShadowSoftness">0.25</float>'
         '<BinaryString name="AttributesSerialize">AQAAACYAAABSQlhfTGlnaHRpbmdUZWNobm9sb2d5VW5pZmllZE1pZ3JhdGlvbgMB</BinaryString>')
if __name__ == "__main__":
    a, b = ids(); print(f"pictures: {a} of {b} have an id")
    service, variants = surfaces()
    server, client = script("Script", "src/Server/MoveKitServer.server.luau"), script("LocalScript", "src/Client/MoveKitClient.client.luau")
    spawn = item("SpawnLocation", "Spawn", None, "", '<bool name="Anchored">true</bool><CoordinateFrame name="CFrame"><X>0</X><Y>-0.5</Y><Z>14</Z><R00>1</R00><R01>0</R01><R02>0</R02><R10>0</R10><R11>1</R11><R12>0</R12><R20>0</R20><R21>0</R21><R22>1</R22></CoordinateFrame><Vector3 name="size"><X>10</X><Y>1</Y><Z>10</Z></Vector3><float name="Transparency">1</float>')
    write("MoveKit_TestWorld.rbxlx", item("Workspace", "Workspace", None, spawn) + item("ReplicatedStorage", "ReplicatedStorage", None, kit())
          + item("ServerScriptService", "ServerScriptService", None, server + script("Script", "src/Place/TestWorld.server.luau", item("ModuleScript", "Square", read("src/Place/Square.luau"))))
          + service
          + item("Lighting", "Lighting", None, "", LIGHT)
          + item("StarterPlayer", "StarterPlayer", None, item("StarterPlayerScripts", "StarterPlayerScripts", None, client + script("LocalScript", "src/Place/TestPanel.client.luau"))))
    write("MoveKit.rbxmx", item("Folder", "MoveKit_Package", None, item("Folder", "into ReplicatedStorage", None, kit()) + item("Folder", "into ServerScriptService", None, server) + item("Folder", "into StarterPlayerScripts", None, client) + (item("Folder", "into MaterialService", None, variants) if variants else "")))
