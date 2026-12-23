#!/usr/bin/env bash
# practice1: sounds on actions. Film seconds: stomp 1.62, slow 1.65, hit 2.77, crash = $1
set -euo pipefail; cd "$(dirname "$0")"; C=${1:-3.76}; F=${2:?frames dir}; O=${3:?out.mp4}
i=(); f=""; n=0; add(){ i+=(-i "sfx/$1.wav"); local ms; ms=$(python3 -c "print(max(0,int(($2)*1000)))"); f+="[$n:a]aresample=48000,aformat=channel_layouts=stereo,${4:-anull},volume=$3,adelay=$ms|$ms[a$n];"; n=$((n+1)); }
[ -f sfx/fogair.wav ] || ${EARSHOT:-$HOME/earshot-venv/bin/earshot} make "a soft low wind breathing slowly" --dur 7 -o sfx/fogair.wav >/dev/null
add fogair 0 .35; add cloth .98 .5; add stomp 1.44 .6; add swing 1.46 .9; add slow 1.62 .8 "atrim=0:1,afade=t=out:st=0.75:d=0.25"; add swing 2.60 .8
add punch 2.77 1.5; add boom 2.77 1.3; add crash "$C" 1.4; add stomp "$C" .8; add bits "$C+.45" .5; add cloth "$C+1.2" .45; add sparkle "$C+1.75" .25
m=""; for((k=0;k<n;k++)); do m+="[a$k]"; done
ffmpeg -y -v error -framerate 60 -i "$F/f%05d.jpg" "${i[@]}" -filter_complex "$(echo "$f" | python3 -c "
import re,sys;s=sys.stdin.read();print(re.sub(r'\[(\d+):a\]',lambda m:'[%d:a]'%(int(m[1])+1),s),end='')")${m}amix=inputs=$n:normalize=0,volume=0.8,alimiter=limit=0.72:level=0,apad[a]" -map 0:v -map "[a]" -shortest -c:v libx264 -crf 17 -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart "$O"
