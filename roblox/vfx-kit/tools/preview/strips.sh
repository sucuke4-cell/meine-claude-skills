#!/bin/bash
# Film strips of several effect models under each other: strips.sh <out.jpg> <textures folder> <second,second,..> <model.json> [more ...]
# For comparing: original beside our copy, normal beside phone version, all moves of a set. A grey figure stands in the middle for the size (FIG=0 = without). COLS=1 VIEW="r=9&yaw=-215&pitch=14&at=0,3,0" CELL=300
P="$(cd "$(dirname "$0")" && pwd)/play.mjs"; out=$1; tex=$(realpath "$2"); t=$3; shift 3; D=$(mktemp -d); trap 'rm -rf "$D"' EXIT; export P tex t D FIG=${FIG:-1} CELL=${CELL:-300} VIEW="${VIEW:-r=9&yaw=-215&pitch=14&at=0,3,0}"; L=(); i=0
one() { python3 - "$2" "$D/$1.json" <<'P'
import json, os, sys
d = json.load(open(sys.argv[1])); I = d['inst']; k = max(map(int, I)) + 1
if os.environ['FIG'] == '1':
    for n, p, s in (('Torso', (0, 3, 0), (2, 2, 1)), ('Head', (0, 4.6, 0), (1.2, 1.2, 1.2)), ('LA', (-1.5, 3, 0), (1, 2, 1)), ('RA', (1.5, 3, 0), (1, 2, 1)), ('LL', (-.5, 1, 0), (1, 2, 1)), ('RL', (.5, 1, 0), (1, 2, 1))):
        I[str(k)] = dict(cls='Part', parent=1, props=dict(Name=n, CFrame=dict(pos=list(p), rot=[1, 0, 0, 0, 1, 0, 0, 0, 1]), size=list(s), Transparency=0, Color3uint8=[.55, .57, .63])); k += 1
json.dump(d, open(sys.argv[2], 'w'))
P
	timeout 55 node "$P" "$D/$1.json" "$tex" "$D/$1" "studio=1&w=$CELL&h=$((CELL * 13 / 15))&bg=30,36,56&cyc=9&floor=1&$VIEW" "$t" > "$D/$1.log" 2>&1; ls "$D/$1"/f*.jpg > /dev/null 2>&1 || { echo "$2: no picture"; tail -2 "$D/$1.log"; return; }
	montage "$D/$1"/f*.jpg -tile x1 -geometry +1+0 "$D/$1.png"; convert -background '#0c1020' -fill white -pointsize 20 label:" $(basename "$2" .json)" "$D/$1.png" -append "$D/$1.jpg"; }; export -f one
for m in "$@"; do printf '%s\0%s\0' $i "$m"; L+=("$D/$i.jpg"); i=$((i + 1)); done | xargs -0 -n 2 -P 4 bash -c 'one "$0" "$1"'
for ((j = 0; j < $#; j++)); do [ -f "$D/$j.jpg" ] && R+=("$D/$j.jpg"); done; [ ${#R[@]} -gt 0 ] || exit 1; montage "${R[@]}" -background '#0c1020' -tile ${COLS:-1}x -geometry +4+4 -quality 88 "$out"; echo "$out ${#R[@]} of $# models"; [ ${#R[@]} = $# ]
