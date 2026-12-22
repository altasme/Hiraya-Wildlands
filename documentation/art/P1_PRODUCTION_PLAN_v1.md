> **SUPERSEDED by `ENVIRONMENT_PRODUCTION_PLAN_v2.md` (H-ART-0156).**
> **STATUS (H-ART-0154, D-ART-087): the P1a finish direction is NOT approved and trees/amenities must now be front-facing and Beast-matched. This plan is on hold and must be rewritten after the director reviews `DIRECTION_TEST_BEAST_MATCH_REPORT_v1.md`.**

# P1 Production Plan v1 — PROPOSED (ART, 2026-12-22, H-ART-0152; updated H-ART-0153)

## DIRECTOR DECISION RECORDED (D-ART-086): standard home = Option B, Low Box Home
Approved visual direction: ordinary residential buildings about **6 tiles wide x 5.5 tiles tall**; modern box-style, front-facing facades; door about 1.05 to 1.15 x the Tamer's visible height; R2 language kept (warm windows, matte painted surfaces, timber accents, colourful planting, clean roof silhouettes); buildings and street furniture face the player; trees, shrubs and natural vegetation stay three-quarter; the front-facing rule is not applied to every environmental asset. **The smooth-digital finish is not approved**; a genuinely hand-painted look with visible brushwork and texture is required without losing gameplay-scale readability; the zero-credit filter is rejected as a final solution. Authorised now: **P1a only** (3 variants, expected 3 credits, hard cap 5, stop and report). P1b, P1c, P1d are NOT authorised. DES and ENG boundaries unchanged; no building or Tamer Center footprints assumed.
**P1a executed (3 credits): see `P1A_FINISH_CALIBRATION_REPORT_v1.md`.** Result summary: all three variants front-facing; V2 (oil/impasto) most visibly hand-painted; at door-rule scale the homes are 5.5 tiles tall as required but 8.4 to 8.9 wide (not 6), so the next prompt must fix the facade aspect; finish still only partly hand-painted. Awaiting your review; no further spend. Sections 3 and 4 below were written before this decision (Option A/B text kept as history; Option B is now the standard).

---
Original header: PROPOSED, not authorised.

Director decision D-ART-083 and the orientation-by-function revision (D-ART-084) approved `ASSET_DIRECTION_SPEC_v2.md` as the **visual direction only**. This plan is for review. **Nothing is generated, 0 credits spent, no P1 work started.** P0 ledger stays 5 of 5; credits remaining about 131. DES and ENG ownership unchanged (every DES/ENG item below is an ask, not an assumption).

## 1. The six refinements: how each is answered
| # | Your refinement | Answer in this plan | Status |
|---|---|---|---|
| 1 | Notice board clearly front-facing | **Correction of my earlier claim:** I called the P0 board compliant, but looking at it again it is **turned about 30 degrees** with an angled gable roof, so it is not clearly front-facing. It cannot be fixed without regeneration. It is in the P1c furniture sheet with an explicit "straight-on, symmetrical" prompt and a symmetry check. | needs generation |
| 2 | Bench, planter, lamp and amenities front-facing | The P0 bench and planter were generated three-quarter (non-compliant). P1c regenerates bench, 2 planter types, 2 lamp types (banner turned straight-on), signs, fence, mailbox, bicycle rack as **front-facing sheets** with the rule "functional front toward viewer, symmetrical, top surface only slightly visible". | needs generation |
| 3 | Trees, natural vegetation, environmental objects three-quarter | Kept as generated for P0; P1d (optional) extends the kit (2 more trees, rocks, shrubs); ground flowers and grass become ground decals (P2). | partly done |
| 4 | More visibly hand-painted finish, clear at gameplay scale | See §2: finish calibration first (P1a), with a go/no-go gate. | **open risk** |
| 5 | Consistent Tamer-to-object proportions | See §3: one proportion table, every prompt and every cut is checked against it. Decision needed on home height (D1). | needs your decision |
| 6 | Keep modern box homes and cheerful HIRAYA identity | R2 stays the building reference. Teal leaf emblem, warm window light, planting skirts, colourful accents retained. | carried |

