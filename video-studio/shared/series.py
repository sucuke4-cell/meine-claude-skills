#!/usr/bin/env python3
"""series.py — plan and keep a multi-episode story series consistent (skill: series-engine).

One premise -> many episodes. A series lives in video-studio/series/<slug>/:
  bible.md    the fixed rules (hero, place with hard numbers, the rule/threat, tone, episode shape)
  state.json  what has happened: per-episode summary, cliffhanger, facts, open/closed threads, counter

Commands
  new    <slug> --title T --premise P [--episodes 20] [--counter "Day"] [--hero H] [--place P]
  prompt <slug> <n>          print the brief for writing episode n (bible + recap + open threads + rules)
  log    <slug> <n> --summary S --cliff C [--facts "a;b"] [--opened "x;y"] [--closed "x"] [--counter 7]
  status <slug>
"""
import argparse, json, os, sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'series')

BIBLE = """# {title}

## Premise (one sentence, the hook of every episode)
{premise}

## Hero (fixed look = character-bible / cast json)
{hero}

## Place (hard numbers make it real: levels, rooms, distances, counts)
{place}

## The rule / threat (what can never change)
-

## Counter shown in every episode
{counter} 1 … {episodes}

## Episode shape (60–90 s Short or 8–12 min long-form)
1. Cold open: counter + where we are + the danger in ONE line ("Day 7. Level B3. The lights are off.")
2. Second-person narration for immersion ("You are the night guard. Your radio is dead.") or a fixed narrator voice
3. One new problem -> one clever action -> one cost
4. A map/diagram card when the place changes (info_card.js)
5. Cliffhanger in the last 3 s + "Part {{n+1}}" promise

## Tone and limits
- Tense but readable (bright_check), no gore, no real brands or places
- Every episode must work alone in 2 sentences of recap
"""


def path(slug, *p):
    return os.path.join(ROOT, slug, *p)


def load(slug):
    with open(path(slug, 'state.json')) as f:
        return json.load(f)


def save(slug, s):
    with open(path(slug, 'state.json'), 'w') as f:
        json.dump(s, f, indent=2, ensure_ascii=False)


def split(v):
    return [x.strip() for x in (v or '').split(';') if x.strip()]


def cmd_new(a):
    d = path(a.slug)
    if os.path.exists(d):
        sys.exit(f'series {a.slug} already exists')
    os.makedirs(d)
    with open(path(a.slug, 'bible.md'), 'w') as f:
        f.write(BIBLE.format(title=a.title, premise=a.premise, hero=a.hero or '- ', place=a.place or '- ',
                             counter=a.counter, episodes=a.episodes))
    save(a.slug, {'title': a.title, 'episodes_planned': a.episodes, 'counter_name': a.counter,
                  'episodes': {}, 'facts': [], 'open': [], 'closed': []})
    print(f'created {d} — fill bible.md (rule/threat, place numbers) before episode 1')


def cmd_prompt(a):
    s = load(a.slug)
    bible = open(path(a.slug, 'bible.md')).read()
    n = a.n
    prev = [(int(k), v) for k, v in s['episodes'].items() if int(k) < n]
    prev.sort()
    out = [f'# Brief: {s["title"]} — episode {n} of {s["episodes_planned"]}', '', bible, '', '## Story so far']
    if not prev:
        out.append('- (first episode: introduce hero, place and rule in the first 5 seconds)')
    for k, v in prev[-6:]:
        out.append(f'- Ep {k} ({s["counter_name"]} {v.get("counter", "?")}): {v["summary"]} | cliff: {v["cliff"]}')
    if prev:
        last = prev[-1][1]
        out += ['', f'## Episode {n} MUST open by answering this cliffhanger', f'- {last["cliff"]}']
    out += ['', '## Facts that must stay true'] + ([f'- {x}' for x in s['facts']] or ['- (none yet)'])
    out += ['', '## Open threads (pay one off, keep one open)'] + ([f'- {x}' for x in s['open']] or ['- (none)'])
    out += ['', '## Already resolved (do not reopen)'] + ([f'- {x}' for x in s['closed']] or ['- (none)'])
    left = s['episodes_planned'] - n
    out += ['', '## Rules for this episode',
            '- Same hero look, same narrator voice, same counter style',
            '- New location detail or new object every episode (no repeated set-piece)',
            f'- {"FINALE: resolve the main rule/threat, close most threads" if left <= 0 else ("Build towards the finale" if left <= 2 else "End on a NEW cliffhanger")}',
            '- After writing: run story_check.py, then `series.py log` with summary/cliff/facts']
    print('\n'.join(out))


def cmd_log(a):
    s = load(a.slug)
    s['episodes'][str(a.n)] = {'summary': a.summary, 'cliff': a.cliff, 'counter': a.counter}
    for x in split(a.facts):
        if x not in s['facts']:
            s['facts'].append(x)
    for x in split(a.opened):
        if x not in s['open']:
            s['open'].append(x)
    for x in split(a.closed):
        if x in s['open']:
            s['open'].remove(x)
        if x not in s['closed']:
            s['closed'].append(x)
    save(a.slug, s)
    print(f'logged episode {a.n}; open threads: {len(s["open"])}')


def cmd_status(a):
    s = load(a.slug)
    done = sorted(int(k) for k in s['episodes'])
    print(f'{s["title"]}: {len(done)}/{s["episodes_planned"]} episodes ({", ".join(map(str, done)) or "none"})')
    print('open threads:', '; '.join(s['open']) or 'none')


p = argparse.ArgumentParser()
sp = p.add_subparsers(dest='cmd', required=True)
x = sp.add_parser('new'); x.add_argument('slug'); x.add_argument('--title', required=True); x.add_argument('--premise', required=True)
x.add_argument('--episodes', type=int, default=20); x.add_argument('--counter', default='Day'); x.add_argument('--hero'); x.add_argument('--place')
x = sp.add_parser('prompt'); x.add_argument('slug'); x.add_argument('n', type=int)
x = sp.add_parser('log'); x.add_argument('slug'); x.add_argument('n', type=int); x.add_argument('--summary', required=True)
x.add_argument('--cliff', required=True); x.add_argument('--facts'); x.add_argument('--opened'); x.add_argument('--closed'); x.add_argument('--counter')
x = sp.add_parser('status'); x.add_argument('slug')
a = p.parse_args()
{'new': cmd_new, 'prompt': cmd_prompt, 'log': cmd_log, 'status': cmd_status}[a.cmd](a)
