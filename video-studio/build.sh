#!/usr/bin/env bash
# Build one episode: voices -> music/sfx mix -> frames -> MP4.
# Usage: ./build.sh episodes/part2 [--skip-frames]
set -euo pipefail
cd "$(dirname "$0")"
EP="$1"; ROOT="$(pwd)"; NAME="$(basename "$EP")"
mkdir -p "$EP/audio"
(cd "$EP" && python3 make_vo.py "$ROOT/voices" && python3 make_audio.py)
python3 shared/vo_check.py "$EP"   # every line equally loud (skill: voice-emotion)
python3 shared/visemes.py "$EP"   # lip-sync data (skill: lip-sync)
ffmpeg -loglevel error -y -i "$EP/audio/mix.wav" -af loudnorm=I=-14:TP=-2.5:LRA=11 -ar 48000 "$EP/audio/final.wav"
if [ "${2:-}" != "--skip-frames" ]; then rm -rf "$EP/frames"; WORKERS=${WORKERS:-4} node shared/render.mjs "$EP" 30; fi
mkdir -p out
# grade (lesson alive1+wolf1: dark/night stories came out flat + dull every time) — override with GRADE="eq=..."
GRADE="${GRADE:-eq=contrast=1.14:brightness=0.025:saturation=1.16}"
ffmpeg -loglevel error -y -framerate 30 -i "$EP/frames/f%05d.jpg" -i "$EP/audio/final.wav" -vf "$GRADE" \
  -c:v libx264 -preset slow -crf 22 -maxrate 8M -bufsize 16M -pix_fmt yuv420p -profile:v high -movflags +faststart \
  -c:a aac -b:a 192k -shortest "out/$NAME.mp4"
python3 shared/qa.py "out/$NAME.mp4" || echo "QA found problems (see above)"
python3 shared/final_check.py "$EP" || true   # loudness of the mp4, every word understood, strips at every cut (skill: glitch-guard)
echo "Done: out/$NAME.mp4"
