#!/bin/bash
# proc50.sh N : unpack 1986 50x archive N into scratch, make 780px thumbnails of every frame,
# keep full-resolution 16-bit TIFFs of frames listed by tiles86.py for the SRAM/ROM region, then delete the raw frames.
set -e
G=$(cd "$(dirname "$0")/.." && pwd);N=$1;  T=${GIME_SCRATCH:-$G/scratch}/t50/x$N
A="$G/1986 GIME/gime86metal50x$N.7z"
[ -f "$A" ] || { echo "archive $N missing"; exit 1; }
mkdir -p "$T" "$G/tiles86/thumbs/a$N" "$G/tiles86/full/a$N"
cd "$T"; 7zz x -y "$A" >/dev/null
keep=$("$G/.venv/bin/python" -I "$G/tools/tiles86.py" 16300 3000 25400 10000 | awk -v n=$N -F'[][]' '$0 ~ "^"n" \\[" {print $2}' | tr -d ' ')
i=0
for f in $(ls *.CR3 | sort); do
  b=$(basename $f .CR3)
  [ -f "$G/tiles86/thumbs/a$N/$b.jpg" ] || sips -s format jpeg -Z 780 $f --out "$G/tiles86/thumbs/a$N/$b.jpg" >/dev/null 2>&1
  if echo ",$keep," | grep -q ",$i,"; then
    printf -v ii "%03d" $i
    [ -f "$G/tiles86/full/a$N/f$ii.tif" ] || sips -s format tiff $f --out "$G/tiles86/full/a$N/f$ii.tif" >/dev/null 2>&1
  fi
  i=$((i+1))
done
cd /; rm -rf "$T"
echo "archive $N done: $(ls $G/tiles86/thumbs/a$N | wc -l) thumbs, $(ls $G/tiles86/full/a$N | wc -l) full"
