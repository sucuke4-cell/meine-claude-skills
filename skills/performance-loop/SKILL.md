---
name: performance-loop
description: "Learns from the user's REAL TikTok / YouTube Studio numbers: the user sends screenshots, Claude reads views, average watch time, % watched to the end, 3-second retention, swipe-away, likes, comments, shares and the seconds where the retention graph drops, logs them with shared/analytics_log.py, names the retention-curve shape against benchmarks, writes a timestamped fix list, (per episode, plus the episode's own hook length, duration, words/min, cold open) and the report ranks the videos and shows what the best third has in common. Rules that hold for ≥ 3 videos go into the skills. Use whenever the user shares stats or asks why a video did well or badly."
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

## Reading the retention curve → timestamped fix list
(adapted from `youtube-retention` in youtuber-skills, MIT, © 2026 CloudYeti; rewritten for story Shorts)
1. **Name the shape.** *Cliff* (most viewers lost in the first 2–3 s of a Short or the first 30 s of a long video), *gradual* (steady loss), *bump* (a rise = people rewatch that moment), *flat* (holds).
2. **Compare with the benchmark** (average % viewed):
   | Length | Good | Great | Problem |
   |---|---|---|---|
   | Shorts (≤ 3 min) | 70 % | 90 %+ (loops) | under 50 % |
   | under 5 min | 50 % | 60 % | under 40 % |
   | 5–15 min (compilations) | 40 % | 50 % | under 30 % |
   | 15–30 min | 30 % | 40 % | under 25 % |
   These are rough guide values from creator research, not official YouTube numbers.
3. **Audit the opening.** For a Short: is the rule or the danger on screen by 0:02? Does something move in the first second? Is there no intro? For long videos: promise by 0:05, action by 0:15.
4. **Mark every drop** that is steeper than its neighbours. Log it (`analytics_log.py drop`), look at that shot at 1 fps and write what is on screen.
5. **Fix list, most important first.** Every fix names a timestamp and ONE on-screen change ("0:14 — cut the 3 s walk, jump straight to the door opening"). A fix without a timestamp is not a fix.
6. **Rewatch bump** → that moment becomes the next cover image, the opener of the next part, or its own Short.
7. **Compilations:** restate the premise / series question every 2–3 minutes (narrative loop), and place a payoff right after 8:00 on videos longer than 8 minutes.

Output to the user (German), e.g.:
```
Kurve: Klippe, dann flach. 46 % → Problem für einen Short.
Abbrüche: 0:01–0:03 (keine Bewegung, Titel-Schild) · 0:22 (dieselbe Einstellung 4 s lang)
Fixes: 1. 0:00 mit dem Zähler 40→41 starten  2. 0:22 Schnitt auf die Zwillinge vorziehen
Wiederholt: 0:37 (das leere Spiegelbild) → nächstes Titelbild
```

## Learned so far
(no data yet — fill in from the first screenshots)
