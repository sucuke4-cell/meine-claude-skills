#!/usr/bin/env python3
"""german_voice.py — our narrator (and other cast voices) speaking REAL German, fast. 2026-12-02.
User: "the same voice as always, only in German" + "it must not sound American".
v2 pipeline (v1 = Chatterbox Multilingual TTS took ~1 hour per line on this CPU next to a render):
  1. Piper TTS (MIT, offline) speaks the German text natively — de_DE-thorsten-high (male) / de_DE-kerstin-low (female) in voices/piper/
  2. Chatterbox VC (MIT, offline) converts the timbre to a reference voice: voices/narrator_ref.wav (our narrator, 14 s from mog1)
     or voices/refs/<name>.wav for the cast. Non-autoregressive → seconds per line.
Run in its own venv:  /home/user/venv_cb/bin/python shared/german_voice.py out.wav "Text" [ref.wav] [piper_model]
Setup (once, ~3 GB): ./setup_german.sh does all of it, the voice samples come from voice_refs/*.flac. By hand:  python3 -m venv /home/user/venv_cb && /home/user/venv_cb/bin/pip install torch==2.6.0 torchaudio==2.6.0
  --index-url https://download.pytorch.org/whl/cpu && /home/user/venv_cb/bin/pip install chatterbox-tts==0.1.7 piper-tts
Piper models: https://huggingface.co/rhasspy/piper-voices/resolve/main/de/de_DE/thorsten/high/de_DE-thorsten-high.onnx (+ .onnx.json)"""
import sys, os, numpy as np, soundfile as sf, torch, torchaudio
HERE = os.path.dirname(os.path.abspath(__file__)); VOICES = os.path.join(HERE, '..', 'voices')
REF = os.path.join(VOICES, 'narrator_ref.wav')
_vc = None; _piper = {}
def piper_say(text, path, model='de_DE-thorsten-high', length=1.0):
    from piper import PiperVoice, SynthesisConfig
    if model not in _piper: _piper[model] = PiperVoice.load(os.path.join(VOICES, 'piper', model + '.onnx'))
    v = _piper[model]; a = np.concatenate([c.audio_float_array for c in v.synthesize(text, SynthesisConfig(length_scale=length, noise_scale=0.7, noise_w_scale=0.85))])
    sf.write(path, a, v.config.sample_rate); return path
def say(text, out, ref=REF, model='de_DE-thorsten-high', length=1.0):
    global _vc
    from chatterbox.vc import ChatterboxVC
    if _vc is None: torch.manual_seed(7); _vc = ChatterboxVC.from_pretrained(device='cpu')
    src = out + '.piper.wav'; piper_say(text, src, model, length)
    wav = _vc.generate(src, target_voice_path=ref); torchaudio.save(out, wav, _vc.sr); os.remove(src); return out
if __name__ == '__main__':
    out, text = sys.argv[1], sys.argv[2]; ref = sys.argv[3] if len(sys.argv) > 3 else REF; model = sys.argv[4] if len(sys.argv) > 4 else 'de_DE-thorsten-high'
    say(text, out, ref, model); print('wrote', out)
