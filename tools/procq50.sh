#!/bin/bash
# procq50.sh N x0 y0 x1 y1 : unpack 1986 50x archive N, write quarter-scale JPEGs (tiles86/q/aN/fIII.jpg) of the frames
# covering metal box x0..x1 × y0..y1, then delete the raws.
set -e
G=$(cd "$(dirname "$0")/.." && pwd);N=$1;  T=${GIME_SCRATCH:-$G/scratch}/t50/q$N
A="$G/1986 GIME/gime86metal50x$N.7z"
keep=$("$G/.venv/bin/python" -I "$G/tools/tiles86.py" $2 $3 $4 $5 | awk -v n=$N -F'[][]' '$0 ~ "^"n" \\[" {print $2}' | tr -d ' ')
[ -n "$keep" ] || { echo "archive $N: no frames in box"; exit 0; }
mkdir -p "$T" "$G/tiles86/q/a$N"; cd "$T"; 7zz x -y "$A" >/dev/null
i=0; n=0
for f in $(ls *.CR3 | sort); do
  if echo ",$keep," | grep -q ",$i,"; then printf -v ii "%03d" $i; o="$G/tiles86/q/a$N/f$ii.jpg"
    [ -f "$o" ] || { sips -s format jpeg -s formatOptions 92 -Z 1560 $f --out "$o" >/dev/null 2>&1; n=$((n+1)); }; fi
  i=$((i+1))
done
cd /; rm -rf "$T"; echo "archive $N: $n new quarter frames"
