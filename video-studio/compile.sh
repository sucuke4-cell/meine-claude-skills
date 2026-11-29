#!/usr/bin/env bash
# Long-form compilation of finished Shorts for YouTube (skill: compilation-maker).
# usage: ./compile.sh <name> "<Title shown in the intro>" ep1 ep2 ep3 ...
#   → out/compilation_<name>.mp4 (1920x1080, each Short centred over a blurred copy of itself, 2.2 s title card per story with its number + name)
#   → out/compilation_<name>_chapters.txt (YouTube chapters: paste into the description, first line 0:00)
set -euo pipefail
cd "$(dirname "$0")"; NAME="$1"; TITLE="$2"; shift 2; TMP="$(mktemp -d)"; FONT=/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf
esc() { printf '%s' "$1" | sed "s/'/’/g; s/:/\\\\:/g"; }
card() { # $1 out  $2 big text  $3 small text  $4 duration
  ffmpeg -nostdin -loglevel error -y -f lavfi -i "color=c=0x101828:s=1920x1080:d=$4:r=30" -f lavfi -i "anullsrc=r=48000:cl=stereo" -t "$4" \
    -vf "drawtext=fontfile=$FONT:text='$(esc "$2")':fontcolor=white:fontsize=96:x=(w-text_w)/2:y=(h-text_h)/2-50:borderw=6:bordercolor=black,drawtext=fontfile=$FONT:text='$(esc "$3")':fontcolor=0xffd24a:fontsize=52:x=(w-text_w)/2:y=(h/2)+70,fade=t=in:d=0.3,fade=t=out:st=$(python3 -c "print($4-0.3)"):d=0.3" \
    -c:v libx264 -preset fast -crf 20 -pix_fmt yuv420p -c:a aac -ar 48000 -ac 2 "$1"; }
LIST="$TMP/list.txt"; CH="out/compilation_${NAME}_chapters.txt"; : > "$CH"; T=0
card "$TMP/000.mp4" "$TITLE" "$# stories" 3.0; echo "file '$TMP/000.mp4'" >> "$LIST"; printf '0:00 Intro\n' >> "$CH"; T=3.0; i=1
for ep in "$@"; do
  SRC="out/$ep.mp4"; [ -f "$SRC" ] || { echo "missing $SRC"; exit 1; }
  STORY=$(head -1 "out/${ep}_beschreibung.md" 2>/dev/null | sed 's/^# *//' | python3 -c "import sys,re; s=sys.stdin.read().strip(); s=re.sub(r'^[a-z]+[0-9]+ *[–-] *','',s); print(re.sub(r'[^\x20-\x7E’]','',s).strip())")
  card "$TMP/$(printf %03d $i)a.mp4" "Story $i" "${STORY:-$ep}" 2.2
  ffmpeg -nostdin -loglevel error -y -i "$SRC" -filter_complex "[0:v]split[a][b];[a]scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,boxblur=30:3,eq=brightness=-0.12[bg];[b]scale=-2:1080[fg];[bg][fg]overlay=(W-w)/2:0,fps=30,format=yuv420p" \
    -c:v libx264 -preset fast -crf 20 -c:a aac -ar 48000 -ac 2 "$TMP/$(printf %03d $i)b.mp4"
  echo "file '$TMP/$(printf %03d $i)a.mp4'" >> "$LIST"; echo "file '$TMP/$(printf %03d $i)b.mp4'" >> "$LIST"
  printf '%d:%02d %s\n' $(python3 -c "t=int($T); print(t//60, t%60)") "${STORY:-$ep}" >> "$CH"
  D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$TMP/$(printf %03d $i)b.mp4"); T=$(python3 -c "print($T+2.2+$D)"); i=$((i+1))
done
ffmpeg -nostdin -loglevel error -y -f concat -safe 0 -i "$LIST" -af loudnorm=I=-14:TP=-1.5 -c:v libx264 -preset medium -crf 21 -pix_fmt yuv420p -movflags +faststart -c:a aac -b:a 192k "out/compilation_$NAME.mp4"
rm -rf "$TMP"; echo "Done: out/compilation_$NAME.mp4 ($(python3 -c "t=int($T); print(f'{t//60}:{t%60:02d}')") min)"; cat "$CH"
