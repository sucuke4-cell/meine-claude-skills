---
name: vibecheck
description: Use when a Roblox sound design request describes a feel instead of exact sounds, such as "professional", "modern", "old", "retro", "clean", "premium", "juicy", "cinematic", "make the audio feel better" or "sound like a game, era or genre".
---

# Vibecheck

A feel word is not a spec. "Modern" can mean a soft phone-app tap, a punchy shooter menu or a glossy sci-fi hum. **Research what the user means before picking, generating or changing any sound.** Your first guess is the generic one.

## House rules (added 2026-12-24, they win over the rest)

- Order for finding sounds: the user's own sound collection in the private vault, then earshot and free sounds with a clear licence. ElevenLabs or anything else that costs money or credits only after the user's yes.
- Sounds from the private vault are never copied into a public repository or shared.
- First read in the code which sound file each moment really plays. The same id under two names, one sound for "blocked" and "hit", and silent moments are the biggest finds.
- Before a library recording goes to Roblox: get it from the official source under your own licence, keep the asset private.
- Put audio players (`![[file.ogg]]`) into the Obsidian note, so the user can listen before saying yes.
- Listening sample (worked 2026-12-24): one card video with every sound twice, sounds levelled by their loudest 0.1 s. Check in numbers: onset under 10 ms, "hit" louder than "block", and most energy above 400 Hz, because phone speakers lose lower tones (raise the pitch or add overtones).
- User feedback 2026-12-24, after four rounds on "tap in the rain": every short knock per tap (rising drips, layered real drops, even softened ones) sounded wrong and "too much like AI". For an action done hundreds of times use NO hit sound per action. Let one real ambience loop swell softly while the player acts (about 12 dB, 0.16 s rise, 1 s fall) and keep one-shot sounds for results.
- For nature sounds search a real field recording first, not a generated one. CC0: BigSoundBank (licence on each page; the user downloads, programs and AI are asked not to fetch its audio files) and Freesound (check the licence per sound, many are NC). Loop with a 2 s equal-power crossfade, calm the hardest drops.
- Creature voices without AI or generators: slow down real animals (house cat x0.4-0.5 = growl, cow x0.6 = giant roar, sika deer call x0.5 = eerie howl, stomach x0.7 = huge belly). 2-3 layers, soft start, a little echo, then keep at least a third of the energy above 400 Hz for phones. Check that the voice, not a crack or creak, is the loudest moment.
- User feedback 2026-12-24: a slowed-down sink gurgle sounded like an animal. Slowing gurgles, creaks or air makes a voice. For water, rain and object bosses keep the recordings at natural speed and use only noise-like water (rain, waterfall, splash); slow things down only when a creature voice is wanted.
- World ambience: the user finds constant wind annoying. Use one very quiet, evened-out loop per world plus rare single accents (every 25-60 s), about 4 dB above the loop. Limit peaks in the loop so no drop knocks. Look at the spectrogram of every source: one "cave" recording was a synthetic drone with repeating tones, so it was dropped.
- The user does not want to test sounds in Studio. Show them in context: a video of the real map (map code run in a mock Roblox, parts drawn in three.js), a walking figure, and the real sound script driving the volumes, plus a 3-minute version for "does it get annoying" (moving gameplay at 30 fps; a still image looked like a broken video to the user). Private vault tool: `Games/RainCatcher/tools/spielprobe`. Say clearly what it cannot prove (errors in real Studio, loudness on the device).
- Rain Catcher: the user first said "rain only", then kept the sea in Storm Coast after a 3-minute moving gameplay video. Show ONE world in context, long enough and with movement, before asking for the decision and before making a whole set.
- Show the sound brief in simple German and wait for the OK before any sound goes into the game. Uploading sounds to Roblox needs a yes too.
- Mixing and volume: `sound-design`. Sounds for fights: `wordless-action-film`.

## Steps

1. **Read the game.** Genre, art style, UI, existing sounds, and which moments make noise. "Modern" for a horror game is not "modern" for a shop simulator.
2. **Check for known meaning.** Skip to step 4 only if the user already named concrete sounds or a reference, or their notes or this session define this word for this game. "I know what modern sounds like" does not count.
3. **Research.** Run several web searches: the word plus the genre plus "sound design", named reference games or media, and video breakdowns or gameplay (watch and listen where a video tool exists, otherwise say you could not hear it). If the word still has two or more clearly different readings, ask one question offering them, each with an example the user can go and hear.
4. **Write the sound brief** and show it before making anything:

| Field | Content |
|---|---|
| Meaning | One sentence: what the feel is, for this game |
| References | 2-3 links or titles, and what to take from each |
| Sources | What makes the sound (wood, synth, tape, orchestra) |
| Processing | Length, attack, pitch range, reverb, bandwidth, noise |
| Avoid | What would break the feel |
| Sound list | Each game moment and its sound in this style |

5. **Make or find the sounds** to the brief. Follow the project's own rules for audio sources, asset IDs, licences and credit spending. To generate them, the ElevenLabs MCP is recommended if it is connected; if not, suggest it.

Every row must be concrete enough to search or generate from. "Crisp and satisfying" is another feel word; "under 0.2 s, soft click, high-passed, no reverb" is a spec.
