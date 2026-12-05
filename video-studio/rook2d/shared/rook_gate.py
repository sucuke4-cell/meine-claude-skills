#!/usr/bin/env python3
"""rook_gate.py <episode> — skill gate for the 2D 'Rook Survives' pipeline (user feedback 2026-11-30: use the skills, never leave a scene empty or lifeless).
Per scene in scenes.js (SC.<name> = {...}) it checks:
  background  : a painted background (bg('…')) or its own drawn set
  life        : ≥ 2 kinds of movement/life (dust, rain, cat, mouse, walker, flicker, lamps, catEyes, steam/smoke, water, birds…;
                an animated set helper like beachSet(lt) counts as one kind)
  acting      : Rook has an expression (expr:) and the scene uses blinkAt / look: (eyes alive)
  shots       : ≥ 2 camera shots (punch-ins / cuts), not one static frame
  lighting    : lighting(…) (flashlight/darkness mood) or an explicit day scene
Exit 1 lists the scenes that miss something → render.cjs refuses 'full' (override: SKIP_GATE=1)."""
import re, sys, os
ep = sys.argv[1]; s = open(os.path.join(ep, 'scenes.js'), encoding='utf-8').read()
parts = re.split(r'\nSC\.(\w+)\s*=\s*\{', s); names = parts[1::2]; bodies = parts[2::2]
LIFE = r'\b(dust|rain|cat|mouse|walker|lampsDraw|catEyes|steam|smoke|drip|water|birds|flies|leaves|snow|bubbles|flame|fire|sparks|fog|breath|candle|wind)\s*\(|flick|Math\.sin\(lt|\b\w+Set\(lt'
bad = 0
for n, b in zip(names, bodies):
    miss = []
    if not re.search(r"\bbg\(|\bcache\(|floorP\(|tiles\(|\b\w+Set\(", b): miss.append('background (bg / drawn set)')
    kinds = set(m.group(1) or 'motion' for m in re.finditer(LIFE, b))
    if len(kinds) < 2: miss.append(f'life ≥ 2 kinds (found {sorted(kinds) or "none"})')
    if re.search(r'\brook(Side|Back)?\(', b) and not re.search(r'expr\s*:', b): miss.append('acting (expr:)')
    if re.search(r'\brook\(', b) and not re.search(r'blinkAt|look\s*:', b): miss.append('eyes alive (blinkAt / look:)')
    shots = len(re.findall(r'C_\(', b.split('draw(')[0]))
    if shots < 2: miss.append(f'shots ≥ 2 (found {shots})')
    if 'lighting(' not in b and 'day:true' not in b.replace(' ', ''): miss.append('lighting / mood')
    if miss: bad += 1; print(f"  ✗ {n}: " + '; '.join(miss))
print(f"ROOK GATE {ep}: {len(names) - bad}/{len(names)} scenes OK")
print("  RESULT:", "FIX NEEDED" if bad else "OK"); sys.exit(1 if bad else 0)
