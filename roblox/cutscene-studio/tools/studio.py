#!/usr/bin/env python3
"""The work bench of CutsceneStudio. Everything runs here without Roblox Studio; Studio stays the judge.
  new     <Name>                          -> scenes/<Name>.luau, a small scene that already runs
  check   <Name>                          finds mistakes: camera, rhythm, silence before the blow, sound, advertising
  test    <Name>                          plays it as the game does: to the end, skipped, stopped; nothing may stay behind
  still   <Name> out.jpg 1.2,3.4,5        pictures of these seconds (as on the screen)        [--col 3] [--size 640x360]
  board   <Name> out.jpg                  three pictures of every shot: look at it before the film
  film    <Name> out.mp4                  the film with sound   [--size 1280x720] [--fps 30] [--from 3 --to 8] [--blur 2] [--look film|game]
  place   <Name>                          -> out/<Name>.rbxlx, a place to open in Studio (press Play)
Needs: the luau program (LUAU=path), node + playwright, ffmpeg, python with numpy scipy soundfile. SOUNDS=folder made by move-kit/tools/sounds.py."""
import json, os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); KITS = os.path.dirname(ROOT); MK = os.path.join(KITS, "move-kit"); VK = os.path.join(KITS, "vfx-kit"); sys.path.insert(0, os.path.join(MK, "tools")); sys.dont_write_bytecode = True
import film as mk
LUAU = os.environ.get("LUAU", "luau"); SOUNDS = os.environ.get("SOUNDS", os.path.join(ROOT, "out/sounds")); WORK = os.environ.get("WORK", os.path.join(ROOT, "out"))
def read(p): return open(p, encoding="utf-8").read()
def scene_path(name): return name if name.endswith(".luau") else os.path.join(ROOT, "scenes", name + ".luau")
def set_of(name): m = re.search(r'set\s*=\s*"(\w+)"', read(scene_path(name))); return m and next(p for p in (os.path.join(ROOT, "scenes", "sets", m[1] + ".luau"), os.path.join(MK, "src/Place", m[1] + ".luau")) if os.path.exists(p))
def modules(scene=""):
    out = {}
    for kit, folder in (("SceneKit", os.path.join(KITS, "scene-kit/src/SceneKit")), ("CutsceneStudio", os.path.join(ROOT, "src/CutsceneStudio"))):
        for f in sorted(os.listdir(folder)):
            if f.endswith(".luau"): out[kit if f == "init.luau" else f"{kit}/{f[:-5]}"] = os.path.join(folder, f)
    if "effects = {" in scene:  # only scenes that play an effect of VfxKit carry it
        for f in sorted(os.listdir(VK + "/src/VfxKit")): out["VfxKit" if f == "init.luau" else f"VfxKit/{f[:-5]}"] = f"{VK}/src/VfxKit/{f}"
        for e in re.findall(r'name = "(\w+)"', scene.split("effects = {", 1)[1].split("\n\t}", 1)[0]): out["Effects/" + e] = f"{VK}/src/Effects/{e}.luau"
    return out
