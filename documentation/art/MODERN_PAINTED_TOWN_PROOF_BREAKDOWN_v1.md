# Modern Painted Town Proof — Production Breakdown v1 (ART, 2026-12-22, H-ART-0147)

Status: PROPOSED for director review and budget approval. **No generation, 0 credits spent.** Nothing built. Stage A, Gate 0 and all previous assets preserved. Handoff drafts untouched.
Reference: the director's town image, saved as `documentation/art/reference/town_reference_director_2026-12-22.webp` (1672x941; provenance unknown; **reference only, never a source for extraction or image-to-image**).
Figure: `documentation/art/overworld/town_proof_breakdown/scale_and_footprint_reference.png` (size references only).

## 0. Direction as I understand it (please correct)
Elevated top-down camera (ground plane square on the grid, vertical objects drawn front-on with a visible roof plane); richly painted 2D; modern box-style homes and a distinctive modern Tamer Center; cheerful, colourful nature (trees, river, bridge); original identity; one cohesive painted look built from **separate, game-usable assets**; no full-map flattened image.
**Assumptions to confirm**
1. The reference's rendering reads as chunky pixel-influenced art. Your brief says no pixel art, so I take from it: camera, scale relationships, density, layout language, colour mood and motifs; and I produce **smooth painted rendering, not pixels**.
2. Style guide v2's "original fantasy architecture" and decision D-ART-077's fantasy Tamer Center (Beacon Tower) are **superseded for building style** by this direction. Palettes and luma bands in the guide stay PROPOSED and will be re-based on the approved proof (addendum v2.1 after approval). The beacon-light motif may stay as an identity element. Cultural and originality rules (DESIGN.md §4) still apply.
3. Gate 0 tools stay useful (paint guide, overlays, checker, chunk loader), but the **full-map master route is superseded** by the modular route requested now. Stage A tile pipeline stays as the fallback renderer.
4. The reference shows more than the proof list: waterfall, terraces with stairs, cave mouth, cafe, market stalls, fishing dock, gate arch, crystal monument. Per your list the proof excludes them; items marked OPTIONAL in §2.

## 1. What the reference teaches (measured from the image)
- **Proportions:** a person is about 60 px tall; a home about 150x160 px; the Tamer Center about 390x260 px. With the Tamer at 2.25 tiles tall (our 96x144 frame at 64 px per tile) this means homes of about 5.5 tiles wide x 6 tall, a shop about 6.4 wide, and a Tamer Center about **14 tiles wide x 10 tall** (a base of roughly 12x5). Our DES Tamer Center footprint is 4x3, so **the reference scale cannot be met without a DES footprint decision**; I propose 8x4 as a compromise (§8).
- **Language:** box homes with flat roofs and solar panels, balconies, planter boxes, warm lit windows; Tamer Center with a glass atrium and a teal sprout emblem; teal banners on lamp posts; a plaza medallion decal; fences, stone retaining walls and stairs; green density at every edge so open paving is broken up.
- **Why it feels composed (the thing we missed in Stage A):** paving is limited to a plaza; every building has planting at its base; props appear in pairs and clusters; the player sits at a clear focal axis (building at the end, gate at the start); rivers and woods frame the plaza; several heights and silhouettes.
- **Motifs that can be original HIRAYA identity (PROPOSED):** the teal sprout emblem (our own design, a hexagon with a stylised leaf; to be drawn originally), warm gold window light, living green on every structure.
Not copied: layouts, building designs and emblems are generated and approved by us from prompts, never traced from this image or from any game.

