#!/usr/bin/env bash
# German narrator (Piper speaks, Chatterbox gives it our voice): own venv ~/venv_cb, about 3 GB. Free, offline afterwards. Test at the end.
set -euo pipefail
cd "$(dirname "$0")"; V=$HOME/venv_cb; mkdir -p voices/piper voices/refs
command -v uv >/dev/null || pip install -q uv
[ -x $V/bin/python ] || uv venv -q --python 3.11 --seed $V
$V/bin/python -c "import chatterbox, piper" 2>/dev/null || { uv pip install -q -p $V torch==2.6.0 torchaudio==2.6.0 --index-url https://download.pytorch.org/whl/cpu; uv pip install -q -p $V chatterbox-tts==0.1.7 piper-tts soundfile "setuptools<81"; }
U=https://huggingface.co/rhasspy/piper-voices/resolve/main/de/de_DE
for m in thorsten/high/de_DE-thorsten-high kerstin/low/de_DE-kerstin-low; do for e in onnx onnx.json; do f=voices/piper/$(basename $m).$e; [ -s $f ] || curl -sfL --retry 3 -o $f $U/$m.$e; done; done
for f in voice_refs/*.flac; do n=$(basename $f .flac); o=voices/refs/$n.wav; [ $n = narrator_ref ] && o=voices/$n.wav; [ -s $o ] || ffmpeg -v error -y -i $f $o; done
$V/bin/python shared/german_voice.py voices/test_de.wav "Hallo! Das ist unsere Stimme, jetzt auf Deutsch."
