#!/usr/bin/env bash
# Reproducible debug exports (ENG-018). Usage: tools/export_builds.sh <web|web_vfx|web_device|android|android_capture|all>
# Prerequisites: tools/setup_godot.sh --templates (Godot 4.8-stable + pinned export templates); for Android also
#   ANDROID_SDK_ROOT = an SDK with platform-tools, build-tools;36.1.0, platforms;android-36, cmake;3.10.2.4988404, ndk;28.1.13356709
#   JAVA_HOME = a JDK (17 is the documented minimum; 21 was used and works)
# Signing: DEBUG ONLY. A debug keystore is created in .tools/ (git-ignored) with the public Android debug convention
# (alias androiddebugkey, password "android") if HIRAYA_DEBUG_KEYSTORE is not set. No release signing exists here; nothing secret is stored in the repo.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
source "$ROOT/tools/godot_pins.env"
GODOT="$ROOT/.tools/Godot_v${GODOT_VERSION}_linux.x86_64"
[[ -x "$GODOT" ]] || { echo "run tools/setup_godot.sh --templates first" >&2; exit 1; }
target="${1:?target: web|web_vfx|web_device|android|android_capture|all}"
cd "$ROOT/client"
export_one() { # <preset> <output>
  mkdir -p "$(dirname "$ROOT/build/$2")"
  "$GODOT" --headless --path . --export-debug "$1" "$ROOT/build/$2" 2>&1 | grep -E "ERROR|DONE.*export|Signed" || true
  [[ -f "$ROOT/build/$2" ]] || { echo "export failed: $1" >&2; exit 1; }
  echo "built build/$2"
}
need_android() {
  : "${ANDROID_SDK_ROOT:?set ANDROID_SDK_ROOT}"; : "${JAVA_HOME:?set JAVA_HOME}"
  local ks="${HIRAYA_DEBUG_KEYSTORE:-$ROOT/.tools/debug.keystore}"
  if [[ ! -f "$ks" ]]; then
    "$JAVA_HOME/bin/keytool" -genkeypair -keystore "$ks" -storepass android -alias androiddebugkey -keypass android \
      -keyalg RSA -keysize 2048 -validity 9999 -dname "CN=Android Debug,O=Android,C=US" >/dev/null 2>&1
  fi
  local cfg="${XDG_CONFIG_HOME:-$HOME/.config}/godot/editor_settings-4.8.tres"
  mkdir -p "$(dirname "$cfg")"
  if [[ ! -f "$cfg" ]] || ! grep -q "android_sdk_path" "$cfg"; then
    cat > "$cfg" <<EOF
[gd_resource type="EditorSettings" format=3]

[resource]
export/android/android_sdk_path = "$ANDROID_SDK_ROOT"
export/android/java_sdk_path = "$JAVA_HOME"
export/android/debug_keystore = "$ks"
export/android/debug_keystore_user = "androiddebugkey"
export/android/debug_keystore_pass = "android"
EOF
  fi
}
case "$target" in
  web) export_one "Web Preview" web/index.html;;
  web_vfx) export_one "Web VFX Demo" web_vfx/index.html;;
  web_device) export_one "Web Device Capture" web_device/index.html;;
  android) need_android; export_one "Android Debug (Redmi 14C)" android/hiraya_wildlands_debug.apk;;
  android_capture) need_android; export_one "Android Device Capture (Redmi 14C)" android/hiraya_device_capture_debug.apk;;
  all) "$0" web; "$0" web_vfx; "$0" web_device; "$0" android; "$0" android_capture;;
  *) echo "unknown target" >&2; exit 2;;
esac
# Godot rewrites tracked .import files and creates new ones while exporting: never commit them (see CLAUDE.md notes).
git -C "$ROOT" checkout -q -- client/assets 2>/dev/null || true
git -C "$ROOT" clean -fq -- 'client/assets/*.import' 2>/dev/null || true