## 2. Proposed town asset inventory (stable ids; MUST NOT use franchise names)
Unit: logical px at 64 px per tile (authored 2x: see §5).
| # | Group | Assets | Count | Logical size | Layer / behaviour |
|---|---|---|---|---|---|
| 1 | Tamer Center | `bld_tamer_center` (modern, glass atrium, rooftop solar, emblem sign, planting skirt), optional lit variant | 1 (+1 variant) | 8x4 footprint (ask), sprite about 8x9 tiles | y-sorted landmark; base sort; DES footprint collision; door at entrance tile; sign must read "TAMER CENTER" |
| 2 | Residential | `bld_home_a..d` (box-style, different massing, roof, balcony, colour, door) | 4 | 5x3 footprint (ask), sprite about 5x6 | y-sorted; collision per DES; doors decorative unless DES says enterable |
| 3 | Shop | `bld_shop` with awning, display crates, sign | 1 | 6x4 footprint (ask), sprite about 6x6 | y-sorted; interactable or not per DES |
| 4 | Plaza | `gnd_plaza_pave` (seamless), `gnd_plaza_trim` (border and curb pieces), `dec_plaza_medallion` (emblem decal), `dec_crosswalk`, `dec_manhole` etc. | 2 families + about 8 decals | families 8x8 tiles; medallion about 5x5 tiles | ground and decal layers; walkable |
| 5 | Roads and walkways | `gnd_road` (modern road surface), `gnd_sidewalk`, curb and edge sheet, `dec_road_markings` | 2 families + edge sheet | 8x8 tiles | ground, overlay transitions; walkable |
| 6 | Forest and vegetation | grass family, forest floor family, 5 to 6 trees (incl. 1 hero tree), shrubs, flower clumps, reeds and water plants | 2 families + 14 to 18 sprites | trees 3x4 tiles, shrubs 1 to 1.5 | trees are y-sorted sprites on DES blocked tree cells; shrubs and flowers decals or small props |
| 7 | River and bridge | `gnd_water_shallow`, `gnd_water_deep` (animated by mask), bank/shore edge sheet, `bld_bridge` (deck on ground layer, rails/posts sprite on top), rocks | 2 water families + edges + 1 bridge + 3 rocks | bridge about 7x3 (DES existing footprint) | water blocked per DES; bridge walkable per DES |
| 8 | Street props | lamp post with teal banner (x2 styles), bench, bulletin board, planter boxes, fences, bicycle, mailbox, signposts | about 10 | 1 to 2 tiles | y-sorted small props; footprint rule from DES |
| 9 | Scale references | static Tamer, adult NPC, child NPC, one Beast silhouette in the same render style | 3 to 4 | Tamer 96x144, NPC 96x144, child about 80x112 | **references only**, not animated; the walking Tamer and NPCs remain placeholders until separately authorised |
OPTIONAL (not in estimate): waterfall and rock cascade (+3 expected credits), terraces with stairs (needs a DES elevation rule), cafe and stalls, crystal monument, gate arch, fishing dock, cave mouth.

## 3. Visual consistency and style specifications (PROPOSED, to be locked at P0)
- **Camera:** ground texture orthogonal top-down (no foreshortening). Vertical objects front elevation, roof plane visible, about 25% of building height; no vanishing points, no isometric diagonal, no 3D render look.
- **Light:** upper-left key, soft; shadows fall down-right; one shared contact-shadow recipe applied procedurally by ART to every sprite (generated shadows are removed in keying and replaced).
- **Rendering:** painted 2D with soft edges, clean shapes and modest texture; **no pixel art, no photoreal, no cel outlines**; no detail finer than about 6 px at game scale; edge treatment: thin darker-hue edge, consistent across assets.
- **Palette discipline:** 3 ground hues (grass green, warm road/path, cool plaza stone), neutral architecture (white, light grey, warm timber), accent teal-gold reserved for Tamer Center, banners and beacon light; flower colour as small accents; water saturated but not brighter than the Tamer.
- **Value structure (greyscale test):** Tamer and NPCs top, then Tamer Center and interactables, then buildings, props, ground lowest. Luma bands re-based on the approved P0 sheet; Gate 0 checker retargeted.
- **Scale table:** Tamer 2.25 tiles tall; door 1 tile wide x 2.2 tall; homes 5x6; shop 6x6; Tamer Center 8x9 (ask); tree 3x4; lamp post 2.4 tall; bench 1.5 wide.
- **Texture density:** same px-per-tile for every asset at authoring (128), so brick, leaf and paving detail match across assets. Cohesion levers beyond prompts: shared **style block** in every prompt, assets of one class generated **in one sheet**, a per-class **colour-transfer grade** toward the approved sample, shared shadow recipe, a global in-engine colour grade (ENG, CanvasModulate or light) for time-of-day warmth.
- **Originality:** no franchise terms or designs; no Stardew-specific or Pokemon-specific shapes; no crosses or religious symbols; Glimmer Hollow remains natural glow only; English-first signage.

