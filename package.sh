#!/usr/bin/env bash
set -euo pipefail

uv sync
uv pip install mazegenerator-00001/mazegenerator-2.1.0-py3-none-any.whl
uv run pyinstaller --clean --noconfirm pac-man.spec

cp config.json dist/pac-man/config.json
cp INSTRUCTIONS.txt dist/pac-man/INSTRUCTIONS.txt

(cd dist && rm -f pac-man-linux.zip && zip -r pac-man-linux.zip pac-man)
echo "Package created: dist/pac-man-linux.zip"