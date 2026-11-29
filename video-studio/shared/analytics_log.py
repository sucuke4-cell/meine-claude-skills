"""Learn from the REAL numbers (skill: performance-loop).
The user sends screenshots of TikTok / YouTube Studio; Claude reads the numbers off them and logs them here.
  python3 shared/analytics_log.py add <ep> <platform> views=12000 avg=18.5 full=31 r3=72 likes=900 comments=45 shares=30 saves=20 swipe=38 hours=48
      avg = average watch time (s) · full = % watched to the end · r3 = % still watching at 3 s (YouTube "stayed to watch" / TikTok 3-s retention)
      swipe = % swiped away (YouTube Shorts "viewed vs swiped away") · hours = how many hours after upload the numbers were read
  python3 shared/analytics_log.py drop <ep> <platform> <second> <pct>    a visible drop in the retention graph (second where many leave)
  python3 shared/analytics_log.py report                                  ranking + what the winners have in common + concrete rules
Data: video-studio/analytics/log.json (no personal data — only per-video numbers)."""
import json, os, sys, re, glob
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); F = os.path.join(ROOT, 'analytics', 'log.json'); os.makedirs(os.path.dirname(F), exist_ok=True)
log = json.load(open(F)) if os.path.exists(F) else {}
def save(): json.dump(log, open(F, 'w'), indent=1)
def feats(ep):  # features of the episode itself, read from its timeline/script
    tl = os.path.join(ROOT, 'episodes', ep, 'timeline.json')
    if not os.path.exists(tl): return {}
    T = json.load(open(tl)); L = sorted(T['vo'].values(), key=lambda v: v['start']); words = sum(len(v['text'].split()) for v in L)
    return {'dur': round(T['duration'], 1), 'hook_s': round(L[0]['dur'], 1), 'hook': L[0]['text'], 'wpm': round(words / (T['duration'] / 60)), 'question': L[-1]['text'], 'lines': len(L),
            'cold_open': not L[0]['text'].lower().startswith('in this world')}
cmd = sys.argv[1] if len(sys.argv) > 1 else 'report'
if cmd == 'add':
    ep, pf = sys.argv[2], sys.argv[3]; kv = dict(a.split('=') for a in sys.argv[4:]); rec = {k: float(v) for k, v in kv.items()}
    log.setdefault(ep, {'features': feats(ep), 'platforms': {}})['platforms'].setdefault(pf, {}).update(rec); log[ep]['features'] = feats(ep) or log[ep]['features']; save(); print('logged', ep, pf, rec)
elif cmd == 'drop':
    ep, pf, sec, pct = sys.argv[2:6]; log.setdefault(ep, {'features': feats(ep), 'platforms': {}})['platforms'].setdefault(pf, {}).setdefault('drops', []).append([float(sec), float(pct)])
    # what was on screen / said at that second?
    tl = os.path.join(ROOT, 'episodes', ep, 'timeline.json'); said = ''
    if os.path.exists(tl):
        T = json.load(open(tl)); s = float(sec); cap = [c['text'] for c in T['captions'] if c['start'] <= s + 0.5 and c['end'] >= s - 0.5]; said = ' '.join(cap)
    save(); print(f'drop at {sec}s ({pct}%) — words around it: “{said}” → check that shot: slow? unclear? no motion? (fix the pattern in the next episodes)')
else:
    rows = []
    for ep, d in log.items():
        for pf, p in d['platforms'].items():
            if 'views' not in p: continue
            # quality score: retention matters more than raw views (views depend on luck/time)
            q = p.get('full', 0) * 1.0 + p.get('r3', 0) * 0.5 + (p.get('avg', 0) / max(1, d['features'].get('dur', 40))) * 100 * 0.8 + (p.get('shares', 0) + p.get('comments', 0)) / max(1, p['views']) * 1000
            rows.append((q, ep, pf, p, d['features']))
    if not rows: print('no numbers yet — send screenshots of TikTok/YouTube Studio (views, average watch time, % watched to the end, 3-s retention, likes, comments, shares)'); sys.exit()
    rows.sort(reverse=True); print(f'{"score":>6} {"episode":12} {"pf":4} {"views":>8} {"avg s":>6} {"full%":>6} {"3s%":>5}  hook')
    for q, ep, pf, p, f in rows: print(f'{q:6.1f} {ep:12} {pf:4} {p["views"]:8.0f} {p.get("avg", 0):6.1f} {p.get("full", 0):6.1f} {p.get("r3", 0):5.0f}  {f.get("hook", "")[:60]}')
    n = len(rows); top, bot = rows[:max(1, n // 3)], rows[-max(1, n // 3):]
    if n >= 4:
        avg = lambda L, k: sum(r[4].get(k, 0) for r in L) / len(L)
        print('\nWHAT THE TOP THIRD HAS IN COMMON (vs bottom third):')
        for k, lab in [('hook_s', 'hook length (s)'), ('dur', 'duration (s)'), ('wpm', 'words/min')]: print(f'  {lab:18} top {avg(top, k):6.1f}   bottom {avg(bot, k):6.1f}')
        co = lambda L: sum(1 for r in L if r[4].get('cold_open')) / len(L) * 100; print(f'  {"cold open %":18} top {co(top):6.0f}   bottom {co(bot):6.0f}')
        drops = [(ep, d) for ep, dd in log.items() for pf, p in dd['platforms'].items() for d in p.get('drops', [])]
        if drops: print('  retention drops logged at seconds:', ', '.join(f'{ep}@{d[0]:.0f}s' for ep, d in drops))
        print('\nUpdate the rules in skills/performance-loop/SKILL.md ("Learned so far") when a difference holds for ≥ 3 videos.')
    else: print(f'\n{n} data point(s) — patterns need ≥ 4 videos with numbers.')
