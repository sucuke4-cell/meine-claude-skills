#!/bin/bash
# All six aura styles side by side in one picture: aura_styles.sh <level: rare|epic|legendary|mythic|secret> <out.jpg> [phone]     (W = work folder of tools/setup_cloud.sh, for the pictures; about 20 s)
# For a new style or level: does every style still look different, is none too bright? env: YAW=20 TT=1.3 (second) BG=22,27,40 FL=1
T="$(cd "$(dirname "$0")/.." && pwd)"; level=$1; out=$(realpath -m "$2"); ph=false; [ "$3" = phone ] && ph=true; D=$(mktemp -d); trap 'rm -rf "$D"' EXIT; mkdir "$D/tex"; [ -n "$W" ] && [ -d "$W/tex" ] && cp -r "$W/tex/." "$D/tex/"; cd "$D"; P=()
for x in "fire #ff7a18 #3a0800" "shadow #9a3cff #08000f" "storm #ffc21a #5a3000" "star #7a5cff #0a0626" "frost #5cc4ff #0a2a5a" "holy #ffcf52 #6a4300"; do read -r s c d <<< "$x"
	echo "{\"name\":\"$s\",\"color\":\"$c\",\"dark\":\"$d\",\"phone\":$ph,\"blocks\":[{\"block\":\"rim\",\"style\":\"$s\",\"level\":\"$level\"}]}" > $s.json; python3 "$T/vfx_recipe.py" $s.json $s.m.json --tex tex > $s.log 2>&1 || { tail -2 $s.log; exit 1; }; done
for s in fire shadow storm star frost holy; do node "$T/preview/play.mjs" $s.m.json tex $s "r=4.4&yaw=${YAW:-20}&pitch=5&w=400&h=460&bg=${BG:-22,27,40}&floor=${FL:-1}&at=0,2.9,0&studio=1" ${TT:-1.3} > $s.log 2>&1 & done; wait
for s in fire shadow storm star frost holy; do [ -f $s/f0000.jpg ] || { echo "$s: no picture"; tail -3 $s.log; exit 1; }; P+=($s/f0000.jpg); done
montage -label '%d' "${P[@]}" -tile 3x -geometry +2+2 -background '#0c1020' -fill white -pointsize 22 -quality 88 "$out"; echo "$out ($level, phone: $ph)"
