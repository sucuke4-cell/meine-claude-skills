#!/usr/bin/env python3
"""german_voice.py — our narrator, speaking REAL German (no American accent). 2026-12-02, user: "same voice as always, only in German,
it must not sound American". Kokoro has no German, so: Chatterbox Multilingual TTS (MIT, free, offline on CPU) clones the narrator's
timbre from voices/narrator_ref.wav (14 s of am_adam 0.82 +6 st lines from mog1) and speaks native German.
Runs in its own venv (torch 2.6 CPU):  /home/user/venv_cb/bin/python shared/german_voice.py out.wav "Text …" [exaggeration] [cfg]
Setup (once, ~3 GB):  python3 -m venv /home/user/venv_cb && /home/user/venv_cb/bin/pip install torch==2.6.0 torchaudio==2.6.0
  --index-url https://download.pytorch.org/whl/cpu && /home/user/venv_cb/bin/pip install chatterbox-tts==0.1.7"""
import sys, os, torch, torchaudio
from chatterbox.mtl_tts import ChatterboxMultilingualTTS
REF = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'voices', 'narrator_ref.wav')
_m = None
def say(text, out, exaggeration=0.55, cfg=0.5, ref=REF, lang='de'):
    global _m
    if _m is None: torch.manual_seed(7); _m = ChatterboxMultilingualTTS.from_pretrained(device='cpu')
    wav = _m.generate(text, language_id=lang, audio_prompt_path=ref, exaggeration=exaggeration, cfg_weight=cfg)
    torchaudio.save(out, wav, _m.sr); return out
if __name__ == '__main__':
    out, text = sys.argv[1], sys.argv[2]; ex = float(sys.argv[3]) if len(sys.argv) > 3 else 0.55; cf = float(sys.argv[4]) if len(sys.argv) > 4 else 0.5
    say(text, out, ex, cf); print('wrote', out)
