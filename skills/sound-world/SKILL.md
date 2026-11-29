---
name: sound-world
description: "A richer sound world for the user's story videos (shared/foley.py): footsteps by surface (wood, stone, grass, snow, gravel, water, metal, carpet) with steps() scheduling, knocks, creaking and slamming doors, coins, glass, paper, cloth, sword clash, bells, clock; wind, fire, rain, water, crowds, night forest; whoosh, magic rise, chimes, boing, pop, heartbeat, riser, impact; plus five new music moods (playful, magic, spooky, medieval, epic) and key() to transpose the score per episode. Use when writing make_audio.py for every episode, and when the user says sound is boring or always the same."
---

# Sound World

```python
from foley import *          # make_audio.py already has ../../shared on sys.path
steps(S[2]['start'], S[2]['start'] + 3, 0.42, 'snow', add, 0.25)
add(knock(3), vs('knock'), 0.6); add(door_creak(1.2), vs('open'), 0.5); add(impact(1.2), vs('boom'), 0.7)
mix[a:b] += medieval(b_s - a_s)[: b - a] * 0.18          # or music = key(music, 2) to change the key per episode
```

- **Every visible action has a sound:** steps on the right surface, doors, hand props, effects.
- **Every location has a bed:** wind outside, fire in the tavern, crickets at night, crowd in the square, water at the sea.
- **Music changes with the story beat** (cues). Use the new moods for fairy tales (medieval, magic), spooky stories and fun ones (playful). Use the epic mood for the climax.
- **Vary the key per episode** (`key(music, ±2)`) so the series doesn't sound identical.
- **Leave space for the voice:** music at 0.15–0.22, effects 0.2–0.7.
- **Demo:** geraeusche_musik.mp3 in the session scratchpad.
