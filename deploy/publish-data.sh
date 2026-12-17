#!/usr/bin/env bash
# Publish newly collected raw files to the private data repository (docs/DEPLOYMENT.md, "Sending collected files").
# Runs as the swimrisk user from swimrisk-publish.service. Publishes data/raw and the weather cache (data/cache, which
# the data repository's .gitignore leaves out, so it is added with -f), so that the development copy can train on the
# same weather. Nothing is pushed unless the archive checks out.
set -euo pipefail

data="${SWIMRISK_DATA_DIR:?SWIMRISK_DATA_DIR must be set}"
cd "$data"

"${SWIMRISK_BIN:-/opt/swimrisk/app/engine/.venv/bin/swimrisk}" archive verify
git add raw
if [ -f cache/MANIFEST.jsonl ]; then
    git add -f cache
fi
if git diff --cached --quiet; then
    echo "Nothing new to publish."
    exit 0
fi
count=$(git diff --cached --name-only -- raw cache | grep -vc '/MANIFEST.jsonl$' || true)
git commit --quiet -m "Collected $count file(s), $(date -u +%Y-%m-%dT%H:%MZ)"
git push --quiet origin HEAD:main
echo "Published $count file(s)."
