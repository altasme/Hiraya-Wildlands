# On-device performance checklist (ENG-018, VFX prototype review gate)

Status: **NOT RUN on any device.** Written 2026-12-21 under the director's instruction: "complete the ENG-018 Windows and Android on-device performance checklist when hardware is available; clearly distinguish actual device measurements from container measurements".
Every number in this repository is tagged **CONTAINER** or **DEVICE**. A run counts as DEVICE only when the report's `gpu=` is a real GPU and `os=` is Windows or Android. `llvmpipe`, `SwiftShader` or any software rasterizer = CONTAINER.

## Needed hardware (nothing is assumed)
| Target | Minimum to be a valid run | Record |
|---|---|---|
| Windows | one physical PC with a real GPU (an integrated GPU is the more informative case), 1080p window | CPU, GPU, driver, RAM, Windows version |
| Android | one physical mid-range phone, landscape, Android 10+ (a low-end device is a better worst case) | model, SoC, RAM, Android version, battery saver off, device cool at start |
The director has not said which devices exist. Which phone counts as the minimum spec is a decision (open, KI-ENG-029).

## How to run (VFX demo, same scene on both)
1. Build the export (needs ENG-018 export presets, not built yet) or, for a first Windows check, run from the editor: `godot --path client res://scenes/vfx_demo.tscn` (editor/debug builds are slower than exports: record which one).
2. The demo plays the three recorded real-engine battles once and shows `VFX_DEMO_REPORT ...` on screen (and prints it to the log: `adb logcat -s godot` on Android). Windows can also set `HIRAYA_VFX_BENCH=1` to quit when done.
3. Run it 3 times, cold start each; note the median. On Android also run it for 5 minutes in a loop (replay with Space/tap is not wired yet: just repeat) and note throttling.

## What the report contains
`device`, `os`, `gpu`, frames, average frame time, p95, p99, worst frame, max draw calls per frame, peak and total live effect nodes. Not yet captured by the demo (add if the numbers look bad): memory, CPU %, battery drain, GPU time per frame, texture memory.

## Pass criteria (PROPOSED, ENG; the director/DES may change them)
| Metric | Target | Source of target |
|---|---|---|
| Average frame time | ≤ 16.7 ms (60 fps) desktop; ≤ 33 ms (30 fps) minimum Android, 16.7 ms preferred | PROPOSED |
| p99 frame time | ≤ 33 ms desktop; ≤ 50 ms Android | PROPOSED |
| Live effect nodes | ≤ 120 per screen, ≤ 40 per effect | ART `combat_vfx_spec.md` §6 (PROPOSED) |
| Draw calls | no fixed target; record and compare to the container value (41) | measured |
| Visual | no missing textures, hit flash and shake visible, text readable at phone size | manual |

## Results table (fill in; leave blank if not measured)
| Date | Target | Hardware | Build | avg ms | p95 | p99 | worst | max draws | peak nodes | Kind |
|---|---|---|---|---|---|---|---|---|---|---|
| 2026-12-21 | Linux container, Xvfb + Mesa llvmpipe, 4 vCPU, 1920×1080 | software rasterizer | demo scene, debug | 17.57 | 19.49 | 21.74 | 98.95 | 41 | 11 | **CONTAINER (not a device)** |
| — | Windows | — | — | — | — | — | — | — | — | DEVICE: not run |
| — | Xiaomi Redmi 14C (Helio G81-Ultra, Mali-G52 MC2; RAM/OS to be read from the phone) | — | — | — | — | — | — | — | — | DEVICE: not run (see `android_device_capture.md`) |
| — | Android tablet (if available) | — | — | — | — | — | — | — | — | DEVICE: not run |

## Other items for the ENG-018 on-device checklist (outside the VFX scope, listed so they are not forgotten)
Touch target sizes, safe areas and notch, landscape lock, background/foreground return (battle resume), network loss mid-battle, WebSocket reconnect, text legibility, memory after 10 battles, install size.

## Android UI legibility rows (PROPOSED criteria: icon ≥ 24 dp, text ≥ 12 sp, tap ≥ 48 dp; see `android_device_capture.md`)
| Check | Result |
|---|---|
| Status icons readable at arm's length (all 8 statuses + Defend) | NOT RUN |
| Status turns readable | NOT RUN |
| Back row fallback (chip, acting/target strip) readable | NOT RUN |
| Inspection panel tap targets ≥ 48 dp, reachable by thumb | NOT RUN |
| Safe area / notch / gesture bar clear | NOT RUN |
| Colour-blind: shapes + labels distinct | Simulated only (Machado protan/deutan/tritan on the emulated screenshot, see `vfx_android/`); no person tested |
