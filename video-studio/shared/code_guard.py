#!/usr/bin/env python3
"""code_guard.py <episode> — catches my own editing mistakes in scene.js before a render (skill: auto-frame / model-check, 2026-11-30).
Lessons (dragon1): an inline // comment inserted by a text replacement swallowed the rest of the line twice
(once the gAt() body, once `scene.add(gerald)` → the dragon was invisible in every frame).
Checks: 1) node --check (syntax)   2) code after a // comment on the same line (`// … ; foo(` or `// … scene.add(`)
3) objects created with const X = …Avatar/…Dragon/…(…) that are never added to the scene (scene.add / .add(X) / add(X…)."""
import os, re, subprocess, sys, tempfile, shutil
ep = sys.argv[1]; p = os.path.join(ep, 'scene.js'); src = open(p, encoding='utf-8').read(); bad = []
tmp = tempfile.mkdtemp(); q = os.path.join(tmp, 'x.mjs'); shutil.copy(p, q)
r = subprocess.run(['node', '--check', q], capture_output=True, text=True)
if r.returncode: bad.append('SYNTAX: ' + (r.stderr.strip().splitlines() or ['?'])[-1])
for i, line in enumerate(src.split('\n'), 1):
    s = re.sub(r"'(?:\\.|[^'\\])*'|\"(?:\\.|[^\"\\])*\"|`(?:\\.|[^`\\])*`", "''", line)   # strip strings (URLs contain //)
    m = re.search(r'(?<![:\\])//(.*)$', s)
    if m and s[:m.start()].strip() and re.search(r';\s*[A-Za-z_$][\w$.]*\s*(\(|=|\.)|\bscene\.add\(|\brimShade\(|\.name\s*=', m.group(1)):
        bad.append(f'line {i}: code after a // comment (will not run): {line.strip()[:110]}')
for m in re.finditer(r'const\s+(\w+)\s*=\s*(\w*(?:Avatar|Dragon|dragon|Kin|Egg|lungDragon|westernDragon|cuteDragon|mk))\(', src):
    name = m.group(1)
    if not re.search(r'(scene\.add\(\s*%s\b|\.add\(\s*%s\b|add\(%s\b|\[\s*[^\]]*\b%s\b[^\]]*\]\.forEach)' % ((name,) * 4), src) and m.group(2) != 'mk':
        bad.append(f'{name} is created ({m.group(2)}) but never added to the scene')
print(f'CODE GUARD {ep}: ' + ('OK' if not bad else f'{len(bad)} problem(s)'))
for b in bad: print('  ✗', b)
sys.exit(1 if bad else 0)
