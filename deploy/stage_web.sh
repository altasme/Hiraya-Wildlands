#!/bin/sh
# Puts a Godot Web export in place for the proxy (D-ENG-069). Usage: deploy/stage_web.sh <export-dir> [web-dir]
# The proxy serves WEB_DIR read-only and revalidates every load, so this needs no restart. The new files are copied beside the live directory first and
# then swapped in by rename, so a visitor never gets half of an old build and half of a new one. The previous build is kept as <web-dir>.prev (one step back).
set -eu
src="${1:?usage: stage_web.sh <export-dir> [web-dir]}"
dest="${2:-${WEB_DIR:-./build/web}}"
[ -f "$src/index.html" ] && [ -f "$src/index.wasm" ] && [ -f "$src/index.pck" ] || { echo "stage_web: $src is not a Godot Web export (index.html/.wasm/.pck missing)" >&2; exit 1; }
new="$dest.new.$$"
mkdir -p "$new"
cp -R "$src"/. "$new"/
if [ -d "$dest" ]; then
  [ -d "$dest.prev" ] && mv "$dest.prev" "$dest.prev.gone.$$"
  mv "$dest" "$dest.prev"
fi
mv "$new" "$dest"
echo "stage_web: $(ls "$dest" | wc -l) files now in $dest (previous build kept in $dest.prev)"
