"""Run in the Chatterbox venv:  /home/user/venv_cb/bin/python gen_vo.py   → audio/raw_<key>.wav (skips lines that already exist).
make_vo.py (system python, called by build.sh) then trims, levels and builds timeline.json from these files."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'shared'))
from german_voice import say
from lines import SCENES, REFS, EXAG
V = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'voices')
for sid, segs, tail in SCENES:
    for gap, spk, key, text in segs:
        out = f'audio/raw_{key}.wav'
        if os.path.exists(out): continue
        say(text, out + '.tmp.wav', EXAG[spk], 0.5, ref=os.path.join(V, REFS[spk] + '.wav')); os.replace(out + '.tmp.wav', out); print('done', key, flush=True)
print('ALL DONE', flush=True)
