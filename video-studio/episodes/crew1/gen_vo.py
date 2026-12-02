"""Run in the Chatterbox venv:  /home/user/venv_cb/bin/python gen_vo.py   → audio/raw_<key>.wav (skips lines that already exist).
v2 (2026-12-02): Piper German TTS → Chatterbox VC to each character's reference timbre (shared/german_voice.py). Dilara uses the female
Piper voice (kerstin) as the source. make_vo.py (system python, build.sh) then trims, levels and builds timeline.json."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'shared'))
from german_voice import say
from lines import SCENES, REFS
V = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'voices')
MODEL = {"D": "de_DE-kerstin-low"}; LEN = {"N": 0.95, "J": 1.0, "E": 0.92, "Y": 0.92, "D": 0.95, "H": 1.0}
for sid, segs, tail in SCENES:
    for gap, spk, key, text in segs:
        out = f'audio/raw_{key}.wav'
        if os.path.exists(out): continue
        say(text, out + '.tmp.wav', ref=os.path.join(V, REFS[spk] + '.wav'), model=MODEL.get(spk, 'de_DE-thorsten-high'), length=LEN[spk]); os.replace(out + '.tmp.wav', out); print('done', key, flush=True)
print('ALL DONE', flush=True)
