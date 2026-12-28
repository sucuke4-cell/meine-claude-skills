"""Paint a Roblox sky from a look preset, with no image model needed.

Reads the preset's sky_paint block (gradient, glow, cloud style, stars) and computes each
of the six faces directly from view directions, so faces are sharp and meet exactly.
Pass --sun-dir (from sun_search.luau, or Lighting:GetSunDirection() / GetMoonDirection())
so the painted glow sits where Roblox's sun or moon is.

  python3 make_sky.py brainrot_pop --out sky/brainrot_pop --sun-dir=0.42,0.77,-0.48
  python3 make_sky.py my_look.json --out sky/mine --size 512 --preview-only

The orientation switches (--up-rot, --dn-rot, --swap-lr, --mirror) match pano_to_skybox.py;
reuse the ones you found with its --calibrate test.
"""
import argparse
import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import pano_to_skybox as p2s  # noqa: E402
from look_schema import hex_to_rgb  # noqa: E402

CLOUD_STYLE = {  # softness, plane stretch along X, base scale, shading steps (0 = smooth), noise octaves
    "puffy": (0.10, 1.0, 0.55, 0, 4),
    "toon": (0.03, 1.0, 0.45, 2, 3),
    "wispy": (0.28, 0.35, 0.8, 0, 5),
    "storm": (0.22, 1.0, 0.6, 0, 5),
    "streaks": (0.14, 0.32, 0.8, 0, 4),
}


def rgb(c):
    return np.array(hex_to_rgb(c), dtype=np.float64) / 255.0


def smoothstep(a, b, x):
    t = np.clip((x - a) / max(b - a, 1e-9), 0, 1)
    return t * t * (3 - 2 * t)


