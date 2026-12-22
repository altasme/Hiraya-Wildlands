#!/bin/sh
# Creates the host's .env with freshly generated secrets (D-ENG-069). Usage: deploy/make_env.sh <site-address> [project-name]
# Refuses to overwrite an existing .env (that would change the database password and the token secret under a running stack). The file is written 0600 and is
# git-ignored; the secrets exist only on the host. Keep a copy in the operator's password manager: ACCESS_TOKEN_SECRET signs every login, POSTGRES_PASSWORD guards the data.
set -eu
site="${1:?usage: make_env.sh <site-address, e.g. staging.example.com> [project-name]}"
project="${2:-hiraya-staging}"
[ -e .env ] && { echo "make_env: .env already exists; not touching it" >&2; exit 1; }
umask 077
cat > .env <<EOF
POSTGRES_PASSWORD=$(openssl rand -hex 24)
HIRAYA_APP_PASSWORD=$(openssl rand -hex 24)
ACCESS_TOKEN_SECRET=$(openssl rand -hex 32)
SANDBOX_WEBHOOK_SECRET=$(openssl rand -hex 16)
SITE_ADDRESS=$site
COMPOSE_PROJECT_NAME=$project
WEB_DIR=./web
EOF
echo "make_env: wrote .env for $site (project $project); secrets are only in that file"
