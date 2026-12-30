#!/usr/bin/env python3
"""Will the app take every skill? python3 skill_check.py [skills folder]   Exit 1 = something to repair.
Checks each SKILL.md: header readable, name = folder, description there and not longer than 1024 characters, no < > in it, no unknown keys, folder under 5 MB, files named in the text exist."""
import os, re, sys, yaml
R = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'); bad, hint = [], []; D = sorted(d for d in os.listdir(R) if os.path.isdir(os.path.join(R, d)))
OK = {'name', 'description', 'license', 'allowed-tools', 'metadata', 'version', 'compatibility', 'argument-hint', 'disable-model-invocation', 'user-invocable', 'model', 'context', 'agent', 'hooks'}
for d in D:
    p = f'{R}/{d}/SKILL.md'
    if not os.path.exists(p): bad.append(f'{d}: no SKILL.md'); continue
    s = open(p, encoding='utf-8').read(); m = re.match(r'---\n(.*?)\n---\n', s, re.S)
    if not m: bad.append(f'{d}: no header'); continue
    try: h = yaml.safe_load(m[1])
    except yaml.YAMLError as e: bad.append(f'{d}: header not readable: {str(e)[:120]}'); continue
    if not isinstance(h, dict): bad.append(f'{d}: header is not a list of keys'); continue
    t = str(h.get('description') or '')
    if h.get('name') != d or not re.fullmatch(r'[a-z0-9-]{1,64}', d): bad.append(f"{d}: name is {h.get('name')!r}")
    if not t: bad.append(f'{d}: no description')
    if len(t) > 1024: bad.append(f'{d}: description has {len(t)} characters')
    if re.search('[<>]', t): bad.append(f'{d}: < or > in the description')
    if set(h) - OK: hint.append(f'{d}: unknown keys {sorted(set(h) - OK)}')
    z = sum(os.path.getsize(os.path.join(r, f)) for r, _, F in os.walk(f'{R}/{d}') for f in F if os.path.isfile(os.path.join(r, f)))
    if z > 5e6: hint.append(f'{d}: {z / 1e6:.1f} MB')
    for f in set(re.findall(r'[`(]((?:scripts|references|tools)/[\w./-]+\.\w+)', s[m.end():])):
        if not os.path.exists(f'{R}/{d}/{f}'): hint.append(f'{d}: names {f}, not in this skill')
print(*['REPAIR ' + b for b in bad] + ['look   ' + b for b in hint], f'{len(D)} skills, {len(bad)} to repair, {len(hint)} to look at', sep='\n'); sys.exit(bool(bad))
