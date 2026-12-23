# run.sh "<names>" <job> <size> <spp>   three at a time
B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"; s=$(cygpath -m $PWD)
one(){ e=png; o=$s/o_$1; [ "$2" = front ] && o=$s/f_$1.png; [ "$2" = page ] && o=$s/$1.html; [ "$2" = glb ] && o=$s/$1.glb; "$B" -b -t 4 -P brollies.py -- $1 $2 $o $3 $4 2>&1 | grep -E "Error|line [0-9]+|TRIS|PAGE|GLB"; }
for n in $1; do one $n $2 $3 $4 & while [ $(jobs -rp | wc -l) -ge 3 ]; do wait -n; done; done; wait
