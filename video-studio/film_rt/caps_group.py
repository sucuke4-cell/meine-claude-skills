"""caps_group.py <episode>: word captions -> short groups (max 3 words / 16 letters, new group after . ! ? ,), sharp text is drawn by film_kit.finisher"""
import json, sys
p = sys.argv[1] + '/timeline.json'; T = json.load(open(p)); out = []; line = lambda c: next((k for k, v in T['vo'].items() if v['spk'] == c['spk'] and v['start'] - .1 <= c['start'] <= v['start'] + v['dur'] + .1), None)
# a heard time that is far from the estimate (short lines) is a hearing mistake: then spread the words by length
for key, v in T['vo'].items():
    C = [c for c in T['captions'] if line(c) == key]; tot = sum(len(c['text']) + 2 for c in C) or 1; e = v['start']; est = []
    for c in C: est.append(e); e += v['dur'] * (len(c['text']) + 2) / tot
    if key not in ('call', 'live') and any(abs(c['start'] - x) > .30 for c, x in zip(C, est)): print('estimated', key); [c.update(start=x) for c, x in zip(C, est)]
    for a, b in zip(C, C[1:]): a['end'] = b['start']
    if C: C[-1]['end'] = v['start'] + v['dur']
for c in T['captions']:
    k = line(c)
    if out and out[-1]['k'] == k and out[-1]['n'] < 3 and len(out[-1]['text'] + c['text']) < 16 and out[-1]['text'][-1] not in '.!?,': o = out[-1]; o['text'] += ' ' + c['text']; o['end'] = c['end']; o['n'] += 1
    else: out.append(dict(text=c['text'], start=c['start'], end=c['end'], spk=c['spk'], k=k, n=1))
for a, b in zip(out, out[1:]): a['end'] = b['start'] if a['k'] == b['k'] else max(a['end'], T['vo'][a['k']]['start'] + T['vo'][a['k']]['dur'] + .15)
v = T['vo'][out[-1]['k']]; out[-1]['end'] = v['start'] + v['dur'] + .3; T['captions'] = [{k: o[k] for k in ('text', 'start', 'end', 'spk')} for o in out]; json.dump(T, open(p, 'w'), indent=1); print([(o['text'], round(o['start'], 2)) for o in out])
