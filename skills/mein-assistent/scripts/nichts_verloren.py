#!/usr/bin/env python3
"""Nothing gets lost: finds tools that exist only in a work folder, and tools that a skill names but no repo holds.
  python3 nichts_verloren.py [--work <scratch folder>] [--all] <repo> [repo ...]      --all: also read packs of other people (Tools/, fwjelaa/)
  python3 nichts_verloren.py --list <public repo>                                      writes skills/mein-assistent/werkzeuge.md: every own tool with one line
UNSAVED = a script in the work folder whose name and content are in no repo (it is gone tomorrow). NAMED BUT MISSING = a skill or README tells you to run it, but the file is nowhere."""
import hashlib, os, re, sys
a = sys.argv[1:]; work = None; every = '--all' in a; a = [x for x in a if x != '--all']
EXAMPLES = {'job.py': 'name in an example', 'fetch.sh': 'lies in the lemo-opuscar repo, cloned one line above'}
if '--work' in a: i = a.index('--work'); work = a[i + 1]; del a[i:i + 2]
CODE = ('.py', '.sh', '.js', '.mjs', '.luau', '.lua'); SKIP = {'.git', 'node_modules', '__pycache__', 'site-packages', '.venv', 'venv'}
def files(root, ext):
    for d, ds, fs in os.walk(root):
        ds[:] = [x for x in ds if x not in SKIP]
        for f in fs:
            if f.endswith(ext): yield os.path.join(d, f)
def line(p): # first sentence a tool says about itself
    for l in open(p, encoding='utf-8', errors='ignore').read().split('\n')[:12]:
        l = re.sub(r'^\s*(#!.*|#\s?|//\s?|/\*+|--+(!\w+)?|[rf]?"""|\'\'\')', '', l).strip(' *"-')
        if len(l) > 12 and not l.startswith(('import ', 'from ', 'const ', 'set -', 'use strict')): return l.replace('|', '/')[:190]
    return '(says nothing about itself)'
if '--list' in a:
    a.remove('--list'); r = a[0]; out = ['# Every own tool (made by scripts/nichts_verloren.py --list, do not edit)', 'Look here before writing a new helper: it probably exists. New helper = into the repo in the same session, then make this list again.', '']; n = 0
    import glob
    for d in sorted(glob.glob(r + '/roblox/*/tools') + [r + '/video-studio/shared'] + [f'{r}/skills/{s}/{x}' for s in ('mein-assistent', 'detail-lupe', 'real-motion', 'vfx-meister', 'sfx-designer', 'roblox-look', 'building-expert', 'play-like-a-player', 'hud-lupe', 'webseite-online') for x in ('scripts', 'tools') if os.path.isdir(f'{r}/skills/{s}/{x}')]):
        P = lambda p, d: os.path.relpath(p, d).replace(os.sep, '/')   # the same list on Windows and Linux
        L = sorted((p for p in files(d, ('.py', '.sh', '.mjs', '.js')) if not re.search(r'/(scenes|directors|sfx_lib|vendor|lib)/', p.replace(os.sep, '/'))), key=lambda p: P(p, d))
        if L: out += ['## ' + os.path.relpath(d, r).replace(os.sep, '/')] + [f'- `{P(p, d)}`: {line(p)}' for p in L] + ['']; n += len(L)
    open(r + '/skills/mein-assistent/werkzeuge.md', 'w', encoding='utf-8', newline='\n').write('\n'.join(out)); print(n, 'tools listed'); sys.exit()
have, sums = set(), set()
for r in a:
    for p in files(r, CODE): have.add(os.path.basename(p)); sums.add(hashlib.md5(open(p, 'rb').read()).hexdigest())
missing = {}
for r in a:
    for p in files(r, ('.md',)):
        if not every and re.search(r'/(Tools|fwjelaa|advanced-motion-reconstruction)/', p): continue
        txt = open(p, encoding='utf-8', errors='ignore').read()
        for m in re.finditer(r'(?:python3?(?: -I)?|bash|node|sh)\s+((?:[\w$./{}-]+/)?([\w-]+\.(?:py|sh|mjs|js)))\b', txt):
            if m.group(2) not in have and m.group(2) not in EXAMPLES: missing.setdefault(m.group(2), set()).add(os.path.relpath(p, os.path.dirname(os.path.abspath(r))))
for n, w in sorted(missing.items()): print(f'NAMED BUT MISSING {n}  <- ' + ', '.join(sorted(w)[:3]))
un = 0
if work:
    for p in files(work, CODE):
        if os.path.getsize(p) < 200 or os.path.getsize(p) > 200_000 or p.endswith('_scene.js') or hashlib.md5(open(p, 'rb').read()).hexdigest() in sums: continue
        un += 1; print(f'UNSAVED {p}' + ('  (a file of this name is in a repo, but different)' if os.path.basename(p) in have else ''))
print(f'{len(have)} tools in the repos, {len(missing)} named but missing, {un} unsaved')
sys.exit(bool(missing or un))
