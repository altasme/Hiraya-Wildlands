#!/bin/sh
# Publishes the Web export to the R2 bucket and deploys the relay Worker (ENG, D-ENG-064). STAGING ONLY. Secrets stay out of the repo: the API token comes from the network
# proxy (Claude sessions) or CLOUDFLARE_API_TOKEN; the relay key from RELAY_KEY. Needs: CF_ACCOUNT_ID, RELAY_KEY, build/web (Godot "Web Preview" export), wrangler.
# VERSIONED: the engine files go to <bucket>/b<hash>/index.* (hash of js+wasm+pck, so a redeploy can never mix old wasm with new js), served immutable for a year; index.html is rewritten
# to point at that folder and uploaded LAST with no-cache. Older build folders stay in the bucket for open tabs and rollback (delete them by hand, not here).
set -eu
: "${CF_ACCOUNT_ID:?}"; : "${RELAY_KEY:?}"
ROOT=$(cd "$(dirname "$0")/../.." && pwd); W="${WRANGLER:-npx wrangler}"; BUCKET=hiraya-staging-assets; WEB="$ROOT/build/web"
export CLOUDFLARE_ACCOUNT_ID=$CF_ACCOUNT_ID CLOUDFLARE_API_TOKEN="${CLOUDFLARE_API_TOKEN:-proxy-injected}"
ID=b$(cat "$WEB/index.js" "$WEB/index.wasm" "$WEB/index.pck" | sha256sum | cut -c1-10)
TMP=$(mktemp -d)
sed "s#\"executable\":\"index\"#\"executable\":\"$ID/index\"#; s#\"index.pck\":#\"$ID/index.pck\":#; s#\"index.wasm\":#\"$ID/index.wasm\":#; s#src=\"index.js\"#src=\"$ID/index.js\"#" "$WEB/index.html" > "$TMP/index.html"
grep -q "$ID/index.js" "$TMP/index.html" && grep -q "\"executable\":\"$ID/index\"" "$TMP/index.html" && grep -q "\"$ID/index.wasm\":" "$TMP/index.html" || { echo "patching index.html failed" >&2; exit 1; }
put() { $W r2 object put "$BUCKET/$1" --file "$2" --content-type "$3" --remote; }
for f in index.js:text/javascript index.wasm:application/wasm index.pck:application/octet-stream index.audio.worklet.js:text/javascript index.audio.position.worklet.js:text/javascript; do
  put "$ID/${f%%:*}" "$WEB/${f%%:*}" "${f##*:}"
done
for f in index.png index.icon.png index.apple-touch-icon.png; do put "$f" "$WEB/$f" image/png; done
put index.html "$TMP/index.html" text/html            # last: the page switches to the new build only when every file of it is already there
META="{\"main_module\":\"worker.js\",\"compatibility_date\":\"2026-12-01\",\"bindings\":[{\"type\":\"durable_object_namespace\",\"name\":\"RELAY\",\"class_name\":\"Relay\"},{\"type\":\"r2_bucket\",\"name\":\"ASSETS\",\"bucket_name\":\"$BUCKET\"},{\"type\":\"secret_text\",\"name\":\"RELAY_KEY\",\"text\":\"$RELAY_KEY\"}]}"
curl -fsS -X PUT "https://api.cloudflare.com/client/v4/accounts/$CF_ACCOUNT_ID/workers/scripts/hiraya-staging-relay" -F "metadata=$META;type=application/json" -F "worker.js=@$ROOT/deploy/relay/worker.js;type=application/javascript+module;filename=worker.js" >/dev/null
echo "deployed build $ID; start the agent next to the stack: TRUST_FORWARDED=1 node tools/web_preview/serve.ts --host 127.0.0.1 ; RELAY_URL=wss://<worker-host>/__relay/connect RELAY_KEY=... node deploy/relay/agent.mjs"
