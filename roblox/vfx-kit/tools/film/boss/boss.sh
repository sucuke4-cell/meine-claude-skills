#!/bin/bash
# Checks for a long film made with render.mjs. FILM=<folder with render.mjs and <name>.js>  WORK=<scratch folder>
#   boss.sh at <name> <out> <t,t,t> [cols 4] [width 600] [scale .4]        listed moments as one sheet
#   boss.sh all <name> <out> <from> <to> <n> [cols 6] [width 420] [scale .3]  n moments at the same distance. Whole film: three sheets of 55, every .4 s
#   boss.sh bones <name> <out> "<cut,cut,..>" a-b a-b ..                    skeletons (scene gives window.BONES), then the jump check
#   boss.sh try <name> <t> <out> '[[[place],[look],fov],..]' [cols] [width] [scale]   one moment from many camera places
#   boss.sh probe <name> '<js>'                                              runs js inside build(), prints console.log (places, boxes, distances)
#   boss.sh near <name> <from> <to>                                          what comes too close to the lens, whole film in seconds (near.js)
#   boss.sh done <name> <out> <cols> <width> t t t                           finished frames of the big render as one sheet
#   boss.sh pop <name> [cut,cut,..]                                         does something appear or vanish in one frame? (finished frames, sheet pop.jpg)
#   boss.sh final <name> <out.mp4> [limit .75]                               frames + wav + titles.json, loudness
H=$(cd "$(dirname "$0")" && pwd); : "${FILM:=$PWD}" "${WORK:=/tmp/film}"; mkdir -p "$WORK"; cd "$FILM" || exit 1; c=$1; n=$2; shift 2
R() { node render.mjs "$@" 2>&1 | grep -v '^ready' | tail -12 | cut -c1-900; }
patch() { python3 - "$n" "$1" "$2" "$3" <<'P'
import sys
s = open(sys.argv[1] + '.js').read(); a, b, o = sys.argv[2:5]; assert s.count(a) == 1, ('exactly once needed:', a); open(o, 'w').write(s.replace(a, b))
P
}
case $c in
 at) COLS=${3:-4} TW=${4:-600} R $n.js "$WORK/$1.jpg" "$2" ${5:-.4} 4;;
 all) l=$(python3 -c "a,b,n=$2,$3,$4; print(','.join('%.3f'%(a+(b-a)*i/max(1,n-1)) for i in range(n)))"); COLS=${5:-6} TW=${6:-420} R $n.js "$WORK/$1.jpg" "$l" ${7:-.3} 4;;
 bones) o=$1; k=$2; shift 2; i=0; for r in "$@"; do BONES="$WORK/$o.$i.json" node render.mjs $n.js "$WORK/_$i.jpg" $r@25 .05 1 > "$WORK/$o.$i.log" 2>&1 & i=$((i+1)); done; wait
   python3 -c "import json,sys; a=[]; [a.extend(json.load(open('$WORK/$o.%d.json'%k))) for k in range($i)]; json.dump(a,open('$WORK/$o.json','w')); print(len(a),'skeletons')"; python3 "$H/jumps.py" "$WORK/$o.json" "$k";;
 try) patch 'const c = fx.shots(CAM, t)' "const TRY=$3,zi=Math.round((t*10000)%100),z=TRY[zi]||TRY[0],c=[0,99,()=>v(...z[0]),()=>v(...z[1]),z[2],0]" zz_try.js
   l=$(python3 -c "import json,sys; print(','.join('%.4f'%($1+i/10000) for i in range(len(json.loads(sys.argv[1])))))" "$3"); COLS=${4:-3} TW=${5:-800} R zz_try.js "$WORK/$2.jpg" "$l" ${6:-.6} 4; rm -f zz_try.js;;
 probe) patch 'const state = t =>' "{ $1 } const state = t =>" zz_t.js; R zz_t.js "$WORK/_x.jpg" 1 .1 1 | grep -v frames; rm -f zz_t.js;;
 near) "$0" probe $n "$(sed "s/FROM/$1/;s/TO/$2/" "$H/near.js")";;
 done) o=$1; k=$2; w=$3; shift 3; d="$WORK/_f"; rm -rf "$d"; mkdir -p "$d"; i=0; for t in "$@"; do cp "$WORK/$n.mp4.f/$(python3 -c "print('%05d.jpg'%round($t*30))")" "$d/$(printf %03d $i).jpg"; i=$((i+1)); done
   ffmpeg -y -v error -framerate 1 -i "$d/%03d.jpg" -vf "scale=$w:-1,tile=${k}x$(((i+k-1)/k))" -frames:v 1 "$WORK/$o.jpg"; echo $o $i;;
 pop) python3 "$H/pop.py" "$WORK/$n.mp4.f" 30 "$1" "$WORK/pop.jpg";;
 final) python3 "$H/titles.py" "$WORK/$n.mp4.f" "$WORK/$n.wav" "$WORK/_t.mp4" "$WORK/${n}_titles.json" || exit 1
   ffmpeg -y -v error -i "$WORK/_t.mp4" -i "$WORK/$n.wav" -map 0:v -map 1:a -c:v libx264 -crf 25 -preset medium -pix_fmt yuv420p -af "aresample=192000,alimiter=limit=${2:-0.75}:level=false:attack=2:release=60,aresample=48000" -c:a aac -b:a 224k -shortest -movflags +faststart "$1"
   ffmpeg -nostats -i "$1" -af ebur128=peak=true:framelog=quiet -f null - 2>&1 | grep -E 'I:|Peak:' | tail -2; ls -la "$1";;
 *) sed -n 2,12p "$0";;
esac
