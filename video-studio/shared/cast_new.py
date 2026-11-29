"""Save a character from an episode into the series bible (skill: character-bible).
usage: python3 shared/cast_new.py <id> '<json>'   e.g. python3 shared/cast_new.py vera '{"name":"Vera","role":"brave girl","look":{...},"voice":{...}}'
       python3 shared/cast_new.py list
Writes video-studio/cast/<id>.json (keeps existing fields, merges new ones, appends the episode list)."""
import json, os, sys
D = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'cast'); os.makedirs(D, exist_ok=True)
if sys.argv[1] == 'list':
    for f in sorted(os.listdir(D)):
        c = json.load(open(os.path.join(D, f))); print(f"{c['id']:12} {c.get('name',''):12} {c.get('role','')}  — episodes: {', '.join(c.get('episodes', []))}")
    sys.exit()
cid, new = sys.argv[1], json.loads(sys.argv[2]); f = os.path.join(D, cid + '.json'); old = json.load(open(f)) if os.path.exists(f) else {'id': cid, 'episodes': []}
eps = sorted(set(old.get('episodes', []) + new.pop('episodes', []))); old.update(new); old['episodes'] = eps; json.dump(old, open(f, 'w'), indent=1); print('saved', f)
