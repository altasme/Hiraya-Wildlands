# World Art Expansion — Inspection Findings and Proposed Sequence (ART-012)

| Field | Value |
|---|---|
| Owner | ART |
| Status | **PROPOSAL for director approval.** Nothing in §3–§6 is started. Written in response to the director's "World Art" directive of 2026-12-21 |
| Preserves | ART-001 style guide v0.1, ART-002 asset spec, ART-003 placeholders, ART-004 Beast proof, ART-005 Tamer proof, ART-006 vendor brief, the ₱8,300 art budget (GDD §18.1, CA) |
| Labels | CLIENT-APPROVED (CA) · PROPOSED (P) · TBD · TECHNICAL REQUIREMENT (TR), as in GDD §0.1 |

## 1. What I inspected
`CLAUDE.md`, `handoff/README.md`, `departments/ART.md`, GDD v2.1 (§3.1, 3.3, 5.1–5.3, 14.1–14.4, 18), all three handoff files,
`decisions.md`, `data/_sources.md`, `design/world/vs1_art_counts.md`, `vs1_roster.md`, the 8 Beast briefs, `client_questions.md`,
and every file under `documentation/art/`. The repo tree: `client/` exists (Godot project, empty `src/` and `scenes/` folders) but
**`client/assets/` does not exist yet** (ART-003 not done), and there are no generated or painted world assets of any kind.

