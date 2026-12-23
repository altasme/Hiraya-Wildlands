#!/usr/bin/env bash
# D1 Godot journey driver runner. Starts a REAL local server (Postgres database, API, realtime) with the demo taming switch ON in a non-production environment
# (HIRAYA_ENV=demo) and plays one run with the REAL Godot client through client/src/world/d1_journey.gd.
#   journey:   tools/d1_godot_journey.sh journey <starter beast_ph_01|02|03> [label]          (nine steps, ~30-60 min real time: recovery timers are real)
#   negative:  tools/d1_godot_journey.sh negative <l10|l4|l5> <perm 0-5> [label]               (one Warden fight with a seeded team)
#   switch:    tools/d1_godot_journey.sh switch                                                (demo taming switch OFF and production start protection, against the real API)
# Needs: node (repo deps), Postgres reachable with TEST_DATABASE_URL (superuser URL), xvfb-run, ffmpeg, .tools Godot. Output: $OUT (default build/d1_godot/<label>).
# Dev/review only: throwaway database, local ports. This is a scripted player, not a human playthrough; Linux software GL, not device or Windows behaviour.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
MODE="${1:?mode: journey | negative | switch}"; shift
ADMIN="${TEST_DATABASE_URL:?set TEST_DATABASE_URL to a superuser postgres URL}"
GODOT="${GODOT_BIN:-$ROOT/.tools/Godot_v4.8-stable_linux.x86_64}"
KIT_NOTE="demo kit (5 capsules + 1 potion) because DEMO_TAMING=1"
case $MODE in
  journey) STARTER="${1:?starter species}"; LABEL="${2:-journey_${STARTER#beast_ph_}}";;
  negative) NEG="${1:?l10|l4|l5}"; PERM="${2:?perm 0-5}"; LABEL="${3:-neg_${NEG}_p${PERM}}";;
  switch) LABEL="switch";;
esac
OUT="${OUT:-$ROOT/build/d1_godot/$LABEL}"; mkdir -p "$OUT"
RUNID="$$_$RANDOM"
DB="hiraya_d1_$RUNID"
API_PORT="${API_PORT:-$((20000 + RANDOM % 10000))}"; WS_PORT="$((API_PORT + 1))"
psql "$ADMIN" -qc "CREATE DATABASE $DB"
DBURL="$(node -e "const u=new URL(process.argv[1]);u.pathname='/$DB';console.log(u.toString())" "$ADMIN")"
cleanup() { [ -n "${API_PID:-}" ] && kill "$API_PID" 2>/dev/null || true; [ -n "${WS_PID:-}" ] && kill "$WS_PID" 2>/dev/null || true; psql "$ADMIN" -qc "DROP DATABASE IF EXISTS $DB WITH (FORCE)" >/dev/null 2>&1 || true; }
trap cleanup EXIT
export DATABASE_URL="$DBURL" ACCESS_TOKEN_SECRET="d1-secret-d1-secret-d1-secret-d1-secret-00" SANDBOX_WEBHOOK_SECRET="d1-sandbox-secret-d1-sandbox-secret-00"
SWITCH=1; [ "$MODE" = switch ] && SWITCH=0
(cd "$ROOT" && node server/db/migrate.ts >/dev/null)
(cd "$ROOT" && PORT=$API_PORT HIRAYA_ENV=demo NODE_ENV=demo DEMO_TAMING=$SWITCH exec node server/apps/api/src/main.ts >"$OUT/api.log" 2>&1) & API_PID=$!
(cd "$ROOT" && PORT=$WS_PORT HIRAYA_ENV=demo NODE_ENV=demo exec node server/apps/realtime/src/main.ts >"$OUT/realtime.log" 2>&1) & WS_PID=$!
for i in $(seq 1 60); do curl -sf "http://127.0.0.1:$API_PORT/health" >/dev/null 2>&1 && curl -sf "http://127.0.0.1:$WS_PORT/health" >/dev/null 2>&1 && break; sleep 0.5; done
API="http://127.0.0.1:$API_PORT"
EMAIL="d1-$RUNID@example.test"; PW="correct horse battery"
if [ "$MODE" = switch ]; then
  # switch OFF: register, claim a starter, and the demo-taming call is refused; then production configuration must refuse to start.
  R="$(curl -s -X POST "$API/auth/register" -H 'content-type: application/json' -d "{\"email\":\"$EMAIL\",\"password\":\"$PW\"}")"
  TOKEN="$(node -e "console.log(JSON.parse(process.argv[1]).accessToken)" "$R")"
  curl -s -o /dev/null -X POST "$API/tamer" -H "authorization: Bearer $TOKEN" -H 'content-type: application/json' -d '{"name":"SwitchOff","appearance":{"body_type":"body_ph_01","skin_tone":"skin_ph_01","hair_style":"hair_ph_01","hair_color":"color_ph_01","outfit":"outfit_ph_01"}}'
  curl -s -o /dev/null -X POST "$API/starters/claim" -H "authorization: Bearer $TOKEN" -H 'content-type: application/json' -d '{"speciesId":"beast_ph_01"}'
  BID="$(curl -s "$API/beasts" -H "authorization: Bearer $TOKEN" | node -e "let s='';process.stdin.on('data',d=>s+=d).on('end',()=>console.log(JSON.parse(s).beasts[0].id))")"
  {
    echo "GET /beasts demoTaming flag: $(curl -s "$API/beasts" -H "authorization: Bearer $TOKEN" | node -e "let s='';process.stdin.on('data',d=>s+=d).on('end',()=>console.log(JSON.parse(s).demoTaming))")"
    echo "POST /beasts/:id/demo-tame with the switch OFF: $(curl -s -w ' HTTP %{http_code}' -X POST "$API/beasts/$BID/demo-tame" -H "authorization: Bearer $TOKEN")"
    echo "Starter kit with the switch OFF (shipped kit): $(psql "$DBURL" -Atc "select string_agg(item_id||'='||qty, ', ') from inventory")"
    set +e
    PORT=$((API_PORT + 5)) HIRAYA_ENV=production NODE_ENV=production DEMO_TAMING=1 timeout 20 node "$ROOT/server/apps/api/src/main.ts" >"$OUT/prod_start.log" 2>&1; RC=$?
    set -e
    echo "API start with HIRAYA_ENV=production NODE_ENV=production DEMO_TAMING=1: exit code $RC (expected 1, refuses to start)"; tail -2 "$OUT/prod_start.log"
    set +e
    PORT=$((API_PORT + 6)) HIRAYA_ENV=local NODE_ENV=production DEMO_TAMING=1 timeout 20 node "$ROOT/server/apps/api/src/main.ts" >"$OUT/prod_start2.log" 2>&1; RC2=$?
    set -e
    echo "API start with HIRAYA_ENV=local NODE_ENV=production DEMO_TAMING=1: exit code $RC2 (expected 1)"; tail -1 "$OUT/prod_start2.log"
  } | tee "$OUT/switch_results.txt"
  exit 0
