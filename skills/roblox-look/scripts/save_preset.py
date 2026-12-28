"""Save an approved trial look as a permanent preset. Run only after the user says yes.

  python3 save_preset.py look/trials/pop_cool.json --name cool_pop --label "Cool pop" --mood "..." --genres brainrot obby
  python3 save_preset.py look/trials/pop_cool.json --to my_presets/

Validates first, refuses to replace an existing preset unless --force, and keeps the
record of what the look was based on and how it was changed.
"""
import argparse
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from look_schema import validate  # noqa: E402


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("trial", type=Path, help="The trial preset file to save")
    ap.add_argument("--name", help="Final preset name: lowercase letters, digits and underscores")
    ap.add_argument("--label", help="Label shown to people (default: trial label without '(trial)')")
    ap.add_argument("--mood", help="One line on the intended feel")
    ap.add_argument("--genres", nargs="+", help="Genres this look suits")
    ap.add_argument("--to", type=Path, default=HERE.parent / "presets", help="Folder to save into (default: this skill's presets)")
    ap.add_argument("--force", action="store_true", help="Replace a preset with the same name")
    o = ap.parse_args()
    preset = json.loads(o.trial.read_text(encoding="utf-8"))
    name = o.name or re.sub(r"_trial$", "", preset["name"])
    if not re.fullmatch(r"[a-z][a-z0-9_]{1,47}", name):
        ap.error("--name must be lowercase letters, digits and underscores, starting with a letter")
    preset["name"] = name
    preset["label"] = o.label or re.sub(r"\s*\(trial\)$", "", preset.get("label", name))
    if o.mood:
        preset["mood"] = o.mood
    if o.genres:
        preset["genres"] = o.genres
    errors, warnings = validate(preset)
    if errors:
        sys.exit("Not saved; the look has errors:\n  " + "\n  ".join(errors))
    o.to.mkdir(parents=True, exist_ok=True)
    out = o.to / f"{name}.json"
    if out.exists() and not o.force:
        sys.exit(f"Not saved: {out} already exists. Pick another --name, or pass --force to replace it.")
    out.write_text(json.dumps(preset, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"saved": str(out), "warnings": warnings,
                      "next": "Recompile LookPresets (preset_to_luau.py ... --installer) so the game can use it."}, indent=2))


if __name__ == "__main__":
    main()
