"""crew1 voices v3 (2026-12-02): the VC route (Piper → Chatterbox VC) smeared German words ("gebügelte Hemden" → "Gebührüte").
Now: NARRATOR = Chatterbox Multilingual TTS clone of our narrator (the sample the user picked: exaggeration 0.5, cfg 0.5) — slow but clear;
CHARACTERS = native Piper German voices (clear), each with its own model / pitch so they sound different.
Run in the Chatterbox venv:  /home/user/venv_cb/bin/python gen_vo2.py  [--chars-only | --narrator-only]   (re-writes audio/raw_<key>.wav)"""
import os, sys, numpy as np, soundfile as sf, torch, torchaudio
from scipy.signal import resample_poly
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'shared'))
from german_voice import piper_say
from lines import SCENES, SAY
V = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'voices')
CHAR = {"J": ("de_DE-thorsten-high", 1.0, 3), "E": ("de_DE-karlsson-low", 0.92, 0), "Y": ("de_DE-pavoque-low", 0.92, 1), "D": ("de_DE-kerstin-low", 0.95, 1), "H": ("de_DE-thorsten_emotional-medium", 1.0, -2)}
mode = sys.argv[1] if len(sys.argv) > 1 else ''
ONLY = set(sys.argv[2].split(',')) if len(sys.argv) > 2 else None
tts = None
for sid, segs, tail in SCENES:
    for gap, spk, key, text in segs:
        out = f'audio/raw_{key}.wav' if 'SEED' not in os.environ else f'audio/cand_{key}_{os.environ["SEED"]}.wav'
        if ONLY and key not in ONLY: continue
        if spk == 'N':
            if mode == '--chars-only': continue
            if tts is None:
                from chatterbox.mtl_tts import ChatterboxMultilingualTTS
                tts = ChatterboxMultilingualTTS.from_pretrained(device='cpu')
            torch.manual_seed(int(os.environ.get('SEED', 7))); wav = tts.generate(text, language_id='de', audio_prompt_path=os.path.join(V, 'narrator_ref.wav'), exaggeration=0.5, cfg_weight=0.5)
            torchaudio.save(out + '.tmp.wav', wav, tts.sr); os.replace(out + '.tmp.wav', out)
        else:
            if mode == '--narrator-only': continue
            model, ln, st = CHAR[spk]; piper_say(SAY.get(key, text), out + '.tmp.wav', model, ln); a, sr = sf.read(out + '.tmp.wav')
            if st: a = resample_poly(a, 1000, int(round(1000 * 2 ** (st / 12))))
            sf.write(out, a, sr); os.remove(out + '.tmp.wav')
        print('done', key, flush=True)
print('ALL DONE', flush=True)
