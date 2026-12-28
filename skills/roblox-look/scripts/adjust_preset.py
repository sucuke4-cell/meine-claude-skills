"""Make a trial look from a preset: natural-language recipes, direct edits, or a mix of two looks.

The source preset is never changed. The result is a new trial file (default folder
look/trials/) that records where it came from and every change, ready to preview, apply
and compare. Save it as a real preset only after the user approves (save_preset.py).

  python3 adjust_preset.py --list
  python3 adjust_preset.py brainrot_pop --adjust colder --adjust less_fog:0.5 --name pop_cool
  python3 adjust_preset.py dark_fantasy_moonlit --adjust dramatic_shadows --set bloom.Intensity=0.4 --name moon_drama
  python3 adjust_preset.py golden_hour_real --mix teal_orange_cinematic:0.5 --name golden_teal

Recipe strength: name:amount, where 1 is a normal step, 0.5 slight, 2 strong ("much colder").
"""
import argparse
import copy
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from look_schema import EXTRA, ROBLOX, hex_to_rgb, validate  # noqa: E402

PRESETS = HERE.parent / "presets"

# Each recipe: description, then steps. A step is (op, path, value):
#   add: add value*amount       mul: multiply by value**amount     tint: shift a color warmer (+) or cooler (-)
#   scale_color: multiply color channels by value**amount         use: apply another recipe with value*amount
#   set: put a fixed value (ignores amount)
RECIPES = {
    "warmer": ("Warmer light, shade, haze and grade", [
        ("tint", "lighting.ColorShift_Top", 1), ("tint", "lighting.OutdoorAmbient", 0.6), ("tint", "lighting.Ambient", 0.6),
        ("tint", "atmosphere.Color", 1), ("tint", "atmosphere.Decay", 0.6), ("tint", "color_grade.TintColor", 0.5),
        ("tint", "sky_paint.horizon", 1), ("tint", "sky_paint.glow", 1), ("tint", "sky_paint.zenith", 0.4)]),
    "colder": ("Cooler light, shade, haze and grade", [("use", "warmer", -1)]),
    "brighter": ("Raise exposure", [("add", "lighting.ExposureCompensation", 0.3)]),
    "darker": ("Lower exposure", [("add", "lighting.ExposureCompensation", -0.3)]),
    "more_fog": ("Thicker atmosphere", [("add", "atmosphere.Density", 0.08), ("add", "atmosphere.Haze", 0.5)]),
    "less_fog": ("Clearer air", [("use", "more_fog", -1)]),
    "more_contrast": ("Stronger contrast in the grade", [("add", "color_grade.Contrast", 0.08)]),
    "less_contrast": ("Softer contrast in the grade", [("use", "more_contrast", -1)]),
    "more_saturated": ("More vivid color", [("add", "color_grade.Saturation", 0.12)]),
    "less_saturated": ("More muted color", [("use", "more_saturated", -1)]),
    "sharper_shadows": ("Crisper shadow edges", [("mul", "lighting.ShadowSoftness", 0.6)]),
    "softer_shadows": ("Blurrier shadow edges", [("mul", "lighting.ShadowSoftness", 1.5), ("add", "lighting.ShadowSoftness", 0.03)]),
    "dramatic_shadows": ("Darker shade, crisper and longer shadows, more contrast", [
        ("use", "sharper_shadows", 1), ("scale_color", "lighting.OutdoorAmbient", 0.8), ("scale_color", "lighting.Ambient", 0.8),
        ("add", "lighting.EnvironmentDiffuseScale", -0.15), ("add", "color_grade.Contrast", 0.06), ("add", "sun.elevation", -8)]),
    "flatter_light": ("Brighter shade and softer shadows, less contrast", [("use", "dramatic_shadows", -1)]),
    "more_glow": ("More bloom", [("add", "bloom.Intensity", 0.2), ("add", "bloom.Threshold", -0.04)]),
    "less_glow": ("Less bloom", [("use", "more_glow", -1)]),
    "more_sun_rays": ("Stronger sun rays", [("add", "sun_rays.Intensity", 0.05)]),
    "less_sun_rays": ("Weaker sun rays", [("use", "more_sun_rays", -1)]),
    "lower_sun": ("Sun lower in the sky (longer shadows); rerun sun_search after", [("add", "sun.elevation", -10)]),
    "higher_sun": ("Sun higher in the sky (shorter shadows); rerun sun_search after", [("use", "lower_sun", -1)]),
    "later": ("One hour later", [("add", "lighting.ClockTime", 1)]),
    "earlier": ("One hour earlier", [("use", "later", -1)]),
    "more_particles": ("More ambient particles", [("mul", "particles.rate", 1.6)]),
    "less_particles": ("Fewer ambient particles", [("mul", "particles.rate", 0.6)]),
    "tilt_shift": ("Miniature look: blur near and far so the scene reads like a tabletop model (high graphics only)", [
        ("set", "depth_of_field.Enabled", True), ("set", "depth_of_field.NearIntensity", 0.5),
        ("set", "depth_of_field.FarIntensity", 0.6), ("set", "depth_of_field.FocusDistance", 30),
        ("set", "depth_of_field.InFocusRadius", 10)]),
    "no_depth_of_field": ("Turn depth of field off (phones, competitive games)", [("set", "depth_of_field.Enabled", False)]),
    "moodier": ("Darker, more muted, foggier, more contrast", [
        ("use", "darker", 0.5), ("use", "less_saturated", 0.7), ("use", "more_fog", 0.6), ("use", "more_contrast", 0.5)]),
    "dreamier": ("Glowier, hazier, softer and brighter", [
        ("use", "more_glow", 1), ("use", "more_fog", 0.5), ("use", "less_contrast", 1), ("use", "brighter", 0.5),
        ("use", "softer_shadows", 0.5)]),
    "punchier": ("More contrast and color, crisper shadows", [
        ("use", "more_contrast", 1), ("use", "more_saturated", 1), ("use", "sharper_shadows", 0.5)]),
}