def play(name, dump=True, tool="driver.luau"):
    code = mk.bundle(); more = "".join(f'SOURCES["{k}"] = {mk.quote(read(p))}\n' for k, p in modules(read(scene_path(name))).items()) + f"SOURCES.SCENE = {mk.quote(read(scene_path(name)))}\n"
    if set_of(name): more += f"SOURCES.SET = {mk.quote(read(set_of(name)))}\n"
    cut = code.index("\nlocal say = print"); code = code[:cut] + "\n" + more + code[cut:] + f"local DUMP = {'true' if dump else 'false'}\n" + read(os.path.join(HERE, tool))
    r = mk.run(LUAU, code)
    if tool != "driver.luau": print((r.stdout + r.stderr)[-900:].strip()); return 0 if "SCENE PASSES" in r.stdout and "WARN" not in r.stdout else 1
    J = dict(fps=30, frames=[], sounds=[], emits=[], props=[], plan=[], issues=[], walk={}, warn=[]); where = {}; stage = '{"p":[],"l":[]}'
    for l in r.stdout.splitlines():
        k, _, d = l.partition(" ")
        if k == "F": J["frames"].append(d)
        elif k == "S": stage = d
        elif k == "V": J["plan"].append(json.loads(d))
        elif k == "E": J["emits"].append(json.loads(d))
        elif k == "P": n, _, p = d.partition(" "); where[int(n)] = len(J["props"]); J["props"].append(p)
        elif k == "N": J["sounds"].append(json.loads(d))
        elif k == "W": n, _, p = d.partition(" "); J["walk"][n] = json.loads(p)
        elif k == "I": J["long"], J["story"] = map(float, d.split())
        elif k == "C": J["issues"].append(d.split(" ", 2))
        elif k == "D": J["load"] = d
        else: J["warn"].append(l)
    if r.returncode or not J["plan"]: sys.exit("the scene does not run:\n" + "\n".join(J["warn"][:9]) + r.stderr[-1800:])
    for e in J["emits"]: e[5] = where[e[5]]
    for w in J["warn"][:9]: print("  " + w)
    P = J["plan"]  # the last picture before a cut is marked: nobody slides into the next shot (pictures are in story time, the plan in screen time)
    for i in {int(p["t"] * 30 + 1e-3) for p, q in zip(P, P[1:]) if p["shot"] != q["shot"]}: J["frames"][i] = '{"cut":1,' + J["frames"][i].lstrip()[1:]
    if dump:
        d = os.path.join(WORK, os.path.basename(name).replace(".luau", "")); os.makedirs(d, exist_ok=True); J["dir"] = d; open(d + "/stage.json", "w").write(stage)
        open(d + "/scene.json", "w").write('{"fps":30,"frames":[' + ",\n".join(J["frames"]) + '],"sounds":[],"emits":' + json.dumps(J["emits"]) + ',"props":[' + ",".join(J["props"]) + "]}"); J["frames"] = len(J["frames"])
    return J
def views(J, times):  # the picture and the camera a moment later (for the blur of speed), never across a cut
    P, out = J["plan"], []
    for t in times:
        x = min(len(P) - 1.001, max(0, t * 30)); i = int(x); k = x - i; a, b = P[i], P[min(len(P) - 1, i + 1)]
        if a["shot"] != b["shot"]: b = a; k = 0
        mix = lambda u, v: [round(p + (q - p) * k, 5) for p, q in zip(u, v)]
        v = mix(a["v"], b["v"]); step = [q - p for p, q in zip(a["v"], b["v"])] if a["shot"] == b["shot"] else [0] * 15; out.append(dict(t=round(a["t"] + (b["t"] - a["t"]) * k, 4), v=v, w=[round(p + q, 5) for p, q in zip(v, step)], x=a["x"]))
    return out
def render(J, plan, out, q):
    p = out + ".plan.json"; json.dump(plan, open(p, "w")); r = subprocess.run(["node", os.path.join(MK, "tools/film/render.mjs"), J["dir"] + "/scene.json", os.path.join(KITS, "vfx-kit/textures"), out, p, q], capture_output=True, text=True); os.remove(p)
    if r.returncode or "ERROR" in r.stdout: sys.exit((r.stdout + r.stderr)[-1500:])
    return r.stdout.strip()
def sheet(J, times, out, col, size, look="film"):
    w, h = size.split("x"); n = 4; parts = [times[i::n] for i in range(n)]; q = f"w={w}&h={h}&look={look}&moon=0&col=1"; tmp = [f"{out}.{i}" for i in range(n)]
    with ThreadPoolExecutor(n) as ex: list(ex.map(lambda a: a[0] and render(J, views(J, a[0]), a[1], q), zip(parts, tmp)))
    files = [f"{tmp[i % n]}/f{i // n:04d}.jpg" for i in range(len(times))]; marks = [x for f, t in zip(files, times) for x in ("-label", f"{t:.2f}", f)]
    subprocess.run(["montage", *marks, "-tile", f"{col}x", "-geometry", "+3+3", "-background", "#222", "-fill", "#ddd", out], check=True); subprocess.run(["rm", "-rf", *tmp])
