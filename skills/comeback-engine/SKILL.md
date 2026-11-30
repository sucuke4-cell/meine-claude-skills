---
name: comeback-engine
description: "Turns one-time viewers into returning viewers, followers and sharers for the user's story channel (YouTube 2026-11-29: 99.6 % new viewers, 0.4 % returning; TikTok: 2 shares on 8.4K views): one recognisable series identity (name in the title + cover template + colour; no badge in the video), an end card with a teaser for the next video and a FOLLOW button (comeback_kit.js), share and comment triggers, pinned comments, playlists and a posting rhythm. Use for every video's ending, cover, description and posting plan, and whenever returning viewers, followers or shares are low."
---

# Comeback engine — why should they come back?

## 1. One recognisable series
- Series name in every title: **"In This Town, …"** (best format of the channel). Number every episode.
- **NO series badge in the video** (user 2026-11-30: the "IN THIS TOWN #13" corner badge looks bad on TikTok/Reels). `seriesBadge()` stays in the kit but is NOT used; the series identity lives in the title, the cover and the end card.
- Same cover template every time (packaging-lab + channel-look): same font, same colour bar, episode number.
- A recurring face helps: the narrator's town, or a mascot who appears for 1 s in every video (e.g. the crow on the sign).

## 2. The ending
- `endCard({ t0: duration - 2.6, teaser: 'Tomorrow: …', cta: 'FOLLOW', share: 'Send this to …' })` — the last 2.5 s.
- The teaser names the NEXT town/rule (a real plan from story-idea-engine), so following has a reason.
- Don't end on the end card alone: the last story image + the viewer question stay visible above it.

## 3. Share and comment triggers (TikTok counts shares most)
- Share line that names a person: "Send this to someone who …" (who would love a dragon / who always forgets to bow).
- Comment question answerable in one word: "Which rule would you break?" / "Name your dragon 👇". Pin your own answer as the first comment.
- Reply to the first comments within an hour (with a video reply when a comment asks for a part 2).

## 4. Rhythm
- Post 1 video per day at the same time (YouTube + TikTok), the same series for at least 2 weeks.
- Playlists per series on YouTube; "Part of IN THIS TOWN" in every description.
- Log the stats after 48 h (performance-loop) and keep what brings returning viewers.

Related: `packaging-lab`, `channel-look`, `upload-launch`, `hook-lab`, `series-engine`, `performance-loop`.
