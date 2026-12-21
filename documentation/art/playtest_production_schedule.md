# VS-1 playtest package: ENG specifications, prioritized schedule, budget and placeholder register (ART, H-ART-0075)

Status: **PROPOSED; no spend authorized; no scale or spacing decided.** Companions: `playtest_environment_and_world_plan.md`, `playtest_beast_and_card_audit.md`. Nothing is estimated from measurement; all credit and time figures are planning ranges from `asset_tracker.md` / `production_plan.md` / `environment_asset_pipeline.md` (1 credit per generated image is the only measured rate, T-001).

## 1. Asset specifications to confirm with ENG (R-ART-022; coordination, not new rules)
`asset_spec.md` remains the source; this lists what the playtest package adds or depends on. **ENG answers decide; ART does not assume.**
| Topic | Proposal (PROPOSED) | Open question for ENG |
|---|---|---|
| Format | PNG RGBA 8-bit, straight alpha, snake_case `<owner>__<kind>.png`, <= 2048 px per side, 4 px transparent padding, `_licenses.md` row per file | any change to the validator rule set for new owners (`hab_*`, `bg_*`, `npc_*`, `poi_*`, `struct_*`, `card_*`) |
| Ground | tileable 512x512 on a 64 px logic grid; transitions as alpha masks | E-1 method: tile atlas vs. painted chunks vs. hybrid; atlas size limit |
| Occlusion | L0 ground, L1 decals, L2 y-sorted props, L3 overhead, L4 atmosphere; tall assets split `base`/`top` | E-2 y-sort and overhead fade; Godot node structure |
| Collision | collision hint per family (ellipse base, polygon footprint); ENG authors | E-3 authoring method and who draws them |
| Import | backgrounds mipmaps off; sprites linear filter; no per-asset import overrides beyond defaults | confirm project defaults, Android ETC2/ASTC compression vs. lossless, and the Web preview |
| Scaling | `canvas_items` stretch, `expand` aspect; viewport about 2460x1080 on the Redmi 14C **(nominal, to be measured)** | the measured viewport and safe area (R-ART-017); Beast scale still undecided |
| Memory/performance | Android budget not known: a full habitat set (ground, props, backdrop layers) estimated at tens of MB of textures | a **texture memory budget** and a draw-call target on the Redmi 14C (Helio G81-Ultra, Mali-G52 MC2); max atlas size; whether to ship backdrops as 2048-wide JPG/WebP-lossy instead of PNG |
| Animation | shader/AnimationPlayer sway and water shimmer preferred over spritesheets | who owns the shaders; max shader complexity on Mali-G52 |
| Cards | layered card scene, glyph atlas, element frames as 9-patch | structure and atlas budget (R-ART-025) |
Gates before bulk production (not after): **ENG imports and runs one proof set**: one forest chunk (ground + 5 props + path) and the 3 Beasts per backdrop test, on the Redmi 14C, with a frame-time and memory reading. Nothing is mass-produced before that proof (cheaper than redoing 100+ assets).

## 2. Priority tiers
| Tier | Meaning | Rule |
|---|---|---|
| **P0 playtest-critical** | the playtest cannot start without it, or testers will mistake the game for a prototype | all must be real art or an explicitly accepted placeholder |
| **P1 should have** | strongly improves cohesion; do if P0 is done and budget remains | placeholder acceptable only with the director's written OK |
| **P2 optional polish** | atmosphere and delight | after the playtest if needed |
| **P3 future** | not in VS-1 | no budget |

