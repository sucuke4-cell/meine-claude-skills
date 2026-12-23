"""Packs every skill as a ZIP for uploading in the Claude app (Settings > Capabilities > Skills). Works without the `zip` program.
Usage: python3 tools/make_zips.py                 all skills -> download/ (watch is left out: Claude Code only)
       python3 tools/make_zips.py <skill folder> <target folder>   one skill from anywhere, e.g. a private one"""
import pathlib, re, sys, zipfile
ROOT = pathlib.Path(__file__).resolve().parent.parent
SKIP = {"__pycache__", "tests", ".git"}

def pack(skill, target):
    text = (skill / "SKILL.md").read_text(encoding="utf-8")
    head = re.match(r"---\r?\n(.*?)\r?\n---", text, re.S)
    assert head and re.search(r"^name:", head[1], re.M) and re.search(r"^description:", head[1], re.M), f"{skill.name}: header"
    desc = re.search(r"^description:\s*(.*)", head[1], re.M)[1]
    if len(desc) > 1024:
        print("description too long for the app:", skill.name, len(desc))
    out = target / f"{skill.name}.zip"
    files = [f for f in sorted(skill.rglob("*")) if f.is_file() and not SKIP & set(f.relative_to(skill).parts) and f.suffix != ".pyc"]
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for f in files:
            info = zipfile.ZipInfo(f"{skill.name}/{f.relative_to(skill).as_posix()}", (2026, 1, 1, 0, 0, 0))  # same content = same file
            info.compress_type, info.external_attr = zipfile.ZIP_DEFLATED, 0o644 << 16
            z.writestr(info, f.read_bytes())
    return out, len(files)

if len(sys.argv) == 3:
    out, n = pack(pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]))
    print(out, n, "files", out.stat().st_size, "bytes")
else:
    target = ROOT / "download"
    target.mkdir(exist_ok=True)
    skills = [d for d in sorted((ROOT / "skills").iterdir()) if (d / "SKILL.md").exists() and d.name != "watch"]
    for d in skills:
        pack(d, target)
    print(len(skills), "ZIPs")
