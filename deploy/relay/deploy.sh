#!/bin/sh
# Publishes the Web export to the R2 bucket and deploys the relay Worker (ENG, D-ENG-064). STAGING ONLY. Secrets stay out of the repo: the API token comes from the network
# proxy (Claude sessions) or CLOUDFLARE_API_TOKEN; the relay key from RELAY_KEY. Needs: CF_ACCOUNT_ID, RELAY_KEY, build/web (Godot "Web Preview" export), wrangler.
set -eu
: "${CF_ACCOUNT_ID:?}"; : "${RELAY_KEY:?}"
ROOT=$(cd "$(dirname "$0")/../.." && pwd); W="${WRANGLER:-npx wrangler}"; BUCKET=hiraya-staging-assets
export CLOUDFLARE_ACCOUNT_ID=$CF_ACCOUNT_ID CLOUDFLARE_API_TOKEN="${CLOUDFLARE_API_TOKEN:-proxy-injected}"
for f in index.html:text/html index.js:text/javascript index.wasm:application/wasm index.pck:application/octet-stream index.png:image/png index.icon.png:image/png index.apple-touch-icon.png:image/png index.audio.worklet.js:text/javascript index.audio.position.worklet.js:text/javascript; do
  $W r2 object put "$BUCKET/${f%%:*}" --file "$ROOT/build/web/${f%%:*}" --content-type "${f##*:}" --remote
done
META="{\"main_module\":\"worker.js\",\"compatibility_date\":\"2026-12-01\",\"bindings\":[{\"type\":\"durable_object_namespace\",\"name\":\"RELAY\",\"class_name\":\"Relay\"},{\"type\":\"r2_bucket\",\"name\":\"ASSETS\",\"bucket_name\":\"$BUCKET\"},{\"type\":\"secret_text\",\"name\":\"RELAY_KEY\",\"text\":\"$RELAY_KEY\"}]}"
curl -fsS -X PUT "https://api.cloudflare.com/client/v4/accounts/$CF_ACCOUNT_ID/workers/scripts/hiraya-staging-relay" -F "metadata=$META;type=application/json" -F "worker.js=@$ROOT/deploy/relay/worker.js;type=application/javascript+module;filename=worker.js" >/dev/null
echo "deployed; start the agent next to the stack: RELAY_URL=wss://<worker-host>/__relay/connect RELAY_KEY=... node deploy/relay/agent.mjs"