## 2. Painted-finish approach (refinement 4) and what I tested at zero credit
Findings so far: P0 samples were prompted with "polished professional finish", which pushes toward glossy digital rendering; R2 added gouache/watercolour wording and was visibly better but still smooth.
**Zero-credit test (this turn):** a deterministic painterly pass (Kuwahara filter, brush-direction streaks, paper grain) on the R2 home and the tree: `documentation/art/overworld/p0_style_lock/finish_test_before_after.png`. **Result: not good enough.** It adds texture but reads as mottled noise/stucco speckle, softens window frames and the door, and does not look like brush strokes. I do not recommend post-processing as the answer; I keep it only as a possible light finishing grain (about one third strength) after a better generated source.
**Proposed approach (needs generation to validate):**
1. Prompts name the painting medium and its evidence ("visible gouache brush strokes following the form, flat colour shapes with directional strokes, dry-brush edge texture, paper grain, slightly rough edges, hand-painted illustration") and drop "polished", "professional", "clean", "crisp", "detailed render".
2. **P1a finish calibration** (3 generations expected, cap 5): the same R2 home brief generated with 3 prompt variants, then the one that survives a gameplay-scale look (100% crop) is chosen. No other asset is generated before this passes.
3. Measurable proxy (not a substitute for your eye): mid-frequency texture energy and low specular-highlight fraction on the building facade vs R2, plus your side-by-side review at 1920x1080 and a 2340x1080 crop.
4. Clarity guard: windows, doors, signs and edges must stay readable at the 17x9 view; a finish that hurts clarity fails.
**If P1a fails** (no variant is visibly hand-painted): stop and report; options then are a human painter for the finish pass or a different generation tool; no further generation is spent.

## 3. Proportion table (refinement 5) — PROPOSED, one source of truth (logical px at 64 px per tile; authored at 128)
Reference: placeholder Tamer frame 96x144 logical; visible figure about 120 px tall (1.9 tiles). The Tamer art will be replaced by painted art; the table is expressed relative to the visible figure H (H = 1.9 tiles) so it survives the repaint.
| Object | Size relative to H | Tiles (approx.) |
|---|---|---|
| Door (opening) | 1.05 to 1.15 x H high, 0.55 x H wide | 2.0 to 2.2 high x 1.1 wide |
| Home, two-storey narrow box (**Option A**) | facade 3.3 x H high, roof band extra 25%, width about 3.2 x H | **about 6 wide x 7.5 tall** |
| Home, low box (**Option B**, one storey and a half) | facade 2.4 x H, width about 3.2 x H | about 6 wide x 5.5 tall |
| Shop | width about 3.6 x H, facade about 2.5 x H (awning at door height) | about 7 x 5.5 |
| Tamer Center | landmark: width about 5 to 7 x H, height about 4 x H | about 10 to 13 wide x 9 tall; the DES footprint is a separate question |
| Tree (large) | canopy width about 1.8 x H, height about 2.6 x H | about 3.4 wide x 5 tall (hero larger) |
| Shrub | 0.5 to 0.8 x H | 1 to 1.5 |
| Lamp post | 1.6 x H | about 3 tall |
| Bench | width 1.3 x H, height 0.6 x H | about 2.5 wide x 1.2 tall |
| Planter box | width 1.0 x H, height 0.45 x H | about 2 wide x 0.9 tall |
| Notice board | height 1.2 x H, width 1.1 x H | about 2.1 x 2.3 |
| Sign | height 1.1 x H | about 2.1 tall |
| Fence section | width 1.0 x H, height 0.55 x H | about 2 wide x 1 tall |
**Why the door matters:** the P0 R2 home was generated with a door only about a quarter of its facade height, so a believable door forced a home about 8 x 8 tiles. P1 prompts will specify a door about 35% of the facade height. **Decision D1 for you:** Option A (two-storey, about 6x7.5 tiles) or Option B (one and a half storeys, about 6x5.5) as the standard home; or keep the reference-image ratio (door about 0.7 x Tamer) at the cost of believability. DES footprints are not decided by this table.
Enforcement: each cut sprite is scaled to the table by a script (door and figure measured), not by eye; the composition renders show a 1-tile ruler and the Tamer.