## 4. AI-assisted generation and editing workflow
Tool facts: the REST image endpoint has no documented edit, inpaint or reference endpoint [VERIFY]; one image can be generated up to the vendor's documented 1920x1080 (tested to 1536x1152); sprites come back on opaque magenta and ART keys them. So **consistency comes from sheet generation and deterministic ART processing, not from AI editing**; corrections are regeneration or code.
1. **P0 Style lock (gate):** 3 small sampler sheets (one home, one tree, one lamp and bench, planter, a paving patch) in the target camera. Choose one. ART derives the palette, value statistics and shadow recipe from it. Director approves or rejects before any other spending.
2. **Prompt kit:** one fixed STYLE + CAMERA + LIGHT + PALETTE + EXCLUSION block reused verbatim; asset-specific part only for the object; magenta background for sprites; seamless ground prompts at 1024x1024.
3. **Generation by class, in sheets:** buildings (Tamer Center alone; shop alone; homes 2 per sheet), vegetation (trees 1 sheet, shrubs and flowers 1 sheet), props (2 sheets), ground families (one per image), edge and decal sheets, water, bridge, character references.
4. **ART processing (zero credit, deterministic scripts):** key and despill (extends the Stage A cutter), connected-component cut and naming, scale-normalise to the scale table, per-class colour-transfer toward the P0 sample, procedural contact shadow, edge feather, seamless blend for ground, footprint masking (DES taper rules), atlas packing with 2x gutters.
5. **Selection gates:** each class is reviewed at gameplay scale against the P0 sample and the greyscale test; reject and regenerate within the phase cap.
6. **Assembly:** ART places everything via the art-layer JSON (see §6) over the DES map; composition rules follow the reference lessons (plaza edge planting, paired props, focal axis, gateway and building ends). No flattened scene is ever the deliverable.
7. **Checks:** Gate 0 readability checker (retargeted bands), collision overlay review, scale-reference render, 1920x1080 and 2340x1080 captures.

## 5. Asset dimensions and formats
- **Authoring scale 128 px per tile** (Gate 0 recommendation), drawn at world scale 0.5 on the existing 64 px logical grid. Pixel dimensions below are authored px.
| Asset | Authored size | Format |
|---|---|---|
| Ground families (plaza, road, sidewalk, grass, forest, water x2) | 1024x1024 seamless (8x8 tiles), opaque | PNG sRGB, then cut into atlas cells with 2 px extruded gutter |
| Edge/transition sheets, decals | up to 1536x1152 generated; each decal or edge piece tile-aligned | PNG RGBA |
| Tamer Center | about 1024x1152 usable (8x9 tiles) | PNG RGBA, anchor bottom centre |
| Homes | about 640x768 each | PNG RGBA |
| Shop | about 768x768 | PNG RGBA |
| Trees | about 384x512 each (hero about 512x640) | PNG RGBA in atlas |
| Shrubs, flowers, rocks, reeds | 128 to 256 px | PNG RGBA in atlas |
| Props | 128 to 320 px | PNG RGBA in atlas |
| Bridge | deck 896x384 ground piece + rails 896x256 sprite | PNG RGBA |
| Character references | 192x288 authored (96x144 logical) | PNG RGBA |
- Atlases: at most 2048x2048 per atlas for mobile safety (4096 only after device verification); 2 px gutter; naming `^[a-z0-9]+(?:_[a-z0-9]+)*__...` per validate_assets; each file gets a `_licenses.md` row. Everything sRGB 8-bit.
- Memory (arithmetic, unmeasured on device): proof content about 6 buildings (about 0.5 to 0.8 MB each compressed), 6 ground families (about 0.5 MB each), 3 atlases (about 1 to 2 MB each) → roughly **10 to 20 MB GPU compressed**; ETC2 and S3TC compression measured in Gate 0 at about 0.5 byte per px RGB. Mipmaps recommended for sprites drawn at 0.5 scale.

## 6. Godot integration requirements (ENG owns implementation; nothing requested yet)
- Art-layer JSON v2 (ART authors data, ENG decides the loader): keep `ground`, `overlays`, `props`, `landmarks`; add `px_per_tile_authored` and per-atlas `scale`, decal layer entries with positions, per-sprite `sort_y`, optional `occluder` flag, water mask file, `emblem` decals. Existing tile renderer stays as fallback.
- Draw rules: y-sort by base line; sprites drawn with the Gate 0 finding applied to atlas regions (gutters and `clip_uv=false` or equivalent); integer camera snap; ground drawn first, overlays and decals next, sorted sprites last; water animation by shader or sparkle tied to `mask_water`.
- Collision, walkability, encounter rectangles, entrance and spawn: **only DES data** (map letters, region data); art never feeds rules; the bridge deck art follows DES `B` cells, tree sprites sit on DES `T` cells.
- Buildings: blocked footprint from DES `C`-type letters (new letters for homes and shop are a DES decision); door positions at DES entrance cells; no building interiors in the proof.
- Characters: Tamer, NPCs and Beasts stay separate sprites with y-sort; references are static for the proof.
- Mobile and web: confirm world scale 0.5 for authored-128 assets, 2340x1080 stretch policy, VRAM compression import, web export behaviour.

