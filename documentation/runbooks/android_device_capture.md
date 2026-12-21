# Runbook: physical Android capture and performance run (VFX battle UI)

Status: **APK BUILT, NOT RUN ON A DEVICE.** (The current pack, hub scene, install and ruler steps are in `android_capture_pack.md`; this file keeps the capture list and measurement background.) No Android device or emulator is available to ENG's container, so there is **no Android legibility
or performance result** yet. Everything measured so far is `CONTAINER` or `EMULATION` (layout only, see `documentation/review/vfx_android/`).
Primary device CONFIRMED by the director (2026-12-21): **Xiaomi Redmi 14C** (official spec: 6.88 in, 1640 × 720, 260 PPI, MediaTek Helio G81-Ultra, Mali-G52 MC2). RAM (director states 8 GB; the phone's MemTotal is still recorded), OS/HyperOS version and display settings are NOT assumed: read them from the phone first (§0b). A tablet is optional. The same phone is used for the readability AND the performance tests; the VS-1 three-active-Beast layout is the primary benchmark and 3×3 a separate future stress test. Also record the Godot stretch configuration (the scene prints canvas, window and density) and the landscape viewport. Owner of the run: the director or whoever holds the device; ENG reads the report.

## 0. What the build contains
- `client/scenes/device_capture.tscn`: the capture scene (same script as `vfx_demo.tscn`, `device_mode = true`). It shows a synthetic
  Front/Mid/Back view with three Beasts per side and several statuses, then the recorded real-engine battles incl. Slow.
- Sizes follow `UiScale` (`client/src/battle/ui_scale.gd`): status icon 28 dp (floor 24), text 14 sp / 12 sp small, tap target 48 dp.
  On Android density = screen DPI / 160. The screen prints `DEVICE MEASUREMENT (Android)` plus the real DPI, density, safe-area margins and the resulting dp sizes.
- Back-row fallback: Front/Mid show the strip when they have ≤ 2 markers; otherwise (and always for the back row) the strip shows only for the acting Beast, the targeted Beast and an inspected Beast; the rest read "N statuses · tap". Tapping any Beast opens the inspection panel with every status and its turns left.

## 0b. Before any test: record the phone (required)
`tools/android_capture.sh <package> <out_dir> pre` writes `device_facts.txt`: model, Android and HyperOS/MIUI version, **actual RAM (MemTotal)**, `wm size`, `wm density`, refresh rate, font scale, animation scales, battery saver, battery level/temperature and thermal state. Results are valid only with this file attached. Also note: charger connected or not, brightness, room temperature, case on/off, other apps closed.
Expected on this phone (spec, to be confirmed by the file): 1640 × 720 (about 20:9), density about 260 dpi → UiScale density about 1.6 (Android reports its own DPI; the screen prints the value it used). At this size a 28 dp icon is about 45 px on screen and 12 sp text about 20 px.

## 1. Build (reproducible; details in `documentation/runbooks/export_builds.md`)
```bash
tools/setup_godot.sh --templates
export ANDROID_SDK_ROOT=/path/to/sdk JAVA_HOME=/path/to/jdk
tools/export_builds.sh android_capture   # build/android/hiraya_device_capture_debug.apk, package com.hirayawildlands.devicecapture
```
The preset "Android Device Capture (Redmi 14C)" (`client/export_presets.cfg`) is debug-signed with a local debug key (never committed), arm64-v8a, landscape, INTERNET only, recorded-battle fixtures included, main scene = `device_capture.tscn`. ENG built and signature-checked this APK in the container (2026-12-21); it has NOT been installed or run on the Redmi 14C. Record: Godot version, debug build, date, `sha256sum` of the APK.
Install with `adb install -r build/android/hiraya_device_capture_debug.apk`; for the other package name use `com.hirayawildlands.devicecapture` in `tools/android_capture.sh`.

## 2. Run (use `tools/android_capture.sh`: `pre`, then `run`, then `post`)
Test order (all landscape, the actual Godot Android build, never the emulator):
1. `device_capture.tscn`: synthetic Front/Mid/Back view, acting/target strips, inspection panel, safe-area frame (captures 1-4 below).
2. Three-active-Beast VS-1 configuration: the recorded battles in the same build (3 Beasts per side is the VS-1 setup of this build). The 3×3 layout is a separate future stress test, not part of this run.
3. Performance: normal combat (battles 1-2, 4) and heavier VFX (battle 4 "Statuses" with Poison/Burn/Slow/Stun, battle 6 Empower). Then a 5-minute loop for thermal throttling.
Measured per run: FPS and frame-time spikes (`VFX_DEMO_REPORT`: avg, p95, p99, worst, draw calls, peak effect nodes; plus `gfxinfo.txt`), memory (`samples.txt`, PSS/graphics every 10 s), crashes (`crash_buffer.txt`, `NO_PROCESS` line), thermal and battery (`samples.txt`, `battery_after.txt`; battery impact is only meaningful as level/temperature change over the run, say so) .

```bash
adb install -r hiraya_capture.apk
adb logcat -c
adb shell screenrecord --time-limit 180 /sdcard/hiraya_capture.mp4 &   # or the phone's own screen recorder
adb shell monkey -p <package> 1
adb logcat -s godot | grep -E "VFX_DEMO_REPORT|DEVICE"
```
Cold start each time; run 3 times and note the median. Then 5 minutes looped for throttling (note temperature/battery if known).
After the run: `adb pull /sdcard/hiraya_capture.mp4`, and the files the scene writes to `user://` (`device_capture_report.txt`, screenshots):
`adb pull /sdcard/Android/data/<package>/files/` (path varies; on some builds use `adb shell run-as <package>` for debug builds).

## 3. Capture list (what DES asked for)
1. Front, Mid and Back rows on one screen (shot `01_rows_chips`).
2. Status icons with turns, acting Beast strip and targeted Beast strip (`02_acting_strip`).
3. Inspection panel open on a Beast with 3+ statuses (`03_inspection_panel`).
4. Safe areas and HUD: the cyan frame marks the reported safe area; check nothing important is under the notch/cut-out or gesture bar.
5. Slow applied and shown in a real battle (battle 7 "Slow").
6. Reader test: a person who has not seen the screen reads each status and turns left at **arm's length, normal landscape hold**; record pass/fail per status and who tested.
7. Tablet (if the director has one): the same shots; check icons are not tiny relative to the screen.

## 3b. Emulated pre-check (NOT device evidence)
`documentation/review/vfx_android/EMULATED_redmi14c_1640x720_density1.625_acting_strip.png`: the same scene at the Redmi 14C resolution with density forced to 1.625 (`HIRAYA_UI_DENSITY=1.625`, `--resolution 1640x720`). It only shows the layout fits that aspect ratio; it says nothing about how the real screen looks or performs.

## 4. Send back
Attach to the repo under `documentation/review/vfx_android_device/` (video, screenshots, `device_capture_report.txt`, a 5-line note with phone model, Android version, Godot build kind). Then ENG fills the results table in `device_performance_checklist.md` (row kind `DEVICE`) and DES reviews against the 24 dp / 12 sp / 48 dp criteria (PROPOSED).

## 5. Do not
Do not report any number from the container or the emulated screenshots as a device result. Do not edit the app to hide failures; a failing result is the point.
