"""Lay out screenshots as a labeled grid so looks can be picked side by side.

Name captures <preset>__<camera>.png (two underscores) and point this at the folder:
  python3 contact_sheet.py shots/ --out compare.png
Rows are presets, columns are cameras. Missing images leave a gap.
"""
import argparse
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


def font(size):
    for name in ("DejaVuSans.ttf", "Arial.ttf", "arial.ttf"):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            continue
    return ImageFont.load_default(size)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("folder", type=Path)
    ap.add_argument("--out", required=True, type=Path)
    ap.add_argument("--cell", type=int, default=420, help="Cell width in pixels (default 420)")
    o = ap.parse_args()
    shots = {}
    for p in sorted(o.folder.glob("*")):
        if p.suffix.lower() in (".png", ".jpg", ".jpeg") and "__" in p.stem:
            preset, camera = p.stem.split("__", 1)
            shots[(preset, camera)] = p
    if not shots:
        raise SystemExit("No files named <preset>__<camera>.png found.")
    presets = sorted({k[0] for k in shots})
    cameras = sorted({k[1] for k in shots})
    first = Image.open(next(iter(shots.values())))
    cw = o.cell
    ch = int(cw * first.height / first.width)
    label_w, head, pad = 170, 30, 8
    W = label_w + len(cameras) * (cw + pad)
    H = head + len(presets) * (ch + pad)
    sheet = Image.new("RGB", (W, H), (22, 22, 26))
    d = ImageDraw.Draw(sheet)
    f = font(15)
    for j, cam in enumerate(cameras):
        d.text((label_w + j * (cw + pad), 7), cam, fill=(220, 220, 225), font=f)
    for i, preset in enumerate(presets):
        y = head + i * (ch + pad)
        d.text((8, y + ch // 2 - 8), preset, fill=(240, 240, 240), font=f)
        for j, cam in enumerate(cameras):
            p = shots.get((preset, cam))
            if p:
                sheet.paste(Image.open(p).convert("RGB").resize((cw, ch), Image.Resampling.LANCZOS), (label_w + j * (cw + pad), y))
    sheet.save(o.out)
    print(f"Wrote {len(presets)} looks x {len(cameras)} cameras to {o.out}")


if __name__ == "__main__":
    main()
