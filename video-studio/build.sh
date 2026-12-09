#!/usr/bin/env bash
# Build one episode: voices -> mix -> EARLY word check -> smoke test + shot guard -> frames -> MP4 -> final checks.
# Usage: ./build.sh episodes/part2 [--skip-frames | --preview]      RESUME=1 → keep finished frames, render only the missing ones
#   --preview  10 fps draft (≈3× faster) → out/<ep>_preview.mp4, to look at timing and shots before the full render
# Look: episodes/<ep>/look.json  {"use": "<name>"} loads looks/<name>.json (grade, caption colours …) — skill channel-look
set -euo pipefail
cd "$(dirname "$0")"
EP="$1"; ROOT="$(pwd)"; NAME="$(basename "$EP")"; MODE="${2:-}"
mkdir -p "$EP/audio" out
for f in make_vo.py make_audio.py scene.js index.html; do [ -f "$EP/$f" ] || { echo "MISSING $EP/$f — write it before building"; exit 3; }; done   # kappa1 lesson: a missing make_audio.py was found only after the start
python3 shared/code_guard.py "$EP" || { echo "CODE GUARD: fix scene.js first (see above)"; exit 6; }   # auto-frame skill: syntax, code after // comments, objects never added
[ "${SKIP_GATE:-}" = "1" ] || python3 shared/skill_gate.py "$EP" || { echo "SKILL GATE: the scene does not use the skills yet (see above). Fix it, or SKIP_GATE=1 on purpose."; exit 5; }
[ -f "$EP/STORY.json" ] && { python3 shared/story_plan_check.py "$EP" || { echo "STORY PLAN: fix STORY.json first (skill story-architect)"; exit 7; }; }
(cd "$EP" && python3 make_vo.py "$ROOT/voices")
python3 -c "import json,sys;bad=[k for k in json.load(open('$EP/timeline.json'))['vo'] if k in ('mix','final')];sys.exit('VO KEY CLASH: rename line key(s) %s in make_vo.py — audio/<key>.wav would overwrite audio/mix.wav or audio/final.wav (mog1 lesson)' % bad if bad else 0)"
(cd "$EP" && python3 make_audio.py)
python3 shared/caption_align.py "$EP" 2>&1 | grep -v Warning || true   # captions exactly on the spoken words (faster-whisper word timestamps)
python3 shared/vo_check.py "$EP"   # every line equally loud (skill: voice-emotion)
python3 -c "import librosa" 2>/dev/null && { python3 shared/voice_check.py "$EP" 2>&1 | grep -v "Warning\|_mean\|rcount" || true; } || echo "voice_check skipped (pip install librosa to check the narrator sounds the same)"   # voice-emotion: narrator unchanged?
python3 shared/visemes.py "$EP"   # lip-sync data (skill: lip-sync)
ffmpeg -loglevel error -y -i "$EP/audio/mix.wav" -af "acompressor=threshold=-26dB:ratio=2.5:attack=15:release=250:makeup=2,loudnorm=I=-13.8:TP=-2.2:LRA=9,alimiter=limit=0.66:level=false:attack=1:release=60" -ar 48000 "$EP/audio/final.wav"   # scare1b lesson: quiet stories · lights1 lesson: AAC added +2 dB true peak (-2.2 → -0.1) on the bulb burst → limiter at -4 dBFS after loudnorm with long silences ended at -17 LUFS with loudnorm alone
python3 shared/final_check.py "$EP" --wav || true   # EARLY: can every line be understood in the mix? (before the long render)
if [ "$MODE" != "--skip-frames" ]; then node shared/glitch_check.mjs "$EP" 2>&1 | grep -v "404" | tail -25 || true; fi   # smoke test + shot guard
FPS=30; OUT="out/$NAME.mp4"; [ "$MODE" = "--preview" ] && { FPS=10; OUT="out/${NAME}_preview.mp4"; }
if [ "$MODE" != "--skip-frames" ]; then [ -n "${RESUME:-}" ] || rm -rf "$EP/frames"; WORKERS=${WORKERS:-4} node shared/render.mjs "$EP" $FPS; fi   # RESUME=1 ./build.sh … keeps finished frames (after a crash/restart)
# grade: look.json (channel-look) → GRADE env → default (lesson alive1+wolf1: dark stories came out flat + dull)
LOOKGRADE=$(python3 -c "import json,os,sys;p='$EP/look.json';d=json.load(open(p)) if os.path.exists(p) else {};d={**json.load(open('looks/'+d['use']+'.json')),**d} if 'use' in d else d;print(d.get('grade',''))" 2>/dev/null || true)
GRADE="${GRADE:-${LOOKGRADE:-eq=contrast=1.14:brightness=0.025:saturation=1.16}}"
ffmpeg -v error -f lavfi -i color=c=gray:s=64x64:d=0.1 -vf "$GRADE" -f null - || { echo "BAD GRADE FILTER: $GRADE (looks/*.json)"; exit 4; }
ffmpeg -loglevel error -y -framerate $FPS -i "$EP/frames/f%05d.jpg" -i "$EP/audio/final.wav" -vf "$GRADE" \
  -c:v libx264 -preset slow -crf 22 -maxrate 8M -bufsize 16M -pix_fmt yuv420p -profile:v high -movflags +faststart -r 30 \
  -c:a aac -b:a 192k -shortest "$OUT"
if [ "$MODE" = "--preview" ]; then python3 shared/hook_check.py "$EP" "$OUT" || true; python3 shared/contrast_check.py "$EP" "$OUT" || true; echo "Preview: $OUT  (fix hook + flat scenes NOW, before the full render)"; exit 0; fi
python3 shared/qa.py "$OUT" || echo "QA found problems (see above)"
python3 shared/background_check.py "$OUT" || true
python3 shared/hook_check.py "$EP" "$OUT" || true
python3 shared/film_gate.py "$OUT" || true   # storytime-comedy: slideshow / empty middle / blue-purple (RED = fix before upload)   # hook-lab: the first 3 seconds   # empty backgrounds? (mood-skies / big-worlds / living-worlds)
python3 shared/final_check.py "$EP" || true   # loudness of the mp4, every word understood, strips at every cut (skill: glitch-guard)
echo "Done: $OUT"