## 3. Prioritized schedule (dependency order, not calendar dates; durations unmeasured)
Calendar dates are **not** given because the pipeline rates (hours per asset) have not been measured (asset tracker §3). The sequence is firm; durations come after Gate 2 below.
| Step | Work | Tier | Depends on | Est. generation credits (range, PROPOSED) | Gate |
|---|---|---|---|---:|---|
| 0 | DES and ENG replies: R-ART-016/017/018/019/020-025; Redmi 14C measurements | P0 | DES, ENG, device | 0 | **Gate 0: layouts and scale decided** |
| 1 | Environment proof set (1 forest chunk), imported and run on the Redmi 14C | P0 | E-1..E-3, step 0 | 6-10 | **Gate 1: ENG accepts method and budget** |
| 2 | Forest set complete (ground, path, trees, undergrowth, decals, transitions) | P0 | Gate 1 | 14-23 (after the proof) | **Gate 2: cohesion composite review; measured credit/hour rates** |
| 3 | Hub + Tamer Center exterior + shop props + common road/fence/signposts | P0 | Gate 2 | 9-15 | |
| 4 | River/lake set incl. footbridge and Eel Pool | P0 | Gate 2 | 22-38 | |
| 5 | Cave set incl. Cave Gate (2 states) and Glimmer Hollow | P0 | Gate 2 | 20-33 | |
| 6 | Player Tamer layers (2 body, 3 hair, 2 outfit; recolors procedural) + idle/walk x4 | P0 | ENG rig/shader (E: palette-map owner) | 30-48 | |
| 7 | 4 NPC Tamers (outfit/hair layers, silhouette cues), exclamation cue, Warden portrait | P0 | step 6 | 30-48 (incl. portrait 3) | |
| 8 | Battle backdrops: forest final layers, river/lake and cave sets, `stage__shadow` | P0 | Gate 0 (scale), director credit approval (8 requested) | 8-14 | |
| 9 | Combat cards: frame, gem, glyph set, art windows, **Option A chosen (0 credits)**; representative layout shown (`ui/combat_card_layout_a_v1.png`), the other 20 wait for approval and DES/ENG answers | P0 | R-ART-023/025 (024 answered) | **0** | |
| 10 | UI kit finish: status icons, element icons, action icons, HP/AP bars, formation screen art, party panel dim state | P0 | ENG UI scaling | 0-6 | |
| 11 | Beast integration validation: import, anchors, VFX overlay, contrast on 3 backdrops, Stinkbloom shader, colour-vision check | P0 | steps 8, ENG | 0 | **Gate 3: all 8 Beasts pass on all 3 backdrops on the Redmi 14C** |
| 12 | Element VFX for the 7 roster elements finalised (some exist); capture, hit, faint, encounter cues | P0 | ENG VFX build | 0-10 | |
| 13 | Main menu / key art, loading art, logo lock-up | P1 | title decision | 6-12 | |
| 14 | Card art option B/C painted illustrations | P1 | director | 8-24 | |
| 15 | Hub background buildings (2-3), more decals/variants, ambient animation, weather overlays, recovery glow state | P2 | | 10-25 | |
| 16 | Volcanic/frozen/coastal environments, Beast rigs, additional Beasts, interiors | P3 | | not budgeted | |
**Order rationale:** proof before volume (credits are the scarcest resource); habitats before NPCs only where ENG's rig/shader answer is not yet in (steps 6-7 can run in parallel with 4-5 if ENG confirms the palette-map shader); backdrops wait for scale (Gate 0).

## 4. Budget position (honest)
| Item | Credits |
|---|---:|
| GameLabStudio Pro credits remaining by our ledger | **185** (65 used; the vendor dashboard may lag) |
| P0 generation, steps 1-12, low end | about 150 |
| P0 generation, high end | about 240 |
| P1 (menu art 6-12 + card art 8-24) | 14-36 |
| P2 | 10-25 |
**Reading:** the P0 package **fits the 185 remaining credits only at the low end**, with no margin for retries on 100+ assets. At the high end the shortfall is about 55 credits (about $4.4 at $0.08/credit); P1/P2 would add 25-60. Four levers exist **without** a new decision on style: (1) kitbash and re-colour (a tree variant is a flip, re-tint and scale of another), (2) paint fewer unique families and reuse across habitats (rock, log, fence), (3) procedural/local composition for ground and atmosphere (0 credits), (4) card art option A. A fifth lever, topping up credits (the plan already assumed 460-610 total for VS-1, KI-ART-003), needs the director. **No credit is spent or committed by this plan.** The ₱8,300 art budget (CA) is not reallocated.
**Director status (H-ART-0077):** card art = Option A, 0 credits. The proof set (about 6-10 credits) and the 8-credit backdrop request are **not approved**: they need separate approval after DES and ENG respond and the Redmi 14C measurements exist. No bulk production authorized. **Decision still requested (R-ART-026, director):** (a) authorize the **8-credit backdrop request** once scale is reconciled, and the **proof set** (about 6-10 credits) once ENG answers E-1..E-3; (b) card art option; (c) whether to top up credits or cut scope if the high end materialises.

