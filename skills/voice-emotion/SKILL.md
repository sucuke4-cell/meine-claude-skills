---
name: voice-emotion
description: "Emotion in the voices of the user's story videos: an optional 5th field per line in make_vo.py ('happy', 'excited', 'sad', 'scared', 'whisper', 'angry', 'shout', 'tired', 'mysterious', 'sarcastic') changes tempo, pitch, loudness and texture via shared/voice_fx.py (whisper = breath noise shaped like the voice, anger/shouting = soft grit, fear = tremble, sadness = slower, darker, a pause before). Use when writing every script line, and when the user says voices sound flat or all the same."
---

# Voice Emotion

```python
SCENES = [ (3, 0, [(0.15,"N","door","Something knocked.", 'mysterious'),
                   (0.2,"G","who","Who's there?!", 'scared')], 0.15) ]
```
- `make_vo.py` (fish1, puppet1, sesame1, tower1, holle1, garden1 and every copy) applies `EMO[emo]['speed']` to Kokoro and `perform()` to the audio. Lines without a 5th field stay neutral, as before.
- **Choose per line, not per character.** The same person whispers in the hut and shouts at the gate.
- **Contrast sells:** whisper before a scare, shout after a quiet line, a sad line slower with a pause before it.
- **Don't overdo it:** at most 2–3 emotional lines per video plus the narrator's mood shifts.
- **Demo:** the same sentence in 9 emotions is in the session scratchpad (stimmen_gefuehle.mp3).
