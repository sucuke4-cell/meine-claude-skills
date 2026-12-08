# Copy tips + how-to steps from script.py into timeline.json WITHOUT re-running the voice (ep.4 lesson, 2026-12-08):
# tts.py stores tips/steps in timeline.json, so moving a tip card or a panel side in script.py did nothing until the next TTS run.
# Usage: python3 shared/sync_meta.py episodes/<ep>   (text lines must be unchanged - it refuses if they differ)
import json, sys, os, importlib.util
ep = sys.argv[1]; spec = importlib.util.spec_from_file_location('s', os.path.join(ep, 'script.py')); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
tl = json.load(open(os.path.join(ep, 'timeline.json'))); rows = {r[0]: r for r in m.S}; ch = 0
for sc in tl['scenes']:
    r = rows[sc['id']]; lines = [l.split('||')[0].rstrip() for l in r[5]]
    if lines != [l['text'] for l in sc['lines']]: sys.exit(f"{sc['id']}: narration text changed -> run tts.py instead")
    sv = r[6] if len(r) > 6 else {}
    tips = [list(t) for t in sv.get('tips', [])]; steps = [list(st) for st in sv.get('steps', []) if len(st) in (4, 5)]
    if tips != sc.get('tips') or steps != sc.get('steps'): ch += 1
    sc['tips'], sc['steps'] = tips, steps
json.dump(tl, open(os.path.join(ep, 'timeline.json'), 'w'), indent=1); print('sync_meta: scenes updated', ch)
