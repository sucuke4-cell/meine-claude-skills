# What the user's real recordings taught us (2026-12-30)
Measured: eight firecrackers in a street and six small snaps, phone in the hand, against our built hits. All numbers from `own.py`; levels in dB under the loudest moment.

| | real bang | our built bang | what follows |
|---|---|---|---|
| dies away (60 dB), 250 to 2000 Hz | 2.0 to 2.4 s | 0.5 to 1.0 s | outdoors is not dry: give every outdoor hit a room |
| dies away, 4000 to 14000 Hz | 1.3 to 1.5 s | 0.2 to 0.4 s | treble may ring on, quietly. Cutting it early sounds like a computer |
| left against right (1 = the same) | 0.03 to 0.3 | 0.64 to 1.0 | the hit stands in the middle, its echo is different on both sides |
| brightest moment | often 10 to 40 ms after the start | first millisecond | the phone flattens the first blow; real air also answers a little later |
| small snap | 30 ms loud, then 15 to 20 dB down, the middle is gone at once, only the treble rings .4 s | same decay in all bands | short dry middle + long quiet treble = "electric" |

## Rules
1. **A bang outdoors is a photo of the place.** Take the first 12 ms away, take its colour out, fold it onto a dry sound: `place`. Every built hit then stands in a real street. Near -14 dB, far -6 dB under the dry sound.
2. **A phone turns the quiet end up by itself.** Slowed down, such a tail is a wall of noise that stops suddenly. Cure: `fall` (drop 5 to 9 dB in the first tenths, then 60 dB in 1.6 to 4 s). Too much of it is as wrong: an explosion was then heard as a slammed door.
3. **Thunder is not one bang with echo.** The lightning is kilometres long, all pieces bang at once and arrive one after the other, far ones later and duller. 900 to 2000 small bangs along a crooked path, then low-pass 620 + 1500 Hz: listening model "Thunder .30 to .53" (real recording .77). Seven slowed bangs one after the other: 0.
4. **Compare the spectrum with a real recording as soon as a name does not come.** Real thunder: 1000 Hz -9 dB, 2000 Hz -19 dB, 8 s long. Ours was 15 dB too bright, and that led to the fault below.
5. **Fault in our own tool:** `flt` in `sfx_synth.py` filtered a stereo sound across left and right instead of along the time (`axis` missing), so `lp=` did nothing. Repaired. Found because the numbers did not move when the filter did. Only the groups `bolts` and `bangs` were touched, checked with a spy on all 216 recipes. When a control changes nothing, test the control first.
6. The take matters more than the mixing: the same recipe with another bang rose from Explosion .16 to .64. Score all takes, keep the best as lead.
7. **Even beats sound like music.** The street bolt (lamps every .13 s) is still called music .2 to .35, with less hum and with more snaps. The beat belongs to the picture, so it stays.

Limits: judged by measuring and by a recognition model, not by ears. The levels after the hit are changed by the phone, so the decay times are too long rather than too short.
