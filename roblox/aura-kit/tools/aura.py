#!/usr/bin/env python3
"""Shows the aura without Studio: the real server, client and drawing code runs in an imitation of Roblox. Studio stays the judge.
  still <play> out.jpg 1.2,3.4      pictures [--col 3] [--size 640x360]
  film  <play> out.mp4              with sound [--size 1280x720] [--fps 30] [--from 3 --to 8]
  sound <play> old.mp4 new.mp4      only the sound again, the pictures stay [--from 3]
  hear  <play> out.wav              only the sound
  load  <play>                      only how many parts, beams, lamps, particles
  test                              the rules: levels, nonsense, death, leaving, joining late, phone, far away, nothing stays behind
plays = tools/plays/*.luau. Needs LUAU, node + playwright, ffmpeg, numpy scipy soundfile; AURA_SOUNDS = folder made by tools/sounds.py."""
import json, os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); KITS = os.path.dirname(ROOT); MK = KITS + "/move-kit"; sys.dont_write_bytecode = True; sys.path[:0] = [KITS + "/cutscene-studio/tools", MK + "/tools"]
import film as mk, studio, ear
SOUNDS = os.environ.get("AURA_SOUNDS", ROOT + "/out/sounds")
def read(p): return open(p, encoding="utf-8").read()
def code(play, tests=None):
    s = mk.bundle(); more = {f"AuraKit/{f[:-5]}": f"{ROOT}/src/AuraKit/{f}" for f in os.listdir(ROOT + "/src/AuraKit") if f != "init.luau"} | {"AuraKit": ROOT + "/src/AuraKit/init.luau", "SERVER": ROOT + "/src/Server/AuraServer.server.luau", "CLIENT": ROOT + "/src/Client/AuraClient.client.luau", "RUN": HERE + "/run.luau", "PLAY": f"{HERE}/plays/{play}.luau", "SET": MK + "/src/Place/Square.luau"}
    cut = s.index("\nlocal say = print"); return s[:cut] + "\n" + "".join(f'SOURCES["{k}"] = {mk.quote(read(p))}\n' for k, p in more.items()) + s[cut:] + f"local TESTS_ONLY = {mk.quote(read(tests)) if tests else 'nil'}\n" + read(HERE + "/driver.luau")
def run(play, size=None):
    r = mk.run(studio.LUAU, code(play)); J = dict(fps=30, frames=[], sounds=[], loops=[], emits=[], props=[], plan=[], warn=[]); where = {}; stage = '{"p":[],"l":[]}'
    for l in r.stdout.splitlines():
        k, _, d = l.partition(" ")
        if k == "F": J["frames"].append(d)
        elif k == "S": stage = d
        elif k in "VENH" and k: J[dict(V="plan", E="emits", N="sounds", H="loops")[k]].append(json.loads(d))
        elif k == "P": n, _, p = d.partition(" "); where[int(n)] = len(J["props"]); J["props"].append(p)
        elif k == "I": J["long"] = float(d.split()[0])
        elif k == "D": J["load"] = d
        else: J["warn"].append(l)
    for w in J["warn"][:9]: print("  " + w)
    if r.returncode or not J["plan"]: sys.exit("does not run:\n" + r.stderr[-1800:])
    for e in J["emits"]: e[5] = where[e[5]]
    P = J["plan"]
    for i in {i for i, (p, q) in enumerate(zip(P, P[1:])) if p["shot"] != q["shot"]}: J["frames"][i] = '{"cut":1,' + J["frames"][i].lstrip()[1:]
    d = J["dir"] = os.path.join(studio.WORK, "aura_" + play); os.makedirs(d, exist_ok=True); open(d + "/stage.json", "w").write(stage)
    open(d + "/scene.json", "w").write('{"fps":30,"frames":[' + ",\n".join(J["frames"]) + '],"sounds":[],"emits":' + json.dumps(J["emits"]) + ',"props":[' + ",".join(J["props"]) + "]}"); print(J["load"]); return J
def main():
    a = sys.argv[1:]
    def opt(k, d=None):
        if "--" + k in a: i = a.index("--" + k); v = a[i + 1]; del a[i:i + 2]; return v
        return d
    size, col, fps, lo, hi = opt("size"), int(opt("col", 3)), int(opt("fps", 30)), float(opt("from", 0)), opt("to")
    if not a: sys.exit(__doc__)
    if a[0] == "test":
        r = mk.run(studio.LUAU, code("rules", HERE + "/tests.luau")); print((r.stdout + r.stderr[-1500:]).strip()); sys.exit(0 if "ALL RULES HOLD" in r.stdout and "WARN" not in r.stdout else 1)
    J = run(a[1]); day = "&day=1" if re.search(r"day = true", read(f"{HERE}/plays/{a[1]}.luau")) else ""; real = studio.render
    studio.render = lambda J, plan, out, q: real(J, plan, out, q.replace("&moon=0", "") + day if day else q)
    if a[0] == "still": studio.sheet(J, [float(x) for x in a[3].split(",")], a[2], col, size or "640x360")
    if a[0] == "hear": ear.mix(J, SOUNDS, a[2])
    if a[0] == "sound":
        ear.mix(J, SOUNDS, a[3] + ".wav"); subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", a[2], "-ss", str(lo), "-i", a[3] + ".wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", a[3]], check=True); os.remove(a[3] + ".wav")
    if a[0] == "film":
        w, h = (size or "1280x720").split("x"); hi = float(hi or J["long"]); out = a[2]; n = round((hi - lo) * fps); V = studio.views(J, [lo + i / fps for i in range(n)]); k = 4; tmp = out + "_f"; os.makedirs(tmp, exist_ok=True); q = f"w={w}&h={h}&look=film&moon=0&mb=2"; parts = [(i, V[n * i // k:n * (i + 1) // k]) for i in range(k)]
        with ThreadPoolExecutor(k) as ex: print(list(ex.map(lambda p: studio.render(J, p[1], f"{tmp}/{p[0]}", q), parts)))
        open(tmp + "/list.txt", "w").write("".join(f"file '{os.path.abspath(tmp)}/{i}/f{j:04d}.jpg'\nduration {1 / fps:.6f}\n" for i, p in parts for j in range(len(p)))); ear.mix(J, SOUNDS, tmp + "/track.wav")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-r", str(fps), "-f", "concat", "-safe", "0", "-i", tmp + "/list.txt", "-ss", str(lo), "-t", str(hi - lo), "-i", tmp + "/track.wav", "-r", str(fps), "-c:v", "libx264", "-crf", "17", "-preset", "slow", "-pix_fmt", "yuv420p", "-af", "anull", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out], check=True); subprocess.run(["rm", "-rf", tmp]); print(out)
if __name__ == "__main__": main()