## 4. P1 scope, asset inventory and generation count (PROPOSED; all ESTIMATES; nothing authorised)
P1 is split into gated sub-phases so spend stops early if the finish fails.
| Sub-phase | Content (ids) | Base gens | Expected | Cap |
|---|---|---|---|---|
| **P1a Finish calibration (gate)** | R2 home brief x 3 prompt variants; pick | 3 | 3 | 5 |
| **P1b Buildings** | `bld_home_a..d` (4 box homes, 2 per sheet, front-facing, door 35%); `bld_shop` (front-facing, awning); `bld_tamer_center` (2 candidates, modern glass atrium, emblem sign "TAMER CENTER", teal-gold accents) | 5 | 8 | 12 |
| **P1c Street furniture (front-facing)** | sheet 1: `prop_lamp_a/b`, `prop_bench`, `prop_planter_a/b`; sheet 2: `prop_noticeboard`, `prop_sign_a/b`, `prop_fence_seg`, `prop_mailbox`, `prop_bike_rack` | 2 | 4 | 6 |
| **P1d Nature kit (three-quarter, OPTIONAL in P1)** | 2 tree sheets (4 to 6 trees incl. hero), 1 rocks and shrubs sheet | 3 | 4 | 6 |
| **Total** | about 4 homes, 1 shop, 1 to 2 Tamer Center candidates, 11 street-furniture items, 8 to 12 nature items | **13** | **19** | **29** |
- **Measured retry factor so far:** buildings needed 3 jobs for 1 accepted home (isometric reject, R1 over-corrected, R2 accepted) = factor 3; vegetation and props 1.0 (one sheet each). I therefore use about 1.6 on buildings and 1.5 on furniture; **still unverified**.
- Each job costs 1 credit (17 of 17 jobs previously); sizes up to 1536x1152 cost the same. At the documented $0.08 per credit, expected about $1.5, cap about $2.3.
- After the expected spend about 112 credits would remain. P1d can be dropped (-4 expected).
- Out of P1 (later phases, unchanged): ground families, edges, water, bridge, plaza centrepiece (P2/P3), painted Tamer and NPC characters (separate scope), animations, waterfall and other optional items.
- Per-asset sizes and formats are as in the proof breakdown §5 (128 px per tile authored, RGBA PNG, atlases at most 2048, gutters), with the cut to the proportion table in §3.

## 5. Dependencies
- **Director:** authorise P1 scope and caps separately; decide D1 (home option), whether the P1d nature kit is included, whether bench and planter are only decor or interactable (affects collision, DES).
- **DES (asks only, R-ART-050 already open):** proof layout, footprints (Tamer Center and homes, since the proportion table implies much larger footprints than the 4x3 and 5x3 asks), plaza and decoration footprint rule, whether furniture blocks movement. Nothing is assumed.
- **ENG (confirmation only, R-ART-051 open):** atlas scale 0.5 for 128 px-per-tile art, sort anchors and occluders, VRAM compression, memory budget. No implementation requested.
- **ART internal:** shared prompt kit v2 (medium wording, per-class view, door rule), cutter generalisation for front-facing sheets, scale-to-table script, symmetry and finish checks, `_licenses.md` rows. All zero credit.
- **Cross-department:** painted Tamer and NPC art is not in P1; the placeholder Tamer is not a style benchmark.

## 6. Acceptance criteria for P1 (director's in-game or full-size review is final)
1. **Finish (P1a gate):** at 100% gameplay scale the facade shows visible hand-painted strokes and surface texture; no glossy specular glass or 3D-render look; windows, door and signs remain readable at 17x9 and at a 2340x1080 crop.
2. **Orientation:** buildings and all street furniture are front-facing (symmetry check: the vertical axis of the object is within 5 degrees of straight on, no visible side faces); the notice board in particular reads straight-on; trees and nature stay three-quarter.
3. **Proportions:** every cut sprite sits within 5% of the §3 table relative to the Tamer figure; door about 1.05 to 1.15 x H.
4. **Consistency:** shared light (upper left), colour palette bands, edge treatment and shadow recipe across buildings, furniture and the existing trees; greyscale hierarchy with the Tamer on top.
5. **Identity:** modern box homes, teal leaf emblem, warm window light, colourful planting, no franchise designs, no crosses or religious symbols, English-first signage ("TAMER CENTER" legible).
6. **Technical:** clean cut (no magenta fringe), RGBA, named per convention, licence rows, within the 2048 atlas rule, zero side effects on client, DES or ENG files; no import or integration claimed.
7. **Process:** spend within sub-phase caps with a stop-and-report after each; measured retry factor reported; every report lists what is not done.
8. **Composition test:** a zero-credit gameplay-scale composition of P1 outputs with the ruler and Tamer reference, reviewed before any P2 request.
Status vocabulary stays separate: produced / cut / composited are not imported, integrated, visually validated or device-verified.

## 7. Risks
Finish may not be achievable with this tool (P1a gates it); no edit/inpaint endpoint exists so corrections are regenerations; building repeatability is untested beyond one home; front-facing prompts may drift to isometric (it happened once); large building footprints conflict with DES numbers; the finish pass at post-processing level failed this turn.

## 8. Not done
No generation, no spending, no P1 production, no DES or ENG change, no footprint decision. The handoff drafts remain uncommitted.
