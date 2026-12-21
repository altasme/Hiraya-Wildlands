#!/usr/bin/env bash
# Collects device facts and measurements for the Android capture run (runbook: documentation/runbooks/android_device_capture.md).
# Usage: tools/android_capture.sh <package> <out_dir> [install|pre|run|post|shot] [apk | shot name]
#   install: checks the APK against build/android/SHA256SUMS, requires exactly one adb device, installs with -r (arg 4 = apk path)
#   pre : records RAM, OS, display settings, battery and thermal BEFORE testing (required before any result is valid)
#   run : starts screen recording, launches the app, samples memory / thermal / battery every 10 s for 3 minutes
#   post: pulls the app's report + screenshots, dumps gfxinfo and battery stats
# Needs adb with USB debugging on. Writes plain text; nothing here is a result until a real device produced it.
set -u
pkg="${1:?package}"; out="${2:?out dir}"; step="${3:-pre}"
mkdir -p "$out"
a() { adb shell "$@" 2>&1 | tr -d '\r'; }
case "$step" in
install)
  apk="${4:-build/android/hiraya_device_capture_debug.apk}"
  sums="$(dirname "$apk")/SHA256SUMS"
  [ -f "$apk" ] || { echo "no APK at $apk (build it: tools/build_capture_pack.sh)"; exit 1; }
  if [ -f "$sums" ]; then (cd "$(dirname "$apk")" && sha256sum -c --ignore-missing SHA256SUMS) || { echo "CHECKSUM MISMATCH: do not install"; exit 1; }
  else echo "WARNING: no SHA256SUMS next to the APK; compare the checksum from the runbook by hand: $(sha256sum "$apk")"; fi
  n="$(adb devices | awk 'NR>1 && $2=="device"' | wc -l)"
  [ "$n" -eq 1 ] || { echo "need exactly one authorised adb device, found $n (adb devices)"; exit 1; }
  adb install -r "$apk" && echo "installed $pkg; launch it from the phone or: adb shell monkey -p $pkg -c android.intent.category.LAUNCHER 1";;
shot)
  name="${4:?shot name}"; adb exec-out screencap -p > "$out/shot_${name}.png" && echo "wrote $out/shot_${name}.png";;
pre)
  { echo "# DEVICE FACTS (read from the phone, $(date -u +%FT%TZ))";
    for p in ro.product.manufacturer ro.product.model ro.product.device ro.build.version.release ro.build.version.sdk ro.miui.ui.version.name ro.build.display.id ro.hardware ro.soc.model ro.product.cpu.abi; do echo "$p=$(a getprop $p)"; done
    echo "--- RAM"; a "grep -E 'MemTotal|MemAvailable' /proc/meminfo"
    echo "--- display"; a wm size; a wm density; a "dumpsys display | grep -E 'mBaseDisplayInfo|densityDpi|refreshRate|fps=' | head -5"
    echo "--- settings (font scale, animation scales, refresh rate, battery saver)"; for k in font_scale window_animation_scale transition_animation_scale animator_duration_scale; do echo "$k=$(a settings get system $k)$(a settings get global $k)"; done; a settings get system peak_refresh_rate; a settings get global low_power
    echo "--- battery"; a dumpsys battery
    echo "--- thermal"; a "dumpsys thermalservice | head -30" ; for z in /sys/class/thermal/thermal_zone*/temp; do echo "$z $(a cat $z)"; done 2>/dev/null | head -12
  } > "$out/device_facts.txt"; echo "wrote $out/device_facts.txt";;
run)
  adb shell screenrecord --time-limit 180 /sdcard/hiraya_capture.mp4 &
  adb logcat -c; adb shell monkey -p "$pkg" -c android.intent.category.LAUNCHER 1 >/dev/null
  adb logcat -v time -s godot > "$out/logcat_godot.txt" &
  lp=$!
  : > "$out/samples.txt"
  for i in $(seq 1 18); do
    sleep 10
    { echo "== t=$((i*10))s"; a "dumpsys meminfo $pkg | grep -E 'TOTAL|Native Heap|Graphics'"; a "dumpsys battery | grep -E 'level|temperature'"; a "dumpsys thermalservice | grep -E 'Temperature|mStatus' | head -6"; a "top -b -n 1 | grep $pkg | head -1"; } >> "$out/samples.txt"
  done
  wait; kill $lp 2>/dev/null; a "pidof $pkg || echo NO_PROCESS_(crash_or_exit)" >> "$out/samples.txt"
  a "logcat -d -b crash" > "$out/crash_buffer.txt"; echo "samples in $out";;
post)
  adb pull /sdcard/hiraya_capture.mp4 "$out/" ; adb pull "/sdcard/Android/data/$pkg/files/" "$out/user_files" 2>&1 | tail -1
  a "dumpsys gfxinfo $pkg" > "$out/gfxinfo.txt"; a "dumpsys batterystats $pkg | head -60" > "$out/batterystats.txt"; a "dumpsys battery" > "$out/battery_after.txt"
  grep -h "VFX_DEMO_REPORT" "$out"/logcat_godot.txt > "$out/vfx_demo_report.txt" 2>/dev/null; echo "pulled to $out";;
*) echo "step must be install, pre, run, post or shot"; exit 2;;
esac
