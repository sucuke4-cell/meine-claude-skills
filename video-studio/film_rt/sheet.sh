#!/bin/bash
# sheet.sh <page> <w> <h> <out> name name ... : test pictures side by side
P=$1; W=$2; H=$3; O=$4; shift 4; cd "$(dirname "$0")/.."; timeout 170 node film_rt/still.mjs film_rt/$P "$(IFS=,; echo "$*")" $W $H || exit 1; cd ${FILM3D_WORK:-/home/user/p1work}/out; python3 -c "
import sys; from PIL import Image
n=sys.argv[1:]; s=Image.new('RGB',($W*len(n),$H)); [s.paste(Image.open(f'{x}.png').convert('RGB'),($W*k,0)) for k,x in enumerate(n)]; s.save('$O')" "$@"
