# Asset Tracker — Hiraya Wildlands VS-1

Owner: ART. Updated at every handoff. Planning numbers come from `production_plan.md` §4 and are **estimates**
until ART-004 measures real values. Every actual is the amount billed or the hours logged, never a guess.

Status: `planned` · `prompted` · `generating` · `QA` · `editing` · `rigging` · `in repo` · `done` (meets brief §8 DoD)
Credits are GameLabStudio credits (artwork 0.5 low / 1 standard). ₱ is the amount actually billed. Op hours are the operator's time in the tool. ART hours are this department's session time.

## 1. Budget
| Line | Budget | Spent | Committed | Remaining | Source |
|---|---:|---:|---:|---:|---|
| Art total (CA) | ₱8,300 | ₱0 | — | ₱8,300 | GDD §18.1 |
| GameLabStudio Pro subscription | $20 (one month or monthly: R-ART-003 item 2) | $0 | $20 | — | Client direction 2026-12-21 |
| Pro credits (verified: 250/month, never expire) | 250 | 65 | — | 185 by our ledger (sum of `credits_debited`); the director's dashboard read 250 after the 402 (H-ART-0032), so the dashboard may lag API usage | gamelabstudio.co/pricing, 2026-12-21 |
| Credit prices | artwork 0.5 (low) / 1 (standard); spritesheet 1; Pro $0.08/credit | — | — | — | pricing + FAQ pages |
| Paint-over / manual artist | not budgeted | ₱0 | — | — | needs director approval |

