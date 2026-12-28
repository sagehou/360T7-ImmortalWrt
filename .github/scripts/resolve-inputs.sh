#!/usr/bin/env bash
set -euo pipefail
git clone --depth 1 --branch "$REPO_BRANCH" "$REPO_URL" source
upstream=$(git -C source rev-parse HEAD)
echo "upstream=$upstream" >> "$GITHUB_OUTPUT"
echo "UPSTREAM=$upstream" >> "$GITHUB_ENV"
if [ -f feeds.conf.default ]; then cp feeds.conf.default source/; fi
(cd source && bash ../diy-part1.sh)
python3 .github/scripts/lock-feeds.py source/feeds.conf.default > feeds.lock
cat feeds.lock
