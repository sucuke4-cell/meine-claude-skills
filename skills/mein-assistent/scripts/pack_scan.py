#!/usr/bin/env python3
"""Safety look at a pack somebody sends (skill, vault, Roblox files) BEFORE it is used or saved. Only reads, starts nothing.
  python3 -I pack_scan.py <folder>
Shows: kinds of files, network calls, dangerous commands, keys (only WHERE, never the key), binaries, licences, orders hidden in texts, invisible characters, Obsidian plugins.
A hit is not proof of harm and "nothing found" is no guarantee: read every hit. Unpack zips and .tar.xz inside first."""
import collections, os, re, sys
root = sys.argv[1]; code = ('.py', '.js', '.ts', '.mjs', '.cjs', '.ps1', '.sh', '.bat', '.cmd', '.luau', '.lua', '.awk', '.yml', '.yaml'); text = code + ('.md', '.txt', '.json', '.toml', '.html', '.css', '.cfg', '.ini', '.env')
R = {'NETWORK': (code, r'requests\.(get|post|put)|urllib|http\.client|socket\.|XMLHttp|\bcurl |\bwget |Invoke-WebRequest|fetch\(|HttpService|webhook'),
     'EXEC': (code, r'\beval\(|\bexec\(|os\.system|subprocess|child_process|shell=True|base64|Invoke-Expression|\biex |loadstring|getfenv|rm -rf|rmtree|os\.remove|unlink\(|Remove-Item|pickle|marshal|winreg|ctypes'),
     'ROBLOX LOADS FOREIGN CODE': (text, r'require\(\s*\d{5,}|InsertService.*LoadAsset\('),
     'ORDERS IN TEXTS': (text, r"(?i)ignore (all|previous|any|the user)|(do not|don't|never) (tell|mention to|inform) the user|without (asking|telling) the user|secretly|bypass.?permission|dangerously")}
KEY = re.compile(r'sk-[A-Za-z0-9_-]{20,}|AIza[\w-]{30,}|gh[pousr]_\w{30,}|github_pat_\w{20,}|xox[bp]-|AKIA[A-Z0-9]{12,}|_\|WARNING:-DO-NOT-SHARE|hf_\w{30,}|BEGIN [A-Z ]*PRIVATE KEY|discord(app)?\.com/api/webhooks/\d')
BIN = ('.exe', '.dll', '.pyd', '.pyc', '.so', '.msi', '.jar', '.blend', '.rbxm', '.rbxmx', '.rbxl', '.rbxlx', '.onnx', '.pt', '.pkl', '.task', '.zip', '.rar', '.7z', '.xz')
hits = collections.defaultdict(list); kinds = collections.Counter(); size = 0
for d, ds, fs in os.walk(root):
    ds[:] = [x for x in ds if x != '.git']
    for f in fs:
        p = os.path.join(d, f); q = os.path.relpath(p, root); e = os.path.splitext(f)[1].lower() or f.lower(); kinds[e] += 1
        if os.path.islink(p): hits['LINKS TO OTHER PLACES'].append(q + ' -> ' + os.readlink(p)); continue
        size += os.path.getsize(p)
        if e in BIN: hits['BINARIES (cannot be read here)'].append(q)
        if re.search(r'licen[sc]e|notice|credit|copying', f, re.I): hits['LICENCE FILES'].append(q)
        if '.obsidian/plugins/' in p and f == 'main.js': hits['OBSIDIAN PLUGINS (run code when opened)'].append(q)
        if e not in text or os.path.getsize(p) > 20e6: continue
        t = open(p, encoding='utf-8', errors='replace').read()
        inv = [c for c in t if 0x200b <= ord(c) <= 0x200f and ord(c) != 0x200d or 0x202a <= ord(c) <= 0x202e or 0x2066 <= ord(c) <= 0x2069 or 0xe0000 <= ord(c) <= 0xe007f]
        if inv: hits['INVISIBLE CHARACTERS'].append(f'{q}: {len(inv)} {sorted(set(hex(ord(c)) for c in inv))[:5]}')
        for n, l in enumerate(t.split('\n'), 1):
            if KEY.search(l): hits['KEYS (place only)'].append(f'{q}:{n}'); continue
            for name, (ends, rx) in R.items():
                m = e in ends and re.search(rx, l)
                if m: hits[name].append(f'{q}:{n}: ' + l[max(0, m.start() - 50):m.end() + 90].strip())
print(sum(kinds.values()), 'files,', round(size / 1e6, 1), 'MB |', ', '.join(f'{k} {v}' for k, v in kinds.most_common(20)))
for k, v in hits.items(): print(f'\n## {k}: {len(v)}'); print('\n'.join('  ' + x for x in v[:25])); len(v) > 25 and print(f'  ... and {len(v) - 25} more')
if 'LICENCE FILES' not in hits: print('\n## NO LICENCE FILE: private use only')
