#!/bin/bash
# realign50.sh x0 y0 x1 y1 name : frame-to-frame registration + stitch of a metal-coordinate box.
#   1. mosaic50.py  pairwise matches -> per-row stage model solve      -> tiles86/name_pos.json
#   2. anchor50.py  tie to gime86metal.tif (scale, shift; NOROT)       -> tiles86/name_posa.json (+ .scale.json)
#   3. sharp50.py   per-frame sharpness, so blurred frames give way     -> tiles86/name_sharp.json
#   4. stitch50.py  stitch with those positions                         -> tiles86/name.png
#   5. angle50.py / check50.py  wire tilt and local offsets vs the metal image (read these!)
# Rotation is not fitted: archive-level correlations can't pin it, and a wrong one tilts every wire.
# If angle50 shows a tilt error, run deskew50.py on name_posa.json and stitch again.
# Needs the quarter frames for the box in tiles86/q (tools/procq50.sh) and tiles86/g2.npy (metal image at 1/2).
set -e
G=$(cd "$(dirname "$0")/.." && pwd); PY="$G/.venv/bin/python -I"; X0=$1; Y0=$2; X1=$3; Y1=$4; N=$5; T=$G/tiles86
$PY $G/tools/mosaic50.py $X0 $Y0 $X1 $Y1 $T/${N}_pos.json 2>&1 | grep -E "frames in|pairs |iter|links|no link|corrections"
NOROT=1 $PY $G/tools/anchor50.py $T/${N}_pos.json $T/${N}_posa.json 2>&1 | grep -E "dropping|scale|WARN"
$PY $G/tools/sharp50.py $T/${N}_posa.json $T/${N}_sharp.json | cut -c1-200
S=$($PY -c "import json;print(json.load(open('$T/${N}_posa.json.scale.json'))['scale'])")
POS=$T/${N}_posa.json FSCALE=$S SHARP=$T/${N}_sharp.json $PY $G/tools/stitch50.py $X0 $Y0 $X1 $Y1 $T/$N.png 2>&1 | grep -v -i warn | tail -1
CX0=$(( X0 + 100 )); CY0=$(( Y0 + 100 )); CX1=$(( X1 - 100 )); CY1=$(( Y1 - 100 ))
$PY $G/tools/angle50.py $T/$N.png $X0 $Y0 $CX0 $CY0 $CX1 $CY1
$PY $G/tools/check50.py $T/$N.png $X0 $Y0 $X1 $Y1 1500
