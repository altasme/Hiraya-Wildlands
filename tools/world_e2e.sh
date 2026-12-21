#!/usr/bin/env bash
# Integrated encounter flow, end to end: a REAL local server (Postgres + API + realtime) and the REAL Godot WorldScene, driven through its
# buttons by client/src/world/world_e2e.gd. Scenarios: wild, npc, poi. Screenshots go to $OUT (default documentation/review/world_flow).
# Container/desktop render, software GL: proves the flow and layout, NOT device behaviour. Dev only: throwaway database, local ports.
# Needs: node (with the repo's deps), a running Postgres reachable with TEST_DATABASE_URL (superuser URL), xvfb-run, .tools Godot.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
ADMIN="${TEST_DATABASE_URL:?set TEST_DATABASE_URL to a superuser postgres URL}"
OUT="${OUT:-$ROOT/documentation/review/world_flow}"
GODOT="${GODOT_BIN:-$ROOT/.tools/Godot_v4.8-stable_linux.x86_64}"
DB="hiraya_e2e_$$"
API_PORT="${API_PORT:-3910}"; WS_PORT="${WS_PORT:-3911}"
mkdir -p "$OUT"
psql "$ADMIN" -qc "CREATE DATABASE $DB"
DBURL="$(node -e "const u=new URL(process.argv[1]);u.pathname='/$DB';console.log(u.toString())" "$ADMIN")"
cleanup() { [ -n "${API_PID:-}" ] && kill "$API_PID" 2>/dev/null || true; [ -n "${WS_PID:-}" ] && kill "$WS_PID" 2>/dev/null || true; psql "$ADMIN" -qc "DROP DATABASE IF EXISTS $DB WITH (FORCE)" >/dev/null 2>&1 || true; }
trap cleanup EXIT
export DATABASE_URL="$DBURL" ACCESS_TOKEN_SECRET="e2e-secret-e2e-secret-e2e-secret-e2e-0000" SANDBOX_WEBHOOK_SECRET="e2e-sandbox-secret-e2e-sandbox-0000"
(cd "$ROOT" && node server/db/migrate.ts >/dev/null)
(cd "$ROOT" && PORT=$API_PORT exec node server/apps/api/src/main.ts >"$OUT/api.log" 2>&1) & API_PID=$!
(cd "$ROOT" && PORT=$WS_PORT exec node server/apps/realtime/src/main.ts >"$OUT/realtime.log" 2>&1) & WS_PID=$!
for i in $(seq 1 40); do curl -sf "http://127.0.0.1:$API_PORT/health" >/dev/null 2>&1 && curl -sf "http://127.0.0.1:$WS_PORT/health" >/dev/null 2>&1 && break; sleep 0.5; done
(cd "$ROOT/client" && "$GODOT" --headless --import >/dev/null 2>&1) || true        # new class_name scripts and fonts need an import pass first
rc=0
for sc in ${SCENARIOS:-wild npc poi}; do
  case $sc in wild) X=12; Y=30;; npc) X=34; Y=51;; poi) X=85; Y=40;; esac
  EMAIL="$sc-$$@example.test"; PW="correct horse battery"
  curl -sf -X POST "http://127.0.0.1:$API_PORT/auth/register" -H 'content-type: application/json' -d "{\"email\":\"$EMAIL\",\"password\":\"$PW\"}" >/dev/null
  ACC="$(psql "$DBURL" -Atc "SELECT id FROM accounts WHERE email = '$EMAIL'")"
  # Tamer creation content is not final (KI-ENG-011), so the Tamer and a three-Beast party are inserted directly, as the server tests do.
  psql "$DBURL" -qc "INSERT INTO tamers (account_id, name, region_id, pos_x, pos_y) VALUES ('$ACC', 'E2E $sc', 'region_ph_01', $X, $Y)"
  for s in 1 2 3; do psql "$DBURL" -qc "INSERT INTO beasts (account_id, species_id, state, level, hp, ap_max, obtained_via) VALUES ('$ACC', 'beast_ph_0$s', 'tamed', 10, 9999, 6, 'starter')"; done
  [ "$sc" = poi ] && psql "$DBURL" -qc "INSERT INTO inventory (account_id, item_id, qty) VALUES ('$ACC', 'item_essence_capsule', 2)"
  set +e
  (cd "$ROOT/client" && HIRAYA_E2E_SCENARIO=$sc HIRAYA_UI_DEVICE_DENSITY="${DEVICE_DENSITY:-}" HIRAYA_E2E_EMAIL="$EMAIL" HIRAYA_E2E_PASSWORD="$PW" HIRAYA_SHOT_DIR="$OUT" HIRAYA_API_URL="http://127.0.0.1:$API_PORT" HIRAYA_WS_URL="ws://127.0.0.1:$WS_PORT/ws" \
    timeout 300 xvfb-run -a -s "-screen 0 ${RES:-1920x1080}x24" "$GODOT" --path . --rendering-driver opengl3 --resolution ${RES:-1920x1080} res://scenes/world_e2e.tscn 2>&1 | grep -E "^E2E |SCRIPT ERROR|Parse Error" | tee -a "$OUT/e2e.log")
  [ "${PIPESTATUS[0]}" -eq 0 ] || rc=1
  set -e
done
(cd "$ROOT" && git checkout -q client/assets 2>/dev/null; git clean -fq -- 'client/assets/*.import' 2>/dev/null) || true
grep -c "E2E FAIL" "$OUT/e2e.log" || true
exit $rc
