"""mixdown.py — the last step of every make_audio.py (skills: sound-world, voice-emotion).
Rules from the herk-edit-kit playbook (MIT) + our own lessons:
  * music + ambience + SFX bed ≈ 11 dB under the voice (working range 9–14 dB), ducked under speech
  * every voice line is already levelled in make_vo.py (voice_fx.level) — the mix never scales a single line
  * the last spoken word is never faded; the fade starts after it
Use:   from mixdown import finish_mix;   finish_mix(mix, voice, "audio/mix.wav", SR, last_word_end=ve('question'))"""
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt

def _lp(x, f, sr): return sosfilt(butter(2, f, 'low', fs=sr, output='sos'), x)

def ambience_check(beds, sr, max_share=0.35, floor=0.08):
    """beds = {"wind": gain_curve, "crickets": gain_curve, ...} (the per-sample gain you multiply the loop with).
    Rule (user 2026-12-08, Rook 04 + scare1b): an ambience bed (wind, rain, crickets, fire, surf) plays ONLY while its
    source is on screen — never as a carpet under the whole video. Fails when a bed is audible > 35 % of the runtime."""
    bad = 0
    for name, g in beds.items():
        g = np.asarray(g); share = float(np.mean(np.abs(g) > floor)) if g.size else 0
        if share > max_share: bad += 1; print(f"AMBIENCE ✗ {name} audible {share:.0%} of the runtime (max {max_share:.0%}) — only where its source is visible")
        else: print(f"AMBIENCE ok {name} {share:.0%}")
    if bad: raise SystemExit("ambience_check failed: remove the carpet, keep the bed only in the scenes that show its source")

def finish_mix(mix, voice, out_path, sr=48000, bed_db=-11.0, last_word_end=None, fade=0.5):
    n = len(mix); t = np.arange(n) / sr
    env = _lp(np.abs(voice), 6, sr); duck = 1 - np.clip(env * 5, 0, 0.5)
    vmask = np.abs(voice) > 0.01
    vr = np.sqrt(np.mean(voice[vmask] ** 2)) + 1e-9
    bed = mix * duck; br = np.sqrt(np.mean(bed ** 2)) + 1e-9
    target = vr * 10 ** (bed_db / 20)                      # −11 dB under the voice
    k = target / br
    if k < 1 or br < vr * 10 ** (-16 / 20):                 # too loud → down; far too quiet (< −16 dB) → up to −11 dB
        bed *= k; print(f"mixdown: bed set to {bed_db:.0f} dB under the voice (×{k:.2f})")
    out = bed + voice
    out = np.tanh(out * 1.1); out *= 0.95 / (np.max(np.abs(out)) + 1e-9)
    D = n / sr; f0 = max(D - fade, (last_word_end or 0) + 0.15)
    out *= np.clip((D - t) / max(0.05, D - f0), 0, 1) if f0 < D else 1
    sf.write(out_path, np.stack([out, out], 1).astype(np.float32), sr)
    rel = 20 * np.log10((np.sqrt(np.mean((bed[vmask]) ** 2)) + 1e-9) / vr) if vmask.any() else 0
    print(f"mixdown: ok {D:.1f} s, bed under speech {rel:.1f} dB")
