#!/usr/bin/env bash
# Publish newly collected raw files to the private data repository (docs/DEPLOYMENT.md, "Sending collected files").
# Runs as the swimrisk user from swimrisk-publish.service. Only data/raw is published: the weather cache is
# re-fetchable and too large. Nothing is pushed unless the archive checks out.
set -euo pipefail

data="${SWIMRISK_DATA_DIR:?SWIMRISK_DATA_DIR must be set}"
cd "$data"

"${SWIMRISK_BIN:-/opt/swimrisk/app/engine/.venv/bin/swimrisk}" archive verify
git add raw
if git diff --cached --quiet; then
    echo "Nothing new to publish."
    exit 0
fi
count=$(git diff --cached --name-only -- raw | grep -vc '^raw/MANIFEST.jsonl$' || true)
git commit --quiet -m "Collected $count file(s), $(date -u +%Y-%m-%dT%H:%MZ)"
git push --quiet origin HEAD:main
echo "Published $count file(s)."