## 2. Findings that shape the plan
1. **What is client-approved about the world is thin (GDD v2.1).** CA: regions with their own "environmental identity, encounter pools,
   NPC Tamers, quests, landmarks"; environment types "forests, caves and mineral areas, rivers/lakes/coasts, volcanic, frozen, and future
   specialized habitats" (§3.1); POIs such as "shrines, nests, crystals, abandoned structures, hidden areas" (§5.3); NPC placement "near roads,
   camps, bridges, settlements, landmarks" (§5.4); 3/4 top-down overworld (P, D-17). Volcanic, frozen and coastal are CA environment **types**
   but are **not in VS-1** (GDD §2.2 has 3 habitats), so they get art direction only, with no asset budget.
   Nothing in the GDD says what settlements, ruins, research facilities or architecture look like or mean. Those are **PROPOSED visual
   concepts** and must not be written as lore (the director's instruction; DESIGN.md §4).
2. **Cultural risk is real and sits in this scope.** `_sources.md` already says shrines, caves and burial sites must be *invented*, no ethnic group's
   name or symbol is used, and sacred material (anito, diwata) is not decoration. Architecture is the place where copying goes wrong. Rule I
   propose: architecture is an **original fantasy language built from materials, climate and construction logic** (stilt/raised floors for
   flood and heat, thatch and bamboo as *materials*, lashing, lifted granaries, open-air shaded porches), and **no carved motif, textile
   pattern, tribal-specific form or ritual structure** is used until DES/the director supply a cited source and a `[VERIFY]` pass.
3. **I can't research with the access I have.** This environment reaches `gamelabstudio.co` and package registries only. I can't look at
   reference photographs, museum or heritage-site pages, and the existing `_sources.md` was itself written without opening pages. So
   "researched references" would have to be one of: (a) the director or operator supplies licensed/own reference images and links;
   (b) the director approves adding named hosts to the environment (e.g. a public-domain/CC image source, an architecture reference); or
   (c) I write the bible from general knowledge and mark every reference claim `[VERIFY]`. I recommend **(c) now, (a)/(b) before anything is
   treated as final**. I will not invent citations or image licenses.
4. **Budget reality.** The existing plan (`production_plan.md`) already puts VS-1 at roughly 460–610 credits (≈ $37–49) against $20/month
   and ₱8,300, and flags the gap as KI-ART-003 `[CLIENT]`. Documents cost zero credits. Any new generation adds to that, and API images cost
   **1 credit** each, not 0.5 (T-001). This expansion must therefore be sequenced so the world proof draws from the **existing ART-009
   allocation** (3 habitats: ground, decor, battle background; 2 POIs; Trainer Center exterior) rather than adding to it.
5. **Priority conflict to resolve, not hide.** The ART brief makes ART-004 (Beast proof) and ART-005 the M0 priorities and ART-009 (region art)
   an M2 task. The directive wants a forest proof now but says not to disrupt ART-004. Both are possible only if the forest proof is **small and
   capped** (§5) and runs **after** the style_refs set so it inherits approved palettes.
6. **Task-size rule.** `CLAUDE.md` §3 allows 2–3 files per task. The directive asks for 3 new documents, an expanded prompt pack, a Godot scene
   and generated assets, so it is split into the tasks in §3.
7. **GDD naming.** The directive says GDD v2.1; the file is `HIRAYA_WILDLANDS_GDD_v2.md` and its header reads v2.1. No conflict.
8. **Technical specs are not mine to change.** Anything that alters `asset_spec.md` (tile sizes, layering, occlusion, collision authoring) goes
   in as a **PROPOSED addendum with `[ENG]` items** and waits for ENG (R-ART-002 pattern), per the directive.

## 3. Proposed documents (in order; each is one task ≤ 3 files + handoff)
| ID | Deliverable | Files | Credits | Depends on |
|---|---|---|---|---|
| ART-012a | **World Art Bible** (directive §2 A–E) + **VS-1 regional bible** (directive §3, three habitats) | `world_art_bible.md` (regional section inside it, to avoid a 4th file) | 0 | this plan approved; DES answers help but don't block (unknowns marked TBD) |
| ART-012b | **Environment Art Standards** (directive §4): camera, walkable vs blocked, path readability, layering, occlusion, landmarks, mobile readability, collision hints for ENG | `environment_art_standards.md` | 0 | ENG answers to E-1…E-6 (§6) for final status; drafted PROPOSED first |
| ART-012c | **Environment Asset Pipeline** (directive §5): families, naming, sizes, layers, transparency, reuse and variation rules, per-family cost model | `environment_asset_pipeline.md` + a short PROPOSED addendum to `asset_spec.md` | 0 | ART-012b |
| ART-012d | **Reference and research system** (directive §6): per-category reference sheets, palette/lighting/material/composition notes, prompt conventions, avoid-lists, a sources-and-licenses log | expand `prompts/style_refs.md`; new `prompts/reference_log.md` | 0 | access decision (finding 3) |
| ART-013 | **Forest environment proof** (directive §7) | see §5 | **capped, see §5** | style_refs run (SR-01…SR-07), ART-003 placeholder kit |

Existing documents are extended, never overwritten: `style_guide.md` §4 (habitat palettes) stays the source for palettes; the bible
links to it and only adds what it lacks (atmosphere, materials, architecture, storytelling, effects, composition).

## 4. Implementation sequence (honest dependency order)
1. **Now (zero credits):** ART-012a → ART-012b → ART-012c → ART-012d, each committed and logged separately.
2. **In parallel, as already planned:** director answers Option A and the R-ART-003 items; ART-003 placeholder kit (creates
   `client/assets/`, needed by the Godot proof); style_refs run (20 credits, needs go-ahead).
3. **Then ART-004** (1 Beast) stays the first paid proof, as the ART brief requires.
4. **ART-013 forest proof** after steps 2–3 or alongside ART-004 only if the director approves the credit cap below.
5. **Stop rule (ART brief §7):** after ART-004 and ART-013 I report measured cost per Beast, per environment family and the projected VS-1
   total against ₱8,300 and credits. If it doesn't fit, I add `[CLIENT]` options; no silent cuts.

## 5. Forest proof (ART-013): scope, cap, success tests (all P)
| Item | Count | Notes |
|---|---:|---|
| Regional concept images (forest, plus one wide image showing forest→river transition for coherence) | 3–4 | direction only, not assets |
| Top-down composition (a ~1920×1080 test arena built from the pieces, as a layout reference) | 2–3 | judged for navigation clarity |
| Ground textures + transitions (path, grass-moss, leaf litter, forest-to-river edge) | ~6 | tileability test in Godot |
| Vegetation and props (tree ×2 variants, bush, fern, rocks, fallen log, mushrooms, flowers) | ~8–10 | cutouts with edge cleanup test (T-001 halo) |
| Landmark (one large ancient tree or invented ruin/shrine; **invented**, no real sacred form) | 1 (+ retries) | |
| Lighting/atmosphere (canopy light shafts, haze overlay, ambient particles) | 2–3 textures + Godot nodes | |
| Godot scene `forest_proof.tscn` using the assets (y-sort, a path, blocked/walkable read, a Tamer placeholder at real scale) | 1 | built by ART in `client/assets/`; collision shapes are **ENG's** unless ENG says ART authors them |
**Credit cap (P):** ~25 planned credits, **hard stop at 45 including retries**, i.e. about $2–3.60 at Pro rates. This is an estimate before
measurement; the real number replaces it. Money in ₱ is not stated because the director has not given a USD→PHP rate to use (no invented rates).
**Success tests (measured at 1080p and at a ~6" phone preview):** (1) a first-time viewer can point out the path, the blocked areas, and the
landmark within 5 seconds; (2) the Tamer placeholder (~112 px) is never lost in foliage; (3) tiles show no visible repetition seams at
3× tile spans; (4) the cutouts have no halo on the forest floor; (5) it runs at target frame rate in the Godot scene `[ENG device check]`;
(6) no franchise resemblance (style_guide §7). **Failing any test is reported as a failure**, with what to adjust, not rounded up.
The proof is a **visual quality assessment only**; a standalone generated image is never recorded as a finished environment.

## 6. Questions and dependencies (to be logged in `handoff/art.md` Requests)
**To DES (no answers invented; ART proceeds with PROPOSED defaults marked TBD):**
- D-1 Is there a name or one-line identity for the VS-1 region, and what should the player feel in it first? (needed by the regional bible)
- D-2 How should an **encounter zone** look to the player: visible or invisible boundary? (GDD §5.1 says "designated habitat zones", with
  a step-based check). A visible zone marker affects every habitat's ground art. Recommend: soft ground variation, no franchise-style
  "tall grass" marker; DES decides.
- D-3 What are the **2 Discovery POIs** and what do they need to look like (DES-009)? The proof landmark should not collide with them.
- D-4 Where are the Trainer Center, NPC Tamer posts, roads and bridges relative to the three habitats (DES-009, Q-W2 map size)?
- D-5 Is a settlement or research facility needed in VS-1 at all, or only the Trainer Center exterior (vs1_art_counts says exterior only)?
  Anything beyond that is a future concept with no budget.
- D-6 Any story or lore that may appear in the environment (ruins, abandoned camps)? Until DES answers, environmental storytelling is
  limited to unlabeled visual mood with **no implied history, factions or peoples**.
**To ENG (confirmation needed, `[ENG]`):**
- E-1 Ground: TileMap vs large tiling Polygon2D regions (already open in asset_spec §6).
- E-2 Occlusion and y-sort convention for trees, buildings and bridges (pivot at base contact; overlay layers).
- E-3 Collision and navigation: do you author collision from my art, or do I supply `Marker2D`/polygon hints in the scene?
- E-4 Camera zoom and the minimum supported phone resolution/aspect for readability tests.
- E-5 Lighting approach on Android: `CanvasModulate`/`Light2D` vs baked overlays; CPU vs GPU particles.
- E-6 Per-habitat memory budget for textures (atlas limits).
**To the director:** approve this sequence; approve or decline the 45-credit cap for ART-013; decide the reference-access option (finding 3);
confirm the architecture rule in finding 2 (materials and construction logic only until sourced).

## 7. Budget visibility (CA ₱8,300; credits P)
- Art budget: ₱8,300 (CA, GDD §18.1) **unchanged and still the ceiling**; spent so far: ₱0; credits spent: 1 of 250 (T-001).
- ART-012a–d: 0 credits, ART session hours only.
- ART-013: ~25 credits planned, 45 hard cap (P). It is **inside** the existing ART-009 region allocation, not an addition. If the measured
  cost shows the three habitats, POIs and Trainer Center exceed the existing estimate, that is reported as a `[CLIENT]` item under
  KI-ART-003.
- Buildings, bridges, ruins, research facilities, volcanic, frozen and coastal environments: **concept direction only**, 0 production assets
  in VS-1. They would be costed from the measured forest-proof rates when the director schedules them.

## 8. What this plan will not do
It won't invent regions or lore; use real cultural motifs, sacred forms or indigenous symbols; claim any asset tested that wasn't; add
credits silently; edit ENG's or DES's files, the GDD, or the approved asset spec; or treat a generated image as production-ready without
the edge, scale and Godot checks.

## Change log
| Date | Change |
|---|---|
| 2026-12-21 | ART-012 proposal created |
