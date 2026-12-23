#!/usr/bin/env bash
# DES one-command validation (D-DES-092). Read-only on data; writes nothing to the repo.
# Usage: tools/des_check/des_check.sh [--client] [--server]
#   default : data validation, world validation, asset validation, DES world checks (331 + 70), content gate        (seconds, no services)
#   --client: also the Godot client suite (GdUnit4, headless; needs `tools/setup_godot.sh` once)                       (about 5 min)
#   --walk  : also the DES world acceptance walks (world_walk.test.ts, encounter_rates.test.ts; needs TEST_DATABASE_URL), about 20 s
#   --server: also the full server suite (needs Postgres: TEST_DATABASE_URL, REQUIRE_DB=1 is set here)                (about 20 s)
# Proof level of a pass: automated (data, client unit/scene tests, server tests). It is not a Godot journey, human play or Android.
set -uo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"; cd "$ROOT"
CLIENT=0; SERVER=0; WALK=0; for a in "$@"; do case $a in --client) CLIENT=1;; --server) SERVER=1;; --walk) WALK=1;; *) echo "unknown option $a" >&2; exit 2;; esac; done
fail=0; run() { local name="$1"; shift; printf '%-34s' "$name"; if out=$("$@" 2>&1); then echo "PASS  $(echo "$out" | tail -1 | cut -c1-90)"; else echo "FAIL"; echo "$out" | tail -15; fail=1; fi; }
run "validate:data"            npm run -s validate:data
run "validate:world"           npm run -s validate:world
run "validate:assets"          npm run -s validate:assets
if [[ -f documentation/design/world/art_systems/check_all.sh ]]; then run "DES world checks (v2 + v1)" bash -c "bash documentation/design/world/art_systems/check_all.sh 2>&1 | grep -a RESULT | tr '\n' ' '; bash documentation/design/world/art_systems/check_all.sh >/dev/null 2>&1"; fi
run "VS-1 content gate (data)" python3 -B -I tools/des_check/content_gate.py "$ROOT"
if [[ $WALK -eq 1 ]]; then
  : "${TEST_DATABASE_URL:?set TEST_DATABASE_URL to a superuser postgres URL}"
  run "DES walks, encounters, Scout cone" env REQUIRE_DB=1 npx vitest run tools/des_check/world_walk.test.ts tools/des_check/encounter_rates.test.ts tools/des_check/scout_sight.test.ts tools/des_check/npc_tile_rule.test.ts tools/des_check/wild_cap_contract.test.ts
fi
if [[ $SERVER -eq 1 ]]; then
  : "${TEST_DATABASE_URL:?set TEST_DATABASE_URL to a superuser postgres URL}"
  run "server suite" env REQUIRE_DB=1 npx vitest run
fi
if [[ $CLIENT -eq 1 ]]; then
  G="${GODOT_BIN:-$ROOT/.tools/Godot_v4.8-stable_linux.x86_64}"; [[ -x "$G" ]] || { echo "Godot missing: run tools/setup_godot.sh" >&2; exit 2; }
  (cd client && "$G" --headless --import >/dev/null 2>&1)
  run "client suite (GdUnit4)" bash -c "cd client && GODOT_BIN='$G' ./addons/gdUnit4/runtest.sh --headless --ignoreHeadlessMode -a res://test 2>&1 | sed 's/\x1b\[[0-9;]*m//g' | grep -a 'Overall Summary' | tail -1 | tee /dev/stderr | grep -aq ' 0 errors | 0 failures'"
fi
python3 -B -I tools/des_check/acceptance_matrix.py --data "$([[ $fail -eq 0 ]] && echo ok || echo fail)" --walk "$([[ $WALK -eq 1 ]] && echo ok || echo skip)" --client "$([[ $CLIENT -eq 1 ]] && echo ok || echo skip)" --server "$([[ $SERVER -eq 1 ]] && echo ok || echo skip)"
[[ $fail -eq 0 ]] && echo "des_check: ALL PASS (automated level only)" || echo "des_check: FAILURES"
exit $fail
