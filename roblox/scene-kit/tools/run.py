"""Runs a SceneKit scene without Roblox Studio (our stand-in for Roblox + the luau program).
  python3 tools/run.py test  <luau dir>                      types, unit tests and the example scene
  python3 tools/run.py check <luau dir> <scene.luau>         camera and rhythm check of one scene
  python3 tools/run.py dump  <luau dir> <scene.luau> out.json 0.5,2,3.4   parts + camera at these moments (for storyboard.py)
A scene file returns { new = function(SceneKit, origin, onEnd) -> Scene }. <luau dir>: luau, luau-lsp, globalTypes.d.luau (github luau-lang/luau, JohnnyMorganz/luau-lsp)."""
import json, os, subprocess, sys, tempfile
K = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
rd = lambda p: open(p, encoding="utf-8").read()


def quote(t):
    eq = "="
    while "]" + eq + "]" in t: eq += "="
    return f"[{eq}[\n{t}]{eq}]"


def run(luau, scene, body, times=""):
    mods = {n[:-5]: rd(f"{K}/src/SceneKit/{n}") for n in sorted(os.listdir(f"{K}/src/SceneKit")) if n.endswith(".luau")}
    src = "local MOCK = " + quote(rd(f"{K}/../vfx-kit/tools/smoke/mock.luau")) + "\nlocal S = {}\n" + "".join(f'S["{n}"] = {quote(t)}\n' for n, t in mods.items())
    src += f"local SCENE = {quote(rd(scene).replace("= GATE", "= (function() " + rd(f"{K}/demo/SkyGate.luau").replace("--!strict", "") + " end)()"))}\nlocal TIMES = {{{times}}}\n" + rd(f"{K}/tools/env.luau") + "\n" + body
    with tempfile.NamedTemporaryFile("w", suffix=".luau", delete=False, encoding="utf-8") as f: f.write(src)
    r = subprocess.run([f"{luau}/luau", f.name], capture_output=True, text=True); os.unlink(f.name)
    return r


def types(luau):
    m = lambda n, p, c=(): {"name": n, "className": "ModuleScript", "filePaths": [p], "children": list(c)}
    kids = [m(n[:-5], f"src/SceneKit/{n}") for n in sorted(os.listdir(f"{K}/src/SceneKit")) if n.endswith(".luau") and n != "init.luau"]
    tree = {"name": "Game", "className": "DataModel", "children": [{"name": "ReplicatedStorage", "className": "ReplicatedStorage", "children": [m("SceneKit", "src/SceneKit/init.luau", kids), m("SkyGate", "demo/SkyGate.luau")]}]}
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f: json.dump(tree, f)
    files = [f"src/SceneKit/{n}" for n in os.listdir(f"{K}/src/SceneKit")] + ["demo/SkyGate.luau"]
    r = subprocess.run([f"{luau}/luau-lsp", "analyze", f"--definitions=@roblox={luau}/globalTypes.d.luau", f"--sourcemap={f.name}", *files], cwd=K, capture_output=True, text=True); os.unlink(f.name)
    print("\n".join(l for l in (r.stdout + r.stderr).splitlines() if not l.startswith(("[INFO]", "[WARN]"))) or "types: ok")
    return r.returncode == 0


if __name__ == "__main__":
    mode, luau, *a = sys.argv[1:]; luau = os.path.abspath(luau)
    if mode == "test":
        ok = types(luau); r = run(luau, f"{K}/demo/SkyGate.luau", rd(f"{K}/tools/test.luau"))
        print(r.stdout + r.stderr); sys.exit(0 if ok and r.returncode == 0 and "ALL PASS" in r.stdout else 1)
    if mode == "check":
        r = run(luau, a[0], 'local ok = Kit.Check.print(make()); print(if ok then "CHECK PASS" else "CHECK FAIL")')
        print(r.stdout + r.stderr); sys.exit(0 if "CHECK PASS" in r.stdout else 1)
    if mode == "dump":
        r = run(luau, a[0], rd(f"{K}/tools/dump.luau"), a[2])
        if r.returncode: sys.exit(r.stderr)
        open(a[1], "w").write("[" + ",\n".join(l for l in r.stdout.splitlines() if l.startswith("{")) + "]"); print(a[1])
