# HIRAYA WILDLANDS: Painted-World Style Guide (v2, for final director approval)

| Field | Value |
|---|---|
| Owner | ART |
| Date | 2026-12-22 (H-ART-0136; clarified H-ART-0137) |
| Status | **DIRECTOR-APPROVED 2026-12-22** (final approval, including the H-ART-0137 clarifications; recorded as D-ART-076). It is the governing painted-world art direction. **Palettes, luma bands, sizes and technical targets inside it remain PROPOSALS until validated.** DES retains gameplay and world-layout ownership; ENG retains implementation and technical confirmation. Production stays on hold. v1 is kept as history. |
| Clarifications after approval of direction (H-ART-0137) | §4.3 luma bands now non-overlapping; §1.2 tests split asset vs scene level; §7.1 gameplay footprint vs visual sprite and overhang. Direction approved by the director 2026-12-22; **final document approval still pending**. |
| What this revises | v1 plus the director's review (2026-12-22): aligned with the painted-world direction subject to the revisions below, and a new quality benchmark. All of it is listed in §0.2. |
| Production | **On hold.** No images, no assets, no O1-O5, no credits spent. The 153 remaining credits are reserved until the director separately authorises a specific production stage. |
| Builds on | `style_guide.md`, `world_art_bible.md`, `environment_art_standards.md`, `OVERWORLD_ENVIRONMENT_PLAN_v1.md`, `BROWSER_PRODUCTION_PLAN_v1.md`, `DIRECTOR_REVIEW_COMPANION_v1.md`. |
| Labels | `DIRECTOR DIRECTION` = stated by the director on 2026-12-22 (final approval still pending) · `EXISTING` = written earlier (PROPOSED there unless it says approved) · `APPROVED` = an earlier approval fixes it · `NEW` = new ART recommendation, PROPOSED · `MEASURED` = measured on the placeholder world · `DES` = DES owns the decision · `ENG` = ENG owns the answer, ART requests no work · `[VERIFY]` = source or measure before it becomes final. **Every palette, value, size and technical target in this document is a proposal until validated.** |

## 0. Reading guide

### 0.1 Authority
`APPROVED`: painted 2D top-down, not pixel art (GDD §14.1); the PS-3 layout (DIRECTOR-APPROVED, conditional on ENG confirmation, D-DES-064); cultural-integrity rules (DESIGN.md §4). `DIRECTOR DIRECTION` (2026-12-22, §1): quality benchmark, original fantasy identity and architecture, selective Filipino inspiration, English-first, "push simpler" retained, readability retained, PS-3 and DES ownership of collision retained. Everything else is a proposal.

### 0.2 What changed from v1
| Change | Where |
|---|---|
| New premium quality benchmark with testable review criteria and an honest feasibility section | §1, §14 |
| World identity rewritten as an **original fantasy** identity; "Philippine-inspired" no longer the base | §2 |
| **Architecture direction replaced**: Philippine-vernacular recommendation removed; original fantasy architecture, with a Tamer Center redesign brief | §2.3, §7 |
| Filipino inspiration made **selective** and subordinate | §2.4 |
| English-first terminology, UI and signage added | §10 |
| Habitat identities developed with composition, depth, atmosphere and landmarks | §6 |
| Simplicity rewritten as "premium through controlled detail" | §9 |
| Readability rules, greyscale, colour-vision and mobile checks kept and extended | §4 |
| Answered architecture questions removed (PW-D1, PW-X1 architecture part, PW-X3); genuine DES and ENG questions kept and renumbered | §15 |
| Everything else (palettes, measured placeholder data, value targets, browser guidance, PS-3 constraints) carried over, still labelled as proposals | §3-§5, §8, §11-§13 |
Renumbering: v1 §1-§11 map to v2 §1-§15 as laid out here; v1 stays available for comparison.

## 1. Quality benchmark and visual direction (DIRECTOR DIRECTION)
**Goal:** when someone first sees HIRAYA WILDLANDS it should feel like entering a beautifully crafted, premium fantasy world: polished, immersive, visually cohesive, memorable and commercially competitive with internationally recognised fantasy games. The 2D format is not an excuse for a basic indie presentation.

**Kept:** painted 2D, not pixel art (APPROVED, GDD §14.1).

**The benchmark applies to:** environment, architecture, characters, landmarks, UI artwork and the overall presentation.

