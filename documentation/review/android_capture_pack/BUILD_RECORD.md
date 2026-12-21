# Build record — Android capture APK (ENG-023)

**NOT INSTALLED OR RUN ON A DEVICE. No Android evidence, no Android approval.** The screenshots in this folder are container EMULATIONS
(`EMULATED_1640x720_*`: window 1640×720, `HIRAYA_UI_DEVICE_DENSITY=1.625`, software GL; they show the layout fits the aspect ratio, nothing about the phone).

| Item | Value |
|---|---|
| File | `build/android/hiraya_device_capture_debug.apk` (git-ignored artefact, 39,781,018 bytes; delivered as a file with `SHA256SUMS` and `BUILD_INFO.txt`) |
| **SHA-256** | `5b447d85ece5c8a809e7d341b4046901c1745f484a399993ef14a1342f08b615` |
| Built from commit | `1577371aceccad5c8b21b27408705b1d90565310` (clean tree, `tools/build_capture_pack.sh`) |
| Godot | 4.8.stable.official.6b1d9928d, pinned export templates (`tools/godot_pins.env`) |
| Package / version | `com.hirayawildlands.devicecapture` · 0.0.1-debug (code 1) · targetSdk 36 · arm64-v8a · INTERNET only |
| Signing | DEBUG key only (v2 + v3 verified by `apksigner`); signer certificate SHA-256 `1dd7e5f7e0d103f0d5c52d6334512679ff407a2e8127ad85354c235e400fd57e`. No release key exists |
| Main scene | `device_hub.tscn` (feature tag `device_preview`) |
| Reproducibility | contents reproduce from the commit; bytes do NOT (a second build of the same commit gave a different SHA-256: signature and zip timestamps). Verify the file you were given against this table |
| Export warnings seen | `Failed loading resource: res://assets/_placeholder/beasts/beast_ph_06/beast_ph_06__parts.png` and `Cannot set object script` (a stale placeholder reference in the pipeline kit, unrelated to the capture scenes; the export still succeeds) and a launcher-icon `themed_icon` aapt2 warning |

Instructions, ADB commands, capture script and what to record: `documentation/runbooks/android_capture_pack.md`.