class Noise:
    def __init__(self, seed, n=256):
        self.g = np.random.default_rng(seed).random((n, n))
        self.n = n

    def value(self, x, y):
        n = self.n
        x0, y0 = np.floor(x), np.floor(y)
        fx, fy = smoothstep(0, 1, x - x0), smoothstep(0, 1, y - y0)
        x0 = x0.astype(np.int64) % n
        y0 = y0.astype(np.int64) % n
        x1, y1 = (x0 + 1) % n, (y0 + 1) % n
        a, b = self.g[y0, x0], self.g[y0, x1]
        c, d = self.g[y1, x0], self.g[y1, x1]
        return (a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy

    def fbm(self, x, y, octaves=5):
        total, amp, norm = 0.0, 1.0, 0.0
        for o in range(octaves):
            f = 2.0 ** o
            total = total + amp * self.value(x * f + 17.3 * o, y * f - 9.1 * o)
            norm += amp
            amp *= 0.5
        return total / norm


def sky_color(d, sp, sun, noise):
    """Color for unit view directions d (..., 3) in Roblox world space (Y up, front = -Z)."""
    y = d[..., 1]
    el = np.degrees(np.arcsin(np.clip(y, -1, 1)))
    zen, hor, gnd, glow = rgb(sp["zenith"]), rgb(sp["horizon"]), rgb(sp["ground"]), rgb(sp["glow"])
    hh = sp.get("horizon_height", 0.18)
    s = np.clip(el / 90.0, 0, 1)
    k = (1 - np.exp(-s / hh)) / (1 - math.exp(-1 / hh))
    bands = sp.get("bands", 0)
    if bands:
        k = np.round(k * bands) / bands
    col = hor + (zen - hor) * k[..., None]
    below = smoothstep(0, 10, -el)[..., None]
    col = col * (1 - below) + gnd * below

    cos_d = np.clip((d * sun).sum(-1), -1, 1)
    ang = np.degrees(np.arccos(cos_d))
    size = sp.get("glow_size", 15)
    strength = sp.get("glow_strength", 0.8)
    g = strength * (np.exp(-(ang / size) ** 2) + 0.35 * np.exp(-(ang / (size * 3.5)) ** 2))
    g = g * smoothstep(-4, 2, el)
    col = 1 - (1 - col) * (1 - np.clip(g[..., None] * glow, 0, 1))  # screen blend

    style = sp.get("clouds", "none")
    cover = sp.get("cloud_cover", 0)
    if style in CLOUD_STYLE and cover > 0:
        soft, stretch, base, steps, octaves = CLOUD_STYLE[style]
        scale = base * sp.get("cloud_scale", 1.0) * 3.0
        up = np.maximum(y, 0) + 0.12
        px, pz = d[..., 0] / up * scale * stretch, d[..., 2] / up * scale
        n = noise.fbm(px, pz, octaves)
        thr = 1.0 - (0.35 + 0.45 * cover)
        alpha = smoothstep(thr, thr + soft, n) * smoothstep(2, 14, el)
        sx, sz = sun[0], sun[2]
        sl = math.hypot(sx, sz) or 1.0
        n2 = noise.fbm(px + sx / sl * 0.12, pz + sz / sl * 0.12, octaves)
        light = np.clip(0.55 + (n - n2) * 6.0, 0, 1)
        if steps:
            light = np.round(light * steps) / steps
        cc, cs = rgb(sp["cloud_color"]), rgb(sp["cloud_shade"])
        cloud = cs + (cc - cs) * light[..., None]
        cloud = 1 - (1 - cloud) * (1 - np.clip(g[..., None] * glow * 0.6, 0, 1))
        if style == "storm":
            cloud = cloud * (0.75 + 0.25 * light[..., None])
        col = col * (1 - alpha[..., None]) + cloud * alpha[..., None]
    return np.clip(col, 0, 1)


def star_dirs(amount, seed):
    count = int(amount * 7000)
    rng = np.random.default_rng(seed + 1)
    v = rng.normal(size=(count, 3))
    v /= np.linalg.norm(v, axis=1, keepdims=True)
    v = v[v[:, 1] > 0.03]
    mag = rng.random(len(v)) ** 3
    return v, mag


def splat_stars(img, pix, mag, color, darkness):
    for (x, y), m in zip(pix, mag):
        xi, yi = int(x), int(y)
        if 0 <= xi < img.shape[1] and 0 <= yi < img.shape[0]:
            a = (0.35 + 0.65 * m) * darkness[yi, xi]
            img[yi, xi] = img[yi, xi] * (1 - a) + color * a
            if m > 0.6:
                for dx, dy in ((1, 0), (0, 1), (-1, 0), (0, -1)):
                    xx, yy = xi + dx, yi + dy
                    if 0 <= xx < img.shape[1] and 0 <= yy < img.shape[0]:
                        img[yy, xx] = img[yy, xx] * (1 - a * 0.4) + color * a * 0.4


def load_preset(arg):
    path = Path(arg) if arg.endswith(".json") else HERE.parent / "presets" / f"{arg}.json"
    if not path.is_file():
        sys.exit(f"No preset named {arg!r} (looked for {path}).")
    return json.loads(path.read_text(encoding="utf-8")), path


def main():
    sys.argv[1:] = p2s.glue_negative_values(sys.argv[1:])
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("preset", help="Preset name in presets/ or a path to a preset .json")
    ap.add_argument("--out", required=True, type=Path)
    ap.add_argument("--size", type=int, default=1024, help="Face size in pixels (default 1024)")
    ap.add_argument("--sun-dir", help="x,y,z toward the sun or moon, from Studio")
    ap.add_argument("--preview-width", type=int, default=1024, help="Width of preview_pano.png (0 to skip)")
    ap.add_argument("--preview-only", action="store_true", help="Write only the preview panorama")
    ap.add_argument("--no-glow", action="store_true",
                    help="Leave out the painted sun/moon glow; use for day/night cycles, where Roblox's own sun moves")
    ap.add_argument("--yaw", type=float, default=0.0, help="Turn the whole sky this many degrees (from calibration)")
    ap.add_argument("--up-rot", type=int, default=0, choices=(0, 90, 180, 270))
    ap.add_argument("--dn-rot", type=int, default=0, choices=(0, 90, 180, 270))
    ap.add_argument("--swap-lr", action="store_true")
    ap.add_argument("--mirror", action="store_true")
    o = ap.parse_args()
    if o.preview_width and o.preview_width < 64:
        ap.error("--preview-width must be 0 (skip) or at least 64")
    preset, path = load_preset(o.preset)
    sp = preset.get("sky_paint")
    if not sp:
        sys.exit(f"{path.name} has no sky_paint block")
    if o.no_glow:
        sp = dict(sp, glow_strength=0.0)
    if o.sun_dir:
        sun = np.array([float(v) for v in o.sun_dir.split(",")])
        if sun.shape != (3,) or np.linalg.norm(sun) < 1e-6:
            ap.error("--sun-dir needs three numbers that aren't all zero, like --sun-dir=-0.42,0.77,-0.48")
        sun_source = "--sun-dir"
    else:
        e = math.radians(preset.get("sun", {}).get("elevation", 35))
        sun = np.array([0.0, math.sin(e), -math.cos(e)])  # in front of the default camera
        sun_source = "preset elevation, facing front; pass --sun-dir from Studio to line it up"
    sun = sun / np.linalg.norm(sun)
    yaw = math.radians(o.yaw)
    cy, sy = math.cos(yaw), math.sin(yaw)

    def unturn(d):  # sample the sky as if the faces were turned back by yaw
        x, z = d[..., 0], d[..., 2]
        return np.stack([x * cy - z * sy, d[..., 1], x * sy + z * cy], -1)
    noise = Noise(sp.get("seed", 1))
    stars, mags = star_dirs(sp.get("stars", 0), sp.get("seed", 1))
    star_color = rgb(sp.get("star_color", "#FFFFFF"))
    o.out.mkdir(parents=True, exist_ok=True)

    def darkness(img):
        lum = img @ np.array([0.2126, 0.7152, 0.0722])
        return np.clip(1 - lum * 2.2, 0, 1)

    report = dict(preset=preset.get("name"), sun_dir=[round(float(v), 4) for v in sun], sun_source=sun_source,
                  switches=dict(yaw=o.yaw, up_rot=o.up_rot, dn_rot=o.dn_rot, swap_lr=o.swap_lr, mirror=o.mirror))
    if o.preview_width:
        w, h = o.preview_width, o.preview_width // 2
        az = np.radians((np.arange(w) + 0.5) / w * 360 - 180)
        el = np.radians(90 - (np.arange(h) + 0.5) / h * 180)
        AZ, EL = np.meshgrid(az, el)
        d = np.stack([np.cos(EL) * np.sin(AZ), np.sin(EL), -np.cos(EL) * np.cos(AZ)], -1)
        img = sky_color(d, sp, sun, noise)
        if len(stars):
            saz = np.degrees(np.arctan2(stars[:, 0], -stars[:, 2]))
            sel = np.degrees(np.arcsin(stars[:, 1]))
            pix = np.stack([(saz + 180) / 360 * w, (90 - sel) / 180 * h], -1)
            splat_stars(img, pix, mags, star_color, darkness(img))
        Image.fromarray((img * 255 + 0.5).astype(np.uint8)).save(o.out / "preview_pano.png")
        report["preview"] = "preview_pano.png"
    if not o.preview_only:
        files = {}
        for face, (F, R, U) in p2s.FACES.items():
            d = p2s.direction_grid(face, o.size)
            img = sky_color(unturn(d), sp, sun, noise)
            if len(stars):
                F, R, U = (np.array(v, dtype=np.float64) for v in (F, R, U))
                turned = np.stack([stars[:, 0] * cy + stars[:, 2] * sy, stars[:, 1], -stars[:, 0] * sy + stars[:, 2] * cy], -1)
                fwd = turned @ F
                vis = fwd > 1e-6
                a = (turned[vis] @ R) / fwd[vis]
                b = -(turned[vis] @ U) / fwd[vis]
                inside = (np.abs(a) <= 1) & (np.abs(b) <= 1)
                pix = np.stack([(a[inside] + 1) / 2 * o.size, (b[inside] + 1) / 2 * o.size], -1)
                splat_stars(img, pix, mags[vis][inside], star_color, darkness(img))
            img = p2s.orient(img, face, o)
            target = {"lf": "rt", "rt": "lf"}[face] if o.swap_lr and face in ("lf", "rt") else face
            name = f"sky_{target}.png"
            Image.fromarray((np.clip(img, 0, 1) * 255 + 0.5).astype(np.uint8)).save(o.out / name)
            files[p2s.PROPERTY[target]] = name
        report["files"] = files
    (o.out / "sky-report.json").write_text(json.dumps(report, indent=2))
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