### 1.1 What "premium" means here (NEW, PROPOSED; ART's translation into things that can be reviewed)
| Quality pillar | Reviewable criteria |
|---|---|
| Art direction | one clear visual idea per habitat, one world identity, no mixed styles, nothing that reads as a stock or pasted-in asset |
| Composition | every screen has a focal point, a clear foreground / mid / background structure and a path for the eye (see §6); landmarks placed deliberately, not randomly |
| Lighting | a controlled, consistent light story (§8): one key direction, deliberate warm/cool relationships, light used to guide the player |
| Silhouettes | landmarks, props and characters are identifiable as solid shapes at 64 px and at phone size (§5) |
| Richness with control | rich in material and atmosphere, but with a **detail budget** and one focal detail area (§9); richness comes from shape, value and colour, not from noise |
| Cohesion | the Tamer, Beasts, world and UI feel like one game (§11) |
| Polish | seamless tiles and transitions, no placeholder-looking shapes, consistent edge quality, no scale mistakes |

### 1.2 How quality will be judged (NEW, PROPOSED review tests)
Failing any applicable test is reported as a failure. Tests are split by level; no painted asset exists yet, so **no quality claim can be made today**.
| # | Test | Asset level (single prop, tile, landmark, sprite) | Scene level (assembled in-engine view) |
|---|---|---|---|
| 1 | Three-second thumbnail: blurred image reads as the right habitat and focal point | not applicable | **required** |
| 2 | Silhouette: reads as a black shape at 64 px | **required** | scene check only for landmark distinctness |
| 3 | Greyscale: walkable, blocked and water stay distinguishable | tile/prop checked against its class band (§4.3) | **required** |
| 4 | Colour-vision (simulated deuteranopia) | **required** for water, state and rim cues | **required** |
| 5 | Phone-size (about 6 inch): the six readability questions (§4.1) | legibility of the asset's key shapes | **required** (the six questions apply to scenes) |
| 6 | Side by side with approved Beast portraits: no clash of palette, edge quality or finish | **required** | optional spot check |
| 7 | **Director review of a real in-engine screenshot** (not a flat mockup) | not sufficient alone | **mandatory** before any set is called validated |
Assets must pass their asset-level tests before being placed in a scene; scenes must pass the scene-level tests and test 7 before validation. Test 7 and the director review are retained for every set.

### 1.3 Priority rule when goals conflict (NEW, PROPOSED)
Gameplay readability first, then mobile and browser performance, then richness. A beautiful scene that makes navigation unclear fails (existing standard). "Premium" is achieved by composition, lighting and silhouette, not by adding detail.

## 2. World identity and architecture

### 2.1 Identity (DIRECTOR DIRECTION + NEW)
A **distinctive, original fantasy world** that stands beside international fantasy RPGs: warm, luminous, handcrafted and a little mythic. It should be recognisable from a single screenshot. It avoids generic medieval fantasy (thatched cottages, stone keeps, taverns by default) and is not defined by any real-world vernacular. Painted, soft-edged, storybook-like (EXISTING "push simpler"), with a **premium** finish.

