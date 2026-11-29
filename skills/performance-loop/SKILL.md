---
name: performance-loop
description: "Learns from the user's REAL TikTok / YouTube Studio numbers: the user sends screenshots, Claude reads views, average watch time, % watched to the end, 3-second retention, swipe-away, likes, comments, shares and the seconds where the retention graph drops, logs them with shared/analytics_log.py (per episode, plus the episode's own hook length, duration, words/min, cold open) and the report ranks the videos and shows what the best third has in common. Rules that hold for ≥ 3 videos go into the skills. Use whenever the user shares stats or asks why a video did well or badly."
---

# Performance Loop

**When the user sends screenshots**
1. Read every number off the screenshot. Don't guess: ask once for a missing value, otherwise leave it out.
2. Log each video: `python3 shared/analytics_log.py add <ep> tt|yt views=… avg=… full=… r3=… likes=… comments=… shares=… saves=… swipe=… hours=…`.
3. Log each visible drop in the retention graph: `python3 shared/analytics_log.py drop <ep> tt 6 20`. It prints the words said at that second, so check that shot (slow? unclear? no motion?).
4. Run `python3 shared/analytics_log.py report`. The score weights retention more than raw views; views depend on luck and posting time.
5. Write what the top third shares into "Learned so far" below once it holds for ≥ 3 videos. Also change the matching skill (pace-and-polish, story-doctor, …).

**Rules**
- Compare videos at the same age: note `hours` and prefer the 48 h numbers.
- One video is luck, three videos are a pattern.
- Only the numbers go into `analytics/log.json`. No account names or personal data.

## Learned so far
(no data yet — fill in from the first screenshots)