## 5. Placeholder register: every placeholder to be replaced before the external playtest
| ID | Placeholder today | Replaced by | Tier | Status |
|---|---|---|---|---|
| PH-01 | Ground tiles x2 per habitat in `placeholder_kit/world` | painted ground sets (step 2/4/5) | P0 | placeholder |
| PH-02 | ENG world scene: 17x9 grid with T/N/P marker blocks | painted region map with real props, NPC and POI art | P0 | ENG, depends on steps 2-7 |
| PH-03 | Placeholder Tamer and NPC rigs in the kit | painted Tamer and 4 NPCs (steps 6-7) | P0 | placeholder |
| PH-04 | Battle background = SR-01 forest crop (all habitats) | 3 habitat backdrops (step 8) | P0 | placeholder |
| PH-05 | No `stage__shadow`; Beasts use ad-hoc ground contact | `stage__shadow` asset | P0 | missing |
| PH-06 | Combat cards: flat panel/mock frames | card kit + art window (step 9) | P0 | placeholder |
| PH-07 | Status/element/action icons: drawn in mockups, partly in-engine glyph font | final icon set (step 10) | P0 | partial |
| PH-08 | Capture device / capsule appearance TBD (Q-V1) | decided appearance and icon | P0 | **blocked on DES/director** |
| PH-09 | Tamer Center, Hub, 2 POIs: marker blocks only | painted structures (steps 3-5) | P0 | placeholder |
| PH-10 | Beast names `PH_*` | approved names (data only; assets unaffected) | P0 for tester-facing text if the client approves names; else disclosed | placeholder |
| PH-11 | Beast battlers 03-08 without Godot import; no `stage__shadow`; `rig.tscn`/`parts.png` warnings | import + validation (step 11); warnings accepted via R-ART-011 | P0 | validation |
| PH-12 | Logo cutout ragged edges (`hiraya__logo_cutout_v1.png`) | clean cutout | P1 | PROPOSED |
| PH-13 | Fonts: Marcellus + Noto Sans [VERIFY] licence | verified licences | P0 (legal hygiene) | open |
| PH-14 | Main menu, loading screens | key art (step 13) | P1 | not started |
Rule: **no placeholder ships silently.** Any P0 placeholder still present at the playtest freeze is reported to the director as an accepted exception in writing.

## 6. Requests opened by this plan
| ID | To | Ask |
|---|---|---|
| R-ART-020 | DES / ENG | backdrop count and use (habitat backdrop for NPC/POI battles), composition rules in the environment plan §5 |
| R-ART-021 | DES | Hub scope: Tamer Center plus props only, or 2-3 background buildings; any extra landmarks |
| R-ART-022 | ENG | the asset-spec table in §1 above; texture memory and draw-call budget on the Redmi 14C; proof-set run |
| R-ART-023/024/025 | DES / director / ENG | combat card anatomy, card art option, card scene structure (audit doc §3) |
| R-ART-026 | Director | credit decisions in §4 |
Existing and still open: R-ART-006 (ENG: environment standards E-1..E-6), R-ART-016/017/018/019.

## 7. Not done
No asset produced; no credit spent; no durations measured; no ENG or DES answer yet; no layout, scale or spacing decided; the cohesion composite and all gates (0-3) are future.
