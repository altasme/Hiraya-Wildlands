# Director playtest feedback: movement, animation, art integration and battle presentation (ENG, D-ENG-072, H-ENG-0094)

Status words used below: **implemented** = in the build and verified; **partial** = in the build but a placeholder or incomplete; **outstanding** = not in the build. "Verified" means a command, test or browser run in this container; "subjective" means my reading of a screenshot.

## 1. Movement and animation: root causes (all four were real, all in `client/src/world/`)

| # | Symptom you saw | Root cause | Fix (this change) |
|---|---|---|---|
| M1 | Tamer moves in isolated steps; holding a key does nothing more | `WorldScene._unhandled_key_input` acted only on a **non-echo key press** (`e.pressed and not e.echo`). There was no held-key logic at all: one press = one step request, whatever the key did afterwards. | The scene now keeps the pressed direction keys in order and, every frame, walks in the held direction (last pressed wins; the one underneath resumes when it is released; pad buttons hold too). A tap still moves exactly one tile. |
| M2 | (would have appeared as refused steps once M1 was fixed) | The server allows 4 steps a second (`region_ph_01.movement`, burst 4) and the slide lasted 220 ms (4.5 steps a second). Naively repeating would have been refused as `too_fast`. | Step cadence 260 ms (`STEP_GAP_MS`) = slide time; one request at a time, the next only after the server answered. Server rules unchanged. |
| M3 | Slide hung the page in my first held-key attempt | The slide animation requested its next redraw with `queue_redraw.call_deferred()` **from inside the draw callback**, which makes the engine spin on deferred calls. It was masked while a slide lasted only 220 ms. With a key held it froze the browser (reproduced: a GdUnit test hung, then Chromium stopped answering). | Redraw is requested once a frame from `_process`, never from inside `_draw`. |
| M4 | Walking animation "does not work" | The walk frame was chosen by **ground distance** from the ART sheet's feet-lock numbers (32 px per 8-frame cycle for up/down). At 4 tiles a second that is about 64 walk frames a second: far faster than the display, so the legs alias into noise. The pose also dropped to idle between two steps (server round trip), and the Tamer only turned when a step succeeded, never against a wall or in place. | Walk frames are time based (14 a second, 1.75 cycles a second) so every frame is seen; the walk pose continues across the gap between chained steps (180 ms linger); the Tamer turns to the held direction at once, also against an obstacle; idle shows when movement stops. Feet slide slightly on the ground at this speed: a known trade-off, for ART to tune with real art (see section 4). |

Verified (Chromium against the real stack, `tools/web_e2e/held_movement.mjs`, evidence in `results_held_movement.json`): for each of down, right, up, left a key held about 1.7 s produced 6 to 7 step requests, all accepted by the server, 0 refusals, 241 to 320 ms apart, each one tile from the last; no steps after release; a tap moved exactly one tile; no page errors. GdUnit (`world_scene_test.gd`) has three new tests (held key keeps stepping and stops on release, last pressed wins, tap = one tile). Visual: `walk_montage_...png` shows four direction rows (down = front, right and left = profile, up = back), four walking shots each, then the idle shot. **Subjective:** the poses differ between frames and match the direction; I cannot judge how smooth it feels on your machine. The software renderer here runs about 20 frames a second, a real GPU will be smoother. Gamepad, touch-drag and diagonal movement are not implemented (the game is 4-directional). Phone touch on the pad buttons is **not verified**.

## 2. Honest asset-integration status

Counted from the repository and from what the code loads (`grep` of `res://assets`, `world_art.gd`, `battle_screen.gd`), then seen in the browser. Existing in `documentation/art/` does not count as integrated.

| Group | Available (ART) | Imported into Godot | Used by the playable build | Status |
|---|---|---|---|---|
| Tamer, overworld | `world_ph__tamer_sheet.png` (placeholder doll, 4 directions, idle x6 + walk x8), older `tamer_center*.png`, `npc_player.png` | yes (16 PNGs in `assets/world/placeholder/`) | **only `tamer_sheet`** is drawn (the rest load but are never drawn) | **partial**: connected and animated, but a grey placeholder figure |
| NPC Tamers, overworld | 4 placeholder characters | yes | yes (all 4, y-sorted) | partial (placeholders) |
| Overworld ground, props, buildings | PH "painted Stage A" terrain/overlay/props atlases, landmarks, cave gate (open/closed), footbridge, eel pool | yes | yes, driven by ART's art layer file | **partial: placeholder look**. This is the look you already rejected as not production-ready (H-ART-0144); it is what you see |
| Latest ART environment work (P0 style lock, P1a finish test, Beast-matched ground and composition test, painted-world style guide v2, environment production plan v2) | review images, scripts and documents under `documentation/art/` | **no** | **no** | **outstanding: review material only**, 0 game assets. ART's own plan (R-ART-052/053) has production phases E1 to E3 waiting for separate credit authorisation |
| Beast battlers (8 species) | 8 approved | yes | yes, all 8 | implemented |
| Beast portraits and cards (8) | 8 approved | yes | yes (Collection) | implemented |
| Beast candidates v2 (8 x 3) | review only | yes (imported) | no (review switch only; the game never sets it) | not in the game, by design |
| Beast rigs and animation | placeholder kit | no rig for 07/08, others unused | no: battlers are static pictures with code-driven motion | outstanding (no Beast animation art) |
| Attack effects (VFX textures, 8) | approved set | yes | yes | implemented; untouched (frozen fixture checksum unchanged) |
| **Battle background** | **Tier 0 forest backdrop `battle_bg__hab_forest_v0.png` (ART, 0 credits), produced but never imported** | **not before this change; now yes** | **now yes** | **partial: temporary stand-in** (soft 1.5x upscale, forest only, no river or cave variants) |
| Logo | 2 PNGs | yes | only on the sign-in and register screens, which guest entry skips: **you never see it** | partial |
| UI (buttons, panels, bars) | design-system spec (document) | no | the game uses default flat Godot UI | outstanding |
| Sound | none | none | none | outstanding |

