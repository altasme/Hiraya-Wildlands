# Approved and rejected asset variants (ART, authoritative; director decisions)

Rule: a variant marked **DO NOT USE** must not appear in any composition, preview, atlas, inventory entry or production prompt. Do not regenerate or redesign an approved variant without director authorisation.

## Lamp post
| Variant | File | Status |
|---|---|---|
| **Approved: FRONT-FACING** (front-on pole, lantern, hanging teal leaf banner, hex base; Beast-matched direction test, D-ART-087/088, orientation rule D-ART-084) | `source/direction_test_beast_match/cut/dt_lamp_graded.png` (ungraded source `dt_lamp.png`) | **APPROVED. Use everywhere.** No mirroring. |
| Angled / three-quarter (curved arm, lantern turned, angled base and banner) | `source/p0_style_lock/cut/p0_lamp_post.png` | **REJECTED, DO NOT USE** (marker `p0_lamp_post__DO_NOT_USE.txt` beside it; kept only as history) |
| Phase A cut pieces `phase_a/town_lantern__head_01|02.png`, `town_banner__01..04.png` | generated for Phase A | NOT the approved lamp. Not to be assembled into lamp posts without authorisation. |

**Director CONFIRMED 2026-12-23:** `dt_lamp_graded.png` is the authoritative town lamp; never mirror; light states by zero-credit recolour only (`phase_a/town_lamp__off|on|bright.png`, lantern glass recoloured, silhouette unchanged); Phase A lantern and banner pieces must not be assembled into other lamp posts.

## Where it was fixed (H-ART-0172)
- `source/e1_ground_road/town_integration_test.py` now loads `dt_lamp_graded.png`; `town/integration/*_17x9.png` and `*_wide.png` re-rendered (the earlier previews used the rejected lamp).
- Phase A previews contain no lamp posts. The town package images are schematic and draw lamps as plain markers, no sprite.
- Inventory: `town/05_PROP_AND_DECORATION_INVENTORY.md`, `07_PRODUCTION_ASSET_BREAKDOWN.md` and `data/town_v2_assets.csv` row G1 now say lamp posts reuse the approved front-facing asset; the 3 light states (G1) are produced by zero-credit recolour of that asset, not a new design.
- `ASSET_DIRECTION_SPEC_v2.md` row for `p0_lamp_post` marked REJECTED.
