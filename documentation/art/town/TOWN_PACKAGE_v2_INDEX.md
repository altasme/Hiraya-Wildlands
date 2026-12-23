# HIRAYA Wildlands: Town Design Package v2 (reference reconstruction)

Owner: ART. 2026-12-22. **PROPOSED.** Zero credits, no generation. The reference supplies composition and arrangement only; rendering is HIRAYA's Beast-matched painted direction. Originality and cultural rules (DESIGN.md section 4) apply; emblem names use the `PH_` prefix until brand approval.

Director objective (2026-12-22): recreate the reference as faithfully and completely as possible in HIRAYA's own painted direction, as a playable town in Godot; adapt the world around it. This package replaces the T3 footprint proposal (`../TOWN_T3_BLUEPRINT_PROPOSAL_v1.md`, `../TOWN_T3_PRODUCTION_PLAN_v1.md`; both superseded) and the rev-2 T2 plan (on hold).

## Deliverables

| # | Deliverable | File | Status |
|---|---|---|---|
| 1 | Reference reconstruction | 01_REFERENCE_RECONSTRUCTION.md | complete: 204 elements |
| 2 | Master town blueprint | 02_MASTER_TOWN_BLUEPRINT.md | complete, PROPOSED (needs DES validation) |
| 3 | Building designs | 03_BUILDING_DESIGNS.md | design briefs and dimensions; painted designs come from phases A and B |
| 4 | Environment and terrain | 04_ENVIRONMENT_AND_TERRAIN.md | complete as specification |
| 5 | Prop inventory | 05_PROP_AND_DECORATION_INVENTORY.md | complete |
| 6 | Gameplay and navigation overlay | 06_GAMEPLAY_AND_NAVIGATION_OVERLAY.md | ART geometry checks pass; DES/ENG validation pending |
| 7 | Production asset breakdown | 07_PRODUCTION_ASSET_BREAKDOWN.md | 48 lines, 515 sprites |
| 8 | Godot plan | 08_GODOT_IMPLEMENTATION_PLAN.md | requirements for ENG |
| 9 | Fidelity review | 09_QUALITY_AND_FIDELITY_REVIEW.md | pre-production audit; painted comparison per phase |
| 10 | Production budget | 10_PRODUCTION_BUDGET_AND_PHASES.md | cap 107 credits for all, phase A cap 8 |

## Headline findings

- Reference reconstructed: **204 elements**, none omitted or moved. Region grows to 96 x 70; 16 DES constraints need adaptation (02 section 4).
- ART geometry checks: 0 unreachable walkable tiles, 15 of 15 doors reachable, TC entrance 3 steps from spawn.
- **One DES limit fails on the faithful layout**: gate approach 53 steps against a limit of 40.
- Budget: 67 base / 91 expected / 107 hard-cap credits in eight phases (about 9 would remain of 116). Whole-town PNG about 44.2 MB: streaming is mandatory.
- Unvalidated: DES `verify_layout.py` (70 rows), encounters, server collision, placement R1-R9, Godot, any painted asset, device memory.

## Revision log

- **v2.1 (H-ART-0169):** DES findings D1-D4 and D6 incorporated: 6-tile west lane (17..22, 46); NPC-05, 06, 09 moved; DES's exact cover (153 rectangles) is authoritative and ART's cover is retired. Open for the director: DQ-1 region size, DQ-2 habitat re-cut, DQ-3 gate approach (limit 56 or east lane), DQ-4 west lane, S1 Scout facing. See `ADAPTATION_REGISTER.md`.
- **Phase A (H-ART-0168):** Tamer Center hero produced, see `phase_a/`.

Images are in `images/`, data in `data/`, source scripts in this folder (`ref_registry.py`, `town_pkg.py`, `pkg_build.py`, `pkg_data.py`, `pkg_docs.py`).
