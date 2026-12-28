"""Draw a catalog of look presets: each preset's painted sky plus swatches of its key colors.

  python3 preview_presets.py --out catalog.png             # every preset
  python3 preview_presets.py brainrot_pop my_look --out picks.png

This previews the sky and palette only. Judge the real look with Studio screenshots.
"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import make_sky  # noqa: E402
from look_schema import hex_to_rgb  # noqa: E402

SWATCHES = [("lighting", "OutdoorAmbient", "shade"), ("lighting", "ColorShift_Top", "sunlight"),
            ("atmosphere", "Color", "haze"), ("color_grade", "TintColor", "grade")]


def font(size, bold=False):
    for name in (("DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"), "Arial.ttf", "arial.ttf"):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            continue
    return ImageFont.load_default(size)


def sky_strip(preset, width):
    sp = preset["sky_paint"]
    e = np.radians(preset.get("sun", {}).get("elevation", 35))
    sun = np.array([0.35 * np.cos(e), np.sin(e), -np.cos(e)])
    sun /= np.linalg.norm(sun)
    h = width // 3
    az = np.radians(np.linspace(-80, 80, width))
    el = np.radians(np.linspace(70, -12, h))
    AZ, EL = np.meshgrid(az, el)
    d = np.stack([np.cos(EL) * np.sin(AZ), np.sin(EL), -np.cos(EL) * np.cos(AZ)], -1)
    img = make_sky.sky_color(d, sp, sun, make_sky.Noise(sp.get("seed", 1)))
    stars, mags = make_sky.star_dirs(sp.get("stars", 0), sp.get("seed", 1))
    if len(stars):
        saz = np.degrees(np.arctan2(stars[:, 0], -stars[:, 2]))
        sel = np.degrees(np.arcsin(stars[:, 1]))
        keep = (np.abs(saz) < 80) & (sel < 70)
        pix = np.stack([(saz[keep] + 80) / 160 * width, (70 - sel[keep]) / 82 * h], -1)
        lum = img @ np.array([0.2126, 0.7152, 0.0722])
        make_sky.splat_stars(img, pix, mags[keep], make_sky.rgb(sp.get("star_color", "#FFFFFF")), np.clip(1 - lum * 2.2, 0, 1))
    return Image.fromarray((img * 255 + 0.5).astype(np.uint8))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("names", nargs="*")
    ap.add_argument("--out", required=True, type=Path)
    ap.add_argument("--columns", type=int, default=3)
    ap.add_argument("--tile", type=int, default=420, help="Tile width in pixels")
    o = ap.parse_args()
    presets_dir = HERE.parent / "presets"
    paths = [Path(n) if n.endswith(".json") else presets_dir / f"{n}.json" for n in o.names] or sorted(presets_dir.glob("*.json"))
    missing = [str(p) for p in paths if not p.is_file()]
    if missing:
        ap.error("No such preset: " + ", ".join(missing))
    presets = [json.loads(p.read_text(encoding="utf-8")) for p in paths]
    W, pad = o.tile, 14
    sky_h = W // 3
    tile_h = sky_h + 96
    cols = min(o.columns, len(presets))
    rows = (len(presets) + cols - 1) // cols
    sheet = Image.new("RGB", (pad + cols * (W + pad), pad + rows * (tile_h + pad)), (22, 22, 26))
    d = ImageDraw.Draw(sheet)
    f_title, f_small = font(17, True), font(13)
    for i, p in enumerate(presets):
        x = pad + (i % cols) * (W + pad)
        y = pad + (i // cols) * (tile_h + pad)
        if "sky_paint" in p:
            sheet.paste(sky_strip(p, W), (x, y))
        title = p.get("label", p["name"])
        while d.textlength(title, font=f_title) > W - 4 and len(title) > 4:
            title = title[:-2].rstrip(" :,") + "…"
        d.text((x, y + sky_h + 8), title, fill=(240, 240, 240), font=f_title)
        tags = ", ".join(p.get("genres", [])[:3]) + "  ·  " + p.get("budget", "").replace("_", " ")
        d.text((x, y + sky_h + 32), tags, fill=(170, 170, 178), font=f_small)
        sx = x
        for section, prop, label in SWATCHES:
            value = p.get(section, {}).get(prop)
            if not value:
                continue
            if sx + 28 + d.textlength(label, font=f_small) > x + W:
                break  # no room left in this tile
            d.rectangle([sx, y + sky_h + 56, sx + 22, y + sky_h + 78], fill=hex_to_rgb(value), outline=(80, 80, 88))
            d.text((sx + 28, y + sky_h + 60), label, fill=(190, 190, 198), font=f_small)
            sx += 28 + int(d.textlength(label, font=f_small)) + 14
    o.out.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(o.out)
    print(f"Wrote {len(presets)} presets to {o.out} ({sheet.size[0]}x{sheet.size[1]})")


if __name__ == "__main__":
    main()
