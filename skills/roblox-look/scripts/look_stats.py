"""Measure a screenshot's look, and compare it with a reference you want to match.

  python3 look_stats.py shot.png
  python3 look_stats.py shot.png --reference movie_frame.jpg

Reports brightness, contrast, saturation, shadow and highlight color, and clipping. With a
reference, it also suggests starting changes to ExposureCompensation and the
ColorCorrectionEffect (Contrast, Saturation, TintColor), plus the direction to move the
shade color (OutdoorAmbient). These are nudges: apply, re-capture, measure again.
Compare like with like: same kind of shot, same subject distance, no UI on screen.
"""
import argparse
import json
import math

import numpy as np
from PIL import Image


def srgb_to_linear(c):
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def lab(linear):
    xyz = linear @ np.array([[0.4124564, 0.2126729, 0.0193339],
                             [0.3575761, 0.7151522, 0.1191920],
                             [0.1804375, 0.0721750, 0.9503041]])
    x = xyz / np.array([0.95047, 1.0, 1.08883])
    f = np.where(x > (6 / 29) ** 3, np.cbrt(x), x / (3 * (6 / 29) ** 2) + 4 / 29)
    return np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])], -1)


def measure(path, max_side=640):
    im = Image.open(path).convert("RGB")
    im.thumbnail((max_side, max_side))
    srgb = np.asarray(im, dtype=np.float64) / 255.0
    lin = srgb_to_linear(srgb).reshape(-1, 3)
    L = lab(lin)
    Y = lin @ np.array([0.2126, 0.7152, 0.0722])
    order = np.argsort(L[:, 0])
    n = len(order)
    dark, mid, bright = order[: n // 5], order[n // 3: 2 * n // 3], order[-n // 10:]
    chroma = np.hypot(L[:, 1], L[:, 2])
    lit = L[:, 0] > 8
    # Saturation relative to lightness, so exposure alone doesn't change it.
    sat = chroma[lit] / np.maximum(L[lit, 0], 5)
    # Color cast measured on the most neutral lit pixels (gray roads, walls, clouds), where tint shows.
    neutral = np.where(lit)[0][chroma[lit] <= np.percentile(chroma[lit], 35)] if lit.any() else mid
    logY = np.log2(np.maximum(Y, 1e-4))

    def tint(idx):
        a, b = float(L[idx, 1].mean()), float(L[idx, 2].mean())
        return dict(a=round(a, 1), b=round(b, 1), reads_as=describe(a, b))

    return dict(
        file=str(path),
        mean_lightness=round(float(L[:, 0].mean()), 1),
        log2_mean_luminance=round(math.log2(max(float(Y.mean()), 1e-6)), 3),
        contrast_stops_p5_p95=round(float(np.percentile(logY, 95) - np.percentile(logY, 5)), 2),
        saturation=round(float(sat.mean() * 100), 1) if lit.any() else 0.0,
        shadows=tint(dark),
        highlights=tint(bright),
        neutral_rgb_linear=[round(float(v), 4) for v in lin[neutral].mean(axis=0)],
        clipped_pct=round(float((L[:, 0] > 98).mean() * 100), 2),
        crushed_pct=round(float((L[:, 0] < 3).mean() * 100), 2),
    )


def describe(a, b):
    if math.hypot(a, b) < 2.5:
        return "neutral"
    ang = math.degrees(math.atan2(b, a)) % 360
    names = [(0, "magenta-red"), (45, "orange"), (90, "yellow"), (135, "green"), (180, "teal"),
             (225, "cyan-blue"), (270, "blue"), (315, "purple")]
    return min(names, key=lambda n: min(abs(ang - n[0]), 360 - abs(ang - n[0])))[1]


def suggest(shot, ref):
    s = {}
    s["ExposureCompensation_change"] = round(max(-2.0, min(2.0, ref["log2_mean_luminance"] - shot["log2_mean_luminance"])), 2)
    c_ratio = ref["contrast_stops_p5_p95"] / max(shot["contrast_stops_p5_p95"], 1e-6)
    s["ColorCorrection.Contrast_change"] = round(max(-0.4, min(0.4, c_ratio - 1)), 2)
    sat_ratio = ref["saturation"] / max(shot["saturation"], 1e-6)
    s["ColorCorrection.Saturation_change"] = round(max(-0.6, min(0.6, sat_ratio - 1)), 2)
    m_shot, m_ref = np.array(shot["neutral_rgb_linear"]), np.array(ref["neutral_rgb_linear"])
    gain = (m_ref / max(m_ref.mean(), 1e-6)) / np.maximum(m_shot / max(m_shot.mean(), 1e-6), 1e-6)
    if not np.all(np.isfinite(gain)) or gain.max() <= 0:
        gain = np.ones(3)  # an all-black or tiny image has no usable color cast
    gain = gain / gain.max()
    tint = np.clip(gain, 0.75, 1.0) ** (1 / 2.2)
    s["ColorCorrection.TintColor"] = "#%02X%02X%02X" % tuple(int(round(v * 255)) for v in tint)
    da = ref["shadows"]["a"] - shot["shadows"]["a"]
    db = ref["shadows"]["b"] - shot["shadows"]["b"]
    if math.hypot(da, db) > 3:
        s["shade_color"] = f"Reference shadows are more {describe(da, db)}: shift OutdoorAmbient (and Ambient) that way."
    else:
        s["shade_color"] = "Shadow color already close."
    if ref["clipped_pct"] + 1 < shot["clipped_pct"]:
        s["highlights"] = "Your shot clips more highlights than the reference: lower Brightness or Bloom before exposure."
    return s


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("shot")
    ap.add_argument("--reference")
    o = ap.parse_args()
    shot = measure(o.shot)
    out = {"shot": shot}
    if o.reference:
        ref = measure(o.reference)
        out["reference"] = ref
        out["suggested"] = suggest(shot, ref)
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