### 2.2 Proposed visual motifs for the identity (NEW, PROPOSED; visual language only, not lore)
Lore, history and culture belong to DES and the client; these are visual ideas only.
| Motif | Idea | Use |
|---|---|---|
| **Living light** | a soft teal-and-gold glow that treats nature as quietly magical (ties to the proposed UI's teal and gold) | Glimmer Hollow, Cave Gate, lantern details, crystal accents, ambient motes |
| **Grown and carved** | buildings and landmarks that combine pale carved stone, living wood and growth, as if the land and the builders cooperated | Tamer Center, gate, bridge, signage posts |
| **Monumental landforms** | large, simple, memorable landforms (arching trees, sea-stack-like rocks, a prominent cliff) to give each habitat a skyline-like silhouette | forest, river, cave |
| **Layered depth** | strong foreground / mid / background separation by value and colour temperature | every habitat |
Why these: they give recognisable shapes and a signature light without borrowing any existing franchise's look. `[VERIFY]` originality against known franchises before any concept is chosen; no names, designs or terms from existing creature-collection franchises (DESIGN.md §4).

### 2.3 Architecture direction (DIRECTOR DIRECTION)
- Architecture is **original fantasy architecture** suited to the world's setting, geography, materials and atmosphere, and to the purpose of each building.
- **No Philippine-vernacular architecture as a defining direction.** The v1 recommendation (steep hipped roof, woven or bamboo materials, shell-pane windows) is **withdrawn**.
- The Tamer Center, settlements and landmarks should appeal to an international fantasy RPG audience while remaining distinctive to HIRAYA WILDLANDS.
- Materials palette to explore (NEW, PROPOSED): pale carved stone, weathered dark wood, living growth, patinated metal accents, and sparing luminous inlays. Roof and silhouette language must be **original**; avoid red-roof-plus-round-emblem "centre" buildings and other franchise tropes.
- Placeholders in the game (the current red-roof hall, plain wooden props) are placeholders only and are not a direction.

### 2.4 Filipino inspiration (DIRECTOR DIRECTION)
Welcome **where it naturally strengthens the world**, always **selective**, never dictating the architecture or the overall identity. Examples of acceptable selective use (NEW, PROPOSED, each to be proposed individually and sourced): a plant or animal reference, a pattern in a small detail, a place-name idea, a material. Each use must be cited in `data/_sources.md` and flagged `[VERIFY]` (DESIGN.md §4), must not make a real ethnic or indigenous group an enemy category, and must not reference a sacred site. There is no quota and no requirement to include any.

## 3. Colour and environmental colour relationships

### 3.1 Habitat palettes (EXISTING, `style_guide.md` §4, all PROPOSED; unchanged, not approved)
| Habitat | Anchors |
|---|---|
| Hub | no palette exists yet; see §3.3 |
| Dense forest | canopy `#1F3D2B`, leaf `#4C7A3A`, sunlit leaf `#A6C44A`, bark `#5B4128`, soil `#8A6A45`, accent `#E7B94A`; key warm morning `#FFE2A0`, fill cool green-teal `#2F5A55` |
| River / lake | deep `#1B4A63`, shallow `#3F9AA6`, foam `#D9F1EE`, wet stone `#6C7A80`, reeds `#7E9A4A`, sand `#CDB88A`; key bright midday `#FFF1CC`, fill sky `#6FA8C8` |
| Cave | rock dark `#2A2530`, mid `#5A5160`, warm `#8A7A6A`, crystal glow `#6FD6E6`, deep violet `#4B3A78`, torch `#F0A04B`; key a small warm source upper left, cool crystal fill; no lava in VS-1 |

### 3.2 Relationships between habitats (NEW, PROPOSED)
1. One temperature story: warm highlights, cool shadows; the **dominant hue family** names the habitat (forest green, river teal-blue with yellow-green banks, cave violet-grey with warm lights, hub warm neutral).
2. Shared neutrals (soil, bark, wet stone) in the same colour everywhere so the world feels like one place.
3. Saturation budget: terrain quietest, props and landmarks medium, Beasts and the Tamer most saturated; UI and effects may exceed this only briefly.
4. One rationed accent per habitat scene.

### 3.3 Corrections and gaps found on the placeholder (NEW, from an advisory subagent review, not an approval)
Hub palette missing (proposal: warm neutral stone and packed earth, lower in value than the placeholder, with the Tamer Center and cloth as the only saturated warm accents; its architecture follows §2.3 and §7). Water neon cyan to teal-blue between `#1B4A63` and `#3F9AA6`. Lime too strong; keep `#A6C44A` for highlights. Cave crystals: two colours plus small gold or torch accents. The painted set must sit next to the approved Beast portraits (warm earthy tones, gold rim light) without clashing; Beasts stay lighter and more saturated than the ground behind them.

## 4. Value structure, contrast, readability (director: preserved and prioritised)

### 4.1 Rules (EXISTING `environment_art_standards.md` v0.1, PROPOSED)
Ground is the quietest value; the walkable path is lighter than its surroundings by 10-15 % in value with lower detail; blocked obstacles are darker, higher contrast with a hard value edge and a base shadow; deep water is darker and cooler than walkable ground with a defined edge; no ground mark may look like an obstacle; shallow vs deep water differ by value and a visible edge; boundaries align to the 64 px grid within +-8 px (collision itself stays DES-owned, §13). **Six readability questions** in 5 seconds at 1080p and at about 6 inch: where is the Tamer, where can I walk, where can't I, where does the path lead, what is the landmark, what is in front of what.

### 4.2 Measured values on the current placeholder (MEASURED, 2026-12-22)
Mean luma (0.2126 R + 0.7152 G + 0.0722 B on displayed sRGB values, not linearised; a relative guide only):
| Class | Mean RGB | Luma % |
|---|---|---|
| hub paving | 227,208,156 | **82** |
| river-side meadow | 183,198,120 | 74 |
| road | 202,163,105 | 66 |
| forest ground | 104,175,73 | 60 |
| water | 60,166,205 | 58 |
| cave floor | 130,127,152 | 51 |
| bridge | 150,100,56 | 42 |
| rock (blocked) | 93,95,113 | 38 |
Findings: hub paving is the brightest area and competes with the Tamer; road (66) is barely lighter than forest ground (60), short of the 10-15 % rule; water (58) and forest (60) are separated only by hue; blocked rock (38) is correctly darkest.

### 4.3 Proposed value targets for the painted set (NEW, PROPOSED, to be validated)
Ordering lightest to darkest per habitat, with **non-overlapping bands** so the hierarchy holds: **path > open ground > shallow water > blocked obstacles > deep water / void**, with landmarks carrying the strongest local contrast (a landmark may exceed its class band locally, never the path band).
| Class | Proposed luma band | Note |
|---|---|---|
| Walkable path | 62-72 (hub paving at most 70) | at least 10 points above adjacent open ground |
| Open ground | 52-58 | quietest walkable value |
| Shallow water (walkable only if DES says so) | 42-48 | separated from ground by hue, a foam or stone rim and a defined edge, not value alone |
| Blocked obstacles | 30-40 | darkest solid class a player must read as "blocked"; hard value edge plus base shadow |
| Deep water / void | 18-28 | darker and cooler than every obstacle that borders it |
Bands are separated by at least 2 points; where a boundary borders another class, aim for 6 or more. Water vs forest ground differ by at least 12 points (deep) and in hue; shallow water relies on hue, rim and edge, and must pass the greyscale test by its rim. All bands are **PROPOSED, measured nowhere on painted art**; `[VERIFY]` on a real phone panel. (v2 first draft had obstacles 25-40 overlapping deep water 30-42; corrected here.)

### 4.4 Tests (EXISTING method, extended, PROPOSED)
5-second readability, greyscale, simulated deuteranopia, phone-size preview; failure on any is a failed scene. Water must stay readable in greyscale (value and a rim or foam edge, not hue alone). Text and signage in the world must remain legible at phone size (§10).

## 5. Shape language and silhouettes
EXISTING: silhouette first (a Beast reads as a black shape at 64 px); large simplified masses; foliage as readable clumps; rocks as chunky facets; no hard black outline; three values per material; scale ladder Tamer 1.0 (about 112 px), door 1.2, small house 3-4, large tree 3-8, bush 0.5-1.
NEW, PROPOSED:
| Rule | Detail |
|---|---|
| Shape families | **round and soft** for living things; **blocky facets** for stone; **flowing curves** for water and paths; architecture combines a **simple, strong primary shape** with one distinctive crowning element |
| Landmark silhouettes | taller and more distinctive than any ground prop; each landmark has a unique outline readable at 64 px and phone size |
| Tree and prop variety | at least three readable tree outlines (broad crown, tall slender, one distinctive "hero" tree type per habitat); props vary rather than repeat identically side by side; any species reference is optional and selective (§2.4) |
| Upright objects | front and top visible, base at the bottom of the sprite; one apparent camera angle for all |
| Premium shape quality | deliberate, confident shapes: no accidental lumps, consistent curvature language per family |

## 6. Habitat identities: composition, depth, atmosphere, landmarks (NEW, PROPOSED; developed from the existing identities; layout from PS-3 stays fixed, §13)
Habitat identity words below are visual proposals; gameplay purpose and encounters stay DES's.
| Aspect | Hub (connector, spawn) | Dense forest | River / lake | Cave |
|---|---|---|---|---|
| Hero composition | the Tamer Center as an iconic anchor framed by roads, warm and welcoming | layered depth: bright path, dark canopy masses, shafts of light | open and airy: the river and footbridge as a leading line, big sky colour | enclosed: a lit lane and glowing accents in a dark mass |
| Mood | safe, warm, inviting | humid, dappled, secretive | bright, breezy, high contrast | quiet, mysterious, point-lit |
| Depth cues | warm foreground, soft cool background buildings | far lighter and cooler, near darker and warmer, 3 layers | sky and far bank pale, water value steps | darker far walls, brighter near path |
| Signature element | iconic institution + gathering space | arching hero trees, light shafts | footbridge, shimmering water, stepping stones | the Cave Gate, glowing mineral accents, Glimmer Hollow |
| Landmarks (existing places) | Tamer Center | the Warden's approach | footbridge, Eel Pool | Cave Gate, Glimmer Hollow |
| Readable terrain | widest, lightest roads (within §4.3) | earth path against dark growth | stone and sand path against teal water | pale rock lane against dark walls |
| Detail focus | doorway and signage | path edges | bridge and shoreline | gate and glow |
Any extra set-dressing landmark (for example a notable tree or rock formation) is **visual set-dressing only**; if DES wants it to be a gameplay point of interest it is DES's decision (§15).

### 6.1 Terrain, vegetation, water and rocks (carried over from v1, PROPOSED)
- **Ground:** two base textures per habitat plus a hand-placed decal layer; soft, low contrast; painted blend strips at least 128 px wide at transitions; seamless at scale 1.0 (placeholder seam ratio 0.74-1.12, to be re-measured on painted tiles); 2 px extruded gutter in atlases to avoid bleed (ENG confirms, `[E]` below).
- **Vegetation:** forest layered far / mid / near; clumps not single leaves; dense blocking growth as tight overlapping large shapes at higher contrast; riverbank reeds in yellow-green; cave sparse (pale roots, moss).
- **Water:** teal-blue; shallow vs deep by value and a foam or stone rim; a few painted streaks; seamless four-frame loop at about 5 fps (existing convention); the bridge reads walkable before decorative.
- **Rocks and cave:** chunky facets with a visible base shadow; prefer **limestone-like cave forms** over amethyst-style crystal clusters; at most two crystal colours; no lava in VS-1 (DES to confirm the cave identity, §15).

## 7. Structures and landmarks (NEW, PROPOSED; no design is chosen)

### 7.1 Tamer Center redesign brief (DIRECTOR DIRECTION + NEW)
**Purpose (from DES, `ux/trainer_center.md` as written; ART does not decide function):** the Center is where Beasts recover and where Healing Potion and Beast Candy are sold; defeat returns the player to the last Tamer Center visited. Exterior only in art; the screen opens on interaction.
**Direction:** an **original, iconic fantasy institution** suited to its purpose (care, recovery and return), its surroundings (the hub) and the world identity (§2); it should not read as a generic or franchise building. The visual idea to explore: a **sanctuary of care and return**: a welcoming, memorable silhouette with a clear crowning element (a luminous beacon or lantern-like feature the player can see from the roads), carved pale stone grounded by living wood and growth, with a legible entrance and a calm, safe feeling.
**Brief (proposed constraints):**
- Readable from all hub roads.
- **Gameplay footprint vs visual sprite (distinguished):** the **DES-approved gameplay footprint** is 4 x 3 tiles (x44-47, y47-49, 256 x 192 px), entrance (46,50). It defines what blocks movement and is **not changed by ART**. The **visual sprite** may be larger than the footprint (roof, beacon, eaves, growth) as **overhang** drawn over non-blocking tiles; overhang is purely visual and never defines or alters collision. The current placeholder sprite is 448 x 384 px.
- **Permitted overhang (PROPOSED, bounded by the roof-taper invariant, D-DES-062, unchanged):** above the footprint, roof and beacon may rise into rows y44-46 but are opaque only at x <= 46 there; eaves in rows 47-50 extend at most 2 tiles west and 1 east of the footprint; row 50 and the entrance tile stay clear and unobscured. Nothing outside those limits is permitted without DES approval. Sprite size, anchor and sort point must be agreed with ENG (`[E]`).
- **If an iconic silhouette needs more than this** (a wider footprint, or overhang beyond the taper), that is a DES decision (PW-D1), not an ART assumption.
- The building is the brightest landmark but not brighter than the readability rules allow (§4.3); entrance obvious from all hub roads.
- Name on signage in English ("Tamer Center", §10); no cross, religious or franchise symbol; no round-emblem-on-red-roof pattern.
- Material and silhouette options to explore at concept stage (not authorised): three concept silhouettes that differ in overall shape, not in detail, judged by the silhouette and thumbnail tests (§1.2).
- Painted building may be taller than its footprint via roof or beacon layers, subject to the invariant above and to ENG's layering (`[E]`).

### 7.2 Other landmarks (NEW, PROPOSED)
- **Cave Gate:** two states (closed and open), about 384 x 192 px; the open state must also read as an opening for the player; original fantasy design in the grown-and-carved language; no religious symbols.
- **Footbridge:** 7 x 3 tiles (448 x 192 px), a strong leading line; materials from the same palette as the Tamer Center.
- **Glimmer Hollow:** a **natural glow** from rock and moss only; **no shrine, altar, offering, deity or religious imagery** (cultural care; DES to confirm, §15).
- **Eel Pool and signposts:** simple and readable; signage in English (§10).

## 8. Lighting, atmosphere, texture, depth
EXISTING: warm key from the upper left, cool fill; per-habitat key; "if individual leaves, pores or fur strands show at 100 %, it fails". NEW, PROPOSED:
| Topic | Rule |
|---|---|
| Light story | one key direction (upper left), consistent shadow shape and direction (lower right), light used to guide the player toward paths and landmarks |
| Shadow | a soft painted contact shadow under every upright object |
| Atmosphere | depth by **value steps and temperature**, not by gradient overlays; forest haze by layers; river airy; cave darker but path and Beasts stay lighter than the walls |
| Premium lighting tools | painted rim light on landmarks, controlled glow for the "living light" motif, painted light shafts in the forest (baked into art; any runtime lighting is `[E]`) |
| Texture | painterly texture only in a few deliberate places |
| Depth | value, temperature, size and overlap; no depth-of-field blur, no full-screen filters in VS-1 (browser budget `[E]`) |
| Ambient | fireflies, leaves, sparkles and motes are data in the art layer; small, slow, below 3 Hz |
| Time of day | fixed per habitat in VS-1 (DES to confirm, §15) |

## 9. Simplicity and detail control (DIRECTOR DIRECTION: "push simpler" retained)
**Premium does not mean excessive detail.** Premium quality is delivered through deliberate shapes, composition, controlled lighting and clarity.
Rules (EXISTING "push simpler", extended, PROPOSED): large simplified masses; a few deliberate marks; about three values per material; one focal detail area per image; soft painterly edges, no hard black outline; fewer hues per object; richness through material and light, not through noise. Detail budget test (NEW): details that cannot be read at about 6 inch and 64 px per tile are wasted bytes and are removed. Simplicity also protects mobile memory and keeps retries and cost down.

## 10. Language and signage (DIRECTOR DIRECTION: English-first)
- **Player-facing terminology, UI and environmental signage are English-first.** Examples: "Tamer Center" on the building, English names on signposts.
- Wording is DES's (terms and names come from DES data); ART implements letterforms and placement.
- In-world text uses a **legible, clean signage style** (PROPOSED), readable at phone size, with no invented script or unreadable glyph decoration as a substitute for text.
- Filipino terms may appear selectively where DES approves them (names, proper nouns), never as a replacement for English labels.
- Signage is minimal in VS-1 (few signposts), and each sign is a landmark-quality asset in style with the architecture.

## 11. Consistency across habitats, characters, Beasts and UI
| Aspect | Rule (PROPOSED) |
|---|---|
| Light | same direction, same shadow style, same edge softness |
| Scale | one scale ladder (§5) |
| Walkable / blocked | one visual language across habitats |
| Neutrals and saturation | shared neutral set and one saturation budget (§3.2) |
| Decals | low density everywhere |
| Characters | the Tamer and NPCs are rendered in the same painterly finish as the world; their proportions are decided at the Tamer design step, not here |
| Beasts | approved Beast portraits are the finish benchmark; the world must sit next to them |
| UI artwork | the Naturebound Futurism UI direction (PROPOSED) is a separate cleaner layer that shares teal and gold with the "living light" motif; the Design-System Spec is reviewed next and decides it |
A scene fails if it breaks any two checks.

## 12. Asset production requirements and browser performance (PROPOSED; ENG confirms the technical items)

### 12.1 Asset requirements (EXISTING / DERIVED)
- 64 px logic grid; terrain atlas tiles of 64 px with a 2 px extruded gutter (pitch 68, current ENG reader supports it); transitions as feathered overlays; `world_ph__`-style naming and validator rules (`^[a-z0-9]+(?:_[a-z0-9]+)*__...`, a `_licenses.md` row per file).
- The painted kit plan is **30 images in stages O1-O5** (`OVERWORLD_ENVIRONMENT_PLAN_v1.md`; 35 / 46 / 60 credits), **all unauthorised**. **Caveat (NEW, honest):** those estimates were sized for the earlier "simpler" kit; a premium bar, bespoke landmarks and a concept-first validation step may need more images, higher resolution, more retries or a different budget. **They have not been re-estimated here.** Director: the estimates must be reconsidered against the premium benchmark **before any stage is authorised**; all 153 credits remain reserved. A re-estimate would be the next step only if the director asks for it.
- Replacement rule: painted assets replace placeholders one-for-one keeping ids, sizes, anchors and the art-layer data, so ENG's integration does not change. Hero landmarks (Tamer Center, gate) may need new sizes, which require an agreed change.
- Each asset records: source, method, licence, size, anchor, sort point and status (concept-selected, produced, imported, integrated, visually validated, device-verified: kept separate).

### 12.2 Browser performance (EXISTING plan; `ENG` confirms)
| Topic | Guidance |
|---|---|
| First-load world art | about 3 MB proposed (ART); DES BR-31 proposes 30 MB total first load; ENG confirms. **Tension to decide:** a premium bar may press against this budget (§14) |
| Texture memory | RAM = width x height x 4 (+ about 33 % with mipmaps); placeholder world about 11 MB RAM; Beast cards about 3 MB each (load on demand) |
| Atlases | one terrain atlas, one overlay atlas, one props atlas; keep props in one atlas for batching; no block compression on feathered overlays `[VERIFY]` |
| Draw model | ground as one tile layer, overlays in up to three layers, decals batched, only sorted props, landmarks and characters y-sorted (ENG decides) |
| Filtering | linear with gutters, integer-pixel camera; the current import uses mipmaps; `[VERIFY]` the effect on painted art |
| Large landmarks | big sprites (the Tamer Center is 448 x 384 today) cost memory; hero landmarks need ENG's view on per-habitat loading and layering |
| Animation | water 4 frames at about 5 fps; nothing else by default; no full-screen shaders |
| Device | Redmi 14C and Windows validation not done; every number is unverified on a device |

## 13. Constraints from the approved world layout (APPROVED, PS-3; DES owns walkability and collision)
PS-3 is **DIRECTOR-APPROVED, conditional on ENG confirmation** (D-DES-064): `documentation/design/world/tilemap/region_ph_01_tilemap_v1.txt` and `.json`. ART changes none of it, and **DES owns walkability and collision**. The painted art must keep:
1. Region 96 x 64 tiles at 64 px, spawn (48, 51), hub x40-55 y46-58.
2. Forest x10-39 y24-63; river x60-87 y24-59; cave x33-62 y0-23; Cave Gate x45-50 at y24 with walls x33-44 and x51-62.
3. Forest and river walkable shares and connectivity; the 7 x 3 footbridge (x66-72 y44-46) as the only river crossing, water reaching the south edge.
4. Reachability of the four NPCs and two POIs: Scout (28,51), Angler (70,45), Prospector (52,30), Warden (47,26); Eel Pool (86,40), Glimmer Hollow (48,3).
5. Three-tile roads with no obstacle adjacent; Tamer Center footprint x44-47 y47-49 (256 x 192 px), entrance (46,50), roof taper (rows y44-46 opaque only at x <= 46; eaves in rows 47-50 at most 2 tiles west and 1 east; row 50 and the entrance clear).
6. Collision comes only from DES's map letters (`# T ~ C G` blocked); the art draws to match and never defines walkability.
7. The art-layer data conventions (grid indices, anchors, sort points) stay stable.

## 14. Validation path and feasibility (NEW, honest assessment; no production proposed)
- **No painted environment asset exists.** The premium benchmark is a direction, not an achieved result. It cannot be claimed until painted samples pass §1.2 in the engine.
- **Proposed validation order, all unauthorised and unestimated here:** (1) concept sample per habitat and for the Tamer Center silhouettes, judged by the tests in §1.2; (2) director selection; (3) one representative in-engine slice (a hub-to-forest edge) validated on desktop and a phone; (4) only then a production-stage proposal with a fresh estimate.
- **Risks to the benchmark (ranked risks from the project brief):** art production cost and volume; the gap between a premium bar and a limited credit pool; browser budget; consistency across generated images; and the cost of retries. These are stated so the director can weigh them; ART has not changed any plan to answer them.
- **Quality can fail in two directions:** too basic, or too busy to read on a phone. The tests in §1.2 and §9 guard both.

## 15. Unresolved questions (genuine DES and ENG items; answered architecture questions removed)

### For DES (design content or rules; ART decides none of these)
| ID | Question |
|---|---|
| PW-D1 | **Tamer Center size and function:** may the building footprint grow beyond 4 x 3 tiles (256 x 192 px) if an iconic silhouette needs it? What exterior information must it show (for example an open-for-recovery cue)? |
| PW-D2 | **Glimmer Hollow:** confirm a purely natural glow with no shrine, altar or ritual imagery. |
| PW-D3 | **Walk-behind and canopy occlusion:** wanted in VS-1, and how should the Tamer show behind it? |
| PW-D4 | **Slow or special terrain** (shallow water, mud): any in VS-1? Needs a distinct shape language if yes. |
| PW-D5 | **Time of day and weather:** fixed per habitat, or any change? |
| PW-D6 | **Battle backdrops:** which backdrop for NPC and POI battles (R-ART-040 / 042). |
| PW-D7 | **Forest start vs hub edge and road boundary:** where a road ends and the habitat begins, for edge painting. |
| PW-D8 | **Bridge and road widths:** confirm 3 tiles or the real values. |
| PW-D9 | **Selective Filipino sources:** which species, patterns or names, if any, may be used and their citations in `data/_sources.md` (flagged `[VERIFY]`); no obligation to use any. |
| PW-D10 | **NPC appearance briefs** (Scout, Angler, Prospector, Warden): outstanding from R-ART-035; needed before NPC sprites. |
| PW-D11 | **Set-dressing landmarks:** may ART add purely visual landmarks (a notable tree or rock formation)? If DES wants any to be a point of interest, that is DES's decision. |
| PW-D12 | **Signage and naming text:** DES supplies the English terms and names for signs and the Tamer Center; ART does not invent any. |
| PW-D13 | **Cave identity:** confirm limestone-like formations and two crystal colours are acceptable for the cave. |

### For ENG (ART requests no new work; confirmation needed before painted production)
| ID | Item |
|---|---|
| PW-E1 | First-load budget (BR-31) and the world-art share; how a premium bar fits (§12.2). |
| PW-E2 | Mipmaps and filtering on painted tiles; the 2 px gutter reader; integer-pixel camera. |
| PW-E3 | VRAM compression and browser texture formats; no block compression on feathered overlays. |
| PW-E4 | Draw model, y-sort scope, animated water tile, canopy overlay layering. |
| PW-E5 | Large landmark sprites (size, layering, per-habitat loading). |
| PW-E6 | Whether baked painted light and shafts suffice or any runtime lighting is intended (ART assumes baked). |
| PW-E7 | Device performance and memory ceiling on a low-end Android; Windows validation. |
| PW-E8 | The art-layer format changes if hero landmarks get new sizes. |

### For the director
| ID | Item |
|---|---|
| PW-X1 | **Final approval of this guide (v2).** Everything in it is PROPOSED until approved; the director can approve, reject or request revision per section. |
| PW-X2 | **Production stays on hold:** O1-O5 and any generation or credit use need a separate authorisation per stage; whether to ask ART for a re-estimate against the premium bar is the director's call. |
| PW-X3 | Whether a concept-first validation step (§14) should come before any production stage. |

## 16. Not done
No image generated, no painted asset or concept produced, no palette swatches rendered, no tests run on painted material (none exists), no change to the placeholder world, no device test, no re-estimate of credits, no approval status changed or implied, no decision recorded. The 153 credits are untouched. `PAINTED_WORLD_STYLE_GUIDE_v1.md` and `DESIGN_SYSTEM_SPEC_v1.md` are unchanged.
