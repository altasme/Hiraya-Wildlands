# Full-Map Painted Overworld — Production Routes, Workflow and Gate 1 Proposal v1 (ART, 2026-12-22, H-ART-0146)

PROPOSED. For director review. Nothing here is authorised. 0 credits spent. All costs are **estimates, not confirmed**; the earlier 25–40 credit figure is withdrawn as a number and replaced by ranges tied to stated assumptions and explicit unknowns.

## 1. What is known and unknown about our tool (GameLabStudio)
Known (our own records): REST image endpoint takes prompt, width, height, 2d, transparent_bg, chroma_key_hex; 1 credit per job so far (V1: 9 jobs, Stage A: 8 jobs, 17/17 completed, 1 retry); sizes used up to 1536x1152; vendor page documents resolutions up to 1920x1080 at the same price (`production_plan.md` §2). Credits left about 136.
Unknown: **the REST API documents no edit, inpaint, outpaint or reference-image endpoint** (`production_plan.md` §2.2); the web app's "generative fill" exists but its credit cost and whether it can be scripted are unknown. A zero-credit probe of the API root, docs and openapi paths returned 404, so capability can only be confirmed by the vendor or by a paid test. [VERIFY]
Consequence: any route that depends on matching across plates (style, perspective, lighting) has **no tool-level continuity guarantee** today; continuity must come from prompts and from human paint-over.

