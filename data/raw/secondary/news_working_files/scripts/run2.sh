#!/bin/bash
cd "$1"
ls talbot/* | while read f; do [ -s ocrout/$(basename $f).tsv ] || echo $f; done > todo.txt
./scripts/ocr2 $(awk 'NR%2' todo.txt) & ./scripts/ocr2 $(awk 'NR%2==0' todo.txt) & wait
