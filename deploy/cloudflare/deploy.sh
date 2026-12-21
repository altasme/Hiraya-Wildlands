#!/bin/sh
# Deploys deploy/cloudflare/dev-edge.js as the Worker "hiraya-dev-edge" via the Cloudflare API.
# Needs CF_ACCOUNT_ID. The API token is never read here: in Claude sessions the network proxy injects it;
# elsewhere pass it with CURL_AUTH='-H "Authorization: Bearer ..."' kept out of the repo.
# Optional: ORIGIN_URL (the tunnel's public hostname, e.g. https://dev-origin.example.com).
set -eu
: "${CF_ACCOUNT_ID:?set CF_ACCOUNT_ID}"
NAME=hiraya-dev-edge
DIR=$(dirname "$0")
if [ -n "${ORIGIN_URL:-}" ]; then
  META="{\"main_module\":\"dev-edge.js\",\"compatibility_date\":\"2026-12-01\",\"bindings\":[{\"type\":\"plain_text\",\"name\":\"ORIGIN_URL\",\"text\":\"$ORIGIN_URL\"}]}"
else
  META='{"main_module":"dev-edge.js","compatibility_date":"2026-12-01"}'
fi
B=https://api.cloudflare.com/client/v4/accounts/$CF_ACCOUNT_ID/workers
curl -fsS -X PUT "$B/scripts/$NAME" \
  -F "metadata=$META;type=application/json" \
  -F "dev-edge.js=@$DIR/dev-edge.js;type=application/javascript+module;filename=dev-edge.js"
echo
curl -fsS -X POST "$B/scripts/$NAME/subdomain" -H 'content-type: application/json' --data '{"enabled":true,"previews_enabled":false}'
echo
