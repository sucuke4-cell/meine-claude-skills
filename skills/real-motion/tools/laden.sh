#!/bin/bash
# bash laden.sh folder 124_07 79_01 ...   loads recordings of the CMU motion capture database (free to use, credit in SKILL.md)
D=$1; shift; mkdir -p "$D"; for n in "$@"; do s=$(printf %03d $((10#${n%%_*}))); [ -s "$D/$n.bvh" ] || curl -sfL --retry 3 -o "$D/$n.bvh" "https://raw.githubusercontent.com/una-dinosauria/cmu-mocap/master/data/$s/$n.bvh" || echo "not found: $n"; done; ls "$D" | wc -l
