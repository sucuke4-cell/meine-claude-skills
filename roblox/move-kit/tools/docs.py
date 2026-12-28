"""Writes docs/pieces.md from the pieces themselves (say, set, marks), docs/moves.md from Moves.luau. --check: only says whether they are fresh."""
import os, re, sys, subprocess
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def read(p): return open(os.path.join(R, p), encoding="utf-8").read()
def pieces():
    out = "# The pieces\n\nWritten by `tools/docs.py` from the code. Every cue may also use `at`, `when`, `each`, `place`, `as`, `color`, `stuff`, `from`, `to`.\n"
    names = 0
    for f in sorted(os.listdir(os.path.join(R, "src/MoveKit/Pieces"))):
        rows = ""
        for m in re.finditer(r'^\t([a-z]+) = \{\n\t\tsay = "((?:[^"\\]|\\.)*)",\n\t\tset = \{(.*?)\},\n(.*?)\t\tplan', read("src/MoveKit/Pieces/" + f), re.M | re.S):
            marks = re.search(r"marks = \{(.*?)\}", m[4]); stuff = re.search(r'stuff = "(\w+)"', m[4]); names += 1
            rows += f"| `{m[1]}` | {m[2]} | {', '.join('`' + x.strip() + '`' for x in m[3].split(',') if x.strip())} | {marks[1].replace(chr(34), '').strip() if marks else '-'} | {stuff[1] if stuff else '-'} |\n"
        out += f"\n## {f[:-5]}\n\n| piece | what one sees | settings and their usual value | marks | made of |\n|---|---|---|---|---|\n{rows}"
    return out, names
def moves():
    out, n = "# The example moves\n\nWritten by `tools/docs.py`. All of them are our own ideas; copy one and change it.\n\n| move | key | what the player reads | range | wait | pieces |\n|---|---|---|---|---|---|\n", 0
    for m in re.finditer(r"^\t([A-Z]\w+) = \{(.*?)^\t\},$", read("src/MoveKit/Moves.luau"), re.M | re.S):
        g = lambda k: (re.search(k + r' = "?([^",]+(?:, [^"]*)?)"?,', m[2]) or [0, "-"])[1]; n += 1
        used = []
        for p in re.findall(r'piece = "(\w+)"', m[2]):
            if p not in used: used.append(p)
        say = re.search(r'say = "(.*?)",\n', m[2])[1]; out += f"| {m[1]} | {g('key')} | {say} | {re.search(r'range = (\d+)', m[2])[1]} | {re.search(r'cooldown = (\d+)', m[2])[1]} s | {', '.join(used)} |\n"
    return out, n
a, na = pieces(); b, nb = moves(); fresh = True
for p, t in (("docs/pieces.md", a), ("docs/moves.md", b)):
    f = os.path.join(R, p)
    if "--check" in sys.argv: fresh = fresh and os.path.exists(f) and open(f, encoding="utf-8").read() == t
    else: os.makedirs(os.path.dirname(f), exist_ok=True); open(f, "w", encoding="utf-8").write(t)
print(("fresh" if fresh else "OLD: run python tools/docs.py") + f": {na} pieces, {nb} moves")