Why it felt like none of the ART work was in the game: (1) the newest ART output is concept, calibration and planning material, which by design is not wired in; (2) what is wired in (world atlases, Tamer, NPCs) is the Stage A **placeholder** set; (3) the one ready-made production piece that could have been used, the battle backdrop, had been sitting un-imported with a note for ENG (README_TIER0_BACKDROP.md), and the loader pointed at a missing file. That last one was an ENG omission and is fixed.

## 3. Battle presentation (this change)

- **Before:** flat dark-grey background, the two Beasts close together in the middle (`battle_before_flat_background.png`).
- **After:** the Tier 0 forest backdrop behind the stage (`ENVIRONMENT_PATH` now points at it; the plain colour fallback still works), and the whole side layout moved outwards: front column from 0.13 to 0.18 of the stage width, mid 0.25 to 0.30, back 0.365 to 0.42 (row pitch kept at 0.12 and 0.11, row scales unchanged). The player's Beast stands left, the foe right, the clearing between them (`battle_after_backdrop_and_spacing.png`, `battle_after_round1.png`).
- **Preserved:** all attack effects: no code in the effect player changed and the frozen VFX fixture is untouched; the Round 1 result in `battle_after_round1.png` shows the server-resolved exchange. The effect regression suites pass except one timing test that fails in this container with and without these changes (see known issue below).
- **Not done / subjective:** the Beasts keep their ART size classes, so a level-2 foe looks much larger than the level-1 starter (hierarchy is ART's scale, I did not retune it without DES/ART direction). The HP bar is a plain grey/green bar, the command bar is default UI, no trainer/Tamer figures stand on the battlefield, and there is a dark strip above and below the backdrop (UI areas). The back row was checked **by arithmetic only**: no 3-Beast screenshot exists yet.

## 4. Missing or placeholder, by scene

**Overworld:** final Tamer (placeholder doll; feet slide slightly at walking speed; needs frame timing re-tune with the final sheet), NPC Tamers, all terrain, roads, buildings, props, cave gate (placeholder Stage A look), discovery points (plain "P" markers, no art), forest/habitat visual difference (the forest is a placeholder patch), grass encounter cue, Tamer shadow, no camera shake or step dust, no ambient animation except water, caption "PLACEHOLDER WORLD VIEW" and flat default side panel, the map uses about a third of the window (PT-04).
**Battle:** final backdrop (Tier 0 only, forest only, no river/cave variants), Beast animation, Tamer figures, UI skin, HP bar art, hit sounds and music (no audio exists), raw Beast and move names (PT-03).

## 5. Prioritised implementation plan (PROPOSED; no ART credits, no new infrastructure)

1. **Done now (this change):** held-key movement and walk/idle animation; battle backdrop and spacing.
2. **P1, ENG, small:** PT-04 enlarge the overworld view to use the window (the 17x9 view is clamped to 55% of the height); show the overworld as the full-window scene with a small overlay for the pad and the Collection button. Needs your go-ahead on layout only.
3. **P1, ENG + DES:** PT-03 readable Beast and move names (needs DES display names or approval of a prettifier), PT-05 starter-kit message.
4. **P2, ART (credits, separate authorisation):** environment phases E1 to E3 from `ENVIRONMENT_PRODUCTION_PLAN_v2.md`, final Tamer sheet; ENG then swaps files in (the loader, art layer and anchors are already file-driven).
5. **P2, ART, zero credit:** per-habitat battle backdrops from the same Tier 0 pipeline; ENG already supports a replaceable backdrop, a habitat lookup is a small follow-up.
6. **P3, DES/ENG:** PT-17 NPC ambush on the start row; Beast size hierarchy; audio.

## 6. What changed (files)
`client/src/world/world_scene.gd`, `client/src/world/world_art.gd`, `client/src/battle/battle_screen.gd` (constants only), `client/assets/environments/battle_bg__hab_forest_v0.png` + licence row in `client/assets/_licenses.md`, tests (`world_scene_test.gd` +3, `battle_corrections_test.gd`, `battler_roster_test.gd` guard widened 0.37 to 0.42 for the back column), `tools/web_e2e/held_movement.mjs`. This exceeds the usual 2 to 3 files; the code is split into movement (2 files), battle (1 file plus 1 asset) and tests. Nothing in `server/` or `data/` changed.

## 7. Verified and not verified
Verified: `npm run check` (validate_data, validate_assets 0 errors, 481 server tests); GdUnit 196 cases with 1 timing failure (below); held-movement browser run 11/11; full journey (guest entry, world, movement, encounter, battle, capture, Collection, refresh recovery) 13/13 after the changes (`results_full_journey.json`).
Not verified: Windows, real GPU feel, touch on the pad, a 3-Beast battle with the new spacing, Android and Redmi 14C (still a separate gate; no Android approval is claimed).
**Known issue:** `battle_fx_regression_test::test_effect_durations_follow_the_spec_and_scale_with_speed` takes about 715 ms against a 694 ms ceiling in this container, with or without these changes (checked by stashing them). It passed in CI on earlier commits. I did not loosen it.
