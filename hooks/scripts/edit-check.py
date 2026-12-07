#!/usr/bin/env python3
"""PostToolUse hook (Edit / Write / MultiEdit / Bash): checks code right after it was changed (insights 2026-12-01).
Why: twice an edit put code BEHIND a `// comment` on the same line (story_kit: initHUD() never ran; meme3: a path and a whole
crowd never ran) — found only later. Now every change is checked at once:
  .js / .mjs → node --check (syntax) + "code after a // comment" scan     .py → py_compile     .sh → bash -n
Edit/Write: the edited file. Bash: only when the command looks like it edits files (sed -i, python writing a file, cat >, tee …),
then every uncommitted .js/.py/.sh file in that git repo (max 40). Silent when everything is fine; on a problem it exits 2 so Claude
sees the message and fixes it before going on.
SKILL.md (2026-12-07): the description may not contain <tags> like <ep> — claude.ai's marketplace sync warns and strips them."""
import json, os, re, shutil, subprocess, sys, tempfile
try: ev = json.load(sys.stdin)
except Exception: sys.exit(0)
tool, inp = ev.get('tool_name', ''), ev.get('tool_input', {}) or {}
cwd = ev.get('cwd') or os.getcwd()
CODE = ('.js', '.mjs', '.py', '.sh', 'SKILL.md')
files = []
if tool in ('Edit', 'Write', 'MultiEdit'):
    f = inp.get('file_path', '')
    if f.endswith(CODE): files = [f]
elif tool == 'Bash':
    cmd = inp.get('command', '')
    if re.search(r"sed\s+-i|open\([^)]*['\"]w['\"]|\.write\(|cat\s*>|tee\s|>\s*\S+\.(js|mjs|py|sh)\b", cmd):
        d = inp.get('cwd') or cwd
        m = re.match(r'\s*cd\s+([^\s&;]+)', cmd)
        if m and os.path.isdir(os.path.expanduser(m.group(1))): d = os.path.expanduser(m.group(1))
        top = subprocess.run(['git', '-C', d, 'rev-parse', '--show-toplevel'], capture_output=True, text=True).stdout.strip()
        if top:
            out = subprocess.run(['git', '-C', top, 'status', '--porcelain'], capture_output=True, text=True).stdout
            files = [os.path.join(top, l[3:].strip().split(' -> ')[-1]) for l in out.splitlines() if l[3:].strip().endswith(CODE)][:40]
problems = []
STR = re.compile(r"'(?:\\.|[^'\\])*'|\"(?:\\.|[^\"\\])*\"|`(?:\\.|[^`\\])*`")
for f in files:
    if not os.path.isfile(f): continue
    if f.endswith(('.js', '.mjs')):
        tmp = tempfile.mkdtemp(); q = os.path.join(tmp, 'x.mjs'); shutil.copy(f, q)
        r = subprocess.run(['node', '--check', q], capture_output=True, text=True); shutil.rmtree(tmp, ignore_errors=True)
        if r.returncode:
            msg = [l for l in r.stderr.strip().splitlines() if l.strip()]
            if not any('Cannot use import' in l for l in msg): problems.append(f'{f}: SYNTAX ' + ' | '.join(msg[-3:])[:300])
        for i, line in enumerate(open(f, encoding='utf-8', errors='ignore').read().split('\n'), 1):
            s = STR.sub("''", line); m = re.search(r'(?<![:\\])//(.*)$', s)
            if m and s[:m.start()].strip() and re.search(r';\s*[A-Za-z_$][\w$.]*\s*(\(|=)|\b(scene\.add|initHUD|rimShade|put|act)\(', m.group(1)):
                problems.append(f'{f}:{i}: code after a // comment will NOT run → {line.strip()[:120]}')
    elif f.endswith('.py'):
        r = subprocess.run([sys.executable, '-m', 'py_compile', f], capture_output=True, text=True)
        if r.returncode: problems.append(f'{f}: PYTHON ' + r.stderr.strip().splitlines()[-1][:300])
    elif f.endswith('SKILL.md'):
        m = re.match(r'---\n(.*?)\n---', open(f, encoding='utf-8', errors='ignore').read(), re.S)
        d = re.search(r'^description:(.*?)(?=^\w[\w-]*:|\Z)', m.group(1), re.S | re.M) if m else None
        if d and re.search(r'<[A-Za-z/!][^>]*>', d.group(1)): problems.append(f'{f}: SKILL description contains an XML-like tag {re.search(r"<[A-Za-z/!][^>]*>", d.group(1)).group(0)} — claude.ai sync warns ("cannot contain XML tags"); write it without angle brackets (e.g. EP instead of <ep>)')
    elif f.endswith('.sh'):
        r = subprocess.run(['bash', '-n', f], capture_output=True, text=True)
        if r.returncode: problems.append(f'{f}: BASH ' + r.stderr.strip()[:300])
if problems:
    print('EDIT CHECK found problems in code you just changed — fix them before continuing:\n  ' + '\n  '.join(problems[:12]), file=sys.stderr)
    sys.exit(2)
sys.exit(0)
