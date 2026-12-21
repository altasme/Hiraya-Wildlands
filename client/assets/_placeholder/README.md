# Placeholder kit (ART-003)

Stand-ins with the **final names, paths, sizes, origins, markers and clip names** (asset_spec §3, §5, §6, §9), so ENG never waits on art. Everything here is flat-colour and labelled with its ID. **Not final art.**

| Group | Files | Spec |
|---|---|---|
| 8 Beasts `beast_ph_01…08` | `beasts/<id>/<id>__rig.tscn`, `__parts.png` (atlas ≤ 2048²), `__portrait.png` 512×512, `__card.png` 512×720 | Rig contract §3.1: `Skeleton2D` + `Bone2D`, `Parts`, `Markers` (`fx_hit`, `fx_cast`, `fx_status`), `AnimationPlayer`. Part counts follow each DES brief (7–10). Height = size class S 360 / M 420 / L 480 px. Origin at feet centre, faces right |
| Clips (6) | `idle` (loop 2.4 s), `attack` 0.8 s (`anim_event("impact")` @ 0.3 s), `cast` 1.0 s (`anim_event("release")` @ 0.5 s), `hit` 0.35 s, `faint` 1.0 s (holds), `capture` 1.0 s (ends `modulate.a = 0`), plus `RESET` | §3.2; bone-local motion only, the root never moves |
| Tamer | `tamer/tamer__rig.tscn`, `tamer/<layer>/<layer>_ph_a__<dir>.png` (56×112, body, outfit, hair × down/up/left/right) | §5; clips `idle_<dir>`, `walk_<dir>`; accessory layer empty in VS-1 |
| Ground | `world/<hab_id>/<hab_id>__ground_a|b.png` 512×512 (8×8 logic tiles) for `hab_forest`, `hab_river`, `hab_cave` | §6; habitat IDs are **placeholders** until DES sets them |

`placeholder_rig.gd` is the rig root script: it only relays `anim_event` as the signal `anim_event_fired`. **[ENG]** may replace it (R-ART-006 / R-ART-002).
Note: `AnimationPlayer` method calls are deferred by default; ENG may change the call mode.

## Rebuild and verify
```bash
python3 client/assets/_placeholder/_build/make_pngs.py                 # PNGs + layout.json
.tools/Godot_v4.8-stable_linux.x86_64 --headless --path client --import
.tools/Godot_v4.8-stable_linux.x86_64 --headless --path client --script res://assets/_placeholder/_build/build_rigs.gd
.tools/Godot_v4.8-stable_linux.x86_64 --headless --path client --script res://assets/_placeholder/_build/check_placeholders.gd   # exit 0 = pass
```
(`tools/setup_godot.sh` installs the pinned Godot.) The check is ART's own until ENG-012 `tools/validate_assets` exists.
