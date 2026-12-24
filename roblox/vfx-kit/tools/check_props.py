"""Check the property tables passed to Build.emitter/beam/trail/part against the real Roblox class definitions.

luau-lsp cannot see inside `{ [string]: any }` tables, so a typo like `Lifetme = ...` or `Size = 2` (number instead of
NumberSequence) would only fail at runtime in Studio. This script reads globalTypes.d.luau (luau-lsp's Roblox API
types) and checks every key and the rough kind of every value.
    python3 tools/check_props.py <path to globalTypes.d.luau>
"""
import os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TYPES = sys.argv[1] if len(sys.argv) > 1 else os.environ.get("ROBLOX_TYPES", "globalTypes.d.luau")
CALLS = {"emitter": "ParticleEmitter", "beam": "Beam", "trail": "Trail", "part": "Part"}
EXTRA = {"TextureName"}                                    # VfxKit's own key (texture by name)
VALUE_KINDS = {                                            # declared type -> accepted value prefixes
    "NumberSequence": ("Build.ns", "NumberSequence.new"),
    "ColorSequence": ("Build.cs", "ColorSequence.new", "RAINBOW"),
    "NumberRange": ("NumberRange.new",),
    "Vector2": ("Vector2.",),
    "Vector3": ("Vector3.",),
    "Color3": ("Color3.",),
    "boolean": ("true", "false", "not "),
}


def class_props(src):
    classes, cur = {}, None
    for line in src.splitlines():
        m = re.match(r"declare (?:class|extern type) (\w+)(?: extends (\w+))?", line)
        if m:
            cur = m.group(1)
            classes[cur] = {"parent": m.group(2), "props": {}}
            continue
        if line.startswith("end"):
            cur = None
            continue
        if cur:
            pm = re.match(r"\s+(\w+): ([^\n]+)$", line)
            if pm and not pm.group(2).startswith("("):
                classes[cur]["props"][pm.group(1)] = pm.group(2).strip()
    return classes


def all_props(classes, name):
    out = {}
    while name and name in classes:
        for k, v in classes[name]["props"].items():
            out.setdefault(k, v)
        name = classes[name]["parent"]
    return out


def tables(code):
    """Yield (call, line, body) for Build.<call>(..., { body })."""
    for m in re.finditer(r"Build\.(emitter|beam|trail|part)\(", code):
        end, level = m.end(), 1                             # end of this call, so a call without a table is skipped
        while end < len(code) and level:
            level += {"(": 1, ")": -1}.get(code[end], 0)
            end += 1
        i = code.find("{", m.end(), end)
        if i == -1:
            continue
        depth, j = 0, i
        while j < len(code):
            if code[j] == "{":
                depth += 1
            elif code[j] == "}":
                depth -= 1
                if depth == 0:
                    break
            j += 1
        yield m.group(1), code.count("\n", 0, m.start()) + 1, code[i + 1:j]


def top_level_items(body):
    depth, start, items = 0, 0, []
    for k, ch in enumerate(body):
        if ch in "({[":
            depth += 1
        elif ch in ")}]":
            depth -= 1
        elif ch == "," and depth == 0:
            items.append(body[start:k])
            start = k + 1
    items.append(body[start:])
    return [it.strip() for it in items if "=" in it]


def main():
    classes = class_props(open(TYPES, encoding="utf-8").read())
    problems, checked = [], 0
    for folder in ("src", "demos"):
        for dirpath, _, files in os.walk(os.path.join(ROOT, folder)):
            for f in files:
                if not f.endswith(".luau") or f == "Build.luau":
                    continue
                path = os.path.join(dirpath, f)
                code = open(path, encoding="utf-8").read()
                for call, line, body in tables(code):
                    props = all_props(classes, CALLS[call])
                    for item in top_level_items(body):
                        key, _, value = item.partition("=")
                        key, value = key.strip(), value.strip()
                        if not re.fullmatch(r"\w+", key):
                            continue
                        checked += 1
                        rel = os.path.relpath(path, ROOT)
                        if key in EXTRA:
                            continue
                        if key not in props:
                            problems.append(f"{rel}:{line}: {CALLS[call]} has no property '{key}'")
                            continue
                        decl = props[key].rstrip("?")
                        ok = VALUE_KINDS.get(decl)
                        if ok and not value.startswith(ok) and not re.fullmatch(r"[A-Za-z_][\w.]*", value):
                            problems.append(f"{rel}:{line}: {CALLS[call]}.{key} expects {decl}, got '{value[:40]}'")
                        if decl == "number" and re.match(r"(Build\.ns|NumberRange|NumberSequence)", value):
                            problems.append(f"{rel}:{line}: {CALLS[call]}.{key} expects a number, got '{value[:40]}'")
                        enum = "Enum." + decl[4:] if re.fullmatch(r"Enum\w+", decl) else decl
                        if enum.startswith("Enum.") and value.startswith("Enum.") and not value.startswith(enum + "."):
                            problems.append(f"{rel}:{line}: {CALLS[call]}.{key} expects {enum}, got '{value[:40]}'")
    for p in problems:
        print(p)
    print(f"check_props: {checked} property assignments checked, {len(problems)} problems")
    sys.exit(1 if problems else 0)


main()
