"""Convert a 360 sky panorama (equirectangular, 2:1) into Roblox's six Sky faces.

Puts the painted sun where Roblox's sun is. Read the sun direction in Studio with
    print(game:GetService("Lighting"):GetSunDirection())
and pass it as --sun-dir. The painted sun is found automatically (brightest spot),
or give its position with --sun-uv.

Roblox does not document which way each face image is turned, so run --calibrate once
per project, load those faces, look around in Studio, and set the --up-rot, --dn-rot,
--swap-lr and --mirror switches until every label reads correctly and every line meets
its neighbor. Save the switches in look.json and reuse them.

Examples
  python3 pano_to_skybox.py --calibrate --out sky_calib
  python3 pano_to_skybox.py golden.png --out sky_golden --sun-dir=0.53,0.21,-0.82 --below-horizon fade
"""
import argparse
import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

# Roblox world: +X right, +Y up, camera looks toward -Z ("front").
# Each face: forward, image-right, image-up, as seen from inside the cube.
FACES = {
    "ft": ((0, 0, -1), (1, 0, 0), (0, 1, 0)),
    "rt": ((1, 0, 0), (0, 0, 1), (0, 1, 0)),
    "bk": ((0, 0, 1), (-1, 0, 0), (0, 1, 0)),
    "lf": ((-1, 0, 0), (0, 0, -1), (0, 1, 0)),
    "up": ((0, 1, 0), (1, 0, 0), (0, 0, 1)),
    "dn": ((0, -1, 0), (1, 0, 0), (0, 0, -1)),
}
PROPERTY = {"bk": "SkyboxBk", "dn": "SkyboxDn", "ft": "SkyboxFt", "lf": "SkyboxLf", "rt": "SkyboxRt", "up": "SkyboxUp"}


def direction_grid(face, n):
    f, r, u = (np.array(v, dtype=np.float64) for v in FACES[face])
    a = (np.arange(n) + 0.5) / n * 2 - 1
    aa, bb = np.meshgrid(a, a)  # aa: left->right, bb: top->bottom
    d = f[None, None, :] + aa[..., None] * r + (-bb)[..., None] * u
    return d / np.linalg.norm(d, axis=-1, keepdims=True)


def azimuth_elevation(d):
    az = np.degrees(np.arctan2(d[..., 0], -d[..., 2]))  # 0 = front (-Z), 90 = right (+X)
    el = np.degrees(np.arcsin(np.clip(d[..., 1], -1, 1)))
    return az, el


def sample(pano, az, el, az_center):
    h, w, _ = pano.shape
    u = ((az - az_center) / 360.0 + 0.5) % 1.0 * w - 0.5
    v = (0.5 - el / 180.0) * h - 0.5
    v = np.clip(v, 0, h - 1)
    x0 = np.floor(u).astype(int)
    y0 = np.floor(v).astype(int)
    fx, fy = (u - x0)[..., None], (v - y0)[..., None]
    x1, y1 = (x0 + 1) % w, np.minimum(y0 + 1, h - 1)
    x0 %= w
    top = pano[y0, x0] * (1 - fx) + pano[y0, x1] * fx
    bot = pano[y1, x0] * (1 - fx) + pano[y1, x1] * fx
    return top * (1 - fy) + bot * fy


