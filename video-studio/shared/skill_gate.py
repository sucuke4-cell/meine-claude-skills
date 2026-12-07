#!/usr/bin/env python3
"""skill_gate.py <episode> — refuses to render a scene that doesn't use the skills (user feedback 2026-11-30:
"you have all these skills for more life but you don't use them" — kappa1 river had no background, shop1 looked buggy).
Checks scene.js for: background (mood-skies / big-worlds), life (living-worlds, ≥ 3 different kinds), detail (fine-details),
acting (acting_kit), rim light on characters, night sky for night scenes, water kit for water, a furnished interior (interiors)
when there is an interior. Exit 1 = missing skills → build.sh stops before the render. Override only on purpose: SKIP_GATE=1."""
import os, re, sys
ep = sys.argv[1]; src = open(os.path.join(ep, 'scene.js'), encoding='utf-8').read()
has = lambda *pats: any(re.search(p, src) for p in pats)
miss, ok = [], []
def need(cond, skill, what):
    (ok if cond else miss).append(f"{skill}: {what}")
exterior = has(r"ground\(", r"makeWorld\(", r"stream\(", r"ocean\(", r"road")
night = has(r"mood\s*[:=]\s*'night'", r"'night'")
interior = has(r"inside\s*[:=]\s*true", r"inside = true", r"buildRoom\(", r"interior")
if exterior:
    need(has(r"horizonRing\(", r"makeWorld\(", r"skyline", r"treeWall\("), 'mood-skies / big-worlds', 'background: horizon ring / tree wall / town — never an empty plane behind the hero')
    need(len(re.findall(r"\b(treePine|treeRound|bamboo|forest|makeForest|machiya|building|timberHouse|marketStall|treeWall)\(", src)) >= 2, 'big-worlds', 'at least 2 kinds of background set dressing (trees, houses …)')
if night: need(has(r"nightSky\("), 'mood-skies', 'night sky with moon + stars')
life = set(re.findall(r"\b(birds|motes|fireflies|smoke|smokeColumn|windSway|walker|leaves|butterflies|flag|bunting|livingWindows|rainField|cloudField|ripples|splash|stream|chochin|aurora)\(", src))
need(len(life) >= 3, 'living-worlds', f'at least 3 kinds of life (found {len(life)}: {", ".join(sorted(life)) or "none"}) — fireflies, mist, birds, smoke, swaying lanterns, ripples …')
need(has(r"grassTufts\(", r"detail_kit", r"canvasTex\(", r"TEX\.", r"ground\([^)]*'(stone|grass|sand)'"), 'fine-details', 'textured ground / grass tufts / surface detail')
need(has(r"acting_kit", r"lookAt\(", r"flinch\("), 'acting', 'characters look at things and react (lookAt / flinch / listen)')
need(has(r"rimShade\("), 'creature-craft / fine-details', 'rimShade on characters (readable silhouettes)')
if has(r"\b(river|sea|lake|pond|ocean)\b", r"stream\(", r"ocean\("): need(has(r"water_kit", r"ocean\(", r"stream\("), 'living-water', 'moving water (ocean / stream / ripples / splash)')
if interior: need(has(r"buildRoom\(", r"room_kit", r"shopShelves\(", r"cupboard\(", r"bookshelf\(", r"\bbed\(", r"nightLamp\(", r"\bdesk\(", r"\bshelf\("), 'interiors', 'a furnished room (buildRoom or real furniture), not an empty box')   # interior_kit furniture counts too (scare1b)
print(f"SKILL GATE {ep}: {len(ok)} ok, {len(miss)} missing")
for m in miss: print("  ✗", m)
if miss: print("  → add these before rendering (or SKIP_GATE=1 if it is really intended)"); sys.exit(1)
print("  RESULT: OK")
