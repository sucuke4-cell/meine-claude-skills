"""The preset format shared by validate_presets.py, preset_to_luau.py and make_sky.py.

A preset is one JSON file in presets/. Roblox properties live in sections named after the
instance they set. Colors are "#RRGGBB", vectors are [x, y, z], enums are their item name.

HARD limits are what Roblox accepts: documented ranges, or Studio's own clamps where the docs
are silent (depth of field). They are errors. TYPICAL ranges are where the look usually lives;
values outside them are warnings, not errors.
"""

# section -> (Roblox class used in "Class.Property" keys, {property: spec})
# spec: ("num", hard_min, hard_max, typical_min, typical_max) | "bool" | "color" | "vec3" | ("enum", [names]) | ("int", lo, hi)
ROBLOX = {
    "lighting": ("Lighting", {
        "LightingStyle": ("enum", ["Realistic", "Soft"]),
        "PrioritizeLightingQuality": "bool",
        "Brightness": ("num", 0, 10, 0.5, 5),
        "ExposureCompensation": ("num", -5, 5, -1.5, 1.5),
        "EnvironmentDiffuseScale": ("num", 0, 1, 0, 1),
        "EnvironmentSpecularScale": ("num", 0, 1, 0, 1),
        "Ambient": "color",
        "OutdoorAmbient": "color",
        "ColorShift_Top": "color",
        "ColorShift_Bottom": "color",
        "ShadowSoftness": ("num", 0, 1, 0, 0.6),
        "GlobalShadows": "bool",
        "ClockTime": ("num", 0, 24, 0, 24),
        "GeographicLatitude": ("num", -90, 90, -70, 70),
    }),
    "atmosphere": ("Atmosphere", {
        "Density": ("num", 0, 1, 0, 0.8),
        "Offset": ("num", 0, 1, 0, 1),
        "Color": "color",
        "Decay": "color",
        "Glare": ("num", 0, 10, 0, 3),
        "Haze": ("num", 0, 10, 0, 5),
    }),
    "sky": ("Sky", {
        "CelestialBodiesShown": "bool",
        "SunAngularSize": ("num", 0, 60, 0, 30),
        "MoonAngularSize": ("num", 0, 60, 0, 30),
        "StarCount": ("int", 0, 10000),
        "SkyboxOrientation": "vec3",
    }),
    "clouds": ("Clouds", {
        "Enabled": "bool",
        "Cover": ("num", 0, 1, 0, 1),
        "Density": ("num", 0, 1, 0, 1),
        "Color": "color",
    }),
    "bloom": ("BloomEffect", {
        "Enabled": "bool",
        "Intensity": ("num", 0, 10, 0, 1.5),
        "Size": ("num", 0, 56, 0, 56),
        "Threshold": ("num", 0, 10, 0.5, 2),
    }),
    "sun_rays": ("SunRaysEffect", {
        "Enabled": "bool",
        "Intensity": ("num", 0, 1, 0, 0.4),
        "Spread": ("num", 0, 1, 0, 1),
    }),
    "color_grade": ("ColorCorrectionEffect", {
        "Enabled": "bool",
        "Brightness": ("num", -1, 1, -0.2, 0.2),
        "Contrast": ("num", -1, 3, -0.3, 0.4),
        "Saturation": ("num", -1, 3, -0.6, 0.5),
        "TintColor": "color",
    }),
    "tonemapper": ("ColorGradingEffect", {
        "Enabled": "bool",
        "TonemapperPreset": ("enum", ["Default", "Retro"]),
    }),
    "depth_of_field": ("DepthOfFieldEffect", {
        "Enabled": "bool",
        "FarIntensity": ("num", 0, 1, 0, 0.5),
        "NearIntensity": ("num", 0, 1, 0, 0.3),
        "FocusDistance": ("num", 0, 200, 0, 200),  # Studio clamps near 200; not in the docs
        "InFocusRadius": ("num", 0, 50, 0, 50),  # Studio clamps near 50; not in the docs
    }),
    "wind": ("Workspace", {
        "GlobalWind": "vec3",
    }),
    "terrain": ("Terrain", {
        "Decoration": "bool",
        "GrassLength": ("num", 0.1, 1, 0.1, 1),
    }),
}

PARTICLE_KINDS = ["none", "dust", "sparkles", "embers", "snow", "fireflies", "ash", "bubbles", "petals", "rain", "spores"]
BUDGETS = ["mobile_first", "balanced", "pc_high"]

# Sections that are not Roblox properties: used by the scripts.
EXTRA = {
    "name": "str", "label": "str", "genres": "strlist", "mood": "str", "notes": "str",
    "based_on": "str", "changes": "strlist",
    "budget": ("enum", BUDGETS),
    "sun": {"elevation": ("num", -30, 90), "angle_to_main_axis": ("num", 0, 90), "body": ("enum", ["sun", "moon"])},
    "sky_paint": {
        "zenith": "color", "horizon": "color", "ground": "color", "glow": "color",
        "glow_size": ("num", 1, 90), "glow_strength": ("num", 0, 2), "horizon_height": ("num", 0.02, 0.8),
        "clouds": ("enum", ["none", "puffy", "toon", "wispy", "storm", "streaks"]),
        "cloud_cover": ("num", 0, 1), "cloud_color": "color", "cloud_shade": "color", "cloud_scale": ("num", 0.2, 5),
        "stars": ("num", 0, 1), "star_color": "color", "bands": ("int", 0, 12), "seed": ("int", 0, 1000000),
        "panorama_prompt": "str",
    },
    "particles": {
        "kind": ("enum", PARTICLE_KINDS), "rate": ("num", 0, 500), "color": "color",
        "size": "range", "lifetime": "range", "light_emission": ("num", 0, 1), "light_influence": ("num", 0, 1),
    },
    "fill_lights": {
        "enabled": "bool", "mode": ("enum", ["shade", "grid"]), "brightness": ("num", 0, 5), "color": "color",
        "range": ("num", 1, 60), "spacing": ("num", 4, 400), "under_canopy": "bool",
    },
}

