#!/usr/bin/env bash
# Build download/sheet-happens.zip for the Claude app upload.
# The folder inside must be named exactly "sheet-happens" (= the skill name).
set -euo pipefail
cd "$(dirname "$0")/.."
rm -rf dist download/sheet-happens.zip && mkdir -p dist/stage/sheet-happens download
cp -r SKILL.md LICENSE README.md scripts samples dist/stage/sheet-happens/
find dist/stage -name '__pycache__' -prune -exec rm -rf {} +
(cd dist/stage && zip -qr ../../download/sheet-happens.zip sheet-happens)
rm -rf dist
echo "built download/sheet-happens.zip"
