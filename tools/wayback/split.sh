#!/bin/sh
# Packs the files in wayback_downloads into several zips of at most about 25 MB each (upload limit is 30 MB).
# Run on Mac or Linux, in the same folder as wayback_downloads:  sh split.sh
set -eu
cd "$(dirname "$0")"
limit=$((25 * 1024 * 1024))
part=1; size=0; list=""
rm -f wayback_part*.zip
pack() { [ -n "$list" ] && (cd wayback_downloads && printf '%s\n' $list | zip -q "../wayback_part$part.zip" -@) && echo "made wayback_part$part.zip"; }
for f in $(ls wayback_downloads); do
  s=$(wc -c < "wayback_downloads/$f")
  if [ $size -gt 0 ] && [ $((size + s)) -gt $limit ]; then pack; part=$((part + 1)); size=0; list=""; fi
  list="$list $f"; size=$((size + s))
done
pack
echo "Done. Upload each wayback_part*.zip into the Claude chat (one or several at a time)."
