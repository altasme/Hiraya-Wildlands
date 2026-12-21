#!/usr/bin/env bash
# Builds the Android device-capture APK and records what was built (ENG-023). Usage: tools/build_capture_pack.sh
# Needs what tools/export_builds.sh needs (ANDROID_SDK_ROOT, JAVA_HOME, Godot templates). DEBUG signing only; nothing secret is stored or printed.
# Output (build/android/, git-ignored): hiraya_device_capture_debug.apk, SHA256SUMS, BUILD_INFO.txt.
# Note: two builds of the same commit are NOT byte-identical (the signature and zip timestamps differ), so the checksum identifies THE FILE you hand out;
# the content is reproducible from the commit. Hand out the file together with SHA256SUMS and BUILD_INFO.txt.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
: "${ANDROID_SDK_ROOT:?set ANDROID_SDK_ROOT}"; : "${JAVA_HOME:?set JAVA_HOME}"
dirty="$(git status --porcelain --untracked-files=no | wc -l)"
[ "$dirty" -eq 0 ] || echo "WARNING: $dirty tracked file(s) modified; the APK will not match the commit in BUILD_INFO.txt" >&2
(cd client && "$ROOT/.tools/Godot_v4.8-stable_linux.x86_64" --headless --import >/dev/null 2>&1) || true
tools/export_builds.sh android_capture
apk=build/android/hiraya_device_capture_debug.apk
bt="$(ls -d "$ANDROID_SDK_ROOT"/build-tools/* | sort -V | tail -1)"
(cd build/android && sha256sum hiraya_device_capture_debug.apk > SHA256SUMS)
{
  echo "# BUILD INFO ($(date -u +%FT%TZ))"
  echo "commit: $(git rev-parse HEAD)   tracked files modified: $dirty"
  echo "godot: $(.tools/Godot_v4.8-stable_linux.x86_64 --version 2>/dev/null | head -1)"
  echo "preset: Android Device Capture (Redmi 14C), main scene device_hub.tscn (feature device_preview)"
  echo "size_bytes: $(stat -c %s "$apk")"
  cat build/android/SHA256SUMS
  "$bt/aapt2" dump badging "$apk" | grep -E "^package|targetSdkVersion|native-code|uses-permission" || true
  "$bt/apksigner" verify --verbose --print-certs "$apk" 2>&1 | grep -E "^Verifies|Verified using v[23] scheme|Signer #1 certificate SHA-256" || true
} > build/android/BUILD_INFO.txt
cat build/android/BUILD_INFO.txt
git clean -fq -- 'client/assets/*.import' 'client/assets/**/*.import' 2>/dev/null || true
