---
name: compilation-maker
description: "Turns finished story Shorts into one long YouTube video (compile.sh): 1920x1080 with each vertical Short centred over a blurred copy of itself, an intro card and a numbered title card per story, loudness-normalised audio, and an auto-generated chapter list for the description. Long-form earns more per view than Shorts and the studied faceless channels grew with it. Use when 6+ episodes of a series are done, or when the user asks for a long video, a compilation or more income from existing videos."
---

# Compilation Maker

```bash
./compile.sh fairy1 "Fairy Tales Retold — 15 Stories" wolf1 rider1 elves1 piper1 ripvan1 paw1 emperor1 yaga1 giant1 fish1 puppet1 sesame1 tower1 holle1 garden1
```

**What it produces**
- `out/compilation_<name>.mp4`: 1920×1080, about 30 s per story plus 2.2 s title cards.
- `out/compilation_<name>_chapters.txt`: paste it into the YouTube description so the chapters show in the timeline.

**Rules**
- **Length:** 8–15 stories give an 8–12 min video. Put the strongest story first (it decides the retention) and a strong one last.
- **Thumbnail:** a collage of 2–3 story highlights in the packaging-lab template, with a title like "15 Fairy Tales… But Everything Is Different".
- **Story titles:** taken from the first line of `out/<ep>_beschreibung.md`. Keep that line a clean story title.
- **Posting:** upload as a normal long video, not a Short. Post a Short later that ends with "full collection on the channel".
- **Rights:** only the user's own videos, own music and own voices go in (they are; Kokoro voices and our generated music).
