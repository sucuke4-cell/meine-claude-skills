# full film queue: safe to start again at any time (finished frames are skipped)
cd "${FILM3D_WORK:-/home/user/v1work}"; F=/home/user/meine-claude-skills/video-studio/film3d/film_cut.py; L=log9; mkdir -p $L
STILL="d4 e1 e3 p1 f1 f2 g1 j3"; MOVE="c5 h1 k1 c1 c2 c3 c4 d1 d2 d3 e2 e4 e5 f3 f5 g2 g3 g4 h2 h3 h5 k2 k3 j1 j2 j4"
run(){ printf '%s\n' "$@" | xargs -P 2 -I{} bash -c './f.sh {} .6667 12 2 >> log9/{}.log 2>&1; echo "$(date +%H:%M) {} rc=$? n=$(ls frames/{} | wc -l)" >> log9/progress'; }
echo "START $(date +%H:%M)" >> $L/progress; run $STILL $MOVE; run $STILL $MOVE   # 2nd pass only repairs what crashed
bv/bin/python $F need a2,$(echo $MOVE | tr ' ' ,) >> $L/need.log 2>&1; run a2 $MOVE
bv/bin/python $F out/full.mp4 a1,a2,a3,b1,b2,b3,c1,c2,c3,c4,c5,d1,d2,d3,d4,e1,e2,e3,e4,p1,e5,f1,f2,f3,p2,f5,g1,g2,g3,g4,h1,h2,h3,i1,i2,i3,h5,k1,k2,k3,j1,j2,j3,j4 >> $L/cut.log 2>&1 && echo CUT_OK >> $L/progress
echo "ALLDONE $(date +%H:%M)" >> $L/progress
