#!/usr/bin/env python3
"""seo_pack.py — YouTube upload pack for one video (skill: upload-launch).

Builds out/<ep>_upload.md with: search-friendly description (keyword in the first line, short summary,
next-episode line, playlist line, 3 hashtags), a tag list that fits YouTube's 500-character limit,
and the upload checklist. Keywords come from real search suggestions (typed into the YouTube search bar
on the phone, or a free keyword tool) — never invented.

  python3 shared/seo_pack.py <ep> --title "…" --keywords "horror story,scary animation,…" \
      [--script episodes/<ep>/script.txt] [--series "Name"] [--part 3] [--next "Part 4 tomorrow"] [--out out]
"""
import argparse, os, re, sys

p = argparse.ArgumentParser()
p.add_argument('ep'); p.add_argument('--title', required=True); p.add_argument('--keywords', required=True)
p.add_argument('--script'); p.add_argument('--series'); p.add_argument('--part', type=int); p.add_argument('--next')
p.add_argument('--out', default=os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'out'))
a = p.parse_args()

kws = [k.strip() for k in a.keywords.split(',') if k.strip()]
if not kws:
    sys.exit('need at least one keyword')
main = kws[0]

summary = ''
if a.script and os.path.exists(a.script):
    text = re.sub(r'\s+', ' ', open(a.script, encoding='utf-8').read()).strip()
    sents = [x for x in re.split(r'(?<![.…])(?<=[.!?])\s+', text.replace('...', '…')) if x]   # "..." / "…" is a pause, not a sentence end
    summary = ''
    for x in sents:   # at least ~120 characters, so the summary never stops after a teaser half-sentence
        summary = (summary + ' ' + x).strip()
        if len(summary) >= 120: break
    if len(summary) > 220:
        summary = summary[:217].rsplit(' ', 1)[0] + '…'

warn = []
if main.lower() not in a.title.lower() and not any(w in a.title.lower() for w in main.lower().split() if len(w) > 3):
    warn.append(f'title does not contain the main keyword "{main}" (or a word of it)')
if len(a.title) > 70:
    warn.append(f'title is {len(a.title)} characters; keep it ≤ 60–70 so it is not cut')

first = f'{a.title} — an animated {main}' if main.lower() not in a.title.lower() else a.title
lines = [first + '.']
if summary:
    lines += ['', summary]
if a.series:
    lines += ['', f'{a.series}' + (f' · Part {a.part}' if a.part else '') + (f' — {a.next}' if a.next else '')]
    lines += [f'▶ Watch the whole series in order: (playlist link)']
lines += ['', 'What would you have done? Tell me in the comments.']
tags_h = ['#' + re.sub(r'[^A-Za-z0-9]', '', k.title()) for k in kws[:3]]
lines += ['', ' '.join(tags_h)]

tags, total = [], 0
for k in kws + ([a.series] if a.series else []):
    add = len(k) + (2 if tags else 0)
    if total + add > 480:
        break
    tags.append(k); total += add

md = [f'# Upload pack — {a.ep}', '', '## Title', a.title, '', '## Description (paste as is)', '```', *lines, '```', '',
      '## Tags (paste into "Tags", %d characters)' % total, '```', ', '.join(tags), '```', '',
      '## Settings checklist (YouTube Studio)',
      '- [ ] Thumbnail uploaded (series template, packaging-lab)',
      '- [ ] Playlist: the series playlist (create it with episode 1, same title + description)',
      '- [ ] Audience: "Made for kids" answered truthfully (see SKILL.md)',
      '- [ ] Show more → Category: Entertainment (Film & Animation also fine)',
      '- [ ] Language: English (video language + title/description language)',
      '- [ ] Altered or synthetic content: answer truthfully (animated/AI voice)',
      '- [ ] Upload as Unlisted, wait until HD processing is finished, then Public (or schedule)',
      '- [ ] After publishing: pinned comment = the end question; reply to the first comments',
      '- [ ] Add to performance-loop log after 48 h']
if warn:
    md += ['', '## Warnings'] + [f'- {w}' for w in warn]
os.makedirs(a.out, exist_ok=True)
fn = os.path.join(a.out, f'{a.ep}_upload.md')
open(fn, 'w', encoding='utf-8').write('\n'.join(md) + '\n')
print(fn)
for w in warn:
    print('WARN', w)
