---
name: channel-look
description: "Gives each channel/series one recognisable look so viewers know the user's videos in the feed: a look file video-studio/looks/<name>.json (colour grade, caption colours, thumbnail colours/frame, music mood + key, info-card theme, set rules) that build.sh applies when an episode has look.json {\"use\": \"<name>\"}. Use when starting a new series or channel, for every episode of an existing one, and when the user says the videos all look different or not recognisable."
---

# Channel Look

- One file per look: `video-studio/looks/<name>.json` with `grade` (ffmpeg filter), `captions` (role colours for roleHL), `thumbnail` (colours, font, frame idea), `music` (moods, key), `card` (info_card theme), `rules` (things every episode has, e.g. "a red torii in every location").
- Episode: `episodes/<ep>/look.json` → `{ "use": "japan-yokai" }`, optionally overriding single keys. build.sh reads the grade automatically.
- Same look = same caption colours, same thumbnail template, same title pattern, same narrator, same music key across the series. A new channel or series gets a new look (the user's rule: new characters and new towns per story, but one look per series).
- Looks so far: `japan-yokai` (cool shadows, warm lantern highlights, paper cards, red/teal captions).

Related: `packaging-lab` (thumbnail template), `story-shorts-playbook` (caption roles), `music-library`.

Lesson (kappa1, 2026-11-30): a typo in the grade filter (`colorbalance=…:ms=…`) only failed at the very end, after a 24-minute render. build.sh now tests the grade filter before rendering. When you write a new look, test it once: `ffmpeg -f lavfi -i color=c=gray:s=64x64:d=0.1 -vf "<grade>" -f null -`.
