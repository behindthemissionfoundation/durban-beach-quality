#!/bin/sh
cd "$1"; rm -rf small; mkdir -p ocrout
one(){ o=ocrout/$(basename "$1").tsv; [ -s "$o" ] || ./scripts/ocr "$1" > "$o"; }
ls talbot/*.* | awk 'NR%2==0' | while read f; do one "$f"; done &
ls talbot/*.* | awk 'NR%2==1' | while read f; do one "$f"; done &
wait; echo done > ocrout.DONE