# Sections a recipe may switch on when it pushes a value up (e.g. more glow on a look without bloom).
ENABLE_ON_INCREASE = {"bloom", "sun_rays", "color_grade"}


def spec_for(section, field):
    if section in ROBLOX:
        return ROBLOX[section][1].get(field)
    block = EXTRA.get(section)
    return block.get(field) if isinstance(block, dict) else None


def clamp(section, field, value):
    spec = spec_for(section, field)
    if field == "ClockTime":
        return round(value % 24, 3)
    if isinstance(spec, tuple) and spec[0] in ("num", "int"):
        value = min(max(value, spec[1]), spec[2])
        return int(round(value)) if spec[0] == "int" else round(value, 4)
    return round(value, 4)


def to_hex(rgb):
    return "#%02X%02X%02X" % tuple(int(round(min(max(c, 0), 255))) for c in rgb)


def tint(color, amount):
    """Warmer for amount > 0, cooler for amount < 0, keeping brightness roughly level."""
    r, g, b = hex_to_rgb(color)
    k = 0.07 * amount
    r2, g2, b2 = r * (1 + k), g * (1 + 0.15 * k), b * (1 - k)
    old = 0.2126 * r + 0.7152 * g + 0.0722 * b
    new = 0.2126 * r2 + 0.7152 * g2 + 0.0722 * b2
    s = old / new if new > 0 else 1
    return to_hex((r2 * s, g2 * s, b2 * s))


def default_for(section, field):
    """Starting value when a recipe touches something the preset doesn't set."""
    defaults = {"lighting.ExposureCompensation": 0, "lighting.ShadowSoftness": 0.2, "lighting.EnvironmentDiffuseScale": 0,
                "color_grade.Contrast": 0, "color_grade.Saturation": 0, "bloom.Intensity": 0.3, "bloom.Threshold": 1.0,
                "bloom.Size": 24, "sun_rays.Intensity": 0.0, "sun_rays.Spread": 0.6, "atmosphere.Density": 0.3,
                "atmosphere.Haze": 1.0, "sun.elevation": 35, "lighting.ClockTime": 14, "particles.rate": 0}
    return defaults.get(f"{section}.{field}")


def apply_recipe(preset, name, amount, log, depth=0):
    if name not in RECIPES:
        raise SystemExit(f"Unknown recipe {name!r}. Run --list to see them.")
    if depth > 4:
        raise SystemExit(f"Recipe {name!r} nests too deeply.")
    for op, path, value in RECIPES[name][1]:
        if op == "use":
            apply_recipe(preset, path, amount * value, log, depth + 1)
            continue
        section, field = path.split(".", 1)
        block = preset.get(section) if isinstance(preset.get(section), dict) else {}
        current = block.get(field)
        if op == "set":
            if block.get(field) != value:
                block[field] = value
                preset[section] = block
            continue
        if op in ("tint", "scale_color"):
            if current is None:
                continue  # don't invent colors the look doesn't use
            new = tint(current, amount * value) if op == "tint" else to_hex(
                [c * value ** amount for c in hex_to_rgb(current)])
        else:
            if current is None:
                current = default_for(section, field)
                if current is None:
                    continue
            new = current + value * amount if op == "add" else current * value ** amount
            new = clamp(section, field, new)
            if section in ENABLE_ON_INCREASE and new > current and block.get("Enabled") is False:
                block["Enabled"] = True
        if new != block.get(field):
            block[field] = new
            preset[section] = block  # only now does a missing section appear
    if depth == 0:  # log what was asked for, not the recipes it's built from
        log.append(f"{name}:{amount:g}" if amount != 1 else name)


def parse_value(raw):
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        return raw  # bare words like Realistic or #FFAA33


def set_value(preset, assignment, log):
    if "=" not in assignment or "." not in assignment.split("=", 1)[0]:
        raise SystemExit(f"--set needs section.Field=value, got {assignment!r}")
    path, raw = assignment.split("=", 1)
    section, field = path.split(".", 1)
    block = preset.get(section)
    if not isinstance(block, dict):
        block = preset[section] = {}
    block[field] = parse_value(raw)
    log.append(f"set {path}={raw}")


