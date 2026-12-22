# Review package v2: technical sheets, environment asset list, painted-proof proposal (H-ART-0115, PROPOSED)

Director review of the concept sheets (2026-12-22, ART D-ART-067). **Credits spent: 0 (153 left). Nothing generated, nothing in `client/`.** This package contains what can be made without credits. The painted NPC and Tamer Center proofs the director asked for **need generation credits**, which his message does not authorise ("no additional image-generation spending"), so they are specified and quoted in section 3 and **not produced**.

## 1. Director decisions applied
| Item | Decision | ART action |
|---|---|---|
| NPC Tamers | the four designs accepted as the visual-direction baseline; keep silhouettes, equipment, colour identities; 84/112/168 px comparison stays in the readability review; not final painted-art approval | no design change; silhouette test kept (`npc/npc_silhouette_test_v1.*`) |
| Landmarks | continue Tamer Center, Cave Gate, Footbridge, Eel Pool, Glimmer Hollow; "Tamer Center" is the building's identity, recovery shown by environmental design; Glimmer Hollow natural and restrained, no shrines, religious imagery or symbols | thumbnails re-captioned (recovery cued by lantern and rest bench, no emblem or cross); the name stays |
| Tamer Center sheet | clean technical sheet, readable non-overlapping labels; no final dimensions or placement until DES and ENG confirm | `world/tamer_center_technical_sheet_v2.png` (supersedes the v1 envelope study) |
| Region | illustrative planning direction only; DES owns layout and gameplay rules; ART changes no paths, encounter areas, discovery locations or navigation | no layout change; the open ART assumption (river off-map south edge) stays a question to DES (R-ART-036) |
| Production | no bulk production or generation spend; before final painted assets: keep the approved painted 2D identity, check Beast consistency, confirm 112 px readability, coordinate dimensions with ENG, keep proposed dimensions apart from approved specs | sections 2 to 4 |
| Finish line | construction drawings and flat mockups are not game assets | labelled on every sheet |

## 2. Clean technical sheets (0 credits)
- `documentation/art/concepts/prototype_phase3/world/tamer_center_technical_sheet_v2.png`: five envelope options (extension left 0 to 4 tiles), each with free plaza tiles, north-road lanes under the roof band and the DES check result, a legend, and a dimension table with approved and proposed values in separate blocks.
- `.../world/landmark_dimension_sheet_v2.png`: Footbridge 448 x 192 (approved 7 x 3 tiles), Cave Gate 384 wide (approved passage) with 256 high (proposal), Eel Pool 192 x 160 (proposal), Glimmer Hollow 256 x 192 (proposal), player frame 56 x 112 and the proposed NPC frame 96 x 128 with the measured figure sizes.
- Blue = approved or DES value, orange = ART proposal, on every sheet. Findings unchanged: no 512 x 384 placement clears the north road start; options and ART's preference (taper the roof) are on the sheet; DES and ENG decide.

## 3. Painted proofs: proposal and quote (NOT produced; needs a separate credit approval)
Purpose: show real painted style for NPCs and the Tamer Center before any production spend. Rate: 1 credit per generated image (the only measured rate); retry factors as in the forest-proof quote (about 1.14 / 1.43 / 1.86).
| Proof set | Images (first attempt) | Credits min / expected / max |
|---|---|---|
| **A (recommended)**: Warden front view, Scout front view, Tamer Center exterior | 3 | 4 / 5 / 6 |
| **B**: A plus Angler and Prospector front views (all four NPCs) | 5 | 6 / 8 / 10 |
| Portrait add-on: Warden portrait | 1 | 2 / 2 / 2 |
Why these: Warden (tallest, vertical, the one portrait) and Scout (the weakest hook and the palette-closest pair with the Prospector) are the hardest NPC reads; the Tamer Center sets the building language. B adds the widest hook (Angler) and the stooped pack silhouette (Prospector).
Method if approved: concept image of each figure, then a procedural cut-out and downscale to 112 px class height with the Scalewall pipeline (0 further credits); the approved Beast art (for example Sprigdeer and Mudhorn) goes in as a style reference image where the tool allows it, and the checks below are run before anything is shown as a proof.
Acceptance checks (all must be reported, pass or fail): (1) side-by-side with approved Beasts for painted-style consistency (no pixel art, no franchise look); (2) 112 px, 84 px and 168 px silhouette and palette test against the existing sketches; (3) hook elements still readable at 112 px; (4) cultural integrity review (no emblem on staff, key, gate or coat; no real-group garment); (5) Tamer Center keeps the name, recovery cued by a lantern and rest bench, no cross or emblem; envelope inside 512 x 384; (6) edges, alpha and size per the Batch 1 checks. Output stays under `documentation/art/` as proofs, **not** in `client/`.
Decision needed from the director: approve set A (about 5 credits expected, 6 maximum), set B, or none.

