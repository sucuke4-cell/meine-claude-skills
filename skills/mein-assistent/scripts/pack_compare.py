#!/usr/bin/env python3
"""What in a new pack do we not have yet? Compares by CONTENT with everything in our repos, so renamed and moved files count as "have".
  python3 -I pack_compare.py <new pack> [<our folder> ...]      (default: both repos under /home/user)
"changed" = same file name, other content: shows how many lines are only in the new one. Use it before saving a pack, and when a pack comes in a newer version."""
import collections, hashlib, os, re, sys
new = sys.argv[1]; ours = sys.argv[2:] or ['/home/user/meine-claude-skills', '/home/user/ai-roblox-games']
def files(r):
    for d, ds, fs in os.walk(r):
        ds[:] = [x for x in ds if x not in ('.git', 'node_modules')]
        for f in fs:
            p = os.path.join(d, f)
            if os.path.isfile(p) and not (os.path.abspath(p) + '/').startswith(skip): yield p
def h(p): return hashlib.sha1(open(p, 'rb').read().replace(b'\r\n', b'\n')).digest()
skip = '\0'; sizes = set()
for p in files(new): b = open(p, 'rb').read(); sizes |= {len(b), len(b.replace(b'\r\n', b'\n'))}
skip = os.path.abspath(new) + '/'; have = {}; names = collections.defaultdict(list)
for r in ours:
    for p in files(r):
        if os.path.getsize(p) in sizes: have.setdefault(h(p), p)  # only files of a fitting size are read
        names[os.path.basename(p).lower()].append(p)
skip = '\0'; same = 0; changed = []; fresh = []
def lines(p): return set(l.strip() for l in open(p, encoding='utf-8', errors='replace') if len(l.strip()) > 12)
for p in files(new):
    q = os.path.relpath(p, new); same_name = names.get(os.path.basename(p).lower(), [])
    if h(p) in have: same += 1
    elif same_name and re.search(r'\.(md|txt|py|js|mjs|ts|sh|ps1|luau?|json|ya?ml)$', p):
        L = lines(p); best = min(same_name[:60], key=lambda o: len(L - lines(o))); n = len(L - lines(best)); (changed if n < .7 * len(L) else fresh).append((n, q, best))
    else: fresh.append((0, q, ''))
print(f'{same} files we have already, {len(changed)} changed, {len(fresh)} new')
print('\n## changed (lines only in the new one)'); [print(f'  {n:5} {q}  <-  {o}') for n, q, o in sorted(changed, reverse=True)[:60]]
print('\n## new, by folder'); [print(f'  {n:5} {d}') for d, n in collections.Counter('/'.join(q.split('/')[:3]) for _, q, _ in fresh).most_common(60)]
