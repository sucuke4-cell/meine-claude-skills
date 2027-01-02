"""board.py <work>: <work>/schatten.mp4 (today, ink, tendrils; 6 s), schatten_tag.jpg, schatten_stufen.jpg (five levels, both forms, with measured cover) and the phone count"""
import sys; from show import *; import cv2, show, json
W = sys.argv[1]; SK, CO, PA = [.86, .66, .52], [.17, .20, .28], [.11, .12, .16]; name = dict(shadow='HEUTE', shadowA='A  SCHWARZE TINTE', shadowB='B  SCHATTENRANKEN')
def dress(f):   # a person instead of a grey doll
    d = json.load(open(f))
    for v in d['inst'].values():
        p = v['props']
        if v['cls'] == 'Part' and p.get('Transparency', 0) < .5: p['Color3uint8'] = SK if p['Name'] == 'Head' else PA if 'Leg' in p['Name'] else CO; p['size'] = [1.25] * 3 if p['Name'] == 'Head' else p['size']
    json.dump(d, open(f, 'w'))
def pics(st, lv, ph, t, bg, tag, w=620, h=680, view='r=7.4&yaw=-200&pitch=6&at=0,4.5,0&studio=1'):
    one(W, st, lv, ph, [0], bg, 8, 8, tag); n = f'{W}/m/{st}_{lv}_{int(ph)}{tag}'; dress(n + '.json'); return shoot(n + '.json', n + 'x', n + 'q', t, w, h, view, bg=bg, cyc=1)
S = ['shadow', 'shadowA', 'shadowB']; Lv = ['rare', 'epic', 'legendary', 'mythic', 'secret']; N, D = '22,27,40', '150,190,225'
J = [(s, 'legendary', False, [2 + (k * 45 + i) / 30 for i in range(45)], N, f'f{k}') for s in S for k in range(4)] + [(s, 'legendary', False, [4.3], D, 'd') for s in S] + [(s, l, False, [3.1, 4.3, 5.6], N, 'l') for s in S for l in Lv]
with ThreadPoolExecutor(4) as X: R = list(X.map(lambda q: pics(*q), J))
def row(P, T, size=26):
    h, w = P[0].shape[:2]; B = Image.new('RGB', (len(P) * (w + 4) - 4, h + 44), (12, 16, 32)); d = ImageDraw.Draw(B)
    for i, (p, t) in enumerate(zip(P, T)): B.paste(Image.fromarray(p[:, :, ::-1]), (i * (w + 4), 0)); d.text((i * (w + 4) + w // 2, h + 7), t, font=font(size), fill='white' if t != 'HEUTE' else (150, 160, 190), anchor='ma')
    return B
F = {s: sum(R[i * 4:i * 4 + 4], []) for i, s in enumerate(S)}; x, y = row([F[s][0] for s in S], S).size; e = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{x}x{y}', '-r', '30', '-i', '-', '-c:v', 'libx264', '-crf', '18', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', W + '/schatten.mp4'], stdin=subprocess.PIPE)
for i in range(180): e.stdin.write(np.asarray(row([F[s][i] for s in S], [name[s] for s in S])).tobytes())
e.stdin.close(); e.wait(); row([r[0] for r in R[12:15]], [name[s] for s in S]).save(W + '/schatten_tag.jpg', quality=90); row([F[s][69] for s in S], [name[s] for s in S]).save(W + '/schatten_nacht.jpg', quality=90)
E = json.load(open(W + '/m/shadowA_legendary_0l.json')); E['inst'] = {i: v for i, v in E['inst'].items() if v['cls'] != 'ParticleEmitter'}; json.dump(E, open(W + '/m/e.json', 'w')); em = shoot(W + '/m/e.json', W + '/m/shadowA_legendary_0lx', W + '/m/e', [1], 620, 680, 'r=7.4&yaw=-200&pitch=6&at=0,4.5,0&studio=1', bg=N, cyc=1)[0].astype(int)
cov = lambda P: np.mean([(np.abs(p.astype(int) - em).max(2) > 14).mean() for p in P]); wh = lambda P: np.mean([(p.min(2) > 235).mean() for p in P]); L = R[15:]; rows = []
for i, s in enumerate(S):
    c = [cov(L[i * 5 + k]) for k in range(5)]; print(s, 'cover', [f'{v:.0%}' for v in c], 'white', f'{max(wh(L[i * 5 + k]) for k in range(5)):.1%}'); rows += [np.asarray(row([cv2.resize(L[i * 5 + k][1], (400, 440), interpolation=cv2.INTER_AREA) for k in range(5)], [f'{Lv[k].upper()}  {c[k]:.0%}' for k in range(5)], 24))] if i else []
Image.fromarray(np.vstack(rows)).save(W + '/schatten_stufen.jpg', quality=90)
for s in S:
    for ph in (0, 1):
        one(W, s, 'secret', bool(ph), [0], N, 8, 8, 'c'); d = json.load(open(f'{W}/m/{s}_secret_{ph}c.json')); print(s, 'phone' if ph else 'PC', 'particles alive', round(sum(v['props']['Rate'] * sum(v['props']['Lifetime']) / 2 for v in d['inst'].values() if v['cls'] == 'ParticleEmitter')))
