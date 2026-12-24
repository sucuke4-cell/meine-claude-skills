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
- User feedback 2026-12-24: drops pitched higher with every tap (1.0 to 1.5) sounded "too weird". For sounds heard hundreds of times use natural takes with small random changes, and play them over the game's own background in the sample.
- Raw material hides inside other recordings: a thunder take often ends in clean real rain. Cut single drops from it (loud attack that stands out from the 15 ms before), then layer drop + short fabric tap + quiet wet tail, 8 takes in a shuffled bag. More drops as the meter fills, not a higher pitch. Round needle peaks softly, or it clicks.
- User taste 2026-12-24: sounds heard all the time must be gentle on the ear. Start value: attack 7 to 14 ms, highs cut above about 2.3 to 3.6 kHz, 2 to 4 dB quieter, longer soft tail.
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
