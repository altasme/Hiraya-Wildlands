#!/bin/sh
# Builds the Windows playtest ZIP (ENG, D-ENG-071). Run from the repository root on Linux/macOS with: git, curl, unzip, zip, python3, sha256sum, node + npm.
#   sh tools/playtest_package/build.sh [web-export-dir] [out-dir]        defaults: build/web  and  build/playtest
# The web export must already exist (client: godot --headless --import, then --export-release "Web Preview" ../build/web/index.html).
# Downloads (cached in $HIRAYA_PKG_CACHE, default /tmp/hiraya_pkg_cache): Node.js for Windows (checked against nodejs.org's published SHASUMS256) and the PostgreSQL
# Windows binaries zip from EDB (no published checksum; the SHA-256 seen is recorded in BUILD_INFO.txt). Nothing is installed or bought; the ZIP is not uploaded anywhere.
set -eu
web="${1:-build/web}"; out="${2:-build/playtest}"
cache="${HIRAYA_PKG_CACHE:-/tmp/hiraya_pkg_cache}"
NODE_VER="$(node -p 'process.versions.node')"          # same version as the repository pins (package.json engines)
PG_URL="${HIRAYA_PG_URL:-https://get.enterprisedb.com/postgresql/postgresql-16.9-1-windows-x64-binaries.zip}"
here="tools/playtest_package"
[ -f "$web/index.html" ] && [ -f "$web/index.wasm" ] && [ -f "$web/index.pck" ] || { echo "build: $web is not a Godot Web export" >&2; exit 1; }
dirty="$(git status --porcelain --untracked-files=no | wc -l | tr -d ' ')"
commit="$(git rev-parse HEAD)"; short="$(git rev-parse --short HEAD)"
stamp="$(date -u +%Y-%m-%dT%H:%M:%SZ)"
note=""; [ "$dirty" = 0 ] || note=" (WORKING TREE HAD $dirty UNCOMMITTED TRACKED CHANGE(S))"
name="HirayaWildlands_Playtest_${short}"
mkdir -p "$cache" "$out"
stage="$out/stage"; rm -rf "$stage"; mkdir -p "$stage/$name"; pkg="$stage/$name"

# --- Node.js for Windows (verified) ---
nz="node-v${NODE_VER}-win-x64.zip"
[ -s "$cache/$nz" ] || curl -fsSL -o "$cache/$nz" "https://nodejs.org/dist/v${NODE_VER}/$nz"
curl -fsSL "https://nodejs.org/dist/v${NODE_VER}/SHASUMS256.txt" | grep " $nz\$" > "$cache/$nz.sha"
(cd "$cache" && sha256sum -c "$nz.sha") >/dev/null || { echo "build: Node.js zip checksum mismatch" >&2; exit 1; }
# --- PostgreSQL Windows binaries ---
pz="$(basename "$PG_URL")"
[ -s "$cache/$pz" ] || curl -fsSL -o "$cache/$pz" "$PG_URL"
pgsha="$(sha256sum "$cache/$pz" | cut -d' ' -f1)"

mkdir -p "$pkg/runtime" "$pkg/app"
tmp="$stage/_x"; mkdir -p "$tmp"
unzip -q "$cache/$nz" -d "$tmp"; mv "$tmp/node-v${NODE_VER}-win-x64" "$pkg/runtime/node"
unzip -q "$cache/$pz" -d "$tmp"
mkdir -p "$pkg/runtime/pgsql"
for d in bin lib share; do mv "$tmp/pgsql/$d" "$pkg/runtime/pgsql/$d"; done          # drops pgAdmin, StackBuilder, docs, headers
[ -f "$pkg/runtime/pgsql/bin/postgres.exe" ] && [ -f "$pkg/runtime/pgsql/bin/initdb.exe" ] && [ -f "$pkg/runtime/pgsql/bin/pg_ctl.exe" ] || { echo "build: PostgreSQL zip layout not as expected" >&2; exit 1; }
rm -rf "$tmp"

# --- game server (source, as the repository runs it), data, web server, launcher ---
cp -R server "$pkg/app/server"; rm -rf "$pkg/app/server/tests" "$pkg/app/server/db/init"; find "$pkg/app/server" -name '.gitkeep' -delete
cp -R data "$pkg/app/data"
cp tools/web_preview/serve.ts "$pkg/app/serve.ts"
cp "$here/launcher.mjs" "$pkg/app/launcher.mjs"
cp package.json package-lock.json "$pkg/app/"
(cd "$pkg/app" && npm ci --omit=dev --ignore-scripts --no-audit --no-fund >/dev/null)
[ -d "$pkg/app/node_modules/pg" ] && [ -d "$pkg/app/node_modules/ws" ] || { echo "build: npm ci did not install pg and ws" >&2; exit 1; }
cp -R "$web" "$pkg/web"

# --- player-facing files (CRLF so Notepad and cmd are happy) ---
for f in START_GAME.bat STOP_GAME.bat START_HERE.txt WINDOWS_FIRST_RUN_CHECKLIST.txt LICENSES.txt; do cp "$here/$f" "$pkg/$f"; done
demo_line="Demo switch:  OFF (standard playtest package)"
if [ "${HIRAYA_DEMO_BUILD:-}" = 1 ]; then cp "$here/START_HERE_DEMO.txt" "$pkg/START_HERE.txt"; echo "D1 demo build: demo taming switch ON, five-capsule demo starter kit" > "$pkg/DEMO_BUILD"; demo_line="Demo switch:  ON (D1 DEMO BUILD: demo taming, five-capsule demo kit; server-controlled, refused in production)"; fi
cat > "$pkg/BUILD_INFO.txt" <<EOF
Hiraya Wildlands - local playtest prototype
Build:        ${name}
Commit:       ${commit}${note}
Built (UTC):  ${stamp}
Godot export: Web Preview preset, Godot 4.8-stable (single-threaded, no cross-origin isolation needed)
Node.js:      v${NODE_VER} (Windows x64, SHA-256 verified against nodejs.org)
PostgreSQL:   ${pz} (SHA-256 ${pgsha}; EDB publishes no checksum, recorded here)
Database:     $(ls server/db/migrations | wc -l | tr -d ' ') migrations
Status:       LOCAL PROTOTYPE for director playtest. Not a production deployment. Payments, purchases, withdrawals, referrals and blockchain: OFF.
${demo_line}
Windows:      NOT yet tested by ENG (no Windows machine). Use WINDOWS_FIRST_RUN_CHECKLIST.txt.
EOF
python3 - "$pkg" <<'PY'
import sys, pathlib
for f in pathlib.Path(sys.argv[1]).glob('*'):
    if f.suffix in ('.txt', '.bat'):
        b = f.read_bytes().replace(b'\r\n', b'\n').replace(b'\n', b'\r\n'); f.write_bytes(b)
PY

# --- zip + checksum ---
zipf="$out/${name}.zip"; rm -f "$zipf" "$zipf.sha256"
(cd "$stage" && zip -qr -9 "../$(basename "$zipf")" "$name")
(cd "$out" && sha256sum "$(basename "$zipf")" > "$(basename "$zipf").sha256")
rm -rf "$stage"
echo "build: $zipf ($(du -h "$zipf" | cut -f1))"; cat "$zipf.sha256"