def mix(a, b, weight):
    """Blend look b into a: numbers and colors interpolate; switches and words follow the bigger share."""
    out = copy.deepcopy(a)
    for section, block in b.items():
        if not isinstance(block, dict) or section in ("name", "label"):
            continue
        target = out.setdefault(section, {})
        if not isinstance(target, dict):
            continue
        for field, vb in block.items():
            va = target.get(field)
            if va is None:
                if weight >= 0.5:
                    target[field] = copy.deepcopy(vb)
                continue
            if isinstance(va, bool) or isinstance(vb, bool) or isinstance(va, str) and not va.startswith("#"):
                target[field] = vb if weight >= 0.5 else va
            elif isinstance(va, (int, float)) and isinstance(vb, (int, float)):
                if field == "ClockTime":
                    delta = ((vb - va + 12) % 24) - 12
                    target[field] = round((va + delta * weight) % 24, 3)
                else:
                    target[field] = clamp(section, field, va + (vb - va) * weight)
            elif isinstance(va, str) and isinstance(vb, str) and va.startswith("#") and vb.startswith("#"):
                ra, rb = hex_to_rgb(va), hex_to_rgb(vb)
                target[field] = to_hex([x + (y - x) * weight for x, y in zip(ra, rb)])
            elif isinstance(va, list) and isinstance(vb, list) and len(va) == len(vb):
                target[field] = [round(x + (y - x) * weight, 4) for x, y in zip(va, vb)]
            elif weight >= 0.5:
                target[field] = copy.deepcopy(vb)
    return out


def flatten(p):
    out = {}
    for section, block in p.items():
        if isinstance(block, dict):
            for k, v in block.items():
                out[f"{section}.{k}"] = v
    return out


def load(name_or_path):
    path = Path(name_or_path) if str(name_or_path).endswith(".json") else PRESETS / f"{name_or_path}.json"
    if not path.is_file():
        raise SystemExit(f"No preset {name_or_path!r} (looked for {path})")
    return json.loads(path.read_text(encoding="utf-8"))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("base", nargs="?", help="Preset name or path to start from")
    ap.add_argument("--list", action="store_true", help="List the recipes")
    ap.add_argument("--adjust", action="append", default=[], metavar="RECIPE[:AMOUNT]")
    ap.add_argument("--set", action="append", default=[], metavar="section.Field=value")
    ap.add_argument("--mix", metavar="PRESET:WEIGHT", help="Blend another look in, weight 0-1 (0.5 = halfway)")
    ap.add_argument("--name", help="Name for the trial look (default: <base>_trial)")
    ap.add_argument("--label", help="Label shown to people")
    ap.add_argument("--mood", help="One-line description of the intended feel")
    ap.add_argument("--out", type=Path, default=Path("look/trials"), help="Folder for the trial file (default look/trials)")
    o = ap.parse_args()
    if o.list:
        width = max(map(len, RECIPES))
        for name, (desc, _) in RECIPES.items():
            print(f"{name:<{width}}  {desc}")
        return
    if not o.base:
        ap.error("Give a base preset, or --list")
    base = load(o.base)
    preset = copy.deepcopy(base)
    log = []
    if o.mix:
        other_name, _, w = o.mix.partition(":")
        weight = float(w) if w else 0.5
        if not 0 <= weight <= 1:
            ap.error("--mix weight must be 0-1")
        preset = mix(preset, load(other_name), weight)
        log.append(f"mix {other_name}:{weight:g}")
    for item in o.adjust:
        name, _, amt = item.partition(":")
        apply_recipe(preset, name, float(amt) if amt else 1.0, log)
    for assignment in o.set:
        set_value(preset, assignment, log)
    name = o.name or f"{base['name']}_trial"
    preset["name"] = name
    preset["label"] = o.label or f"{base.get('label', base['name'])} (trial)"
    if o.mood:
        preset["mood"] = o.mood
    preset["based_on"] = base["name"] if "based_on" not in base else base["based_on"]
    preset["changes"] = list(base.get("changes", [])) + log
    errors, warnings = validate(preset)
    if errors:
        raise SystemExit("The result isn't a valid preset:\n  " + "\n  ".join(errors))
    o.out.mkdir(parents=True, exist_ok=True)
    out = o.out / f"{name}.json"
    out.write_text(json.dumps(preset, indent=2) + "\n", encoding="utf-8")
    before, after = flatten(base), flatten(preset)
    changed = {k: [before.get(k), after.get(k)] for k in sorted(set(before) | set(after))
               if before.get(k) != after.get(k) and not k.startswith(("changes", "based_on"))}
    print(json.dumps({"trial": str(out), "based_on": preset["based_on"], "changes": preset["changes"],
                      "changed_values": changed, "warnings": warnings}, indent=2))


if __name__ == "__main__":
    main()
