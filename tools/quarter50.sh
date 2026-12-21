#!/bin/bash
# Make quarter-scale (1560x1040) JPEGs of the full-res 50x frames.
G=$(cd "$(dirname "$0")/.." && pwd)
for d in $G/tiles86/full/a*; do a=$(basename $d); mkdir -p $G/tiles86/q/$a
  for f in $d/*.tif; do o=$G/tiles86/q/$a/$(basename $f .tif).jpg; [ -f $o ] || sips -s format jpeg -s formatOptions 92 -Z 1560 $f --out $o >/dev/null 2>&1; done; done
echo "quarter: $(ls $G/tiles86/q/*/ | grep -c jpg) frames"