## 4. Environment asset list (production, NOT authorised). Approved facts and proposals kept apart
Approved facts come from D-DES-058, `prototype_requirements.md` and `region_art_answers_r_art_035.md`. Everything in the "proposed" column is ART's and unconfirmed by ENG.
| Asset | Approved facts | Proposed size and spec | Status | Waiting for |
|---|---|---|---|---|
| Forest ground and 3-tile road | tile 64 px; roads 3 tiles (192 px); forest rect x 10-39, y 24-63; soft edge x 36-39 | ground 512 x 512 tileable, road tile or strip | concept only | ENG ground method (TileMap or polygon fill) |
| Forest props: 2 trees, bush, rock, log | clusters 2 x 2 to 4 x 4 tiles in DES rules | 4 px padding, painted, mipmaps | concept only | ENG pivot rule, texture budget |
| Hub plaza and 2 props | hub x 40-55, y 46-58, no encounters | plaza tile 512, props about 128 | concept only | DES prop choice |
| Tamer Center | footprint 256 x 192 (x 44-47, y 47-49), entrance (46, 50); painted up to 512 x 384 for concepts | non-blocking roof layer, taper over the north road start | sketch + technical sheet | DES and ENG on placement |
| Cave Gate closed and open | passage 6 tiles (384 px) at y 24; rock walls both sides | 384 x 256 each, no emblem | sketch | none for size; ENG for state swap |
| River kit: water, bank/shallows, reeds, bank rock | river 7 wide, banks, 2-tile shallows, lake x 76-85, y 28-35 | water tile 512, bank tile 512 | concept only | DES river-course confirmation (R-ART-036) |
| Footbridge | 7 x 3 tiles (448 x 192), tiles x 66-72, y 44-46 | deck, rails, approach flares | sketch | none for size |
| Eel Pool | position (86, 40) | about 192 x 160 | sketch | none |
| Cave kit: floor, wall edge, stalagmites, crystals | halls and chamber per DES, floor 60 % | floor tile 512, edge tile | concept only | none |
| Glimmer Hollow | position (48, 3) | about 256 x 192, natural, no symbols | sketch | none |
| Battle backdrops river and cave | one backdrop per habitat (PROPOSED default: Scout and forest, Angler and river, Prospector, Warden and cave) | 1920 x 1080 RGBA | not started | credits |
| NPC sprites x 4, Warden portrait | 112 px class; one portrait (Warden) | frame 96 x 128; portrait 512 x 512 | design accepted, painted proof pending | N-A / N-B ruling, proofs, ENG frame |
Naming and checks as in the plan: `hab_forest__<family>_<name>_<variant>.png`, `npc_ph_0N__sprite_<dir>.png`, PNG 8-bit RGBA, licence row, `validate:assets` clean.

## 5. Dependencies and coordination (open)
ENG (R-ART-037): NPC frame size, ground method, camera zoom, texture budget. DES (R-ART-036): river south end, Tamer Center roof band, river-course confirmation, support for the N-A/N-B ruling. Director: proof set A, B or none; N-A or N-B (still unanswered); production budget. No reply from DES or ENG to R-ART-036/037 as of this commit.

## 6. Not done
No painted proofs (credit-gated), no generation, no assets in `client/`, no final dimensions or placement, no device evidence (112 px readability remains unmeasured, KI-ART-013), B-3 open, handoff drafts uncommitted.