def starts(J): s = [0]; P = J["plan"]; s += [i for i in range(1, len(P)) if P[i]["shot"] != P[i - 1]["shot"]]; return [(a / 30, (b - 1) / 30) for a, b in zip(s, s[1:] + [len(P)])]
AD = re.compile(r"discord|patreon|gumroad|ko-?fi|t\.me/|youtu|tiktok|instagram|https?://|www\.|join (my|our)|subscribe|follow (me|us)|made (with|by)|gemacht (mit|von)", re.I)
def check(name):
    J = play(name); src = read(scene_path(name)); bad = [f"{l:5} {float(t):6.2f} s  {x}" for l, t, x in J["issues"]]; cuts = starts(J); L = J["long"]
    for i, s in enumerate(re.findall(r'"([^"\n]*)"', src)):
        if AD.search(s): bad.append(f"error  advertising or a link in the scene: \"{s}\"")
    for i, l in enumerate(src.splitlines(), 1):
        if AD.search(l) and "--" in l and "http" in l: bad.append(f"warn   line {i}: a link in a comment")
    n = [(b - a) for a, b in cuts]; S = J["sounds"]; times = sorted(s[1] for s in S)
    gaps = [(a, b) for a, b in zip([0] + times, times + [L]) if b - a > 3.5]
    for a, b in gaps: bad.append(f"warn  {a:6.2f} s  no new sound for {b - a:.1f} s")
    if L > 14 and max(n) < 2.4: bad.append("warn   no shot longer than 2.4 s: nothing to breathe")
    if not re.search(r"slow\s*=\s*{\s*{", src): bad.append("warn   no moment is stretched (slow): the blow may pass unseen")
    print(f"{name}: {L:.1f} s on the screen, {J['story']:.1f} s story, {len(cuts)} shots ({', '.join(f'{x:.1f}' for x in n)}), {len(S)} sounds, {J['load']}")
    print("\n".join(bad) or "no mistakes found"); return 1 if any(b.startswith("error") for b in bad) else 0
def main():
    a = sys.argv[1:]
    def opt(k, d=None):
        if "--" + k in a: i = a.index("--" + k); v = a[i + 1]; del a[i:i + 2]; return v
        return d
    size, col, fps, lo, hi, blur, look = opt("size"), int(opt("col", 3)), int(opt("fps", 30)), float(opt("from", 0)), opt("to"), int(opt("blur", 2)), opt("look", "film")
    if len(a) < 2: sys.exit(__doc__)
    job, name = a[:2]
    if job == "check": sys.exit(check(name))
    if job == "test": sys.exit(play(name, tool="tests.luau"))
    if job == "new":
        p = scene_path(name); os.path.exists(p) and sys.exit(p + " is there already"); open(p, "w").write(read(os.path.join(HERE, "template.luau")).replace("NAME", name)); print(p); return
    if job == "place": import place; place.write(name, scene_path(name), set_of(name), modules(read(scene_path(name)))); return
    J = play(name)
    if job == "still": sheet(J, [float(x) for x in a[3].split(",")], a[2], col, size or "640x360", look); return
    if job == "board": sheet(J, [x for s, e in starts(J) for x in (s + .02, (s + e) / 2, e)], a[2], 3, size or "480x270", look); return
    size = size or "1280x720"; w, h = size.split("x"); hi = float(hi or J["long"]); out = a[2]; n = round((hi - lo) * fps); times = [lo + i / fps for i in range(n)]; V = views(J, times); k = 4; tmp = out + "_f"; os.makedirs(tmp, exist_ok=True); q = f"w={w}&h={h}&look={look}&moon=0&mb={blur}"; parts = [(i, V[n * i // k:n * (i + 1) // k]) for i in range(k)]
    with ThreadPoolExecutor(k) as ex: print(list(ex.map(lambda p: render(J, p[1], f"{tmp}/{p[0]}", q), parts)))
    open(tmp + "/list.txt", "w").write("".join(f"file '{os.path.abspath(tmp)}/{i}/f{j:04d}.jpg'\nduration {1 / fps:.6f}\n" for i, p in parts for j in range(len(p)))); sound(J, tmp + "/track.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-r", str(fps), "-f", "concat", "-safe", "0", "-i", tmp + "/list.txt", "-ss", str(lo), "-t", str(hi - lo), "-i", tmp + "/track.wav", "-r", str(fps), "-c:v", "libx264", "-crf", "17", "-preset", "slow", "-pix_fmt", "yuv420p", "-af", "volume=-3.6dB", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out], check=True); subprocess.run(["rm", "-rf", tmp]); print(out)
def sound(J, out):
    import numpy as np, soundfile as sf, track
    p = J["dir"] + "/ears.json"; json.dump(dict(fps=30, sounds=J["sounds"], frames=[dict(cam=v["v"][:12]) for v in J["plan"]]), open(p, "w")); y, used = track.track(SOUNDS, [(p, 0., J["long"], 0., 1.)], J["long"]); y = track.finish(y)[:int(J["long"] * track.R)]; q = int(.6 * track.R); y[-q:] *= np.linspace(1, 0, q)[:, None]; sf.write(out, y, track.R, subtype="PCM_16")
if __name__ == "__main__": main()
