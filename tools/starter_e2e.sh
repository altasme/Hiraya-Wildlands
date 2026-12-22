#!/usr/bin/env bash
# Live-server check of the starter flow (D-ENG-052): a REAL local server (Postgres + API + realtime) and the REAL Godot Boot routing + StarterScreen
# + ApiClient over HTTP, headless. Dev only. EVERY scenario gets its own THROWAWAY database that is dropped at exit; the `payments_enabled`
# flag is switched on ONLY inside those throwaway databases (scenarios payments_on, pending_resume), never in any shared or real database.
# Needs: node, a running Postgres reachable with TEST_DATABASE_URL (superuser URL), psql, .tools Godot. Output: $OUT/starter_e2e.log.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
ADMIN="${TEST_DATABASE_URL:?set TEST_DATABASE_URL to a superuser postgres URL}"
OUT="${OUT:-$ROOT/documentation/review/starter_flow}"
GODOT="${GODOT_BIN:-$ROOT/.tools/Godot_v4.8-stable_linux.x86_64}"
API_PORT="${API_PORT:-3920}"; WS_PORT="${WS_PORT:-3921}"
mkdir -p "$OUT"; : > "$OUT/starter_e2e.log"
(cd "$ROOT/client" && "$GODOT" --headless --import >/dev/null 2>&1; "$GODOT" --headless --import >/dev/null 2>&1) || true
rc=0
for sc in ${SCENARIOS:-payments_off free_starter payments_on pending_resume returning}; do
  DB="hiraya_starter_${sc}_$$"
  psql "$ADMIN" -qc "CREATE DATABASE $DB"
  DBURL="$(node -e "const u=new URL(process.argv[1]);u.pathname='/$DB';console.log(u.toString())" "$ADMIN")"
  API_PID=""; WS_PID=""
  cleanup() { [ -n "$API_PID" ] && kill "$API_PID" 2>/dev/null || true; [ -n "$WS_PID" ] && kill "$WS_PID" 2>/dev/null || true; psql "$ADMIN" -qc "DROP DATABASE IF EXISTS $DB WITH (FORCE)" >/dev/null 2>&1 || true; }
  trap cleanup EXIT
  export DATABASE_URL="$DBURL" ACCESS_TOKEN_SECRET="e2e-secret-e2e-secret-e2e-secret-e2e-0000" SANDBOX_WEBHOOK_SECRET="e2e-sandbox-secret-e2e-sandbox-0000" SANDBOX_PAYMENTS=1
  (cd "$ROOT" && node server/db/migrate.ts >/dev/null)
  KITDIR=""
  if [ "$sc" = payments_on ]; then   # TEST COPY of data/ with the approved kit values, so the grant can be seen live; the real data/ is untouched (DES supplies the real file)
    KITDIR="$(mktemp -d)"; cp -r "$ROOT/data/." "$KITDIR/"
    printf '{"grant_id":"starter_kit_v1","items":[{"item_id":"item_essence_capsule","qty":3},{"item_id":"item_healing_potion","qty":1}]}\n' > "$KITDIR/economy/starter_kit.json"
    export DATA_DIR="$KITDIR"
  else unset DATA_DIR; fi
  case $sc in payments_on|pending_resume) psql "$DBURL" -qc "UPDATE feature_flags SET enabled = true WHERE key = 'payments_enabled'";; esac
  (cd "$ROOT" && PORT=$API_PORT exec node server/apps/api/src/main.ts >"$OUT/api_$sc.log" 2>&1) & API_PID=$!
  (cd "$ROOT" && PORT=$WS_PORT exec node server/apps/realtime/src/main.ts >"$OUT/realtime_$sc.log" 2>&1) & WS_PID=$!
  for i in $(seq 1 40); do curl -sf "http://127.0.0.1:$API_PORT/health" >/dev/null 2>&1 && curl -sf "http://127.0.0.1:$WS_PORT/health" >/dev/null 2>&1 && break; sleep 0.5; done
  EMAIL="$sc-$$@example.test"; PW="correct horse battery"
  curl -sf -X POST "http://127.0.0.1:$API_PORT/auth/register" -H 'content-type: application/json' -d "{\"email\":\"$EMAIL\",\"password\":\"$PW\"}" >/dev/null
  if [ "$sc" = returning ]; then
    ACC="$(psql "$DBURL" -Atc "SELECT id FROM accounts WHERE email = '$EMAIL'")"
    psql "$DBURL" -qc "INSERT INTO tamers (account_id, name, region_id, pos_x, pos_y) VALUES ('$ACC', 'E2E returning', 'region_ph_01', 48, 51)"
    psql "$DBURL" -qc "INSERT INTO beasts (account_id, species_id, state, level, hp, ap_max, obtained_via) VALUES ('$ACC', 'beast_ph_01', 'tamed', 1, 11, 4, 'starter')"
  fi
  set +e
  (cd "$ROOT/client" && HIRAYA_E2E_SCENARIO=$sc HIRAYA_E2E_EMAIL="$EMAIL" HIRAYA_E2E_PASSWORD="$PW" HIRAYA_API_URL="http://127.0.0.1:$API_PORT" HIRAYA_WS_URL="ws://127.0.0.1:$WS_PORT" \
    timeout 120 "$GODOT" --headless --path . res://scenes/starter_e2e.tscn 2>&1 | grep -E "^E2E|^\[reason\]" | tee -a "$OUT/starter_e2e.log")
  [ "${PIPESTATUS[0]}" -eq 0 ] || rc=1
  if [ "$sc" = payments_on ]; then
    GOT="$(psql "$DBURL" -Atc "SELECT string_agg(item_id || '=' || qty, ',' ORDER BY item_id) FROM inventory")"
    ROWS="$(psql "$DBURL" -Atc "SELECT count(*) FROM item_grants")"
    if [ "$GOT" = "item_essence_capsule=3,item_healing_potion=1" ] && [ "$ROWS" = 2 ]; then echo "E2E PASS: kit granted once after fulfilment (inventory $GOT, $ROWS grant rows)" | tee -a "$OUT/starter_e2e.log"
    else echo "E2E FAIL: kit (inventory '$GOT', grant rows '$ROWS')" | tee -a "$OUT/starter_e2e.log"; rc=1; fi
  fi
  [ -n "$KITDIR" ] && rm -rf "$KITDIR"
  set -e
  cleanup; trap - EXIT; API_PID=""; WS_PID=""
done
(cd "$ROOT" && git clean -fq -- "client/assets/*.import" "client/assets/**/*.import" 2>/dev/null) || true   # generated import files only; never touches tracked or edited assets
echo "failures: $(grep -c 'E2E FAIL' "$OUT/starter_e2e.log" || true)"
exit $rc
