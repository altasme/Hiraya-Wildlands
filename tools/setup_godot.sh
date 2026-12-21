#!/usr/bin/env bash
# Installs the pinned Godot editor and GdUnit4 (ENG-001a). Usage:
#   tools/setup_godot.sh [--templates]
# Installs into .tools/ (git-ignored) and prints the Godot binary path on the last line.
# Every download is checked against the SHA-512 in tools/godot_pins.env.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
# shellcheck source=godot_pins.env
source "$ROOT/tools/godot_pins.env"
TOOLS="$ROOT/.tools"
mkdir -p "$TOOLS"

fetch_verified() { # <file> <sha512>
  local file="$1" sum="$2"
  if [[ ! -f "$TOOLS/$file" ]] || ! echo "$sum  $TOOLS/$file" | sha512sum -c --status; then
    curl -fsSL --retry 4 -o "$TOOLS/$file" "$GODOT_RELEASE_URL/$file"
  fi
  echo "$sum  $TOOLS/$file" | sha512sum -c --status || { echo "SHA-512 mismatch: $file" >&2; exit 1; }
}

# 1. Godot editor (Linux x86_64; used headless for tests and exports)
fetch_verified "$GODOT_LINUX_ZIP" "$GODOT_LINUX_ZIP_SHA512"
GODOT_BIN="$TOOLS/Godot_v${GODOT_VERSION}_linux.x86_64"
[[ -x "$GODOT_BIN" ]] || unzip -o -q "$TOOLS/$GODOT_LINUX_ZIP" -d "$TOOLS"
actual="$("$GODOT_BIN" --headless --version | tail -n 1)"
[[ "$actual" == "$GODOT_BUILD" ]] || { echo "Godot build is $actual, pinned $GODOT_BUILD" >&2; exit 1; }

# 2. GdUnit4 addon at the pinned commit (not committed to the repo)
ADDON="$ROOT/client/addons/gdUnit4"
if [[ "$(cat "$ADDON/.pinned_commit" 2>/dev/null || true)" != "$GDUNIT4_COMMIT" ]]; then
  rm -rf "$TOOLS/gdunit4" "$ADDON"
  git -c advice.detachedHead=false clone -q --depth 1 --branch "$GDUNIT4_TAG" "$GDUNIT4_REPO" "$TOOLS/gdunit4"
  [[ "$(git -C "$TOOLS/gdunit4" rev-parse HEAD)" == "$GDUNIT4_COMMIT" ]] \
    || { echo "GdUnit4 tag $GDUNIT4_TAG does not match pinned commit" >&2; exit 1; }
  mkdir -p "$ROOT/client/addons"
  cp -r "$TOOLS/gdunit4/addons/gdUnit4" "$ADDON"
  echo "$GDUNIT4_COMMIT" > "$ADDON/.pinned_commit"
fi

# 3. Export templates, only when asked (exports are ENG-018)
if [[ "${1:-}" == "--templates" ]]; then
  fetch_verified "$GODOT_TEMPLATES_TPZ" "$GODOT_TEMPLATES_TPZ_SHA512"
  TPL="$HOME/.local/share/godot/export_templates/${GODOT_BUILD%.official.*}"
  mkdir -p "$TPL"
  unzip -o -q "$TOOLS/$GODOT_TEMPLATES_TPZ" -d "$TOOLS/templates"
  cp -r "$TOOLS/templates/templates/." "$TPL/"
fi

echo "$GODOT_BIN"
