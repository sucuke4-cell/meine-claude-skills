---
name: lip-sync
description: "Mouth shapes that follow the real voice in the user's three.js story videos: shared/visemes.py turns every voice line (audio loudness + the text's letters) into a per-frame mouth track (closed, open a, wide e, round o; m/b/p close the lips; valleys between syllables close), and story_kit applies it automatically to whoever speaks. Use for every episode with dialogue or narration on camera, and when the user says mouths look random, fake or out of sync."
---

# Lip-Sync

- `build.sh` runs `python3 shared/visemes.py episodes/<ep>` after `make_vo.py`. This writes `visemes.json`, and `story_kit.setupStage` loads it.
- `T.act(av, face, …)` uses the track automatically for the avatar that speaks the current line. The speaker comes from the `SPEAK` map in `storyTools(stage, TL, { G: [greta] })`, so every speaking character must be listed there.
- No `visemes.json` means the random talk shapes are used (old behaviour).
- **Why text + audio:** Kokoro TTS is very even, so audio alone gave "always open". Letters decide the shape: vowels a/o/e, m/b/p closed, the rest wide. The audio decides *when*: only voiced frames move, and syllable valleys close.
- **Check:** render 6–8 stills 0.1 s apart during a line in a close-up. The mouth must change shape and close at least once.
- **Objects with eyes** (alive_kit) have no mouth. Let them squash or pulse while talking (`T.talking('F')`).

## Visible talking (user feedback 2026-11-30: "the grandpa doesn't talk")
- Characters with a **beard or mustache** now draw the talking mouth ON TOP of the hair, 25 % bigger, without erasing the beard (avatars_block.js `drawTalk(false)`). Before, the open mouth was hidden under the mustache.
- **The speaker stays on screen for the whole line.** Don't cut to a wide shot halfway through a character's line (Odell's "…Find it before we dock." played over the ferry). Sticker/establishing shots come after the line.
- **Speaker at least 3/4 to the camera and big enough** (close-up/medium). A far side-view two-shot hides the mouth. When a character in a two-shot talks, cut to their close-up.
