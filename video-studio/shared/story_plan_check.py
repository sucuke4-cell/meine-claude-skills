"""Checks episodes/<ep>/STORY.json BEFORE make_vo.py (skill: story-architect, horror-dread).
Usage: python3 shared/story_plan_check.py episodes/<ep>
Beat fields: t, dur, what, link (hook|but|therefore), tension 1-10, voice_s, silent_s, role, question, answered_in, act (1/2/3)
Top level (2026-12-08): retell (≤ 3 sentences), rule_shown (beat index), horror: anticipation. Shorts 45–125 s, target ~90 s.
roles: hook, cost, bond, normal, inciting, escalation, valley, climax, twist, ending
Long format (Rook Survives, 6–18 min): add "format": "long" — beats are scenes; time limits scale with the runtime.
A beat may carry extra roles: "also": ["clock"] (only when the scene really does that job on screen).
Lesson scare1 (2026-12-06): 11 scenes in 56 s, no bond before the loss, no known cost, no silence → "no tension, too much at once"."""
import json, os, sys
if hasattr(sys.stdout, 'reconfigure'): sys.stdout.reconfigure(encoding='utf-8')   # Windows: print the check marks

ep = sys.argv[1]
S = json.load(open(os.path.join(ep, 'STORY.json')))
B = S.get('beats', [])
LONG = S.get('format') == 'long'   # rook04 (2026-12-08): long survival episodes use the same story rules, scaled
bad, warn = [], []
class Roles(list):
    """rook04 (2026-12-08): in a long episode one scene can carry two jobs (cold open = hook + clock,
    SOS scene = reversal + reveal). A beat may list extra roles in "also": [...]; checks see all of them."""
    def __contains__(self, r): return any(r in x for x in self)
    def index(self, r): return next(i for i, x in enumerate(self) if r in x)
    def count(self, r): return sum(1 for x in self if r in x)
RO = lambda b: {b.get('role')} | set(b.get('also', []))
def need(c, msg): (None if c else bad.append(msg))
def soft(c, msg): (None if c else warn.append(msg))

for k in ('premise', 'ending_image', 'bond'): need(str(S.get(k, '')).strip(), f'missing "{k}"')
h = S.get('hero', {}); need(h.get('want') and h.get('wound'), 'hero needs a concrete want AND a wound/flaw')
need(len(S.get('premise', '').split('.')) <= 3, 'premise longer than 2 sentences → probably two ideas')
need(len(B) >= 5, 'fewer than 5 beats')
if B:
    total = B[-1]['t'] + B[-1]['dur']
    E = (lambda sec: total * 0.12) if LONG else (lambda sec: sec)   # 'early' = first ~18 s of a Short / first 12 % of a long episode
    need((300 <= total <= 1100) if LONG else (45 <= total <= 125), f'length {total:.0f} s outside ' + ('300–1100 s (long)' if LONG else '45–125 s'))
    if not LONG: soft(75 <= total <= 105, f'length {total:.0f} s — target is ~90 s (user 2026-12-08: up to 2 min allowed, usually 1:30)')
    need(len(B) / total * 60 <= (3 if LONG else 9.5), f'{len(B)} beats in {total:.0f} s = more than one new event per ~6 s ("too much at once")')
    for i, b in enumerate(B):
        if i and abs(b['t'] - (B[i - 1]['t'] + B[i - 1]['dur'])) > 0.05: bad.append(f'beat {i}: t does not follow the previous beat')
        lim = (15 if LONG else 5.5) if b.get('role') == 'hook' else (15 if LONG else 5)
        soft(b['dur'] >= lim or b.get('role') in ('hook', 'ending'), f'beat {i} "{b["what"][:40]}" only {b["dur"]} s — merge it or give it room')
        soft(b['dur'] <= (110 if LONG else 16), f'beat {i} is {b["dur"]} s long — something must change inside it')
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
    need(voice / total <= (0.85 if LONG else 0.6), f'voice fills {voice / total:.0%} of the runtime (max ' + ('85' if LONG else '60') + ' %) — let pictures and sound work')
    need(sum(1 for s in silent if s >= 1.5) >= 3, 'fewer than 3 held silent moments of ≥ 1.5 s')
    roles = Roles(RO(b) for b in B); idx = lambda r: roles.index(r) if r in roles else None
    c, bo, inc, tw = idx('cost'), idx('bond'), idx('inciting'), idx('twist') if 'twist' in roles else idx('climax')
    st = next((i for i, r in enumerate(roles) if r & {'cost', 'stakes', 'clock', 'game'}), None)
    need(st is not None and B[st]['t'] <= E(20), 'no stakes / cost / clock / game in the first ~18 s — the viewer must know what is at stake')
    (soft if str(S.get('genre')) in ('comedy', "['comedy']") else need)(bo is not None and inc is not None and bo < inc, 'the bond must be on screen BEFORE the inciting event')
    need(tw is not None and B[tw]['t'] >= total * 0.6, 'twist/climax not in the last 40 %')
    soft('valley' in roles, 'no "valley" beat (false calm)')
    P = S.get('plants', [])
    mx = 5 if 'mystery' in str(S.get('genre')) else 3
    need(1 <= len(P) <= mx, f'{len(P)} plants (want 1–{mx})')
    for p in P: need(p['beat'] < p['payoff_beat'], f'plant "{p["what"]}" pays off before it is planted')
    soft(any(p['payoff_beat'] >= len(B) - 3 for p in P), 'the twist does not pay off a plant')
    names = S.get('names', [])
    soft(len(names) <= 3, f'{len(names)} named characters (≤ 3)')

