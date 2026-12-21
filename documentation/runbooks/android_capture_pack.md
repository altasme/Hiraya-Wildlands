# Android capture pack — Redmi 14C (ENG-023)

**Status: APK BUILT and signature-checked in the container. NOT INSTALLED OR RUN on a Redmi 14C. There is NO Android evidence and NO Android approval.**
Everything below is how the person holding the phone gets that evidence. A result counts only if it came from the phone with `device_facts.txt` attached.
Build identity, checksum and the exact commit are in `documentation/review/android_capture_pack/BUILD_RECORD.md` (the APK is a 40 MB build artefact, git-ignored: it is handed over as a file with its `SHA256SUMS` and `BUILD_INFO.txt`, not committed).

## 1. What is in the APK (package `com.hirayawildlands.devicecapture`, debug-signed, arm64-v8a, landscape, INTERNET only)
It opens a **hub** (`device_hub.tscn`, debug build, no server, example data, placeholders) with three entries and a **Hub** button (top right) to come back (Android back gesture does the same):
1. **Battle UI + VFX capture** (`device_capture.tscn`): the original DES capture scene: synthetic Front/Mid/Back view, strips, inspection, recorded battles, measures frame times and prints `VFX_DEMO_REPORT` / `DEVICE MEASUREMENT (Android)`. Starts its scripted run when opened: **tap entry 1 within 10 s of starting `run`** (§4).
2. **Battlefield layout + ruler** (`device_layout.tscn`): the real `BattleScreen` on recorded battle views ("Next battle view" cycles them) and a **ruler overlay**: yellow bar 1.2 cm, cyan bar 1.5 cm, computed from the DPI Android reports, plus dpi / window / canvas / dp scale / art k. "Ruler on/off" hides it. The bars are a guide only: the evidence for the 1.2 / 1.5 cm question is a photo with a physical ruler laid on the screen (DES `battlefield_scale.md` R3).
3. **Formation and pre-battle confirmation** (`device_formation.tscn`): the real `FormationScreen` in six example states (editor, wild confirmation, edit mode, adjusted formation, NPC, unknown opponent). "Next state" steps through them. Lists scroll by touch drag.
Purple/grey/green/yellow boxes are Beasts with no approved battler art (only Beast 01 and 02 have art in the build): label them as placeholders in any report.

## 2. Build (container or any Linux host with the pinned tools)
```bash
tools/setup_godot.sh --templates
export ANDROID_SDK_ROOT=/path/to/sdk JAVA_HOME=/path/to/jdk
tools/build_capture_pack.sh
```
Writes `build/android/hiraya_device_capture_debug.apk`, `SHA256SUMS` and `BUILD_INFO.txt` (commit, Godot version, package, signer certificate digest). Two builds of one commit are **not byte-identical** (signature and zip timestamps); the content is reproducible, the checksum identifies the file you hand out. Debug signing only; no release key exists and none is committed.

## 3. Install over ADB (phone: Developer options, USB debugging on, USB cable, accept the RSA prompt)
```bash
adb devices                                   # exactly one device, state "device" (not "unauthorized")
sha256sum -c build/android/SHA256SUMS         # must print: hiraya_device_capture_debug.apk: OK
tools/android_capture.sh com.hirayawildlands.devicecapture out/redmi14c install
```
(`install` repeats the checksum check, refuses more than one device, then runs `adb install -r`.) Manual equivalent: `adb install -r build/android/hiraya_device_capture_debug.apk`. Failure indicators: `INSTALL_FAILED_*` (e.g. `..._UPDATE_INCOMPATIBLE` after a different debug key: `adb uninstall com.hirayawildlands.devicecapture` first), `CHECKSUM MISMATCH`, no device listed. Xiaomi/HyperOS may ask for "Install via USB" permission on the phone.

## 4. Capture session (all with the same phone, landscape, charger state noted)
```bash
tools/android_capture.sh com.hirayawildlands.devicecapture out/redmi14c pre      # device_facts.txt FIRST: model, OS, RAM, wm size/density, battery, thermal
# Layout screens: open the app, then for each screen take a screenshot and (separately) a PHOTO with a physical ruler on the glass:
tools/android_capture.sh com.hirayawildlands.devicecapture out/redmi14c shot layout_view1     # entry 2, ruler on
tools/android_capture.sh com.hirayawildlands.devicecapture out/redmi14c shot formation_edit   # entry 3, state 1 ... one shot per state
# Performance/VFX run (entry 1): start this, then tap "1  Battle UI + VFX capture" within 10 s
tools/android_capture.sh com.hirayawildlands.devicecapture out/redmi14c run                  # 3 min: screenrecord, logcat, memory/thermal/battery samples
tools/android_capture.sh com.hirayawildlands.devicecapture out/redmi14c post                 # pulls video, reports, gfxinfo, battery
```
Cold start each run, 3 runs, report the median; then a 5-minute loop for thermal throttling. Capture list, reader test (3 people, 50 cm) and the "do not" rules: `android_device_capture.md` §3–§5 (unchanged).

### Layout measurements to record (ruler on the glass, photo taken square-on)
| What | How | Pass criterion (PROPOSED, DES A1/R2) |
|---|---|---|
| Ruler bars | photo: yellow bar vs ruler | bar reads 1.2 cm (±1 mm) and cyan 1.5 cm, else the reported DPI is wrong: record it, the millimetres win |
| Back-row Beast body height | photo next to the ruler, smallest size class | ≥ 1.2 cm hard floor (1.5 cm target) |
| Mid / Front body height | same | ≥ 1.5 / ≥ 1.85 cm floors |
| Status icon, text, tap target | same | ≥ 3.8 mm, ≥ 1.9 mm em, ≥ 7.6 mm |
| Safe areas | screenshots of each screen | nothing under the cut-out or gesture bar |
Calculated values (NOT results): Back ≈ 1.22 cm, Mid ≈ 1.50 cm, Front ≈ 1.87 cm at k = 1.0 with the nominal 102.5 px/cm.

## 5. Expected output and what failing looks like
- `pre`: `out/redmi14c/device_facts.txt` with `MemTotal`, `Physical size: 1640x720`, `Physical density`. Missing lines mean adb shell access failed.
- `run`: `logcat_godot.txt` contains `DEVICE MEASUREMENT (Android)` and, at the end of the scripted run, `VFX_DEMO_REPORT` (avg, p95, p99, worst, draw calls). `samples.txt` ends with a PID line; **`NO_PROCESS_(crash_or_exit)` or a non-empty `crash_buffer.txt` = the app crashed: keep and send both**.
- Blank/white screen, "Parse Error" or `SCRIPT ERROR` in logcat, or the hub missing: report them unedited; do not retry until saved.
- A failing readability or performance number is a result, not a reason to change the app.

## 6. Send back
Commit or hand over `out/redmi14c/` (video, screenshots, ruler photos, `device_facts.txt`, `samples.txt`, `vfx_demo_report.txt`, crash buffer) to `documentation/review/vfx_android_device/` with a 5-line note: phone model, Android/HyperOS version, APK `sha256`, build commit, who tested. ENG then fills `device_performance_checklist.md` (row kind `DEVICE`) and DES reviews; only then can any item be called passed.
