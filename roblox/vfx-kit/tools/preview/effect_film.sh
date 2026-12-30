#!/bin/bash
# One command per step from a finished effect to a finished film. First: export W=<work folder> (made by tools/setup_cloud.sh).
#   effect_film.sh sheet <director> <Effect> <body> <view> <out.jpg> <t,t,t> [cell width]   pictures of single moments (film time = effect time + PRE)
#   effect_film.sh phone  ... same ...                                                       the phone version, with a verdict on the number of parts
#   effect_film.sh final <director> <Effect> <body> <view> <sound.wav> <seconds> <out.mp4>   the film with sound, then lupe by itself (about 90 s: start it in the background)
#   effect_film.sh lupe  <film.mp4> <hit s> [hit s ...]                                      flashes, loudness and EVERY picture around each hit -> <film>_lupe.jpg: open it, faults of one picture are only seen there
# env: TX = distance of the target (10.4), CAM = "5,4,14"
K="$(cd "$(dirname "$0")/../.." && pwd)"; mode=$1; shift; CAM=${CAM:-5,4,14}; D=$K/tools/preview/directors
rec() { # director Effect body view quality scene.js
	local f=$D/_$1_$4_$$.js; sed "s#__CAM__#$CAM#;s#__BODY__#$W/b/$3.body.json#;s#__VIEW__#$4#" "$D/$1.js" > "$f" || return 1
	CTX="cf = M.CFrame.lookAt(M.Vector3.new(0, 0, 0), M.Vector3.new(1, 0, 0)), target = M.Vector3.new(${TX:-10.4}, 0, 0)" BODY=$W/b/$3.body.json PICS=1 CAM="$CAM" CAMWAY="$CW" python3 "$K/tools/preview/record_effect.py" "$2" "$W/luau/luau" "$6" "$5" "$f" 2>&1 | tail -${LOG:-3} | cut -c1-400; rm -f "$f"; [ -s "$6" ]; }
lupe() { local film=$1 o=${1%.*}_lupe.jpg n=0 l=""; shift
	python3 "$K/../../skills/vfx-meister/scripts/flash_check.py" "$film" 2>&1 | grep -E "^(OK|FAIL)" | sed "s#$film##"
	ffmpeg -hide_banner -i "$film" -af ebur128=peak=true -f null - 2>&1 | awk '/^ +I:/{i=$2} /^ +Peak:/{p=$2} END{print "loudness " i " LUFS, peak " p " dBFS" ((i<-20)?"  TOO QUIET":"") ((i>-13)?"  TOO LOUD":"") ((p>-1)?"  CLIPS":"")}'
	for h in "$@"; do ffmpeg -v error -y -ss "$(python3 -c "print(max(0,$h-.17))")" -i "$film" -vf "scale=640:-1,tile=4x3" -frames:v 1 "$film.$n.jpg" && l="$l $film.$n.jpg"; n=$((n+1)); done
	[ -n "$l" ] && convert $l -append "$o" && rm -f $l && echo "every picture around the hits: $o"; }
case $mode in
sheet|phone) q=2; [ $mode = phone ] && q=1; sc=${5%.*}_scene.js; rm -f "$sc"; r=$(rec "$1" "$2" "$3" "$4" $q "$sc") || { echo "$r"; exit 1; }; echo "$r"
	p=$(echo "$r" | grep -o "at most [0-9]*" | grep -o "[0-9]*"); [ $mode = phone ] && { [ "$p" -gt 300 ] && echo "PHONE: $p parts, TOO HEAVY (house limit 300, good is under 220)" || echo "PHONE: $p parts, fine"; }
	CELL=${7:-600} node "$K/tools/cine/render.mjs" "$sc" "$W/tex" "$5" "$6" 1280 720 2>&1 | tail -2 | cut -c1-400;;
final) O=$(mktemp -d "$W/film.XXXX"); sc=$O/scene.js; rec "$1" "$2" "$3" "$4" 2 "$sc" || exit 1
	a=($(python3 -c "print(' '.join(str(round($6*i/3*30)/30) for i in range(4)))"))
	for i in 0 1 2; do e=${a[3]}; [ $i -lt 2 ] && e=$(python3 -c "print(${a[$((i+1))]}-1/30)"); node "$K/tools/cine/render.mjs" "$sc" "$W/tex" "$O/f$i.mp4" "${a[$i]}-$e@30" 1920 1080 2>&1 | tail -1 & done; wait
	for i in 0 1 2; do echo "file $O/f$i.mp4"; done > "$O/l.txt"; pre=$(sed -n 's#^//PRE ##p' "$D/$1.js"); ms=$(python3 -c "print(round(${pre:-0}*1000))")
	ffmpeg -v error -y -f concat -safe 0 -i "$O/l.txt" -i "$5" -filter_complex "[1:a]adelay=$ms|$ms,apad[a]" -map 0:v -map "[a]" -c:v libx264 -crf 18 -pix_fmt yuv420p -c:a aac -b:a 224k -movflags +faststart -shortest "$7" && rm -rf "$O"; lupe "$7" ${HITS:-};;
lupe) lupe "$@";;
*) sed -n 2,8p "$0"; exit 1;; esac
