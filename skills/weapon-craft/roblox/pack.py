"""All scripts as one file for Roblox Studio (drag it into the window): python pack.py OUT.rbxmx"""
import os, sys
from xml.sax.saxutils import escape
H = os.path.dirname(os.path.abspath(__file__)); n = [0]
def item(cls, name, src="", kids="", run=None): n[0] += 1; return f'<Item class="{cls}" referent="R{n[0]}"><Properties><string name="Name">{escape(name)}</string>' + (f'<ProtectedString name="Source">{escape(src)}</ProtectedString>' if src else "") + f"</Properties>{kids}</Item>"
rd = lambda p: open(os.path.join(H, p)).read()
mods = "".join(item("ModuleScript", m, rd(f"{d}/{m}.luau")) for d, m in (("src", "LivingRig"), ("src", "Moonmoth"), ("src", "MoonmothRules"), ("game", "MoonmothSetup")))
doc = "".join((item("Folder", "Moonmoth", kids=mods), item("Script", "MoonmothServer", rd("game/MoonmothServer.server.luau")), item("LocalScript", "MoonmothClient", rd("game/MoonmothClient.client.luau"))))
open(sys.argv[1], "w").write('<roblox version="4">' + item("Folder", "Moonmoth_Einbau", kids=doc) + "</roblox>"); print("OK", n[0], "objects")