## 2. Per-asset tracker
> **Reconciliation note (H-ART-0085):** rows below were written for the rig pipeline and are kept as history. Beasts are **static battlers** (D-ART-015): the rig, parts and 6-clip columns no longer apply; the "awaiting director review (H-ART-0029)" state of `beast_ph_01` is superseded (the Beast art was approved and enhanced, D-ART-028..031); per-row credit figures are estimates and do **not** reconcile with the ledger (65 of 250 used, 185 left). The six-level status (specified, created, imported, integrated, reviewed, device-verified) is in `calibration_round2_reconciliation.md` §2 and the draft `handoff/art/status.md`.
| Asset ID | Asset | Task | Status | Est. ops | Credits | ₱ | Op hrs | ART hrs | Manual work | License recorded |
|---|---|---|---|---:|---:|---:|---:|---:|---|---|
| style_refs | Style reference set (palettes, light, Beast/env/UI samples) | ART-001 | SR-01…07 run (7 credits, results in `prompts/style_refs_results.md`); SR-08…20 not run | 20 | 0 | 0 | 0 | 0 | — | no |
| beast_ph_01 | Beast 1: thumbnails, master, parts, rig, 6 clips, portrait, card (**pipeline proof**) | ART-004/011 | **proof built, awaiting director review (H-ART-0029)**: T2 and M3 approved; 7 parts, rig, 6 clips, portrait, card in `client/assets/beasts/beast_ph_01/`; automated checks pass; seams and hidden-area fills are automatic (proof quality), no hand paint-over; hours not measured | 33 | 7 | 0 | 0 | 0 | part fills | no |
| beast_ph_02 | Beast 2: full set | ART-010/011 | **silhouette approved: Mudhorn T1; master M1 approved (D-ART-012); **simplified rig built, awaiting director review (H-ART-0040)** | 33 | 4 | 0 | 0 | 0 | part fills | no |
| beast_ph_03 | Beast 3: full set | ART-010/011 | **silhouette approved: Hoodfang T1; master M1 approved (D-ART-016); battler, portrait, card built (H-ART-0044); static battler, no rig | 33 | 4 | 0 | 0 | 0 | part fills | no |
| beast_ph_04 | Beast 4: full set | ART-010/011 | **silhouette + painted master M1 approved: Sailback T3** (D-ART-018); static battler/portrait/card built, no rig, not engine-tested | 33 | 4 | 0 | 0 | 0 | part fills | no |
| beast_ph_05 | Beast 5: full set | ART-010/011 | **silhouette approved: Sparkeel T1; master M1 approved (D-ART-017); battler, portrait, card built (H-ART-0046); static battler, no rig | 33 | 4 | 0 | 0 | 0 | part fills | no |
| beast_ph_06 | Beast 6: full set (**v2 visual reference accepted 2026-12-22, D-ART-045: `scalewall_v2_reference.md`; approved files unchanged; v2 production files NOT produced; silhouette issue open, KI-ART-012**) | ART-010/011 | **silhouette + painted master M1 approved: Scalewall re-roll T2** (D-ART-019); static battler/portrait/card built, no rig, not engine-tested | 33 | 7 | 0 | 0 | 0 | part fills | no |
| beast_ph_07 | Beast 7: full set | ART-010/011 | **silhouette + painted master M1 approved: Glimmerbat T1** (D-ART-018); static battler/portrait/card built, no rig, not engine-tested | 33 | 4 | 0 | 0 | 0 | part fills | no |
| beast_ph_08 | Beast 8: full set | ART-010/011 | **silhouette + painted master M1 approved: Stinkbloom re-roll T2** (D-ART-019); static battler/portrait/card built, no rig, not engine-tested | 33 | 7 | 0 | 0 | 0 | part fills | no |
| tamer_base | Tamer paper-doll proof: 1 body, 1 hair, 1 outfit, 1 accessory, 4-dir idle and walk | ART-005 | planned | 48 | 0 | 0 | 0 | 0 | part fills | no |
| tamer_options | Extra creation options (counts TBD by DES, R-ART-004) | ART-005+ | planned | 0–36 | 0 | 0 | 0 | 0 | — | no |
| npc_tamers | 4 NPC Tamers incl. regional challenger (outfit + hair layers) | ART-009 | planned | 48 | 0 | 0 | 0 | 0 | — | no |
| hab_forest | Dense forest: ground, decor, battle background | ART-009 | planned | 33 | 0 | 0 | 0 | 0 | tiling | no |
| hab_river | River/lake: ground, decor, water edges, battle background | ART-009 | planned | 38 | 0 | 0 | 0 | 0 | tiling | no |
| hab_cave | Cave: ground, decor, crystals, battle background | ART-009 | planned | 33 | 0 | 0 | 0 | 0 | tiling | no |
| region_shared | Paths, transitions, shared decor | ART-009 | planned | 5 | 0 | 0 | 0 | 0 | tiling | no |
| trainer_center | Tamer Center exterior (interior TBD, R-ART-004) | ART-009 | planned | 6 | 0 | 0 | 0 | 0 | — | no |
| poi_x2 | 2 discovery POIs | ART-009 | planned | 10 | 0 | 0 | 0 | 0 | — | no |
| vfx_elem | Element VFX textures for 7 elements (5 CA habitat elements + Arcane, Volt proposed) | ART-008 | planned | 32 | 0 | 0 | 0 | 0 | Godot particles | no |
| vfx_ringground | Terra ground ring texture (grey + alpha, normal blend) | H-ART-0054 | built, composite-checked only | 0 | 0 | 0 | 0 | 0 | — | yes |
| stinkbloom_masks | Stinkbloom core and petal masks (`beast_ph_08__mask_*`) | H-ART-0054 | built, not tested in shader | 0 | 0 | 0 | 0 | 0 | — | yes |
| vfx_misc | Neutral hit, capture, 3 encounter cues | ART-008/011 | planned | 13 | 0 | 0 | 0 | 0 | Godot particles | no |
| ui_battle | Battle UI kit | ART-007 | planned | 54 | 0 | 0 | 0 | 0 | 9-slice cleanup | no |
| ui_economy | Economy UI + currency and item icons | ART-007b | planned | 29 | 0 | 0 | 0 | 0 | 9-slice cleanup | no |
| **Total** | | | | **633–669** | **0** | **0** | **0** | **0** | | |

The total includes the 20-op style reference set, which `production_plan.md` §4 leaves out (that table gives 613–649).

## 3. Measured rates (fill from ART-004)
| Measure | Estimate | Actual |
|---|---:|---:|
| Ops per Beast (full set) | 33 | — |
| Credits per op (by type) | image 0.5–1 (verified); generative fill unknown | API `generate/image` 512x512 transparent: **1** (no quality parameter in the API; 0.5 low may be Studio-only). Test T-001, job 80074b0b, 2026-12-21 |
| Operator hours per Beast | — | — |
| ART hours per Beast (rig + 6 clips + import) | — | — |
| Cost per Beast (₱, all-in) | — | — |

## 4. Playtest package plan (H-ART-0075)
Tier schedule, credit ranges and placeholder register: `playtest_production_schedule.md`. Credits unchanged: 65 used, 185 left.
