---
name: character-bible
description: "Keeps recurring characters identical across a series of the user's story videos: one JSON per character in video-studio/cast/ (look = exact makeBlockAvatar options, voice, personality, catchphrase, signature moves, idle, props, rules, episodes), saved with shared/cast_new.py and rebuilt in any episode with cast_kit.castAvatar(id). Use when a story gets Part 2/3, when a character should come back, and when planning a series."
---

# Character Bible

- **Save** after an episode with a character worth keeping:
  `python3 shared/cast_new.py <id> '<json>'`. Copy `look` exactly from the scene's `mk({...})` and convert hex to decimal. List all with `python3 shared/cast_new.py list`.
- **Reuse:**
  `const vera = await castAvatar('vera', makeBlockAvatar); vera.userData.noBlock = true; scene.add(vera);`
  Voice from `info.voice` into make_vo SPK, signature moves from `info.moves` (move_kit), idle from `info.idle`.
- **Always add the episode id to `episodes`.** That makes it the series' memory: what happened, what the character knows.
- **Rules field:** what the character would never or always do. Keep them, or break them on purpose as a plot point.
- **Current cast:** `vera` (yaga1).