## 2. Route A — Generated plates with paint-over
Procedure: split the 5248x1664 master into overlapping plates (generation max about 1536x1152, so a plate covers about 1400x1000 usable px → about 4 columns x 2 rows ≈ 8 plates minimum at 128 px/tile, or generate at lower resolution and upscale), stitch, then paint over seams, lighting, scale and composition.
Evidence on consistency (zero-credit analysis of our own images):
- Three Stage A ground images generated in one session with the same style block measured luma 85.9 / 70.4 / 65.9 and saturation 0.29 / 0.59 / 0.78 (0–100 luma scale, thumbnails). They are different materials, so some spread is expected, but it shows the tool does not hold value and saturation by prompt alone; we had to grade them afterwards.
- The 8 V1 concepts spanned luma 21.6–49.7 across subjects with the same style intent.
- The Tamer Center generated for a 3/4 view sits at a different pitch than the generated ground (the director's finding). That is the **perspective drift** we would face between plates.
- The first V1 hub generation came back as a generic medieval village (1 of 9 jobs rejected): prompts steer, they do not bind.
Assessment: **plates can reach a coherent look only with heavy human correction**; the generator alone will not give one perspective, one light and one palette across 8 plates. Stitching exact continuity at plate borders (roads, shorelines crossing a seam) is the hardest part without inpainting. Realistic only if a paint-over person (or a verified reference/inpaint feature) is part of the route.
Estimated cost (assumptions: 8 base plates + 2 to 3 retries per plate for coherence, plus 6 to 10 jobs for occluder sprites and tests): about **40 to 100 credits** (retry factor unmeasured; V1 1.1 and Stage A 1.0 were single-asset jobs, a poor predictor for coherence retries), roughly $3 to $8 at the documented $0.08 per credit, **plus paint-over labour that the credits do not cover** (TBD).
Schedule: generation days, paint-over weeks (depends on who paints).
Risk rating: coherence HIGH, cost MEDIUM-LOW in credits but HIGH in labour, repeatability LOW (cannot regenerate one plate without breaking neighbours).

## 3. Route B — Hybrid (paint only key areas, tile families elsewhere)
Procedure: painted master for the Tamer Center plaza, the riverbank and the bridge; tile family (Stage A style, corrected) for filler forest and roads.
Assessment: **it compromises exactly the quality the director is asking for** where the two meet. Painted and tiled regions differ in texture density, edge treatment and repetition; a visible quality step at each join is likely, and the director's first rejection was precisely mixed-quality assembly. It is the cheapest route and the most scalable to the 96x64 region, and a hybrid becomes acceptable only with a **soft transition zone designed as a feature** (e.g. a forest edge or tree line where the painted area ends) and with the tile family re-authored in the same hand as the painting.
Cost: lowest (painted area about 40% of the slice; about 20 to 50 credits if Route A is used for it, or a smaller human commission), but each join needs paint-over.
Risk rating: coherence MEDIUM at joins and HIGH without designed transitions; cost LOW; scalability BEST.
Recommendation: **not a first choice for this slice**; keep as the fallback for the full region later.

## 4. Route C — Human digital painter (commission)
What is required:
1. A written brief: style guide v2 plus the correction proposal, the paint guide and overlays (this Gate 0 output is that kit), the reference images (Stage A, V1) marked "mood only", scale table, camera, light direction, luma bands, deliverable list.
2. Deliverables to specify: one layered master PSD (ground, transitions, detail, foliage, light/shadow), flattened PNG at 5248x1664, separate transparent occluder sprites on the same grid, a water mask, a colour script/palette sheet; Tamer Center and interactives as separate sprite sets.
3. Rights: our own rules need full commercial rights and **assignment or buyout of copyright in a signed contract**; default freelance terms often keep copyright with the artist and charge a surcharge (100% or more was cited) for exclusive buyout. Lawyer review needed; not legal advice.
4. Process: paid test (one hub chunk) before the full contract, milestone payments, approval gates at thumbnail, colour block-in, detailed pass.
5. Originality and cultural rules (DESIGN.md §4) written into the brief, no franchise references, AI-use disclosure policy to be set (we may supply AI-generated mood references).
Cost indications from public sources (weak, not quotes; the searches found no per-illustration price list):
- A 2025 studio guide cites freelancers at about $20–50 per hour and experienced US 2D environment artists at $50–120 per hour, with mid-size environment projects of **$2,500 to $10,000+**, and lower rates in some regions ([RocketBrush, 2D environmental art rates](https://rocketbrush.com/blog/2d-environmental-art-rates-costs-tips-things-to-consider)). Marketplace listings show anything from tens of dollars to a $2,500 environment map ([Upwork example](https://www.upwork.com/freelance-jobs/apply/Fantasy-Environment-Landscape-Concept-Artist-for-Original-Manga-Game-World_~022104433941013409144/)).
- Layered source files are often a paid upgrade, and exclusive buyout is a separate fee ([GameDev.net art contracting guidance](https://gamedev.net/tutorials/business/business-and-law/contracting-art-for-your-game-r897), [Game Developer art brief article](https://gamedeveloper.com/blogs/crafting-the-perfect-game-art-brief)).
My working estimate for the slice master with sprites, **PROPOSED and unquoted**: **about $4,000 to $12,000 and 4 to 10 weeks** for a freelancer at mid-range, with the test chunk about $500 to $1,500 and 1 to 2 weeks. Budget authority is the director's (the project budget so far is a $20 subscription; **this is the first route that needs a budget decision outside credits**).
Risk rating: coherence LOW risk if the painter is well chosen; cost HIGH relative to current budget; schedule MEDIUM; legal MEDIUM (rights); can combine with AI mood references.

## 5. Comparison
| | A: plates + paint-over | B: hybrid | C: human painter |
|---|---|---|---|
| Cohesion at gameplay scale | uncertain, needs heavy correction | good inside painted zone, risk at joins | highest expected |
| Perspective/light control | prompt only, drifts | prompt (painted) + tile rules | artist-controlled |
| Cost (estimates) | 40–100 credits + labour TBD | lowest | $4k–12k est. |
| Schedule | days + weeks | shortest | 4–10 weeks est. |
| Fits an existing credit budget | partly (labour excluded) | yes | no, new budget |
| Repeatable for the rest of the region | poor | best | per-area cost |
| Rights/provenance | vendor terms, full commercial per vendor page | same | needs contract |
| Biggest risk | style drift, seams | visible quality step | cost, vendor selection |
My assessment: Route A alone is the weakest on the director's stated priority (cohesion) and carries a hidden labour cost. Route C gives the best chance of the premium result but is a budget decision. The best fit for the quality goal at a controlled risk is **C for the master, with A used only to make mood references and tests** (for a brief and for the test chunk comparison), and B reserved for scaling to the rest of the region. This is a recommendation for the director; the choice and any budget are theirs.

## 6. Recommended production workflow (if approved)
1. Lock rules: scale table, luma bands (recalibrated), outline/shadow recipe, palette sheet, motif list (director sign-off).
2. Build the brief kit from Gate 0 (guide, overlays, checker) — done.
3. Thumbnail and colour-script stage on the DES grid (one painted pass at 64 px/tile): approve composition and value structure before detail. Gate for the director.
4. Hub test chunk at full detail (Gate 1).
5. Remaining slice in chunk order (plaza → forest edge → road → riverbank/bridge), each checked by the readability checker and in-engine view.
6. Occluder and sprite extraction, registered to the grid.
7. Slice, import, ENG integration (new reader, tile fallback), scripted playthrough at 1920x1080 and 2340x1080, device test.
8. Director review in the playable game.
Dependencies: DES (decor footprint rule; confirm bridge-row encounter gap; PW-D1 building size), ENG (chunk reader, `clip_uv=false`, import settings, stretch policy for phones, runnable build), director (route choice, budget, painter selection if C, motif list), ART (kit, checker, brief, acceptance checks). Painted Tamer, NPCs, Tamer Center sprites are separate work either way.

## 7. Gate 1 proposal (NOT authorised)
**Goal:** prove, on one hub test chunk, that the chosen route can deliver a premium, coherent painted environment on the DES grid with a stand-in character in place, before any larger spend.
Scope: chunk "hub plaza" = tiles x40–55, y44–54 (16x11 tiles, 2048x1408 px at 128 px/tile) containing the plaza edge, a road junction, the forest edge, the Tamer Center position (empty, building as a separate sprite later) and spawn.
Budget (PROPOSED, hard caps):
- **Option G1-A (ART credits only):** up to **12 credits**, hard cap **15**, no retries beyond cap; produces 3 to 4 mood/plate candidates plus 1 composite stitched by ART at zero credit. Quality ceiling is limited by §2; its purpose is to **measure** plate coherence and retry factor, not to pass as final.
- **Option G1-C (human painter test):** one paid test chunk, budget cap set by the director (my estimate $500 to $1,500, 1 to 2 weeks), requires the brief kit and a short contract with rights assignment.
- Can run both for comparison; the director decides.
Acceptance criteria (all measured at 17x9 gameplay view, 1920x1080 and 2340x1080 crops, with the placeholder Tamer and a stand-in building sprite placed on top):
1. Reads as one painting: one light direction, one pitch, no visible seam inside the chunk, no tile repetition.
2. Checker: zero C2–C7 flags and bands inside the director-approved (recalibrated) values.
3. Collision readable: every blocked cell looks blocked, every road/bridge cell looks walkable; verified by overlay review.
4. Player, building and entrance are the top three reads (greyscale test).
5. Slices into chunks with max colour difference 1 at the Godot mock; compressed size within +/-20% of the 4 MB-per-slice estimate scaled.
6. Director's own review of the screenshots at gameplay scale (final acceptance remains theirs).
Measurements recorded: credits per useful plate, retry factor, paint-over time, coherence score, checker flags.
Stop rule: after the test chunk, stop and report; no further generation or commission without a new authorisation. A failed test is a valid result and it feeds the decision between C, B and keeping the tile approach.

## 8. Not done / assumptions
All estimates unmeasured; no vendor or painter contacted; no legal review; no image generated; no ENG request.
