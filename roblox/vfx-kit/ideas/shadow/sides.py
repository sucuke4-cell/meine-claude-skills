"""sides.py <work> <out.jpg> style:level ... : every aura from the front, the side and from BEHIND (the player sees his own figure from behind)"""
from show import *; import show
W, out = sys.argv[1:3]; rows = []
def f(a):
    s, l, y = a; c = {'fire': '#ff7a18', 'frost': '#5cc4ff'}.get(s); show.V = ''; n = f'{W}/m/v_{s}{l}{y}'; one(W, s, l, False, [0], '22,27,40', 8, 8, f'v{y}') if not c else None
    if c: json.dump(dict(name=s, color=c, blocks=[dict(block='rim', style=s, level=l)]), open(n + '.r', 'w')); subprocess.run([sys.executable, H + '/../../tools/vfx_recipe.py', n + '.r', n + '.json', '--tex', n + 'x'], check=True, capture_output=True); src = n
    else: src = f'{W}/m/{s}_{l}_0v{y}'
    d = json.load(open(src + '.json'))
    for v in d['inst'].values():   # a person instead of a grey doll
        q = v['props']
        if v['cls'] == 'Part' and q.get('Transparency', 0) < .5: q['Color3uint8'] = [.86, .66, .52] if q['Name'] == 'Head' else [.11, .12, .16] if 'Leg' in q['Name'] else [.17, .20, .28]; q['size'] = [1.25] * 3 if q['Name'] == 'Head' else q['size']
    json.dump(d, open(src + '.json', 'w')); return shoot(src + '.json', src + 'x', n, [4.3], 460, 500, f'r=7.4&yaw={y}&pitch=6&at=0,4.5,0&studio=1', bg='22,27,40', cyc=1)[0]
Q = [(*a.split(':'), y) for a in sys.argv[3:] for y in (20, 100, 200)]
with ThreadPoolExecutor(4) as X: P = list(X.map(f, Q))
Image.fromarray(np.vstack([np.hstack(P[i:i + 3]) for i in range(0, len(P), 3)])[:, :, ::-1]).save(out, quality=90)
