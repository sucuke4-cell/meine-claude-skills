"""Check look presets before using or sharing them.

  python3 validate_presets.py                  # every preset in ../presets
  python3 validate_presets.py my_look.json     # specific files

Exit code 1 if any preset has errors. Warnings flag unusual values but don't fail.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from look_schema import validate  # noqa: E402


def main(argv):
    files = [Path(a) for a in argv] or sorted((Path(__file__).resolve().parent.parent / "presets").glob("*.json"))
    if not files:
        print("No preset files found.")
        return 1
    bad = 0
    names = {}
    for f in files:
        try:
            preset = json.loads(f.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as err:
            print(f"ERROR {f.name}: cannot read JSON ({err})")
            bad += 1
            continue
        errors, warnings = validate(preset)
        if isinstance(preset, dict) and preset.get("name") != f.stem:
            errors.append(f"name {preset.get('name')!r} must match the file name {f.stem!r}")
        if isinstance(preset, dict) and preset.get("name") in names:
            errors.append(f"name {preset.get('name')!r} is also used by {names[preset['name']]}")
        if isinstance(preset, dict) and isinstance(preset.get("name"), str):
            names[preset["name"]] = f.name
        status = "ERROR" if errors else ("warn " if warnings else "ok   ")
        print(f"{status} {f.name}")
        for e in errors:
            print(f"      error: {e}")
        for w in warnings:
            print(f"      warning: {w}")
        bad += bool(errors)
    print(f"\n{len(files) - bad} of {len(files)} presets valid.")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
