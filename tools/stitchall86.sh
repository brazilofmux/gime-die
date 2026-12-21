#!/bin/bash
# Stitch (realign50.sh) and trace (trace86d.py) the remaining cell area, one region at a time. Log: tiles86/stitchall.log
G=$(cd "$(dirname "$0")/.." && pwd); PY="$G/.venv/bin/python -I"; T=$G/tiles86; L=$T/stitchall.log
echo "start $(date)" >> $L
for s in "eastA 19404 9503" "eastB 19403 16004"; do set -- $s
  [ -f $T/$1_nets.npz ] || { echo "trace $1 $(date)" >> $L; $PY $G/tools/trace86d.py $T/$1.png $2 $3 $T/$1 >> $L 2>&1; }
done
for r in "northW 15400 8600 19700 13100" "w1n 11300 2800 15500 12500" "w1s 11300 12400 15500 22100" \
         "w2n 7100 2800 11400 12500" "w2s 7100 12400 11400 22100" "w3n 3700 2800 7200 12500" "w3s 3700 12400 7200 22100"; do
  set -- $r; N=$1
  if [ ! -f $T/$N.png ]; then echo "== stitch $N $(date)" >> $L; bash $G/tools/realign50.sh $2 $3 $4 $5 $N >> $L 2>&1 || echo "FAILED stitch $N" >> $L; fi
  if [ -f $T/$N.png ] && [ ! -f $T/${N}_nets.npz ]; then echo "== trace $N $(date)" >> $L; $PY $G/tools/trace86d.py $T/$N.png $2 $3 $T/$N >> $L 2>&1 || echo "FAILED trace $N" >> $L; fi
done
echo "done $(date)" >> $L