SECTION_ORDER = ["lighting", "sky", "clouds", "atmosphere", "bloom", "sun_rays", "color_grade", "tonemapper",
                 "depth_of_field", "wind", "terrain"]

# Fields the runtime scripts read without defaults: required when the block is present.
REQUIRED = {
    "sky_paint": ["zenith", "horizon", "ground", "glow"],
    "particles": ["kind", "rate", "color", "size", "lifetime", "light_emission", "light_influence"],
}
NAME_PATTERN = r"[a-z][a-z0-9_]{1,47}"


def hex_to_rgb(value):
    v = value.lstrip("#")
    if len(v) != 6:
        raise ValueError(f"color {value!r} must look like #RRGGBB")
    return tuple(int(v[i:i + 2], 16) for i in (0, 2, 4))


def check_value(spec, value, where, errors, warnings):
    if spec == "bool":
        if not isinstance(value, bool):
            errors.append(f"{where}: expected true or false")
    elif spec == "color":
        try:
            hex_to_rgb(value)
        except (ValueError, AttributeError):
            errors.append(f"{where}: expected a color like #FFAA33, got {value!r}")
    elif spec == "vec3":
        if not (isinstance(value, list) and len(value) == 3 and all(isinstance(x, (int, float)) for x in value)):
            errors.append(f"{where}: expected [x, y, z]")
    elif spec == "range":
        if not (isinstance(value, list) and len(value) == 2 and all(isinstance(x, (int, float)) for x in value) and value[0] <= value[1]):
            errors.append(f"{where}: expected [low, high]")
    elif spec == "str":
        if not isinstance(value, str):
            errors.append(f"{where}: expected text")
    elif spec == "strlist":
        if not (isinstance(value, list) and all(isinstance(x, str) for x in value)):
            errors.append(f"{where}: expected a list of words")
    elif spec[0] == "enum":
        if value not in spec[1]:
            errors.append(f"{where}: expected one of {spec[1]}, got {value!r}")
    elif spec[0] == "int":
        if not isinstance(value, int) or isinstance(value, bool) or not spec[1] <= value <= spec[2]:
            errors.append(f"{where}: expected a whole number from {spec[1]} to {spec[2]}")
    elif spec[0] == "num":
        if not isinstance(value, (int, float)) or isinstance(value, bool):
            errors.append(f"{where}: expected a number")
        elif not spec[1] <= value <= spec[2]:
            errors.append(f"{where}: {value} is outside {spec[1]}..{spec[2]}")
        elif len(spec) == 5 and not spec[3] <= value <= spec[4]:
            warnings.append(f"{where}: {value} is unusual (typical {spec[3]}..{spec[4]})")


def validate(preset):
    errors, warnings = [], []
    if not isinstance(preset, dict):
        return ["the file must hold one JSON object"], []
    for key, value in preset.items():
        if key in ROBLOX:
            _, props = ROBLOX[key]
            if not isinstance(value, dict):
                errors.append(f"{key}: expected an object")
                continue
            for prop, v in value.items():
                if prop not in props:
                    errors.append(f"{key}.{prop}: not a supported property (supported: {', '.join(props)})")
                else:
                    check_value(props[prop], v, f"{key}.{prop}", errors, warnings)
        elif key in EXTRA:
            spec = EXTRA[key]
            if isinstance(spec, dict):
                if value is None:
                    continue
                if not isinstance(value, dict):
                    errors.append(f"{key}: expected an object")
                    continue
                for sub, v in value.items():
                    if sub not in spec:
                        errors.append(f"{key}.{sub}: unknown field (known: {', '.join(spec)})")
                    else:
                        check_value(spec[sub], v, f"{key}.{sub}", errors, warnings)
            else:
                check_value(spec, value, key, errors, warnings)
        else:
            errors.append(f"{key}: unknown section")
    for required in ("name", "label", "lighting"):
        if required not in preset:
            errors.append(f"missing {required}")
    import re
    if isinstance(preset.get("name"), str) and not re.fullmatch(NAME_PATTERN, preset["name"]):
        errors.append("name: use lowercase letters, digits and underscores, starting with a letter")
    for block, fields in REQUIRED.items():
        value = preset.get(block)
        if isinstance(value, dict):
            if block == "particles" and value.get("kind") == "none":
                continue
            missing = [f for f in fields if f not in value]
            if missing:
                errors.append(f"{block}: missing {', '.join(missing)}")
    sp = preset.get("sky_paint")
    if isinstance(sp, dict) and sp.get("clouds") not in (None, "none"):
        for f in ("cloud_color", "cloud_shade"):
            if f not in sp:
                errors.append(f"sky_paint: clouds need {f}")
    lighting = preset.get("lighting", {})
    if isinstance(lighting, dict):
        diffuse = lighting.get("EnvironmentDiffuseScale", 0)
        if isinstance(diffuse, (int, float)) and diffuse >= 0.6 and _bright(lighting.get("OutdoorAmbient")) >= 150:
            warnings.append("lighting: high EnvironmentDiffuseScale with a bright OutdoorAmbient usually washes out shade")
        if lighting.get("LightingStyle") == "Soft" and "ShadowSoftness" in lighting:
            warnings.append("lighting.ShadowSoftness: has no effect with LightingStyle Soft (Roblox applies it only to Realistic)")
    return errors, warnings


def _bright(color):
    try:
        return sum(hex_to_rgb(color)) / 3
    except (ValueError, AttributeError, TypeError):
        return 0
