# Asset Specification — Hiraya Wildlands (ART-002)

| Field | Value |
|---|---|
| Owner | ART (values) · ENG confirms engine-facing items marked **[ENG]** (R-ART-002) |
| Status | **PROPOSED v0.1**. Answers R-ENG-001. Becomes v1.0 when ENG confirms the [ENG] items |
| Consumers | ENG-011 battle scene, ENG-012 `tools/validate_assets` and import presets, ART production, GameLabStudio prompt packs |
| Source | ART brief §5; GDD §14; decisions D-17, D-18, D-19; `production_plan.md` |

Rules use MUST/SHOULD/MAY (RFC 2119). `validate_assets` SHOULD enforce every MUST that a script can check.

---

## 1. Global
| Item | Spec | Status |
|---|---|---|
| Base resolution | 1920×1080 | PROPOSED (D-19) **[ENG]** |
| Stretch | mode `canvas_items`, aspect `expand` | PROPOSED (D-19) **[ENG]** |
| Max texture size | 2048×2048 for any single imported texture (Android-safe) | PROPOSED **[ENG]** |
| Format in repo | PNG, 8-bit RGBA, straight (non-premultiplied) alpha, sRGB | PROPOSED |
| Padding | 4 px transparent padding around every sprite and atlas region | PROPOSED |
| Import, painted art | filter Linear, mipmaps **on** for Beasts, world and battle backgrounds (they are scaled); **off** for UI drawn at 1:1 | PROPOSED **[ENG]** |
| Import, compression | Lossless for UI and icons; Beasts and world Lossless until ENG measures Android memory, then VRAM-compressed where the result passes ART QA | PROPOSED **[ENG]** |
| Source files | Raw generations, layered edits and prompts kept in `art_source/<asset_id>/` (Git LFS) or outside the repo; never under `client/` | PROPOSED **[ENG: LFS]** |
| Pixel art | Not allowed (GDD §14.1, CA) | CA |

## 2. Naming and paths
- Lowercase `snake_case`. Content IDs match `data/` IDs exactly (GDD App. B).
- `<owner_id>__<kind>[_<variant>].<ext>`, with a **double underscore** before the kind. Examples: `beast_ph_01__rig.tscn`,
  `beast_ph_01__portrait.png`, `elem_flora__icon.png`.
- Placeholder IDs until DES delivers briefs: `beast_ph_01` … `beast_ph_08`. When the real IDs arrive, the assets move to
  folders under the new IDs and the old ones are marked deprecated (handoff README §1.5).

```
client/assets/
  _placeholder/                         stand-ins (ART-003), same names and sizes as finals
  _licenses.md                          one row per asset: source, tool, plan, date, license
  beasts/<beast_id>/
    <beast_id>__rig.tscn                cutout rig + AnimationPlayer
    <beast_id>__parts.png               part atlas (≤ 2048²)
    <beast_id>__portrait.png            512×512
    <beast_id>__card.png                512×720
  tamer/<layer>/<layer_id>__<dir>.png   body | hair | outfit | accessory
  tamer/tamer__rig.tscn                 paper-doll rig
  npcs/<npc_id>/<npc_id>__rig.tscn      reuses tamer layers + own layers
  world/<hab_id>/                       ground, decor, battle background
  world/trainer_center/  world/<poi_id>/
  vfx/elem_<name>/  vfx/cue_<hab_id>/  vfx/common/
  ui/battle/  ui/economy/  ui/icons/
```

## 3. Beasts
| Item | Spec | Status |
|---|---|---|
| View | Side view, **facing right**. ENG mirrors enemies (`scale.x = -1`) | PROPOSED (D-17) |
| Master | Generated or painted at 2× final size: ~720–960 px tall, padded canvas ≥ 1.25× the body bounds | PROPOSED |
| Pose for rigging | Neutral 3/4-side stance, limbs not crossing the body where avoidable, mouth closed, tail and wings clear of the torso | PROPOSED |
| Battle height at 1080p | Size class from DES brief: **S** 360 px · **M** 420 px · **L** 480 px, measured feet to the top of the silhouette | PROPOSED (DES sets the class) |
| Silhouette test | Readable as a solid black shape at 64 px tall; 3 thumbnails, director picks one | PROPOSED |
| Origin | Rig root at **feet center** (ground contact midpoint) | PROPOSED |
| Parts | 6–14 parts (e.g. head, jaw, torso, front and back leg pairs, tail, wings, crest). Hidden areas painted to ~20% past the joints | PROPOSED |
| Part atlas | One `__parts.png` per Beast, ≤ 2048×2048, 4 px padding, parts at final 1× size | PROPOSED |
| Shadow | Not painted in. ENG draws a shared ground shadow ellipse, unless ENG prefers ART to add one per rig **[ENG]** | PROPOSED |

### 3.1 Rig scene contract (`<beast_id>__rig.tscn`)
```
<beast_id> (Node2D, origin = feet center)
├── Skeleton2D
│   └── Bone2D "root" → child bones per part
├── Parts (Node2D) → Sprite2D or Polygon2D per part, bound to bones
├── Markers (Node2D)
│   ├── Marker2D "fx_hit"    where incoming hit VFX spawn (center of mass)
│   ├── Marker2D "fx_cast"   where outgoing cast VFX spawn (mouth, hands or crest)
│   └── Marker2D "fx_status" above the head, for status icons
└── AnimationPlayer "AnimationPlayer"
```
- The scene MUST NOT contain gameplay logic or numbers. It is presentation only (D-05).
- Element tint and selection highlight are applied by ENG through a shared material. Rigs MUST NOT bake in a highlight.

