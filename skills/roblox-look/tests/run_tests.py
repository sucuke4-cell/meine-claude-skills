"""Tests for the roblox-look skill. Run: python3 tests/run_tests.py

Covers what can be checked outside Roblox: presets, the validator, the Luau compiler and
installer, painted skies, sky conversion, screenshot stats, trial recipes, saving, and the
structure of the Luau files. Studio is the only place that proves the Luau scripts run.
Needs Python 3 with numpy and Pillow.
"""
import importlib.util
import json
import math
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "scripts"
PRESETS = ROOT / "presets"
sys.dont_write_bytecode = True  # no __pycache__ left in the skill
sys.path.insert(0, str(SCRIPTS))

import numpy as np  # noqa: E402
from PIL import Image  # noqa: E402

import look_schema  # noqa: E402


def load(name):
    spec = importlib.util.spec_from_file_location(name, SCRIPTS / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def run(script, *args, cwd=None):
    # -E -P is -I without -s, so packages in the user site-packages (pip --user) still load; -B leaves no __pycache__
    return subprocess.run([sys.executable, "-B", "-E", "-P", str(SCRIPTS / script), *map(str, args)],
                          capture_output=True, text=True, cwd=cwd)


def all_presets():
    return {p.stem: json.loads(p.read_text(encoding="utf-8")) for p in sorted(PRESETS.glob("*.json"))}


class Presets(unittest.TestCase):
    def test_every_preset_is_valid_and_named_after_its_file(self):
        presets = all_presets()
        self.assertGreaterEqual(len(presets), 47)
        for stem, p in presets.items():
            errors, _ = look_schema.validate(p)
            self.assertEqual(errors, [], stem)
            self.assertEqual(p["name"], stem)

    def test_names_describe_looks_not_games(self):
        banned = ["fortnite", "minecraft", "pixar", "ghibli", "gta", "silent_hill", "tron", "dune", "backrooms"]
        for stem in all_presets():
            for word in banned:
                self.assertNotIn(word, stem)

    def test_validator_rejects_bad_presets(self):
        bad = {"name": "bad", "label": "Bad", "lighting": {"Brightness": "lots", "Ambient": "blue", "ShadowSoftness": 3},
               "bloom": {"Glow": 1}, "mystery": {}}
        errors, _ = look_schema.validate(bad)
        joined = " | ".join(errors)
        for expected in ("Brightness", "Ambient", "ShadowSoftness", "Glow", "mystery"):
            self.assertIn(expected, joined)

    def test_incomplete_blocks_and_bad_names_are_rejected(self):
        base = {"name": "ok_name", "label": "x", "lighting": {"Brightness": 2}}
        cases = [({"particles": {"kind": "dust", "rate": 20}}, "particles: missing"),
                 ({"sky_paint": {"zenith": "#000000", "horizon": "#000000", "glow": "#FFFFFF"}}, "sky_paint: missing ground"),
                 ({"sky_paint": {"zenith": "#000000", "horizon": "#000000", "ground": "#000000", "glow": "#FFFFFF", "clouds": "puffy"}}, "clouds need"),
                 ({"name": "Bad Name!"}, "name: use lowercase"),
                 ({"depth_of_field": {"FocusDistance": 300}}, "FocusDistance")]
        for extra, expected in cases:
            errors, _ = look_schema.validate({**base, **extra})
            self.assertTrue(any(expected in e for e in errors), (extra, errors))
        self.assertEqual(look_schema.validate({**base, "particles": {"kind": "none"}})[0], [])

    def test_soft_style_never_carries_shadow_softness(self):
        for stem, p in all_presets().items():
            if p["lighting"].get("LightingStyle") == "Soft":
                self.assertNotIn("ShadowSoftness", p["lighting"], stem)
        _, warnings = look_schema.validate({"name": "s", "label": "s", "lighting": {"LightingStyle": "Soft", "ShadowSoftness": 0.3}})
        self.assertTrue(any("no effect" in w for w in warnings))

    def test_cycle_suggestions_keep_one_lighting_style(self):
        presets = all_presets()
        sets = [["synthwave_sunset", "brainrot_pop", "brainrot_neon"],
                ["dawn_mist", "clear_day_real", "golden_hour_real", "clear_night_real"],
                ["high_fantasy", "eternal_dusk", "dark_fantasy_moonlit"],
                ["cozy_autumn", "clear_day_real", "clear_night_real"]]
        for names in sets:
            styles = {presets[n]["lighting"]["LightingStyle"] for n in names}
            self.assertEqual(len(styles), 1, names)


class Compiler(unittest.TestCase):
    def test_compiles_every_preset(self):
        with tempfile.TemporaryDirectory() as d:
            out, inst = Path(d) / "LookPresets.luau", Path(d) / "install.luau"
            r = run("preset_to_luau.py", "--all", "--out", out, "--installer", inst)
            self.assertEqual(r.returncode, 0, r.stderr)
            src = out.read_text()
            for name in all_presets():
                self.assertIn(f'["{name}"] = {{', src)
            for a, b in ("()", "{}", "[]"):
                self.assertEqual(src.count(a), src.count(b))
            self.assertNotRegex(src, r"\bnan\b|\binf\b")
            self.assertIn("Enum.LightingStyle.", src)
            self.assertIn("module.Source = [", inst.read_text())

    def test_installer_survives_long_bracket_text(self):
        with tempfile.TemporaryDirectory() as d:
            p = json.loads((PRESETS / "classic_roblox.json").read_text())
            p["name"], p["label"] = "bracket_test", "Tricky ]=] label ]] here"
            src = Path(d) / "bracket_test.json"
            src.write_text(json.dumps(p))
            inst = Path(d) / "install.luau"
            r = run("preset_to_luau.py", src, "--out", Path(d) / "m.luau", "--installer", inst)
            self.assertEqual(r.returncode, 0, r.stderr)
            text = inst.read_text()
            level = re.search(r"module\.Source = \[(=*)\[", text).group(1)
            self.assertNotIn("]" + level + "]", text.split("module.Source = [" + level + "[", 1)[1].rsplit("]" + level + "]", 1)[0])

    def test_rejects_duplicates_and_mixed_all(self):
        with tempfile.TemporaryDirectory() as d:
            p = json.loads((PRESETS / "classic_roblox.json").read_text())
            a, b = Path(d) / "a.json", Path(d) / "b.json"
            a.write_text(json.dumps(p)); b.write_text(json.dumps(p))
            self.assertNotEqual(run("preset_to_luau.py", a, b, "--out", Path(d) / "m.luau").returncode, 0)
            self.assertNotEqual(run("preset_to_luau.py", "brainrot_pop", "--all", "--out", Path(d) / "m.luau").returncode, 0)
            self.assertNotEqual(run("preset_to_luau.py", "no_such_look", "--out", Path(d) / "m.luau").returncode, 0)

    def test_tonemapper_compiles_to_its_enum(self):
        with tempfile.TemporaryDirectory() as d:
            out = Path(d) / "m.luau"
            self.assertEqual(run("preset_to_luau.py", "classic_roblox", "--out", out).returncode, 0)
            self.assertIn('["ColorGradingEffect.TonemapperPreset"] = Enum.TonemapperPreset.Retro', out.read_text())

    def test_rejects_invalid_preset(self):
        with tempfile.TemporaryDirectory() as d:
            src = Path(d) / "broken.json"
            src.write_text(json.dumps({"name": "broken", "label": "x", "lighting": {"Brightness": -4}}))
            r = run("preset_to_luau.py", src, "--out", Path(d) / "m.luau")
            self.assertNotEqual(r.returncode, 0)


class Skies(unittest.TestCase):
    def test_faces_meet_at_every_edge(self):
        with tempfile.TemporaryDirectory() as d:
            r = run("make_sky.py", "brainrot_pop", "--out", d, "--size", 96, "--sun-dir", "0.4,0.6,-0.69", "--preview-width", 0)
            self.assertEqual(r.returncode, 0, r.stderr)
            face = {f: np.asarray(Image.open(Path(d) / f"sky_{f}.png"), float) for f in ("ft", "rt", "bk", "lf", "up", "dn")}
            pairs = [(face["ft"][:, -1], face["rt"][:, 0]), (face["rt"][:, -1], face["bk"][:, 0]),
                     (face["bk"][:, -1], face["lf"][:, 0]), (face["lf"][:, -1], face["ft"][:, 0]),
                     (face["ft"][0], face["up"][-1]), (face["ft"][-1], face["dn"][0])]
            for a, b in pairs:
                self.assertLess(np.abs(a - b).mean(), 6.0)

    def test_no_glow_removes_the_painted_sun(self):
        with tempfile.TemporaryDirectory() as d:
            for flag in ("", "--no-glow"):
                args = ["desert_noon", "--out", Path(d) / (flag or "glow"), "--size", 32, "--preview-width", 360,
                        "--sun-dir", "0,0.5,-0.866"] + ([flag] if flag else [])
                self.assertEqual(run("make_sky.py", *args).returncode, 0)
            sun = lambda folder: np.asarray(Image.open(Path(d) / folder / "preview_pano.png"), float).mean(-1)[58:62, 178:182].mean()  # noqa: E731
            self.assertGreater(sun("glow") - sun("--no-glow"), 50)

    def test_negative_sun_direction_works_in_both_forms(self):
        with tempfile.TemporaryDirectory() as d:
            for i, form in enumerate((["--sun-dir", "-0.42,0.77,-0.48"], ["--sun-dir=-0.42,0.77,-0.48"])):
                r = run("make_sky.py", "brainrot_pop", "--out", Path(d) / str(i), "--size", 32, "--preview-width", 0, *form)
                self.assertEqual(r.returncode, 0, r.stderr)
                self.assertAlmostEqual(json.loads(r.stdout)["sun_dir"][0], -0.42, delta=0.01)
            r = run("pano_to_skybox.py", "--calibrate", "--out", Path(d) / "cal", "--size", 128, "--sun-dir", "-0.5,0.5,-0.7")
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertNotEqual(run("make_sky.py", "brainrot_pop", "--out", Path(d) / "z", "--sun-dir=0,0,0").returncode, 0)

    def test_yaw_turns_the_sky(self):
        with tempfile.TemporaryDirectory() as d:
            def brightest_face(yaw):
                out = Path(d) / f"y{yaw}"
                r = run("make_sky.py", "desert_noon", "--out", out, "--size", 48, "--preview-width", 0,
                        "--sun-dir=0,0.2,-0.98", "--yaw", yaw)  # with the glow, so the sky isn't symmetric
                self.assertEqual(r.returncode, 0, r.stderr)
                return max(("ft", "rt", "bk", "lf"), key=lambda f: np.asarray(Image.open(out / f"sky_{f}.png"), float)[:24].mean())
            faces = {brightest_face(0), brightest_face(90), brightest_face(180)}
            self.assertGreaterEqual(len(faces), 2)  # turning the sky moves which side is brightest

    def test_painted_sun_lands_where_asked(self):
        p2s = load("pano_to_skybox")
        w, h = 1024, 512
        el = np.linspace(90, -90, h)[:, None]
        az = np.linspace(-180, 180, w)[None, :]
        e0 = 15.0
        cosd = np.cos(np.radians(el)) * np.cos(np.radians(e0)) * np.cos(np.radians(az)) + np.sin(np.radians(el)) * np.sin(np.radians(e0))
        pano = np.clip(0.3 + np.exp(-(np.degrees(np.arccos(np.clip(cosd, -1, 1))) / 3) ** 2), 0, 1)
        u, v = p2s.find_sun(np.repeat(pano[..., None], 3, -1))
        self.assertAlmostEqual(u, 0.5, delta=0.01)
        self.assertAlmostEqual((0.5 - v) * 180, e0, delta=1.0)


class Stats(unittest.TestCase):
    def test_identical_images_need_no_change_and_one_stop_is_found(self):
        ls = load("look_stats")
        with tempfile.TemporaryDirectory() as d:
            rng = np.random.default_rng(1)
            base = np.clip(rng.random((120, 160, 3)) * 0.6 + 0.2, 0, 1)
            lin = np.where(base <= 0.04045, base / 12.92, ((base + 0.055) / 1.055) ** 2.4)
            enc = lambda x: np.where(x <= 0.0031308, x * 12.92, 1.055 * np.clip(x, 0, None) ** (1 / 2.4) - 0.055)  # noqa: E731
            Image.fromarray((np.clip(enc(lin), 0, 1) * 255).astype(np.uint8)).save(Path(d) / "a.png")
            Image.fromarray((np.clip(enc(lin * 0.5), 0, 1) * 255).astype(np.uint8)).save(Path(d) / "dark.png")
            a, dark = ls.measure(Path(d) / "a.png"), ls.measure(Path(d) / "dark.png")
            same = ls.suggest(a, a)
            self.assertEqual(same["ExposureCompensation_change"], 0)
            self.assertEqual(same["ColorCorrection.TintColor"], "#FFFFFF")
            self.assertAlmostEqual(ls.suggest(dark, a)["ExposureCompensation_change"], 1.0, delta=0.15)


class Trials(unittest.TestCase):
    def adjust(self, d, *args):
        r = run("adjust_preset.py", *args, "--out", d)
        self.assertEqual(r.returncode, 0, r.stderr)
        return json.loads(r.stdout)

    def test_recipes_move_values_the_right_way(self):
        with tempfile.TemporaryDirectory() as d:
            res = self.adjust(d, "brainrot_pop", "--adjust", "colder", "--adjust", "more_fog", "--adjust", "darker", "--name", "t1")
            ch = res["changed_values"]
            r0, _, b0 = look_schema.hex_to_rgb(ch["lighting.ColorShift_Top"][0])
            r1, _, b1 = look_schema.hex_to_rgb(ch["lighting.ColorShift_Top"][1])
            self.assertGreater(b1 / max(r1, 1), b0 / max(r0, 1))
            self.assertGreater(ch["atmosphere.Density"][1], ch["atmosphere.Density"][0])
            self.assertLess(ch["lighting.ExposureCompensation"][1], ch["lighting.ExposureCompensation"][0])
            self.assertEqual(res["changes"], ["colder", "more_fog", "darker"])

    def test_source_preset_is_never_changed_and_trial_is_valid(self):
        before = (PRESETS / "brainrot_pop.json").read_text()
        with tempfile.TemporaryDirectory() as d:
            self.adjust(d, "brainrot_pop", "--adjust", "dramatic_shadows", "--adjust", "more_glow:2", "--name", "t2")
            self.assertEqual((PRESETS / "brainrot_pop.json").read_text(), before)
            trial = json.loads((Path(d) / "t2.json").read_text())
            self.assertEqual(look_schema.validate(trial)[0], [])
            self.assertEqual(trial["based_on"], "brainrot_pop")

    def test_values_stay_inside_roblox_limits(self):
        with tempfile.TemporaryDirectory() as d:
            self.adjust(d, "pitch_black", "--adjust", "darker:40", "--adjust", "more_fog:40", "--adjust", "later:30", "--name", "t3")
            t = json.loads((Path(d) / "t3.json").read_text())
            self.assertEqual(t["lighting"]["ExposureCompensation"], -5)
            self.assertLessEqual(t["atmosphere"]["Density"], 1)
            self.assertTrue(0 <= t["lighting"]["ClockTime"] < 24)

    def test_mix_lands_between_and_wraps_clock(self):
        ap = load("adjust_preset")
        a, b = all_presets()["golden_hour_real"], all_presets()["clear_night_real"]
        m = ap.mix(a, b, 0.5)
        lo, hi = sorted([a["atmosphere"]["Density"], b["atmosphere"]["Density"]])
        self.assertTrue(lo <= m["atmosphere"]["Density"] <= hi)
        self.assertLess(abs(((m["lighting"]["ClockTime"] - 21.2) + 12) % 24 - 12), 0.5)  # 17.4 and 1.0 meet near 21.2, not 9.2

    def test_unknown_recipe_and_bad_value_fail_cleanly(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertNotEqual(run("adjust_preset.py", "brainrot_pop", "--adjust", "colderr", "--out", d).returncode, 0)
            self.assertNotEqual(run("adjust_preset.py", "brainrot_pop", "--set", "lighting.Brightness=lots", "--out", d).returncode, 0)

    def test_tilt_shift_and_no_depth_of_field_recipes(self):
        with tempfile.TemporaryDirectory() as d:
            self.adjust(d, "brainrot_pop", "--adjust", "tilt_shift", "--name", "tilt")
            t = json.loads((Path(d) / "tilt.json").read_text())
            self.assertTrue(t["depth_of_field"]["Enabled"])
            self.assertGreater(t["depth_of_field"]["NearIntensity"], 0)
            self.adjust(d, "golden_hour_real", "--adjust", "no_depth_of_field", "--name", "nodof")
            self.assertFalse(json.loads((Path(d) / "nodof.json").read_text())["depth_of_field"]["Enabled"])

    def test_black_or_tiny_images_dont_crash_stats(self):
        ls = load("look_stats")
        with tempfile.TemporaryDirectory() as d:
            Image.new("RGB", (64, 64)).save(Path(d) / "black.png")
            Image.new("RGB", (64, 64), (120, 110, 100)).save(Path(d) / "grey.png")
            s = ls.suggest(ls.measure(Path(d) / "grey.png"), ls.measure(Path(d) / "black.png"))
            self.assertRegex(s["ColorCorrection.TintColor"], r"^#[0-9A-F]{6}$")

    def test_save_needs_new_name_or_force(self):
        with tempfile.TemporaryDirectory() as d:
            self.adjust(d, "brainrot_pop", "--adjust", "warmer", "--name", "warm_pop_trial")
            dest = Path(d) / "saved"
            first = run("save_preset.py", Path(d) / "warm_pop_trial.json", "--to", dest)
            self.assertEqual(first.returncode, 0, first.stderr)
            self.assertTrue((dest / "warm_pop.json").exists())
            self.assertNotEqual(run("save_preset.py", Path(d) / "warm_pop_trial.json", "--to", dest).returncode, 0)
            self.assertEqual(run("save_preset.py", Path(d) / "warm_pop_trial.json", "--to", dest, "--force").returncode, 0)


class LuauFiles(unittest.TestCase):
    """Structure only: block keywords and brackets balance, and no syntax that older Luau lacks."""

    def strip(self, src):
        """Remove comments and strings with a left-to-right scan, so '--' inside a string or a
        quote inside a comment can't confuse the check."""
        out, i, n = [], 0, len(src)
        while i < n:
            c = src[i]
            long_open = re.match(r"\[(=*)\[", src[i:]) if c == "[" else None
            if src.startswith("--", i):
                block = re.match(r"--\[(=*)\[", src[i:])
                if block:
                    end = src.find("]" + block.group(1) + "]", i + len(block.group(0)))
                    i = n if end < 0 else end + len(block.group(1)) + 2
                else:
                    end = src.find("\n", i)
                    i = n if end < 0 else end
            elif long_open:
                end = src.find("]" + long_open.group(1) + "]", i + len(long_open.group(0)))
                out.append('""')
                i = n if end < 0 else end + len(long_open.group(1)) + 2
            elif c in "\"'":
                j = i + 1
                while j < n and src[j] != c:
                    j += 2 if src[j] == "\\" else 1
                out.append('""')
                i = j + 1
            else:
                out.append(c)
                i += 1
        return "".join(out)

    def test_blocks_and_brackets_balance(self):
        files = sorted(ROOT.joinpath("luau").rglob("*.luau"))
        self.assertGreater(len(files), 8)
        for f in files:
            src = self.strip(f.read_text())
            words = re.findall(r"[A-Za-z_]\w*", src)
            expr_ifs = len(re.findall(r"(=|\(|,|return)\s*if\b", src))
            opens = sum(words.count(k) for k in ("function", "do", "if", "repeat")) - expr_ifs
            self.assertEqual(opens, words.count("end") + words.count("until"), f.name)
            for a, b in ("()", "{}", "[]"):
                self.assertEqual(src.count(a), src.count(b), f"{f.name} {a}{b}")

    def test_no_floor_division_or_deprecated_waits(self):
        for f in ROOT.joinpath("luau").rglob("*.luau"):
            src = self.strip(f.read_text())
            self.assertNotRegex(src, r"[^/-]//[^/]", f.name)
            self.assertNotRegex(src, r"(?<![\w.:])wait\(", f.name)

    def test_edit_scripts_print_their_results(self):
        for f in ROOT.joinpath("luau").glob("*.luau"):
            src = f.read_text()
            self.assertIn("local function finish(", src, f.name)
            self.assertNotIn("return HttpService:JSONEncode(", src, f.name)

    def test_undo_and_director_guards_exist(self):
        apply = (ROOT / "luau" / "apply_look.luau").read_text()
        for needle in ("REVERT_JSON", "__created", "__ActiveLook", "offClasses", "GetMoonDirection"):
            self.assertIn(needle, apply)
        director = (ROOT / "luau" / "client" / "look_director.client.luau").read_text()
        for needle in ("generation", "placeLook", "placeSky.Parent = nil", "EventLook", "WaitForChild(\"LookPresets\", 10)"):
            self.assertIn(needle, director)
        fill = (ROOT / "luau" / "fill_lights.luau").read_text()
        for needle in ("AddToFilter", "NextInteger", "mobile_first = 20"):
            self.assertIn(needle, fill)

    def test_day_night_is_optional_and_never_referenced_as_required(self):
        self.assertTrue((ROOT / "luau" / "optional" / "day_night.server.luau").exists())
        skill = (ROOT / "SKILL.md").read_text()
        self.assertIn("only on request", skill.lower())


if __name__ == "__main__":
    result = unittest.main(verbosity=1, exit=False).result
    sys.exit(0 if result.wasSuccessful() else 1)
