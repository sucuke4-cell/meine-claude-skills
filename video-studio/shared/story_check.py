"""Story check BEFORE building the scene (skill: story-doctor).
usage: python3 shared/story_check.py episodes/<ep>        (needs timeline.json from make_vo.py)
Scores the script against what makes a story Short work and compares it with ALL other episodes so stories don't repeat.
Checks: hook (first line ≤ 4 s, a rule/stakes/question, a concrete strange image), length (30–50 s), names (≤ 3), escalation
(at least 3 rising beats), twist words, emotional payoff, last line = a question to the viewer, similarity of hook/ending/question
templates with earlier episodes, repeated first words of sentences. Prints a score /10 + concrete fixes."""
import json, os, re, sys, glob
from difflib import SequenceMatcher
EP = sys.argv[1].rstrip('/'); TL = json.load(open(os.path.join(EP, 'timeline.json')))
lines = sorted(TL['vo'].items(), key=lambda kv: kv[1]['start']); texts = [v['text'] for _, v in lines]; full = ' '.join(texts)
score, notes = 10.0, []
def fix(pts, msg): global score; score -= pts; notes.append(f"[-{pts}] {msg}")
def good(msg): notes.append(f"[ok] {msg}")
hook = lines[0][1]
# 1 hook
if hook['dur'] > 4.2: fix(1.5, f"hook is {hook['dur']:.1f} s — cut it to ≤ 4 s (the swipe decision happens in 1–2 s)")
else: good(f"hook {hook['dur']:.1f} s")
h = hook['text'].lower()
if not re.search(r"in this world|every|never|only|if you|whoever|can't|cannot|but|\?", h): fix(1, "hook has no rule / stakes / twist word (every, never, only, but, whoever…) — make the strange rule explicit")
if len(h.split()) > 18: fix(0.5, f"hook has {len(h.split())} words — keep it ≤ 16")
# 2 length + pace
D = TL['duration']
LONG = '--long' in sys.argv   # a whole multi-beat story in one video (e.g. a series told as one part): 55–150 s is fine
lo, hi = (55, 150) if LONG else (28, 95) if os.path.exists(os.path.join(sys.argv[1], 'STORY.json')) else (28, 55)   # story-architect: up to 90 s with a planned story
if D < lo or D > hi: fix(1, f"duration {D:.0f} s — aim for {'60–120' if LONG else '30–50'} s" + ("" if LONG else " (whole story in one video? run with --long)"))
else: good(f"duration {D:.0f} s")
wpm = len(full.split()) / (D / 60)
_src = open(os.path.join(EP, 'make_vo.py'), encoding='utf-8').read() if os.path.exists(os.path.join(EP, 'make_vo.py')) else ''
_humor = re.search(r"humor:\s*(strong|light|a bit|viel)", _src, re.I)   # storytime-comedy: jokes NEED a 0.8–1.5 s pause after the absurd line
if wpm < (165 if _humor else 190): fix(0.5, f"{wpm:.0f} words/min — tighten pauses or text (target ≥ {170 if _humor else 200}{', humor: pauses after punchlines are fine' if _humor else ''})")
# 3 names
names = set()
for sent in re.split(r"[.!?…]+|\.\.\.", full):
    ws = sent.split()
    for w in ws[1:]:
        w2 = re.sub(r"\W", "", re.sub(r"['’]s\b", "", w))   # "Leo's" is Leo, not a 2nd name "Leos" (meme2)
        if re.fullmatch(r"[A-Z][a-z]{2,}", w2) and w2 not in ('YOU', 'I'): names.add(w2)
