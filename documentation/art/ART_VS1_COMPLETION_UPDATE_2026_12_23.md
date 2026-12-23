# ART update to the Director: VS-1 completion (2026-12-23)

Proof levels kept separate: document / automated / Godot (test scene) / Godot (live world) / human. Credits: 0 spent this stretch; about 112 remain by ART's ledger; Phase B not authorised.

## Completed and verified (ART-owned)
| Item | Evidence | Level |
|---|---|---|
| Tamer walk v5 sheet (front/back knees, side v4), staged and accepted | `client/assets/world/placeholder/world_ph__tamer_sheet_v3.png`, SHA-256 `d46508d8...84dd`; ENG integrated it | director-accepted |
| ART review of ENG's walk recordings | PASS (provisional); `town/INTEGRATED_REVIEW_WALK_AND_TOWN_2026_12_23.md` | Godot test scene, software GL |
| Tamer Center painted layer stack, lamps, sign, decals, edge overlays | in `client/assets/world/town/`, validate_assets 0 errors; ENG placed them in the test scene | Godot test scene |
| Edge overlay verdict and the R-ART-073 follow-up | ACCEPTED (below) | Godot test scene |
| West lane to forest spec FINAL; shared camera/scale/light/ground standard (PROPOSED); remaining requirements register | `overworld/`, `ENVIRONMENT_CAMERA_SCALE_LIGHT_GROUND_STANDARD_v1.md`, `town/REMAINING_TOWN_VISUAL_REQUIREMENTS_v1.md` | document |

**R-ART-073 verdict (this update):** C1 RESOLVED enough: with alpha 0.85 and a green tint the kerb tufts blend into the grass and no longer read as potted plants (`documentation/review/town_edge_overlays_2026_12_23/r073_before_after.png`); no replacement overlay needed. C2 RESOLVED: lamp shadows now touch the lamp bases. Still open from that verdict: C4 texture memory (103 MB) in the real-GPU measurement. Test-scene level only.

## Currently in progress
Nothing is waiting on ART's own production. ART is waiting for ENG to put the painted town into the live world; ART's review of the live world cannot start before that.

## Remaining ART tasks (genuine)
1. Review the live world once ENG integrates Town v2 (the seven live-world checks in the requirements register); issue a verdict from ENG's 17x9 captures. Blocked on ENG.
2. Review the west lane transition after ENG implements it (spec final). Blocked on ENG.
3. Phase B proposal (which of the 14 unproduced structures VS-1 truly needs, scope, sequence, credit cap), due after the live-world checks pass. Proposal only; no production.
4. Placeholder coherence for the three habitats and Glimmer Hollow: only placeholder art exists (terrain atlas, props atlas, `eel_pool`, `footbridge`, `glimmer_hollow`, `cave_gate_*`). ART proposes a zero-credit procedural colour and scale pass so the placeholders follow the shared standard and sit comfortably next to the painted town. Needs the director's go only because it touches placeholder files that ENG's live world already uses (ART owns `client/assets/`).

## Blockers and who resolves them
| Blocker | Owner |
|---|---|
| Painted Tamer Center and ground not in the live world (KI-ENG-077, D4/D6) | ENG |
| Real-GPU frame time and Redmi 14C measurement of the overlays and ground shader | ENG |
| Row 41 (roof-covered row) decision, R-ART-068 | DES |
| No painted art for 14 structures and the three habitats | Director (Phase B decision); not requested now |

## Expected deliverables
Live-world visual verdict (after ENG's live integration); Phase B proposal (after the seven checks); optional placeholder coherence pass if approved.

## ART does not claim
Town v2 integrated in the live world; real-GPU performance; human review; any painted asset beyond the Tamer Center.
