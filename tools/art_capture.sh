#!/usr/bin/env bash
# ART capture utility (T3, director-approved 2026-12-23). Runs a Godot scene under Xvfb with the pinned editor and writes a screenshot or video.
# Usage:
#   tools/art_capture.sh check                         import the project headless + run validate_assets (run before every ART asset commit, T4)
#   tools/art_capture.sh shot  SCENE OUT.png [FRAMES] [-- scene args]   one real engine frame (default frame 60)
#   tools/art_capture.sh video SCENE OUT.mp4 [FRAMES] [-- scene args]   FRAMES frames at 30 fps (default 90); mp4 needs ffmpeg, else .avi is kept
# SCENE is a res:// path, e.g. res://src/art_test/atlas_swatch.tscn, or "-" to run the project main scene with scene args (e.g. -- --town-test --view17x9).
# Software GL (Mesa) in a container: output proves composition and layout, NOT device speed. Movie Maker renders 1920x1080 and ignores --resolution.
# Env: GODOT_BIN overrides the editor path. Exit codes: 0 ok, 2 usage, 3 missing tool, 4 Godot or validator failed, 5 no frame produced.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
GODOT="${GODOT_BIN:-$ROOT/.tools/Godot_v4.8-stable_linux.x86_64}"
die() { echo "art_capture: $2" >&2; exit "$1"; }
[[ -x "$GODOT" ]] || die 3 "Godot not found at $GODOT; run tools/setup_godot.sh first"
cleanup_imports() { (cd "$ROOT" && git clean -fq -- "client/assets/*.import" "client/assets/**/*.import" 2>/dev/null) || true; }   # generated, untracked; same as art_review.sh
import_project() { (cd "$ROOT/client" && "$GODOT" --headless --import >/dev/null 2>&1; "$GODOT" --headless --import >/dev/null 2>&1) || true; }
MODE="${1:-}"; [[ -n "$MODE" ]] || die 2 "usage: art_capture.sh check | shot SCENE OUT.png [FRAMES] | video SCENE OUT.mp4 [FRAMES]"
shift || true
if [[ "$MODE" == check ]]; then
  import_project; cleanup_imports   # the validator counts generated .import files as unlicensed assets, so remove them first
  (cd "$ROOT" && node tools/validate_assets/cli.ts) || { cleanup_imports; die 4 "validate_assets reported errors"; }
  cleanup_imports; echo "art_capture check: OK"; exit 0
fi
[[ "$MODE" == shot || "$MODE" == video ]] || die 2 "unknown mode $MODE"
SCENE="${1:-}"; OUT="${2:-}"; [[ -n "$SCENE" && -n "$OUT" ]] || die 2 "need SCENE and OUT"; shift 2
FRAMES=$([[ "$MODE" == shot ]] && echo 60 || echo 90)
if [[ "${1:-}" =~ ^[0-9]+$ ]]; then FRAMES="$1"; shift; fi
[[ "${1:-}" == "--" ]] && shift
command -v xvfb-run >/dev/null || die 3 "xvfb-run missing"
mkdir -p "$(dirname "$OUT")"; TMP="$(mktemp -d)"; trap 'rm -rf "$TMP"; cleanup_imports' EXIT
import_project
SC=(); [[ "$SCENE" != "-" ]] && SC=("$SCENE")
if ! timeout 600 xvfb-run -a -s "-screen 0 1920x1080x24" "$GODOT" --path "$ROOT/client" --rendering-driver opengl3 --write-movie "$TMP/f.png" --fixed-fps 30 --quit-after "$FRAMES" "${SC[@]}" ${1:+--} "$@" > "$TMP/log.txt" 2>&1; then
  tail -20 "$TMP/log.txt" >&2; die 4 "Godot failed (log above)"
fi
grep -E "SCRIPT ERROR|ERROR:" "$TMP/log.txt" | head -5 >&2 || true
if [[ "$MODE" == shot ]]; then
  F="$(ls "$TMP"/f*.png 2>/dev/null | tail -1)"; [[ -n "$F" ]] || die 5 "no frame produced"
  cp "$F" "$OUT"; echo "art_capture: wrote $OUT (frame $(basename "$F"))"
else
  [[ -f "$TMP/f.png" || -n "$(ls "$TMP"/f*.png 2>/dev/null | head -1)" ]] || die 5 "no frames produced"
  if command -v ffmpeg >/dev/null; then
    ffmpeg -loglevel error -y -framerate 30 -i "$TMP/f%08d.png" -c:v libx264 -pix_fmt yuv420p "$OUT" && echo "art_capture: wrote $OUT"
  else
    mkdir -p "${OUT%.*}_frames"; cp "$TMP"/f*.png "${OUT%.*}_frames/"; echo "art_capture: no ffmpeg; frames in ${OUT%.*}_frames/"
  fi
fi
