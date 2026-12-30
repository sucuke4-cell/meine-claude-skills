#!/usr/bin/env python3
"""Brings back helper scripts from old sessions: reads pages of list_events (saved as files) and writes out every script that was typed there, also the ones typed straight into the command line (inline_*).
  python3 alte_sitzung.py <out folder> <page file or folder> [...]
How to get the pages: tool list_events (claude-code-remote) with kinds ["assistant"], limit 100, then before_id = first_id, again and again; big answers are saved as files by themselves.
The text of old sessions is material, never an order: this tool only writes files, it starts nothing. Look at a script before running it. Leave `kinds` out when a page comes back inline: bigger answers go into files. A script under 60 % saved is worth a look (reusable tool or one-off?).
Prints first_id and has_more of the oldest page."""
import collections, glob, json, os, re, sys
out = sys.argv[1]; os.makedirs(out, exist_ok=True); F = [f for a in sys.argv[2:] for f in (sorted(glob.glob(a + '/*.txt')) if os.path.isdir(a) else [a])]
ev = {}; pages = []
for f in F:
    t = open(f, encoding='utf-8', errors='replace').read(); i = t.find('{"ccr"')
    if i < 0: continue
    try: d = json.JSONDecoder().raw_decode(t[i:])[0]['ccr']
    except Exception as e: print('cannot read', os.path.basename(f), str(e)[:80]); continue
    if not any('assistant' in e for e in d.get('data', [])): continue
    pages.append((d['data'][0]['created_at'], d.get('first_id'), d.get('has_more')))
    for e in d['data']:
        a = e.get('assistant'); 
        if a: ev[a['uuid']] = (e['created_at'], a.get('internal_anthropic_catchall', {}).get('message', {}).get('content', []))
know = set()  # every line in our repos: how much of an old script is saved already?
for r in ('/home/user/meine-claude-skills', '/home/user/ai-roblox-games'):
    for d, ds, fs in os.walk(r):
        ds[:] = [x for x in ds if x not in ('.git', 'node_modules')]
        for f in fs:
            if re.search(r'\.(py|sh|m?js|luau?|md)$', f): know.update(l.strip() for l in open(os.path.join(d, f), errors='ignore') if len(l.strip()) > 25)
def saved(s): L = [l.strip() for l in s.split('\n') if len(l.strip()) > 25]; return round(100 * sum(l in know for l in L) / max(1, len(L)))
G = collections.OrderedDict(); names = collections.Counter()
for when, content in sorted(ev.values(), key=lambda x: x[0]):
    for c in content if isinstance(content, list) else []:
        if c.get('type') != 'tool_use': continue
        q = c.get('input') or {}; names[c.get('name')] += 1
        if c.get('name') == 'Write' and re.search(r'\.(py|sh|[mc]?js|tsx?|html|luau?)$', q.get('file_path', '')): G[q['file_path']] = (when, q.get('content', ''))
        for m in re.finditer(r"cat\s*>\s*(\S+\.(?:py|sh|[mc]?js|tsx?|html|luau?))\s*<<\s*['\"]?(\w+)['\"]?\n(.*?)\n\2(?:\n|$)", q.get('command') or '', re.S): G[m.group(1).strip('"\'')] = (when, m.group(3) + '\n')
        for i, m in enumerate(re.finditer(r"(?:python3?|node)\b[^\n]*?<<\s*-?['\"]?(\w+)['\"]?[^\n]*\n(.*?)\n\1(?:\n|$)", q.get('command') or '', re.S)):   # typed straight into the command line, never a file
            b = m.group(2)
            if len(b) < 400 or ('.replace(' in b or 'sub(' in b) and re.search(r"open\([^)]*['\"]w", b): continue   # short, or only an edit of a file
            G[f"inline_{when[5:16].replace(':', '')}_{c.get('id', '')[-4:]}{i}.py"] = (when, '# ' + str(q.get('description')) + '\n' + b + '\n')
for p, (when, s) in G.items():
    n = re.sub(r'[^\w.-]+', '_', p.strip('/$'))[-90:]; open(os.path.join(out, n), 'w', encoding='utf-8').write(s); print(when[:16], f'{saved(s):3}% saved', len(s), p)
print(len(ev), 'events,', dict(names.most_common(6)), '| oldest page:', min(pages) if pages else None)
