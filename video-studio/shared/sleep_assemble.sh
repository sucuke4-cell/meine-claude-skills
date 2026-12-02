#!/usr/bin/env bash
# sleep_assemble.sh — turn one seamless loop clip + one audio bed into a 1.5–3 h sleep video (skill sleep-loop-studio, 2026-12-02).
# Usage: shared/sleep_assemble.sh loop.mp4 bed.wav OUT.mp4 HOURS [music.mp3]
#   loop.mp4  : seamless clip (last frame flows into the first) — checked below
#   bed.wav   : loop-safe ambience from shared/ambience.py
#   music.mp3 : optional REAL free track (video-studio/music, licence in LIZENZEN.md), MUSIC is the main layer, ambience ~9 dB under it (AMB_VOL=0.35, MUSIC_VOL=1.0 — user 2026-12-02: rain was too loud), looped end-to-start (pick a track that starts + ends softly)
# SMALL delivery (< 500 MB for 1.5 h, the chat upload limit): loop encoded 2-pass at 600k + AUDIO_BR=96k → ~0.45 GB.
# Video is stream-copied (no re-encode per hour → fast, small CPU); audio is built once at the full length.
set -euo pipefail
LOOP="$1"; BED="$2"; OUT="$3"; HOURS="${4:-2}"; MUSIC="${5:-}"
SEC=$(python3 -c "print(int(float('$HOURS')*3600))")
TMP=$(mktemp -d)
# 1) seam check: first vs last frame of the loop must be (almost) identical
ffmpeg -v error -y -i "$LOOP" -vf "select=eq(n\,0)" -frames:v 1 "$TMP/a.png"
ffmpeg -v error -y -sseof -0.05 -i "$LOOP" -frames:v 1 "$TMP/b.png"
python3 - "$TMP/a.png" "$TMP/b.png" <<'EOF'
import sys, numpy as np
from PIL import Image
a, b = (np.asarray(Image.open(p).convert('L'), dtype=float) for p in sys.argv[1:3])
d = np.abs(a - b).mean(); print(f'seam difference first↔last frame: {d:.2f} (≤ 3 ok)')
if d > 6: sys.exit('LOOP NOT SEAMLESS: fix loop_kit periods (every motion must be periodic in LOOP.L) before assembling')
EOF
# 2) video: repeat the clip until the target length, no re-encode
N=$(python3 -c "import subprocess;d=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0','$LOOP']));print(int($SEC/d)+1)")
ffmpeg -v error -y -stream_loop "$N" -i "$LOOP" -t "$SEC" -c copy -an "$TMP/v.mp4"
# 3) audio: ambience looped (already loop-safe) + optional music; quiet master for sleep (-24 LUFS), slow fade in/out
if [ -n "$MUSIC" ]; then
  ffmpeg -v error -y -stream_loop -1 -i "$BED" -stream_loop -1 -i "$MUSIC" -filter_complex \
    "[0:a]volume=${AMB_VOL:-0.35}[a];[1:a]volume=${MUSIC_VOL:-1.0},aresample=44100[m];[a][m]amix=inputs=2:normalize=0,atrim=0:$SEC,afade=t=in:d=8,afade=t=out:st=$((SEC-20)):d=20,loudnorm=I=-24:TP=-3:LRA=7" \
    -ar 48000 -c:a aac -b:a ${AUDIO_BR:-160k} "$TMP/a.m4a"
else
  ffmpeg -v error -y -stream_loop -1 -i "$BED" -af "atrim=0:$SEC,afade=t=in:d=8,afade=t=out:st=$((SEC-20)):d=20,loudnorm=I=-24:TP=-3:LRA=7" -ar 48000 -c:a aac -b:a ${AUDIO_BR:-160k} "$TMP/a.m4a"
fi
ffmpeg -v error -y -i "$TMP/v.mp4" -i "$TMP/a.m4a" -c copy -movflags +faststart -shortest "$OUT"
rm -rf "$TMP"; echo "Done: $OUT ($HOURS h)"