## 7. Estimated generations and credits (ESTIMATES; unverified; credits left about 136)
| Phase | Content | Base gens | Expected (retries) | High |
|---|---|---|---|---|
| P0 Style lock | 3 sampler sheets | 3 | 3 | 5 |
| P1 Buildings | Tamer Center (2 candidates), shop, homes (2 sheets) | 5 | 8 | 12 |
| P2 Ground | plaza, road, sidewalk/curb, grass, forest floor, shore/bank edges, water, decal sheets (2) | 9 | 15 | 22 |
| P3 Vegetation, bridge, props, refs | trees (2 sheets), shrubs/flowers, reeds; bridge; plaza centrepiece; props (2 sheets); character references (2) | 10 | 18 | 26 |
| **Total** | | **27** | **44** | **65** |
- Assumptions: 1 credit per job (17 of 17 jobs so far), retry factor about 1.6 expected and 2.4 high because coherence, not single-image success, decides; sizes up to 1536x1152 cost the same. **Proposed hard cap 70 credits; phase caps P0 5, P1 12, P2 22, P3 26.** At the documented $0.08 per credit, expected about $3.5, cap about $5.6 (payment is outside this repo; subscription status per director).
- Not covered by credits: ART processing and assembly time, DES layout work, ENG reader work, your review time, walk animations for Tamer and NPCs, the waterfall and other optional items (+3 to +5 credits each), any human painter.
- After the expected spend about 92 credits remain.
- The retry factor, resolution behaviour of the water and edge prompts, and sheet consistency are the three unmeasured risks; P0 measures them before the rest is released.

## 8. Small playable proof: scope and acceptance criteria
**Scope (PROPOSED footprint for DES to decide; DES owns the map):** one town block about 32x20 tiles containing the Tamer Center (8x4 ask, entrance and spawn), four homes (5x3 asks), one shop (6x4 ask), a central plaza, connecting roads and sidewalks, a forest edge, a river with the existing 7x3 footbridge, and a place for static Tamer/NPC scale references. It reuses the existing hub-to-river corridor where possible. Proof runs in the **actual Godot world scene** with the real gameplay camera (17x9 tiles), real Tamer collision and encounter rules.
**Acceptance (director's own review in the playable build is final):**
1. One painting at gameplay scale: same camera, light and palette across all asset classes; passes a greyscale hierarchy test (Tamer first, Tamer Center second).
2. Scale: Tamer, NPC, door, tree and home match the scale table; no asset visibly out of proportion.
3. No visible repetition at 1920x1080 over a full screen; paving limited to plaza and paths; planting at every building base.
4. Integration: buildings ground properly (foundation, shadow), y-sorting and occlusion correct when walking behind buildings and trees.
5. DES rules intact: collision, walkability, bridge, entrance, spawn and encounter rectangles unchanged; checker reports zero C2 to C7 flags.
6. No pixel art, no isometric, no 3D look; originality check passes (no franchise designs).
7. Technical: validate_assets 0 errors, import clean, world tests pass, GPU memory within the budget ENG sets, 2340x1080 crop readable.
8. Credit report within the caps, with measured retry factor and yield.
Fail path: any phase gate may stop the project; assets stay on disk, no further spend.

## 9. Dependencies and risks
- **DES:** proof layout and letters for homes, shop and plaza; footprints (Tamer Center size question PW-D1, now 8x4 ask); decoration footprint rule; terrace/elevation rule if wanted; confirm the bridge-row encounter gap. R-ART-050.
- **ENG:** confirmations of the integration points in §6; no implementation until you authorise. R-ART-051.
- **Director:** approve breakdown, budget and caps; lock P0; approve any identity motifs; provide or confirm the rendering interpretation (§0.1).
- **Risks:** tool has no edit feature; coherence is the main risk; reference scale conflicts with the DES footprints; Tamer/NPC art mismatch persists until animated painted characters are produced (separate scope); modern signage text legibility; 128 px authoring raises memory.
## 10. Not done
No generation, no spending, no DES or ENG changes, no layout invention (the footprints are asks). The scale figure is a size chart, not art.
