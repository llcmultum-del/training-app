#!/usr/bin/env bash
# Stamp a new version before committing an update.
# Installed apps compare version.json with the version built into index.html
# and refresh themselves when they differ.
set -euo pipefail
cd "$(dirname "$0")/.."
V="$(date -u +%Y%m%d.%H%M%S)"
sed -i -E "s/const APP_VERSION='[^']*';/const APP_VERSION='$V';/" index.html
sed -i -E "s/const CACHE = 'training-log-[^']*';/const CACHE = 'training-log-$V';/" sw.js
printf '{"v":"%s"}\n' "$V" > version.json
echo "Version $V"
