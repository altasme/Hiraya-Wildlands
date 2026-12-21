# Runbook: physical Android capture and performance run (VFX battle UI)

Status: **PREPARED, NOT RUN.** No Android device or emulator is available to ENG's container, so there is **no Android legibility
or performance result** yet. Everything measured so far is `CONTAINER` or `EMULATION` (layout only, see `documentation/review/vfx_android/`).
Needs R-ENG-009 (director names the phone and, if possible, a tablet). Owner of the run: the director or whoever holds the device; ENG reads the report.

## 0. What the build contains
- `client/scenes/device_capture.tscn`: the capture scene (same script as `vfx_demo.tscn`, `device_mode = true`). It shows a synthetic
  Front/Mid/Back view with three Beasts per side and several statuses, then the recorded real-engine battles incl. Slow.
- Sizes follow `UiScale` (`client/src/battle/ui_scale.gd`): status icon 28 dp (floor 24), text 14 sp / 12 sp small, tap target 48 dp.
  On Android density = screen DPI / 160. The screen prints `DEVICE MEASUREMENT (Android)` plus the real DPI, density, safe-area margins and the resulting dp sizes.
- Back-row fallback: Front/Mid show the strip when they have ≤ 2 markers; otherwise (and always for the back row) the strip shows only for the acting Beast, the targeted Beast and an inspected Beast; the rest read "N statuses · tap". Tapping any Beast opens the inspection panel with every status and its turns left.

## 1. Build (one-time; export presets do not exist yet, ENG-018)
1. Godot **4.8-stable** editor, Android export templates and Android SDK/JDK installed (Editor Settings → Export → Android).
2. Project → Export → Add… Android. Use a **debug keystore** (Godot can generate one). Do not use or create a release key.
3. Resources tab: *Export all resources* and add the filter `test/fixtures/*.json` (the recorded battles are loaded from there).
4. Project Settings → Application → Run → Main Scene = `res://scenes/device_capture.tscn` (do not commit this change; set it in the export copy only).
5. Orientation: sensor landscape. Export APK (debug). Record: Godot version, debug/release, date.

## 2. Run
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

## 4. Send back
Attach to the repo under `documentation/review/vfx_android_device/` (video, screenshots, `device_capture_report.txt`, a 5-line note with phone model, Android version, Godot build kind). Then ENG fills the results table in `device_performance_checklist.md` (row kind `DEVICE`) and DES reviews against the 24 dp / 12 sp / 48 dp criteria (PROPOSED).

## 5. Do not
Do not report any number from the container or the emulated screenshots as a device result. Do not edit the app to hide failures; a failing result is the point.
