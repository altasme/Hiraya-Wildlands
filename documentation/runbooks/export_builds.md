# Runbook: reproducible debug exports (Web preview + Android debug APK)

Owner: ENG (ENG-018, D-ENG-038). Debug builds only. There is **no release export and no release signing** in the repository.

## Versions (pinned or verified)
| Item | Version | Where |
|---|---|---|
| Godot | 4.8-stable (`4.8.stable.official.6b1d9928d`) | `tools/godot_pins.env`, `tools/setup_godot.sh` |
| Export templates | `Godot_v4.8-stable_export_templates.tpz` (SHA-512 pinned) | `tools/setup_godot.sh --templates` |
| JDK | 17 is the documented minimum; **21 (OpenJDK 21.0.13) was used and works** | `JAVA_HOME` |
| Android SDK | `platform-tools`, `build-tools;36.1.0`, `platforms;android-36`, `cmake;3.10.2.4988404`, `ndk;28.1.13356709` (Godot 4.8 asked for build-tools 36.1.0; older versions are refused) | `ANDROID_SDK_ROOT` |
| Android target | arm64-v8a only, targetSdk 36, permission INTERNET only | preset "Android Debug (Redmi 14C)" |

Install the SDK once (Linux): download Google's `commandlinetools` zip, put it at `<sdk>/cmdline-tools/latest`, run `yes | sdkmanager --licenses`, then `sdkmanager "platform-tools" "build-tools;36.1.0" "platforms;android-36" "cmake;3.10.2.4988404" "ndk;28.1.13356709"`. On Windows/macOS use Android Studio's SDK Manager for the same packages and install the Godot 4.8 export templates from the editor (Editor > Manage Export Templates).

## Build
```bash
tools/setup_godot.sh --templates            # Godot + templates (once)
export ANDROID_SDK_ROOT=/path/to/sdk JAVA_HOME=/path/to/jdk
tools/export_builds.sh android_capture      # build/android/hiraya_device_capture_debug.apk (device capture scene)
tools/export_builds.sh android              # build/android/hiraya_wildlands_debug.apk (normal boot scene)
tools/export_builds.sh web                  # build/web  (also: web_vfx, web_device)
```
Presets live in `client/export_presets.cfg`. Outputs go to `build/` (git-ignored). The script creates a **local debug keystore** in `.tools/` (git-ignored; public Android debug convention) and writes the Godot editor settings if they are missing. In the Godot editor the same presets appear under Project > Export; set the SDK/JDK/debug keystore in Editor Settings > Export > Android.

## Signing rules
- The repo contains no keystore, password or private key. `keystore/*` fields in the presets are empty.
- Debug and release are separate: only `keystore/debug*` is ever used here (by the editor settings). A release preset must be added in its own task with a release key held outside the repo (CI secret store); the debug key must never be used for release.

## Presets
| Preset | Output | Main scene |
|---|---|---|
| Web Preview | `build/web` | `boot.tscn` (login, register, Tamer creation) |
| Web VFX Demo | `build/web_vfx` | `vfx_demo.tscn` via feature tag `vfx_preview` (`run/main_scene.vfx_preview`) |
| Web Device Capture | `build/web_device` | `device_capture.tscn` via `device_preview` |
| Android Debug (Redmi 14C) | `build/android/hiraya_wildlands_debug.apk` | `boot.tscn` |
| Android Device Capture (Redmi 14C) | `build/android/hiraya_device_capture_debug.apk` (package `com.hirayawildlands.devicecapture`) | `device_capture.tscn` |
All include `test/fixtures/*.json` (recorded battles) and exclude test scripts and GdUnit4.

## Verified on 2026-12-21 (ENG container)
APK built headless, signed with the debug key (`apksigner verify` passes), `aapt2` shows package, arm64-v8a, INTERNET only, fixtures included. **Not installed or run on any phone** (no device here). A second developer needs the steps above only; the preset has no machine-specific path (SDK/JDK/keystore come from the environment/editor settings).
Known: "No project icon specified" is printed (no icon is set; Godot uses its default). The preset needs `rendering/textures/vram_compression/import_etc2_astc=true` (set in `project.godot`).

## Web preview
See `documentation/runbooks/web_preview.md`.