def find_sun(pano):
    """Center of the brightest blob above the horizon, as (u, v) in 0-1.
    Uses a circular mean in u so a sun on the panorama's left/right seam still works."""
    g = pano.mean(axis=-1)
    h, w = g.shape
    k = max(1, w // 512)
    small = g[: h - h % k, : w - w % k].reshape(h // k, k, w // k, k).mean(axis=(1, 3))
    sh, sw = small.shape
    small[sh // 2:, :] = 0  # ignore below the horizon
    weight = np.clip(small - np.percentile(small[: sh // 2], 99.7), 0, None)
    if weight.sum() <= 0:
        y, x = np.unravel_index(np.argmax(small), small.shape)
        return (x + 0.5) / sw, (y + 0.5) / sh
    ys, xs = np.mgrid[0:sh, 0:sw]
    ang = (xs + 0.5) / sw * 2 * np.pi
    u = (np.arctan2((weight * np.sin(ang)).sum(), (weight * np.cos(ang)).sum()) / (2 * np.pi)) % 1.0
    v = ((ys + 0.5) * weight).sum() / weight.sum() / sh
    return float(u), float(v)


def any_font(size, bold=False):
    """A scalable font on Linux, macOS or Windows; Pillow's built-in one as a last resort."""
    names = (["DejaVuSans-Bold.ttf", "Arial Bold.ttf", "arialbd.ttf"] if bold else []) + ["DejaVuSans.ttf", "Arial.ttf", "arial.ttf",
             "/System/Library/Fonts/Supplemental/Arial.ttf", "/Library/Fonts/Arial.ttf", "C:/Windows/Fonts/arial.ttf"]
    for name in names:
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            continue
    try:
        return ImageFont.load_default(size)  # Pillow 10.1 or newer
    except TypeError:
        return ImageFont.load_default()


def calibration_pano(w=4096):
    """A labeled sphere: compass labels every 45 degrees, horizon and elevation lines."""
    h = w // 2
    im = Image.new("RGB", (w, h))
    px = np.zeros((h, w, 3), dtype=np.uint8)
    el = np.linspace(90, -90, h)[:, None]
    sky = np.clip((el + 10) / 100, 0, 1)
    px[..., 0] = (60 + 80 * (1 - sky)).astype(np.uint8)
    px[..., 1] = (90 + 70 * sky).astype(np.uint8)
    px[..., 2] = (140 + 100 * sky).astype(np.uint8)
    px[el[:, 0] < 0] = (70, 60, 50)
    im = Image.fromarray(px)
    d = ImageDraw.Draw(im)
    font, small = any_font(w // 40, bold=True), any_font(w // 80)
    for e in (-60, -30, 0, 30, 60):
        y = int((0.5 - e / 180) * h)
        d.line([(0, y), (w, y)], fill=(255, 255, 255) if e == 0 else (200, 200, 220), width=6 if e == 0 else 2)

    def centered(x, y, text, f):
        box = d.textbbox((0, 0), text, font=f)
        for shift in (-w, 0, w):  # repeat across the wrap so labels at 180 degrees stay whole
            d.text((x + shift - (box[2] - box[0]) // 2, y), text, fill=(255, 255, 255), font=f)
    for az in range(-180, 180, 45):
        x = int(((az / 360) + 0.5) % 1 * w)
        d.line([(x, 0), (x, h)], fill=(255, 210, 60), width=4)
        centered(x, int(h * 0.30), f"{az} deg", small)
    for az, label in {0: "FRONT -Z", 90: "RIGHT +X", 180: "BACK +Z", -90: "LEFT -X"}.items():
        x = int(((az / 360) + 0.5) % 1 * w)
        centered(x, int(h * 0.41), label, font)
        centered(x, int(h * 0.56), label + " (below)", small)
    return np.asarray(im, dtype=np.float64) / 255.0


def stamp(img, face):
    """Write the face's property name and an 'image top' arrow, so its turn shows in Studio."""
    im = Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8))
    d = ImageDraw.Draw(im)
    n = im.size[0]
    f = any_font(n // 12, bold=True)
    label = PROPERTY[face]
    box = d.textbbox((0, 0), label, font=f)
    x, y = (n - (box[2] - box[0])) // 2, int(n * 0.66)
    d.rectangle([x - 10, y - 6, x + box[2] - box[0] + 10, y + box[3] - box[1] + 14], fill=(200, 30, 60))
    d.text((x, y), label, fill=(255, 255, 255), font=f)
    d.polygon([(n // 2, int(n * 0.50)), (n // 2 - n // 20, int(n * 0.60)), (n // 2 + n // 20, int(n * 0.60))], fill=(200, 30, 60))
    return np.asarray(im, dtype=np.float64) / 255.0


def orient(img, face, opt):
    if opt.mirror:
        img = img[:, ::-1]
    rot = {"up": opt.up_rot, "dn": opt.dn_rot}.get(face, 0)
    return np.rot90(img, k=-(rot // 90))  # positive = clockwise


def glue_negative_values(argv, flags=("--sun-dir", "--sun-uv")):
    """argparse treats a value like -0.42,0.7,-0.5 as a new flag; join such values onto their flag."""
    out, i = [], 0
    while i < len(argv):
        if argv[i] in flags and i + 1 < len(argv):
            out.append(f"{argv[i]}={argv[i + 1]}")
            i += 2
        else:
            out.append(argv[i])
            i += 1
    return out


def main():
    sys.argv[1:] = glue_negative_values(sys.argv[1:])
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("pano", nargs="?", help="Equirectangular sky panorama, 2:1")
    p.add_argument("--out", required=True, help="Output folder for sky_bk.png ... sky_up.png")
    p.add_argument("--size", type=int, default=1024, help="Face size in pixels (default 1024)")
    p.add_argument("--calibrate", action="store_true", help="Write a labeled test sky instead of converting a panorama")
    p.add_argument("--sun-dir", help="Lighting:GetSunDirection() as x,y,z. Rotates the sky so the painted sun sits there")
    p.add_argument("--sun-uv", help="Painted sun position in the panorama as u,v in 0-1 (default: auto-detect)")
    p.add_argument("--az-center", type=float, default=0.0, help="World azimuth for the panorama's center column when no --sun-dir")
    p.add_argument("--yaw", type=float, default=0.0, help="Turn the whole sky this many degrees (calibration: when FRONT isn't toward -Z)")
    p.add_argument("--below-horizon", choices=("keep", "fade"), default="keep",
                   help="fade replaces everything below the horizon with the horizon color (hides AI ground)")
    p.add_argument("--fix-seam", type=float, default=0.0, metavar="PCT",
                   help="Blend this percent of the width at the left/right edges so they meet (try 3 for AI panoramas)")
    p.add_argument("--up-rot", type=int, default=0, choices=(0, 90, 180, 270), help="Clockwise turn for the up face")
    p.add_argument("--dn-rot", type=int, default=0, choices=(0, 90, 180, 270), help="Clockwise turn for the down face")
    p.add_argument("--swap-lr", action="store_true", help="Swap the left and right faces")
    p.add_argument("--mirror", action="store_true", help="Mirror every face horizontally")
    opt = p.parse_args()
    if not 128 <= opt.size <= 4096:
        p.error("--size must be between 128 and 4096")

    out = Path(opt.out)
    out.mkdir(parents=True, exist_ok=True)
    report = dict(size=opt.size, switches=dict(up_rot=opt.up_rot, dn_rot=opt.dn_rot, swap_lr=opt.swap_lr, mirror=opt.mirror))
    if opt.calibrate:
        pano = calibration_pano()
        az_center = 0.0
        report["mode"] = "calibration"
    else:
        if not opt.pano:
            p.error("Give a panorama, or use --calibrate")
        im = Image.open(opt.pano).convert("RGB")
        w, h = im.size
        if abs(w / h - 2) > 0.02:
            report["warning"] = f"Panorama is {w}x{h}, not 2:1. It was stretched to 2:1."
            im = im.resize((w, w // 2), Image.Resampling.LANCZOS)
        pano = np.asarray(im, dtype=np.float32) / np.float32(255.0)  # float32 halves memory on big panoramas
        az_center = opt.az_center
        if opt.sun_dir:
            sx, sy, sz = (float(v) for v in opt.sun_dir.split(","))
            n = math.sqrt(sx * sx + sy * sy + sz * sz)
            sun_az = math.degrees(math.atan2(sx / n, -sz / n))
            sun_el = math.degrees(math.asin(sy / n))
            su, sv = (float(v) for v in opt.sun_uv.split(",")) if opt.sun_uv else find_sun(pano)
            painted_el = (0.5 - sv) * 180
            az_center = sun_az - (su - 0.5) * 360
            report["sun"] = dict(roblox_azimuth=round(sun_az, 1), roblox_elevation=round(sun_el, 1),
                                 painted_uv=[round(su, 3), round(sv, 3)], painted_elevation=round(painted_el, 1),
                                 elevation_gap=round(painted_el - sun_el, 1))
            if abs(painted_el - sun_el) > 5:
                report["sun"]["advice"] = ("The painted sun is %.0f degrees %s Roblox's sun. Nudge ClockTime so they agree, "
                                           "or ask the image model for a sun at %.0f degrees above the horizon." %
                                           (abs(painted_el - sun_el), "above" if painted_el > sun_el else "below", sun_el))
        seam = float(np.abs(pano[:, 0] - pano[:, -1]).mean() / max(np.abs(np.diff(pano, axis=1)).mean(), 1e-9))
        report["seam_ratio_before"] = round(seam, 2)
        if opt.fix_seam > 0:
            n = max(2, int(pano.shape[1] * opt.fix_seam / 100))
            t = np.linspace(0.5, 0.0, n)[None, :, None]  # 50/50 at the seam, fading to untouched
            left, right = pano[:, :n].copy(), pano[:, -n:][:, ::-1].copy()
            pano[:, :n] = left * (1 - t) + right * t
            pano[:, -n:] = (right * (1 - t) + left * t)[:, ::-1]
            report["seam_ratio_after"] = round(float(np.abs(pano[:, 0] - pano[:, -1]).mean() / max(np.abs(np.diff(pano, axis=1)).mean(), 1e-9)), 2)
        elif seam > 4:
            report["seam_advice"] = "Left and right edges differ a lot; rerun with --fix-seam 3 or ask for a seamless panorama."
        if opt.below_horizon == "fade":
            h = pano.shape[0]
            band = pano[int(h * 0.47):int(h * 0.5)].reshape(-1, 3)
            horizon = np.median(band, axis=0)
            el = np.linspace(90, -90, h)[:, None, None]
            t = np.clip((-el + 1) / 4, 0, 1)  # blends from 1 degree above to 3 degrees below
            pano = pano * (1 - t) + horizon * t
            report["horizon_rgb"] = [int(c * 255) for c in horizon]
    az_center += opt.yaw
    report["az_center"] = round(az_center, 2)
    report["switches"]["yaw"] = opt.yaw

    names = dict(FACES)
    files = {}
    for face in names:
        d = direction_grid(face, opt.size)
        az, el = azimuth_elevation(d)
        img = sample(pano, az, el, az_center)
        if opt.calibrate:
            img = stamp(img, face)
        img = orient(img, face, opt)
        target = {"lf": "rt", "rt": "lf"}[face] if opt.swap_lr and face in ("lf", "rt") else face
        name = f"sky_{target}.png"
        Image.fromarray((np.clip(img, 0, 1) * 255 + 0.5).astype(np.uint8)).save(out / name)
        files[PROPERTY[target]] = name
    report["files"] = files
    (out / "sky-report.json").write_text(json.dumps(report, indent=2))
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
