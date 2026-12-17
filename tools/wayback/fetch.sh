#!/bin/sh
# Downloads the archived eThekwini results that the Internet Archive will not send to our cloud machine.
# Run on your own Mac or Linux computer:  sh fetch.sh
# It only reads public archive pages, waits between downloads, and makes wayback_downloads.zip for you to upload.
set -eu
cd "$(dirname "$0")"
mkdir -p wayback_downloads
while IFS= read -r url; do
  [ -z "$url" ] && continue
  stamp=$(printf '%s' "$url" | sed -E 's#^https://web.archive.org/web/([0-9]+)id_/.*#\1#')
  name=$(printf '%s' "$url" | sed -E 's#^https://web.archive.org/web/[0-9]+id_/https?://##; s#[^A-Za-z0-9.]+#_#g')
  out="wayback_downloads/${stamp}__${name}"
  if [ -s "$out" ]; then echo "have   $out"; continue; fi
  echo "fetch  $url"
  curl -fsSL --retry 3 --retry-delay 10 -o "$out" "$url" || { echo "FAILED $url"; rm -f "$out"; }
  sleep 4
done < urls.txt
zip -qr wayback_downloads.zip wayback_downloads
echo "Done. Upload wayback_downloads.zip into the Claude chat."