names -= {'Moonstone', 'Mushroom', 'Marshmallow', 'Halloween', 'Tuesday', 'Monday', 'Christmas'}
if len(names) > 3: fix(0.5, f"{len(names)} names ({', '.join(sorted(names))}) — viewers track max 2–3")
# 4 escalation: count beats with growth words / numbers / repeated structure
esc = len(re.findall(r"\b(bigger|more|then|again|second|third|every|worse|taller|louder|night \d|day \d|until|finally)\b", full.lower()))
if esc < 3: fix(1, "weak escalation — add 3 rising beats (it gets bigger/worse each time) before the turn")
else: good(f"escalation beats: {esc}")
# 5 twist / turn
if not re.search(r"\b(but|turns out|wasn't|weren't|never|actually|instead|realized|truth|the real|secret)\b", full.lower()): fix(1.5, "no twist/turn word — the best Shorts flip the meaning in the last third")
else: good("has a turn")
# 5b AI-story clichés (skill: story-voice) — they make the narrator sound generic
CLICHE = [r"little did (?:they|he|she|i|we) know", r"unbeknownst", r"in a world where", r"in a land far", r"chill ran down", r"heart (?:pounded|was pounding)", r"testament to", r"tapestry", r"\bdelve", r"\brealm\b", r"everything changed forever", r"would never be the same", r"and (?:she|he|they) learned that"]
hits = [c for c in CLICHE if re.search(c, full.lower())]
if hits: fix(min(1.5, 0.5 * len(hits)), "story clichés: " + ", ".join(re.sub(r"\\b|[\\()?:|]", "", re.sub(r"\(\?:[^)]*\)", "…", h))[:28] for h in hits) + " — say the concrete thing instead (skill story-voice)")
# 6 emotional payoff
if not re.search(r"\b(hug|cried|tears|smiled|laughed|home|safe|loved|love|friend|sorry|together|forgave|thank|afraid|shaking|froze|scream|alone|trust)\b", full.lower()): fix(0.5, "no emotional payoff word — end on a feeling (relief, love, regret, pride — or for horror: fear, distrust)")
# 7 ending question
last = texts[-1].strip()
if not last.endswith('?'): fix(1.5, "last line is not a question to the viewer — end with one (drives comments)")
elif 'YOU' not in last and 'you' not in last.lower(): fix(0.5, "end question does not address YOU — make it personal")
else: good(f"ends with a viewer question: “{last}”")
# 8 sentence starts repeating
starts = [t.split()[0].lower() for t in texts if t.split()]
rep = {w: starts.count(w) for w in set(starts) if starts.count(w) >= 3 and w not in ('the', 'a')}
if rep: fix(0.5, f"sentences keep starting with {rep} — vary the openings")
# 9 similarity with other episodes (templates repeat across a series of 15!)
others = []
for f in glob.glob(os.path.join(os.path.dirname(EP), '*', 'timeline.json')):
    if os.path.dirname(f) == EP or '/_' in f: continue
    try: o = json.load(open(f)); ol = sorted(o['vo'].values(), key=lambda v: v['start']); others.append((os.path.basename(os.path.dirname(f)), ol[0]['text'], ol[-1]['text'], ol[-2]['text'] if len(ol) > 1 else ''))
    except Exception: pass
def sim(a, b): return SequenceMatcher(None, re.sub(r'\W+', ' ', a.lower()), re.sub(r'\W+', ' ', b.lower())).ratio()
qs = sorted(((sim(last, q), n, q) for n, _, q, _ in others), reverse=True)[:1]
if qs and qs[0][0] > 0.6: fix(1, f"ending question is very close to {qs[0][1]} (“{qs[0][2]}”) — find a new angle")
mor = texts[-2] if len(texts) > 1 else ''
ms = sorted(((sim(mor, m), n, m) for n, _, _, m in others), reverse=True)[:1]
if ms and ms[0][0] > 0.6: fix(0.5, f"moral line close to {ms[0][1]} (“{ms[0][2]}”)")
tmpl = sum(1 for _, hk, _, _ in others if hk.lower().startswith('in this world')) if h.startswith('in this world') else 0
if tmpl >= 6: notes.append(f"[tip] {tmpl} other episodes also open with “In this world…” — fine as a series signature, but try a cold-open variant now and then (start mid-action, a sound, a question)")
print(f"STORY CHECK {os.path.basename(EP)}  —  score {max(0, score):.1f}/10")
for n in notes: print('  ' + n)
print('RESULT: ' + ('OK' if score >= 7 else 'REWRITE the flagged parts before building the scene'))
