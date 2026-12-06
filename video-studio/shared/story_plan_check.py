"""Checks episodes/<ep>/STORY.json BEFORE make_vo.py (skill: story-architect, horror-dread).
Usage: python3 shared/story_plan_check.py episodes/<ep>
Beat fields: t, dur, what, link (hook|but|therefore), tension 1-10, voice_s, silent_s, role
roles: hook, cost, bond, normal, inciting, escalation, valley, climax, twist, ending
Lesson scare1 (2026-12-06): 11 scenes in 56 s, no bond before the loss, no known cost, no silence → "no tension, too much at once"."""
import json, os, sys

ep = sys.argv[1]
S = json.load(open(os.path.join(ep, 'STORY.json')))
B = S.get('beats', [])
bad, warn = [], []
def need(c, msg): (None if c else bad.append(msg))
def soft(c, msg): (None if c else warn.append(msg))

for k in ('premise', 'ending_image', 'bond'): need(str(S.get(k, '')).strip(), f'missing "{k}"')
h = S.get('hero', {}); need(h.get('want') and h.get('wound'), 'hero needs a concrete want AND a wound/flaw')
need(len(S.get('premise', '').split('.')) <= 3, 'premise longer than 2 sentences → probably two ideas')
need(len(B) >= 5, 'fewer than 5 beats')
if B:
    total = B[-1]['t'] + B[-1]['dur']
    need(45 <= total <= 95, f'length {total:.0f} s outside 45–95 s')
    need(len(B) / total * 60 <= 9.5, f'{len(B)} beats in {total:.0f} s = more than one new event per ~6 s ("too much at once")')
    for i, b in enumerate(B):
        if i and abs(b['t'] - (B[i - 1]['t'] + B[i - 1]['dur'])) > 0.05: bad.append(f'beat {i}: t does not follow the previous beat')
        lim = 5.5 if b.get('role') == 'hook' else 5
        soft(b['dur'] >= lim or b.get('role') in ('hook', 'ending'), f'beat {i} "{b["what"][:40]}" only {b["dur"]} s — merge it or give it room')
        soft(b['dur'] <= 16, f'beat {i} is {b["dur"]} s long — something must change inside it')
    need(B[0].get('link') == 'hook', 'first beat link must be "hook"')
    for i, b in enumerate(B[1:], 1):
        need(b.get('link') in ('but', 'therefore'), f'beat {i} link "{b.get("link")}" — every beat must follow by BUT or THEREFORE, not "and then"')
    T = [b.get('tension', 0) for b in B]
    need(T[0] >= 4, 'hook tension < 4')
    need(max(T[-3:]) >= 8, 'no peak ≥ 8 in the last three beats')
    dips = [i for i in range(2, len(T)) if T[i] < T[i - 1]]
    need(any(i < len(T) - 1 for i in dips), 'tension never dips before the end (no valley / false calm) — monotone curve')
    peaks = [i for i in range(1, len(T) - 1) if T[i] > T[i - 1] and T[i] >= T[i + 1]]
    soft(len(peaks) >= 2, 'fewer than 2 peaks (a middle scare + the final one)')
    voice = sum(b.get('voice_s', 0) for b in B); silent = [b.get('silent_s', 0) for b in B]
    need(voice / total <= 0.6, f'voice fills {voice / total:.0%} of the runtime (max 60 %) — let pictures and sound work')
    need(sum(1 for s in silent if s >= 1.5) >= 3, 'fewer than 3 held silent moments of ≥ 1.5 s')
    roles = [b.get('role') for b in B]; idx = lambda r: roles.index(r) if r in roles else None
    c, bo, inc, tw = idx('cost'), idx('bond'), idx('inciting'), idx('twist') if 'twist' in roles else idx('climax')
    need(c is not None and B[c]['t'] <= 18, 'the cost of breaking the rule is not shown in the first ~15 s (no dread)')
    need(bo is not None and inc is not None and bo < inc, 'the bond must be on screen BEFORE the inciting event')
    need(tw is not None and B[tw]['t'] >= total * 0.6, 'twist/climax not in the last 40 %')
    soft('valley' in roles, 'no "valley" beat (false calm)')
    P = S.get('plants', [])
    need(1 <= len(P) <= 3, f'{len(P)} plants (want 1–3)')
    for p in P: need(p['beat'] < p['payoff_beat'], f'plant "{p["what"]}" pays off before it is planted')
    soft(any(p['payoff_beat'] >= len(B) - 3 for p in P), 'the twist does not pay off a plant')
    names = S.get('names', [])
    soft(len(names) <= 3, f'{len(names)} named characters (≤ 3)')

print(f'STORY PLAN {ep}')
for m in bad: print('  ✗', m)
for m in warn: print('  !', m)
print('RESULT:', 'OK' if not bad else f'{len(bad)} problem(s) — fix the plan before writing make_vo.py')
sys.exit(1 if bad else 0)