# ---- 2026-12-08 (scare1b, user: "ich musste mehrmals durchgehen, damit ich verstehe, was da abgeht" + "nichts, wo man sich
# Gedanken machen musste, was als Nächstes passiert" + "aufgebaut wie ein Kurzfilm") ----
# 1) CLARITY: "retell" = how a first-time viewer would retell the story in ≤ 3 plain sentences. If you cannot write it, the
#    viewer will not get it. "rule_shown" = beat index where the rule's consequence is SHOWN on screen (not only said).
need(str(S.get('retell', '')).strip() and len([x for x in S.get('retell', '').split('.') if x.strip()]) <= 3,
     '"retell" missing or > 3 sentences — write how a first-time viewer retells the story (clarity test)')
if B and not LONG:
    rs = S.get('rule_shown'); need(isinstance(rs, int) and rs < len(B) and B[rs]['t'] <= 30, '"rule_shown": the rule\'s consequence must be SHOWN on screen by ~30 s (beat index)')
# 2) CURIOSITY: every beat except the last leaves ONE open question ("question"); each is answered later
#    ("answered_in": beat index) — at most one stays open for the ending.
if B:
    Q = [(i, b) for i, b in enumerate(B[:-1])]
    miss = [i for i, b in Q if not str(b.get('question', '')).strip()]
    need(not miss, f'beats {miss} leave no open question ("question") — the viewer must wonder what happens next after every beat')
    qs = {str(b.get('question', '')).strip().lower() for _, b in Q if b.get('question')}
    need(len(qs) >= 3, f'only {len(qs)} different open questions (need ≥ 3 — a new question as old ones get answered)')
    open_q = [i for i, b in Q if b.get('question') and not (isinstance(b.get('answered_in'), int) and b['answered_in'] > i)]
    need(len(open_q) <= 1, f'questions of beats {open_q} are never answered ("answered_in" = later beat index; max 1 stays open for the ending)')
