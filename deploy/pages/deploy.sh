#!/bin/sh
# Deploys the Godot Web export (build/web) to Cloudflare Pages with the same-origin proxy function. Usage:
#   CF_ACCOUNT_ID=... ORIGIN_URL=https://<server-edge-host> deploy/pages/deploy.sh [project-name]
# The API token is never read here: in Claude sessions the network proxy injects it; elsewhere export CLOUDFLARE_API_TOKEN (kept out of the repo).
set -eu
: "${CF_ACCOUNT_ID:?set CF_ACCOUNT_ID}"; : "${ORIGIN_URL:?set ORIGIN_URL}"
PROJECT="${1:-hiraya-wildlands-staging}"
ROOT=$(cd "$(dirname "$0")/../.." && pwd)
PKG=$(mktemp -d)
cp -R "$ROOT/build/web/." "$PKG/"
cp -R "$ROOT/deploy/pages/functions" "$PKG/functions"
B=https://api.cloudflare.com/client/v4/accounts/$CF_ACCOUNT_ID/pages/projects
curl -fsS "$B/$PROJECT" >/dev/null 2>&1 || curl -fsS -X POST "$B" -H 'content-type: application/json' \
  --data "{\"name\":\"$PROJECT\",\"production_branch\":\"main\",\"deployment_configs\":{\"production\":{\"env_vars\":{\"ORIGIN_URL\":{\"type\":\"plain_text\",\"value\":\"$ORIGIN_URL\"}}}}}"
curl -fsS -X PATCH "$B/$PROJECT" -H 'content-type: application/json' \
  --data "{\"deployment_configs\":{\"production\":{\"env_vars\":{\"ORIGIN_URL\":{\"type\":\"plain_text\",\"value\":\"$ORIGIN_URL\"}}}}}" >/dev/null
CLOUDFLARE_ACCOUNT_ID=$CF_ACCOUNT_ID CLOUDFLARE_API_TOKEN="${CLOUDFLARE_API_TOKEN:-proxy-injected}" \
  npx --prefix "${WRANGLER_DIR:-$ROOT}" wrangler pages deploy "$PKG" --project-name "$PROJECT" --branch main --commit-dirty=true
