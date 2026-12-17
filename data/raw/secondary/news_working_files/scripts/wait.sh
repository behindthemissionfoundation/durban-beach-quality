#!/bin/bash
cd "$1"; while pgrep -f "scripts/ocr2 talbot" >/dev/null; do sleep 5; done; ls ocrout | wc -l
