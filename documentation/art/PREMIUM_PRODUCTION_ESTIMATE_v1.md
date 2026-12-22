# Revised production estimate against the approved premium benchmark (v1)

| Field | Value |
|---|---|
| Owner | ART |
| Date | 2026-12-22 (H-ART-0138) |
| Status | **PROPOSED ESTIMATE. Nothing authorised.** Requested by the director after approval of `PAINTED_WORLD_STYLE_GUIDE_v2.md`. It is not a production stage and nothing here was executed. |
| Credits | 153 reserved, 0 spent. No image generated. O1-O5 not started. The older O1-O5 plan (35 / 46 / 60) is **superseded by this estimate for planning** (it was sized for the earlier simpler kit) and stays on file as history. |
| Basis | Measured: **1 credit per image**. **Unmeasured:** yield per image (how many images are kept), cost at higher resolution, and consistency across a premium set. Retry factors **1.14 / 1.43 / 1.86** (min / expected / max) are earlier assumptions, applied with rounding up. Every number below is a **proposal**, not a quote. |

## 1. What the premium benchmark changes (honest reading)
1. **A concept-first validation is added** (§3, V1 and V2). The guide requires every set to pass asset and scene tests and an in-engine director review (§1.2); that cannot be judged from the old five-image "representative sample".
2. **More images:** original-design landmarks (Tamer Center, Cave Gate, footbridge, Glimmer Hollow, Eel Pool, signposts), at least three tree outlines and a hero tree per habitat, hub identity, and variety to avoid repetition. The old kit had 30 images, one or two variants per family.
3. **Higher retry risk:** matching a consistent painted finish and the approved Beast portraits across many generated images is the main risk. The 1.86 maximum factor may prove optimistic for hero landmarks; see §5.
4. **Procedural savings are kept:** class boundaries and transitions stay programmatic (0 credits); ground families are generated once as seamless tiles and cut; recolour variants are produced procedurally where they pass the tests.

## 2. Proposed stage structure
Each stage needs your separate authorisation before any credit is spent; each ends with a report and a stop. **Stage order is a proposal.**

| Stage | Purpose | Images | Credits min / expected / max | Gate before the next stage |
|---|---|---|---|---|
| **V1 Concept validation** | 3 Tamer Center silhouettes (differ in overall shape), 4 habitat key paintings (hub, forest, river, cave), 1 landmark-language frame (Cave Gate and footbridge). Concepts only, not game assets | 8 | 10 / 12 / 15 | director selects Tamer Center silhouette and confirms habitat look; measured yield replaces assumed factors |
| **V2 In-engine slice** (hub-to-forest edge) | Tamer Center final exterior, hub plaza and road tiles, forest ground A, one hero tree, two props, signpost; integrated by ENG, checked on desktop and a phone | 8 | 10 / 12 / 15 | scene tests and director review of a real screenshot (§1.2 test 7) |
| **P1 Hub and gate** | remaining hub tiles and props, Cave Gate closed and open, signage set | 11 | 13 / 16 / 21 | per-stage report, validation |
| **P2 Forest complete** | ground B, three tree outlines plus hero, bush, rock, decal sheet | 12 | 14 / 18 / 23 | same |
| **P3 River** | water, shallow edge, bank ground, reeds, rock, footbridge, Eel Pool | 12 | 14 / 18 / 23 | same |
| **P4 Cave** | floor, wall edge, limestone-like formations, two crystal colours, Glimmer Hollow | 11 | 13 / 16 / 21 | same |
| **Environment total** | | **62** | **74 / 92 / 118** | |

(P1-P4 sum to 46 images; stage credit rows are rounded up individually, so the table total may exceed 46 x factor by 1-3 credits. Totals above are the sum of the rows.)

## 3. Totals against the 153 credits
| Scope | Credits min / expected / max | Left of 153 (expected, max) |
|---|---|---|
| Environment: V1 + V2 + P1-P4 | 74 / 92 / 118 | 61 / 35 |
| Items that are **outside** this estimate but still needed for a complete VS-1 look, from earlier plans, not re-estimated for premium: Tamer design step S1 (4 images, 5 / 6 / 8), NPC sprites flattened at three facings (15 / 19 / 24), backdrops (2 / 3 / 4) | 22 / 28 / 36 | |
| **Combined** | **96 / 120 / 154** | **33 left expected; the maximum case exceeds 153** |
Not included at all: card art (held; a zero-credit proof exists), the full Tamer animation set beyond S1, UI art beyond procedural work, VFX art, extra variants, rework after a failed validation. **The premium environment alone fits in 153 at every factor; the whole VS-1 art set does not fit with confidence at the maximum factor.** This is the honest finding.

## 4. Technical dependencies (ART requests no ENG work; these need confirmation before production)
| Id | Dependency | Owner | Blocks |
|---|---|---|---|
| PW-E1 | first-load budget and the world-art share against a premium bar | ENG | P-stages |
| PW-E2, E3 | mipmaps, filtering, gutter reader, texture compression on painted tiles | ENG | V2 |
| PW-E4, E5, E8 | draw model, canopy layering, large landmark sprites (Tamer Center size, anchor, sort point), art-layer format if sizes change | ENG | V2, P1 |
| PW-E6 | baked light is sufficient (ART assumes baked) | ENG | all |
| PW-E7 | device and memory ceiling on Redmi 14C and Windows | ENG | validation of V2 onward |
| V2 integration | ENG integration of the slice into the game build | ENG | V2 acceptance |
Design dependencies: **PW-D1** (Tamer Center size beyond 4x3 or overhang past the taper), PW-D3 (canopy occlusion), PW-D4 (slow terrain), PW-D12 (English sign wording), PW-D13 (cave identity), PW-D10 (NPC briefs, for NPC sprites). Art-side: concept look chosen by the director before V2; naming and `_licenses.md` rows per asset; magenta-edge cleanup question (held, depends on ENG).

## 5. Likely retries and risks
- Expected factor 1.43 means about 7 in 10 images are kept at best; for **hero landmarks** (Tamer Center, Cave Gate, footbridge) a worse yield is plausible, since silhouette and architectural originality are judged harder. If V1 measures a yield below about 50 %, the expected column should be re-quoted before V2.
- **Style consistency:** repeated generation drifts; mitigation is concept lock in V1, a shared reference set, and procedural harmonising of palette to the §4.3 value bands, all unverified.
- **Browser budget:** painted detail may press on the proposed ~3 MB world-art share; ENG confirmation can force fewer or smaller images.
- **Cost of resolution is unmeasured:** if higher-resolution generation costs more than 1 credit per image, every figure rises. V1 should measure it.
- Failure at a gate means rework credits not counted above.

## 6. Levers if the budget must shrink (options only, not decisions)
Defer P4 or reduce variants; reuse recolours; generate hero landmarks only and paint ground procedurally; cut V1 habitat key paintings to the two least certain habitats; defer NPC and card art to a later top-up. Any change needs your decision.

## 7. Recommendation
If you choose to proceed, authorise **V1 only** (8 images, expected 12 credits, hard cap 15, then stop and report yield, per-image cost at the intended resolution, and the Tamer Center silhouettes). Nothing happens until you authorise it.

## 8. Not done
No generation, no concept, no asset, no credit spent (153 left), no ENG request, no change to approved Beast files or the placeholder world, no decision on any lever. Estimate figures are assumptions awaiting V1 measurement. The three handoff drafts remain uncommitted.