fi
(cd "$ROOT/client" && "$GODOT" --headless --import >/dev/null 2>&1) || true
if [ "$MODE" = negative ]; then
  case $NEG in l10) LEVELS=10;; l4) LEVELS=4,4,4;; l5) LEVELS=5,5,5;; esac
  node "$ROOT/tools/d1_seed_negative.ts" "$API" "$DBURL" "$EMAIL" "$PW" "$LEVELS" >"$OUT/seed.log"
fi
rc=0
(cd "$ROOT/client" && HIRAYA_D1_MODE="$MODE" HIRAYA_D1_LABEL="$LABEL" HIRAYA_D1_STARTER="${STARTER:-}" HIRAYA_D1_NEG="${NEG:-}" HIRAYA_D1_PERM="${PERM:-}" \
  HIRAYA_D1_EMAIL="$EMAIL" HIRAYA_D1_PASSWORD="$PW" HIRAYA_D1_DATA="$ROOT/data" HIRAYA_D1_OUT="$OUT" HIRAYA_API_URL="$API" HIRAYA_WS_URL="ws://127.0.0.1:$WS_PORT/ws" \
  timeout "${RUN_TIMEOUT:-7200}" xvfb-run -a -s "-screen 0 1920x1080x24" "$GODOT" --path . --rendering-driver opengl3 --resolution 1920x1080 res://scenes/d1_journey.tscn 2>&1 | grep -E "^J |SCRIPT ERROR|ERROR:" > "$OUT/godot.log") || rc=$?
# server-side state after the run (what the database says, to compare with what the client showed)
{
  echo "== item grants (the starter kit, one record per item) =="; psql "$DBURL" -Atc "select grant_id, item_id, qty from item_grants order by item_id" || true
  echo "== inventory at the end =="; psql "$DBURL" -Atc "select item_id, qty from inventory order by item_id" || true
  echo "== beasts =="; psql "$DBURL" -Atc "select species_id, state, level, obtained_via, hp from beasts order by created_at" || true
  echo "== world flags =="; psql "$DBURL" -Atc "select key from world_flags" || true
  echo "== npc state =="; psql "$DBURL" -Atc "select npc_id, defeats from npc_state" || true
  echo "== purchases / ledger rows (must be 0 and 0: no payment, no reward) =="; psql "$DBURL" -Atc "select (select count(*) from purchases), (select count(*) from ledger_txn)" || true
  echo "== payments_enabled flag =="; psql "$DBURL" -Atc "select enabled from feature_flags where key='payments_enabled'" || true
} > "$OUT/server_state.txt" 2>&1
# time-lapse recording of the viewport (one frame every 3 s of real time, 10 fps playback = 30x)
if ls "$OUT/${LABEL}_frames/"*.jpg >/dev/null 2>&1; then
  ffmpeg -loglevel error -y -framerate 10 -i "$OUT/${LABEL}_frames/%05d.jpg" -c:v libx264 -pix_fmt yuv420p -crf 30 "$OUT/${LABEL}_timelapse.mp4" || true
fi
{ echo "label=$LABEL mode=$MODE commit=$(cd "$ROOT" && git rev-parse --short HEAD) godot=$("$GODOT" --version 2>/dev/null | head -1) data=$KIT_NOTE rc=$rc"; } > "$OUT/run_info.txt"
(cd "$ROOT" && git checkout -q client/assets 2>/dev/null; git clean -fq -- 'client/assets/*.import' 'client/assets/**/*.import' 2>/dev/null) || true
grep -c "^J FAIL" "$OUT/godot.log" || true
exit $rc