### 3.2 Clips (exact names, D-18)
| Clip | Loop | Length | Contract for ENG |
|---|---|---|---|
| `idle` | yes | 2.0–3.0 s | Seamless loop |
| `attack` | no | 0.6–1.0 s | Method-call track `anim_event("impact")` at the hit frame; ends in the idle pose |
| `cast` | no | 0.8–1.2 s | `anim_event("release")` at the frame VFX should launch from `fx_cast`; ends in the idle pose |
| `hit` | no | 0.3–0.4 s | Ends in the idle pose. Also used for a failed capture break-out, together with VFX (no 7th clip) |
| `faint` | no | 0.8–1.2 s | Holds the last frame; the rig stays on its final pose |
| `capture` | no | 0.8–1.2 s | Beast dissolves into light toward the Essence Capsule; ends with `modulate.a = 0`. The capsule is activated, not thrown (GDD §5.5) |
| `victory` | no | optional | Optional; ENG falls back to `idle` |
- `anim_event(name)` is a method on the rig's root script, or a signal ENG defines **[ENG]**. ART only places the keys.
  If ENG prefers named markers in the timeline instead, ART will follow.
- Clips MUST NOT move the rig's root position. Lunges are bone-local, so formation slots stay in place.

## 4. Portraits and card art
| Asset | Size | Spec |
|---|---|---|
| `<beast_id>__portrait.png` | 512×512 | Head and upper body, facing right, transparent background, used for the turn bar, collection and dialogue |
| `<beast_id>__card.png` | 512×720 | Full illustration on a habitat background; no text and no frame. The UI draws the card frame, name and stats over it |
| Safe area | Card: keep the subject in the top 512×520; the bottom 200 px is covered by UI | PROPOSED |

## 5. Tamer and NPCs (overworld, 3/4 top-down)
| Item | Spec | Status |
|---|---|---|
| Grid | 64 px logic grid (ENG owns collision) | PROPOSED |
| Height | ~112 px tall at 1080p (1.75 tiles); origin at feet center | PROPOSED |
| Directions | `down`, `up`, `left`, `right`. `right` is `left` mirrored, unless asymmetric outfits need their own painting | PROPOSED |
| Layers | z-order back→front: `body`, `outfit`, `hair`, `accessory`. Each is a separate PNG per direction | PROPOSED |
| Recolor | Skin tone and hair color come from a palette-map shader on neutral-value art, not separate paintings | PROPOSED **[ENG: shader owner]** |
| Clips | `idle` (loop ~2 s), `walk` (loop, 4–6 key poses per cycle at ~0.6 s), with names suffixed by direction: `walk_down` … | PROPOSED **[ENG]** |
| NPCs | Same rig and layers. An NPC adds or replaces `outfit` and `hair` layers | PROPOSED |

## 6. World (overworld)
| Item | Spec | Status |
|---|---|---|
| Ground | Painted **tileable textures** 512×512 (8×8 logic tiles), 2 per habitat, plus transition masks; drawn as large tiling regions, not 64 px tile atlases | PROPOSED **[ENG: TileMap vs Polygon2D fill]** |
| Decor | Individual sprites, origin at the base contact point for y-sorting; ≤ 1024 px on the longest side | PROPOSED |
| Lighting key | Per habitat, from the style guide (ART-001). Light comes from the upper left on every painted asset | PROPOSED |
| Battle background | 1920×1080 per habitat, painted, with the lower third kept calm for rows and UI | PROPOSED |
| Trainer Center, POIs | Building and object sprites like decor; an interaction marker point as a `Marker2D` in a small `.tscn` | PROPOSED |

## 7. VFX
| Item | Spec |
|---|---|
| Element sets | `vfx/elem_<name>/` with `hit.tscn`, `cast.tscn`, `aura.tscn` (GPUParticles2D or CPUParticles2D) + textures ≤ 256×256 |
| Encounter cues | `vfx/cue_<hab_id>/cue.tscn`: particles + a light or modulate shift, 0.8 s, ≤ 1.0 s total (GDD §5.1) |
| Common | `vfx/common/`: neutral hit, capture light, capsule activation, faint dust |
| Android | Prefer CPUParticles2D where GPU particles misbehave on target devices **[ENG]** |
| Duration | One-shot effects free themselves (`one_shot`, auto-free) |

## 8. UI
| Item | Spec |
|---|---|
| Panels and frames | 9-slice PNGs with margins recorded in the file name or the theme, e.g. `panel_dark__9s_24.png` (24 px margins) |
| Bars | HP and AP as separate frame and fill textures; the fill is tinted in Godot |
| Icons | Element 12 × 64×64 (`elem_<name>__icon.png`); status 6 × 48×48 (`status_<name>__icon.png`); currency BC and BE 64×64; items 96×96 |
| Theme | One Godot `Theme` resource per family (`ui/battle/battle__theme.tres`, `ui/economy/economy__theme.tres`) |
| Text | Never baked into images. All text is a Godot label (localization, the client's terms) |
| Touch | Interactive elements ≥ 88×88 px at 1080p (Android) |

## 9. Placeholders (ART-003, after ENG-001)
Same paths, names, sizes, origins, markers and clip names as finals. Flat-color shapes labeled with the ID.
`validate_assets` treats `_placeholder/` as the fallback (ENG brief §4).

## 10. Open items
| Item | Waiting on |
|---|---|
| [ENG] rows above | R-ART-002 (ENG) |
| Size class and part list per Beast | R-ART-001 (DES briefs) |
| ~~Final output resolution the tool can produce~~ | Resolved 2026-12-21: up to 1920×1080 at the same credit cost (production_plan §2.1). Painted-look quality still to be proven by the ART-001 style test |
