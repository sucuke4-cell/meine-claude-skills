# Reference study: viral "anime Roblox" story Short (2026-12-17)

The user sent a viral 3-minute TikTok as the quality target ("genauso eine Qualität … und alles").
Measured with `shared/breakdown.py`, faster-whisper, librosa, and 1-fps contact sheets.
We copy the **techniques only**: never the characters, the names, the story, or the monster design.

## Numbers
| | Reference | Our lies1 (for comparison) |
|---|---|---|
| Length | 180 s (176 s story + 4 s app outro) | 93 s |
| Shots | 100, average 1.8 s (median 1.65), 31 shots under 1 s, 15 over 3 s, longest 6.1 s | ~45 |
| Still frames | 69 % (the camera and the characters mostly hold still) | much more motion |
| Loudness | −15.6 LUFS, LRA 10.9 (big quiet/loud contrast) | −14.4 LUFS |
| Words | first person, past tense, ~2.3 words/s | narrator, third person |
| Voice-free stretch | 149–174 s: a **25 s power-up montage** with music + SFX only | none |

## Story structure (Part N of a series)
1. **Hook (0–5 s):** a town rule plus a personal twist in two sentences: "In this town everyone gets one monster. That night I found out I had two." The first frame shows the hero from behind, the mentor, and the glowing fire.
2. **Situation (5–17 s):** a wide shot of the burning city, the hero's face, the hurt mentor.
3. **Lore (17–60 s):** the mentor explains the legend and shows an **object** (an old drawn page with the creature on it), plus a short flashback (the baby's crib, the protector monster).
4. **The threat arrives (60–100 s):** the ground shakes, smoke, eyes in the sky, the voice "Found you", dark arms. The hero's power is gone (tears). He steps in front of the mentor anyway. The mentor warns: "Don't touch your shadow!"
5. **The choice (104 s):** the hero touches his shadow anyway.
6. **Inner world (109–148 s):** a black void with only the hero and two huge glowing eyes. A deal with a price: "If your will breaks, your body belongs to me." He thinks of the people he loves, clenches his fists: "Do it."
7. **Transformation (149–174 s):** no words. Smoke swirls, a light in the chest, lightning, the eyes turn blue. Close-up: "Wait for me, I'm coming." Cliffhanger.

What makes it work:
- **One strong visual symbol:** glowing eye colour (blue) stands for the monster. The hero's eyes turn the same blue at the end, and everybody gets it without a word.
- **Emotion on the faces:** big anime eyes with highlights, lashes, wrinkles, **tears**, and an open mouth when shouting. The camera holds the face for 1–3 s.
- **A decision that costs something**, a warning that is ignored, a price that is named, and an open ending that makes people want Part N+1.
- **Contrast:** loud red danger, then a silent black void, then the blue explosion. The sound and the light change together.

## Look
- **Palette per section:** blood-red cloud sky + dark-grey ground + blue magic fire; the void is near-black with dark blue; the flashback is warm and indoors. Never more than two strong colours at once.
- **Lighting:** low warm key, strong rim light from the sky colour, very dark shadows, depth of field on close-ups, smoke/fog everywhere, sparks and embers.
- **Faces:** block heads with detailed anime faces (2D decal): big eyes with white highlights, eyebrows that move a lot, tears as a blue line, small closed mouth that opens only for shouting.
- **Proportions:** classic block avatar (cube head, block arms) with textured clothes (worn vest, patches, a stitched coat).
- **VFX:** blue flames, black smoke tendrils, glowing eyes in clouds, ground cracks of light, lightning arcs, dust particles, a mirror floor in the void.

## Shots (purpose of each)
- **Close-ups ~55 %:** a face fills the upper half, eye level, sometimes slightly from below. Purpose: emotion.
- **Over the shoulder / two-shot ~20 %:** the hero and the mentor sitting on the hill.
- **Wide / aerial ~10 %:** the burning city, the hill with eyes in the sky. Purpose: scale and threat.
- **Inserts ~15 %:** the shadow on the ground, a hand on the shadow, the drawn page, fists. Purpose: show the object or action that the sentence names.
- **Moves:** mostly locked or a slow push-in; a fast whip/shake only on impact moments (the ground bursts, the arms strike).
- **Rhythm:** a new shot about every 1.5–2 s, on the key word of the sentence; long holds (3–6 s) for big emotional lines and the void.

## Captions
- ONE word at a time, white, bold rounded sans (Poppins-like), soft dark shadow, **no colour**, centred at about 68 % of the frame height (y ≈ 1300 of 1920 on our scale ≈ y 1150–1300 band).
- No title card and no stickers: the picture and the word carry everything.

## Sound
- Narrator: male, calm, first person (~130 Hz), lines of other characters spoken in the same scene voice; the monster voice is much deeper (~70 Hz) with reverb.
- Music: dark low drones under the talk, quiet; it grows to a big climax in the voice-free montage (−25 dB rms under talk vs. full level in the montage).
- SFX on every action: rumble, burst, whoosh of the dark arms, heartbeat silence in the void, lightning cracks.

## How we build this with our free pipeline (what matches, what not)
Matches well:
- Story structure, first-person narrator, one-word white captions, shot rhythm, holds, inserts, colour palettes, fog, rim light, DOF (lens_kit), smoke/flames/lightning (fx_kit, impact_fx), glowing eyes, mirror floor void.
- Our block avatars + **new anime face set** (big eyes with highlights, lashes, tears, glowing eye colour) — needs a face upgrade in the avatar kit.
- Wordless montage with orchestra score + earshot SFX.

Cannot match 1:1:
- Their renders look like Blender/Roblox Studio with real volumetric smoke and soft global light. In three.js (CPU, SwiftShader) we fake it with sprites + fog; it will look close, not identical.
- Very long videos (3 min) take ~2 h to render here; plan 2–3 min only for series parts.

## Checklist for a video in this style
1. Hook = rule + personal twist, 2 sentences, ≤ 5 s; the first frame shows the hero and the symbol.
2. One visual symbol (a colour or glow) that changes at the end.
3. First-person narrator, past tense, short sentences.
4. 55 % face close-ups with strong expressions, tears at the low point.
5. A new shot on the key word every ~1.7 s; hold 3–6 s on the 3–4 biggest lines.
6. Two-colour palette per section, dark shadows, rim light, fog, DOF.
7. A warning, a choice against it, a named price.
8. A 15–25 s wordless climax (music + SFX).
9. Ending: one short line + cliffhanger → the next part.
10. White one-word captions at ~y 1150–1300, no stickers.
