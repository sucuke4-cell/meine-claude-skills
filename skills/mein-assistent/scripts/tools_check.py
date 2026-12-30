#!/usr/bin/env python3
"""Is every tool of a repo still healthy? python3 tools_check.py [repo] [--luau folder with luau-compile] [--all]      about 15 s, runs nothing, only reads
BROKEN = syntax error (python, node, bash, Luau). DEAD PATH = names a scratch folder of an old session or a file of the repo that is gone. MISSING = python module that is not installed here (with the pip name).
Exit 1 if something is BROKEN. --all also shows MISSING of tools that say in their text that they need it."""
import ast, importlib.util, os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
A = sys.argv[1:]; luau = A.pop(A.index('--luau') + 1) if '--luau' in A else None; R = os.path.abspath(([a for a in A if not a.startswith('--')] or ['.'])[0])
BLENDER = {'bpy', 'bmesh', 'mathutils', 'bpy_extras', 'gpu', 'gpu_extras', 'bl_ui'}   # only there inside Blender
SKIP = {'.git', 'node_modules', '__pycache__', 'venv', '.venv', 'dist', 'site-packages'}; PIP = dict(cv2='opencv-python-headless', PIL='pillow', yaml='pyyaml', soundfile='soundfile', skimage='scikit-image', sklearn='scikit-learn', fitz='pymupdf')
F, BY = [], {}
for r, d, fs in os.walk(R):
    d[:] = [x for x in d if x not in SKIP]
    for f in fs: F.append(os.path.join(r, f)); BY.setdefault(f, []).append(F[-1])
def run(c, **k):
    try: p = subprocess.run(c, capture_output=True, text=True, timeout=40, **k); return p.returncode, (p.stderr + p.stdout).strip()
    except FileNotFoundError: return 0, ''
def check(p):
    o, e = [], os.path.splitext(p)[1]
    try: t = open(p, encoding='utf-8-sig').read()
    except UnicodeDecodeError: return p, [('BROKEN', 'not UTF-8')]
    if e == '.py':
        try: tree = ast.parse(t)
        except SyntaxError as x: return p, [('BROKEN', f'line {x.lineno}: {x.msg}')]
        for n in ast.walk(tree):
            for m in ([a.name for a in n.names] if isinstance(n, ast.Import) else [n.module] if isinstance(n, ast.ImportFrom) and n.module and not n.level else []):
                m = m.split('.')[0]
                if m in sys.stdlib_module_names or m in BLENDER or m + '.py' in BY or m in {os.path.basename(os.path.dirname(x)) for x in BY.get('__init__.py', [])}: continue
                if importlib.util.find_spec(m) is None: o.append(('MISSING', f'{PIP.get(m, m)}' + (' (said in the text)' if re.search(r'pip install|venv|[Nn]eeds|inside', t[:900]) else '')))
    elif e in ('.mjs', '.cjs', '.js') and not re.search(r'\.min\.js$', p):
        a = ['node', '--check', p] if e != '.js' else ['node', '--check', '--input-type=module', '-']
        c, m = run(a) if e != '.js' else run(a, input=t)
        if c and e == '.js': c, m = run(['node', '--check', '--input-type=commonjs', '-'], input=t)
        if c: o.append(('BROKEN', next((l for l in m.split('\n') if 'Error' in l), m[:120])))
    elif e == '.sh':
        c, m = run(['bash', '-n', p])
        if c: o.append(('BROKEN', m[-160:]))
        if t.startswith('#!') and not os.access(p, os.X_OK): o.append(('HINT', 'not executable'))
        if '\r' in t: o.append(('BROKEN', 'Windows line ends'))
    elif e in ('.luau', '.lua') and luau:
        c, m = run([luau + '/luau-compile', '--null', p])
        if c and '.template.' not in p and not re.search(r'@@|__[A-Z_]+__|\{\{', t): o.append(('BROKEN', m.split('): ')[-1][:120] + ' ' + ''.join(re.findall(r'\(\d+,\d+\)', m)[:1])))
    for m in sorted(set(re.findall(r'^.*?(/tmp/claude-\d+/[\w./-]+|/home/user/\w*work\b).*$', t, re.M)))[:2]:
        if not re.search(r'(environ|process\.env|:-|argv).{0,60}' + re.escape(m), t): o.append(('DEAD PATH', m))
    for m in sorted(set(re.findall(r'(?:\.\./)+[\w./-]+\.(?:py|mjs|js|sh|json|luau|html)\b', t)))[:20]:
        if os.path.basename(m) not in BY: o.append(('DEAD PATH', m + ' is nowhere in the repo'))
    return p, sorted(set(o))
if __name__ == '__main__':
    P = [p for p in F if os.path.splitext(p)[1] in ('.py', '.mjs', '.cjs', '.js', '.sh') + (('.luau', '.lua') if luau else ())]; n = {}
    with ThreadPoolExecutor(os.cpu_count()) as W:
        for p, o in W.map(check, P):
            for k, m in o:
                if k == 'MISSING' and 'said' in m and '--all' not in A: continue
                n[k] = n.get(k, 0) + 1; print(f'{k:9} {os.path.relpath(p, R)}: {m}')
    print(f'{len(P)} tools looked at:', ', '.join(f'{v} {k}' for k, v in sorted(n.items())) or 'all fine'); sys.exit('BROKEN' in n)