# 3) SHORT FILM: every beat has "act" 1/2/3; act 1 (setup) ≤ 30 % of the runtime, act 3 (climax + end) ≥ 15 %.
if B and not LONG:
    A = [b.get('act') for b in B]; need(set(A) == {1, 2, 3} and A == sorted(A), '"act" 1/2/3 on every beat, in order (short-film structure)')
    if set(A) == {1, 2, 3}:
        a1 = sum(b['dur'] for b in B if b.get('act') == 1) / total; a3 = sum(b['dur'] for b in B if b.get('act') == 3) / total
        need(a1 <= 0.3, f'act 1 (setup) is {a1:.0%} of the runtime (max 30 %)'); need(a3 >= 0.15, f'act 3 is only {a3:.0%} (min 15 %)')

G = S.get('genre', []); G = [G] if isinstance(G, str) else G
need(G and all(g in ('horror', 'comedy', 'heart', 'mystery', 'adventure', 'wonder') for g in G), 'genre missing/unknown (horror, comedy, heart, mystery, adventure, wonder — a list is fine, e.g. ["wonder", "heart"])')
if B:
    roles = Roles(RO(b) for b in B); n = lambda r: roles.count(r)
    late = lambda r: any(r in RO(b) and b['t'] >= total * 0.6 for b in B)
    if 'horror' in G:   # skill horror-dread
        c = idx('cost'); need(c is not None and B[c]['t'] <= E(18), 'horror: the cost of breaking the rule must be known in the first ~15 s (dread, bomb under the table)')
        need('valley' in roles, 'horror: needs a false-calm "valley" before the last scare')
        need(str(S.get('anticipation', '')).strip(), 'horror: write "anticipation" — what the VIEWER knows or fears that the hero does not yet (Hitchcock bomb); this is what makes them think about what happens next')
    if 'comedy' in G:   # skill comedy-story
        need(str(S.get('game', '')).strip(), 'comedy: name the ONE comic game in "game"')
        need(n('heighten') >= 3, f'comedy: {n("heighten")} heighten beats (need ≥ 3, each bigger)')
        soft('rest' in roles, 'comedy: no "rest" beat before the topper')
        need('topper' in roles or 'twist' in roles, 'comedy: needs a "topper" (final reversal)')
    if 'heart' in G:    # skill heart-story
        need(str(S.get('feeling', '')).strip(), 'heart: name the ONE feeling in "feeling"')
        need('low' in roles or 'valley' in roles, 'heart: needs a low point')
        need('choice' in roles, 'heart: the hero must make a CHOICE (role "choice")')
    if 'mystery' in G:  # skill mystery-twist
        need(sum(1 for p in S.get('plants', []) if p.get('clue')) >= 3, 'mystery: needs ≥ 3 clue plants ("clue": true)')
        need(str(S.get('reveal', '')).strip() and late('reveal'), 'mystery: "reveal" text + a role "reveal" beat in the last 40 %')
    if 'adventure' in G:  # skill adventure-stakes
        need(str(S.get('stakes', '')).strip(), 'adventure: write the stakes in "stakes"')
        ck = idx('clock'); need(ck is not None and B[ck]['t'] <= (total * 0.3 if LONG else 20), 'adventure: a ticking clock (role "clock") by 20 s (long: first 30 %)')
        tries = [b for b in B if 'try' in RO(b)]; need(len(tries) >= 2 and any(b.get('fails') for b in tries), 'adventure: ≥ 2 "try" beats, at least one fails')
        need('reversal' in roles, 'adventure: needs a "reversal" before the final push')
    if 'wonder' in G:   # skill wonder-whatif
        need(str(S.get('rule', '')).strip(), 'wonder: write the one rule in "rule"')
        c = idx('cost'); need(c is not None and B[c]['t'] <= E(18), 'wonder: show the price / limit of the rule early (role "cost")')
        soft('wonder' in roles, 'wonder: no held "wonder" beat (the beautiful moment)')

print(f'STORY PLAN {ep}  genre: {"+".join(G) if G else "?"}')
for m in bad: print('  ✗', m)
for m in warn: print('  !', m)
print('RESULT:', 'OK' if not bad else f'{len(bad)} problem(s) — fix the plan before writing make_vo.py')
sys.exit(1 if bad else 0)
