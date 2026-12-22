#!/usr/bin/env bash
# ENG art review: approved vs Batch 1 candidate battlers in the REAL battle scene, side by side (director 2026-12-22, priority 2).
# Needs xvfb-run, .tools Godot, python3 + Pillow. Usage: tools/art_review.sh OUT_DIR   (RES=1640x720 or 1920x1080, default 1640x720)
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"; OUT="${1:?out dir}"; RES="${RES:-1640x720}"; GODOT="${GODOT_BIN:-$ROOT/.tools/Godot_v4.8-stable_linux.x86_64}"
mkdir -p "$OUT"
(cd "$ROOT/client" && "$GODOT" --headless --import >/dev/null 2>&1; "$GODOT" --headless --import >/dev/null 2>&1) || true   # the review reads imported textures
# Every Beast appears in every row: six layouts (then two stress layouts: the four largest Class L Beasts in all rows, and the three widest Beasts) of three Beasts per side (player | enemy), then the same three layouts rotated.
LAYOUTS=("beast_ph_01,beast_ph_02,beast_ph_03|beast_ph_04,beast_ph_05,beast_ph_06"
         "beast_ph_07,beast_ph_08,beast_ph_01|beast_ph_02,beast_ph_03,beast_ph_04"
         "beast_ph_05,beast_ph_06,beast_ph_07|beast_ph_08,beast_ph_01,beast_ph_02"
         "beast_ph_03,beast_ph_04,beast_ph_05|beast_ph_06,beast_ph_07,beast_ph_08"
         "beast_ph_08,beast_ph_07,beast_ph_06|beast_ph_05,beast_ph_04,beast_ph_03"
         "beast_ph_02,beast_ph_08,beast_ph_04|beast_ph_06,beast_ph_01,beast_ph_07"
         "beast_ph_07,beast_ph_08,beast_ph_07|beast_ph_08,beast_ph_07,beast_ph_08"
         "beast_ph_04,beast_ph_06,beast_ph_02|beast_ph_02,beast_ph_04,beast_ph_06")
: > "$OUT/review_${RES}.log"
n=0
for L in "${LAYOUTS[@]}"; do
  n=$((n+1))
  for V in approved candidate; do
    echo "== layout $n variant $V : $L" >> "$OUT/review_${RES}.log"
    HIRAYA_REVIEW_LAYOUT="$L" HIRAYA_REVIEW_VARIANT="$V" HIRAYA_REVIEW_OUT="$OUT/L${n}_${V}_${RES}.png" \
      timeout 120 xvfb-run -a -s "-screen 0 ${RES}x24" "$GODOT" --path "$ROOT/client" --rendering-driver opengl3 --resolution "$RES" res://scenes/art_review.tscn 2>&1 | grep -E "^REVIEW|SCRIPT ERROR|Parse Error" >> "$OUT/review_${RES}.log" || true
  done
  python3 - "$OUT/L${n}_approved_${RES}.png" "$OUT/L${n}_candidate_${RES}.png" "$OUT/compare_L${n}_${RES}.png" <<'PY'
import sys
from PIL import Image, ImageDraw
a, c = Image.open(sys.argv[1]).convert("RGB"), Image.open(sys.argv[2]).convert("RGB")
w, h = a.size
o = Image.new("RGB", (w * 2 + 12, h + 34), (20, 20, 20))
o.paste(a, (0, 34)); o.paste(c, (w + 12, 34))
d = ImageDraw.Draw(o); d.text((8, 10), "APPROVED (client/assets/beasts)", fill=(255, 255, 255)); d.text((w + 20, 10), "CANDIDATE Batch 1 (NOT approved)", fill=(255, 216, 106))
o.save(sys.argv[3])
PY
done
(cd "$ROOT" && git clean -fq -- "client/assets/*.import" "client/assets/**/*.import" 2>/dev/null) || true
echo "wrote $OUT"
