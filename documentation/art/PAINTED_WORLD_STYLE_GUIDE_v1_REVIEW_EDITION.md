# REVIEW EDITION: Painted-World Style Guide v1 (for director review)

**This is a reading copy, not a revision.** The complete original text of `PAINTED_WORLD_STYLE_GUIDE_v1.md` follows, in its original order, with every table, value, measurement, status line and question table unchanged. The only additions are the blockquote lines that start with **REVIEW TAG**; they are reviewer annotations, are **not part of the document**, and are removed to recover the original byte for byte (verified when this file was built, original SHA-256 `4d1424d75fcc3d4e9302df9fbb177bd21c87996bd5e3a4c90143b7e61c07611f`). `PAINTED_WORLD_STYLE_GUIDE_v1.md` and `DESIGN_SYSTEM_SPEC_v1.md` were not modified.

**Status:** everything in the guide is **PROPOSED**. Nothing is approved. This edition does not approve it, change any approval status or authorise production. No image generated, no assets, O1-O5 not started, 153 credits untouched. The three ART handoff drafts remain uncommitted and untouched.

## Director clarification (visible here, **not applied** to the guide)
Recorded for review only, not as a decision row:
- **Globally competitive fantasy identity.**
- **Original fantasy architecture** suited to HIRAYA WILDLANDS (its setting, geography, materials and atmosphere).
- **No defining Philippine-vernacular architectural direction.**
- **English-first** player-facing terminology, UI and environmental signage.
- **Filipino inspiration may be used selectively**, where it naturally strengthens the world, but must not constrain the overall identity.
- The Tamer Center, settlements and landmarks should appeal to an international fantasy RPG audience while staying distinctive to HIRAYA WILDLANDS.
Places where the guide's current text conflicts or needs the director's decision are marked **ARCHITECTURE CLARIFICATION FLAG** in the annotations. Nothing was resolved or reworded.

## Legend for the REVIEW TAG lines
| Tag | Meaning |
|---|---|
| **[A]** | Existing **approved** requirement (GDD CLIENT-APPROVED, director-approved decision, or a DES invariant the director approved) |
| **[B]** | Existing **proposed** direction (written earlier by ART or DES as PROPOSED, or a director direction whose visuals were never formally approved) |
| **[C]** | **New ART recommendation** added by this guide (PROPOSED) |
| **[D]** | **DES-owned** question or decision; ART resolves none |
| **[E]** | **Technical item needing ENG confirmation**; ART resolves none and requests no new work |
| **[DIR]** | Awaits a **director** decision |
| **[M]** | **Measured** fact about the current placeholder world |
Classification is ART's reading and may be wrong; the director is the judge. Where visual choices touch **gameplay readability**, **mobile performance** or **future asset production**, the tag line says "Affects". A cross-section table of those decisions, and the collected ENG-confirmation list, are in `DIRECTOR_REVIEW_COMPANION_v1.md` §4 and §5.

---

<!-- ===== BEGIN ORIGINAL DOCUMENT TEXT (annotations added only on REVIEW TAG lines) ===== -->

# HIRAYA WILDLANDS: Painted-World Style Guide (v1)

> **REVIEW TAG** Whole document: **[B/C] PROPOSED, documentation only**; not approved, no production authorised. Its status line (below) is original text and is unchanged.


| Field | Value |
|---|---|
| Owner | ART |
| Date | 2026-12-22 (H-ART-0133) |
| Status | **PROPOSED. Documentation only.** No image, asset or decision was produced; no credit was spent (153 remain). The painted-stage notes used here (from the 2026-12-22 subagent review and `PLACEHOLDER_WORLD_REVIEW_NOTES_v1.md`) are **advisory model output**, not approvals. |
| Builds on | `style_guide.md` (identity, "push simpler" D-ART-006, habitat palettes, light), `world_art_bible.md`, `environment_art_standards.md`, `OVERWORLD_ENVIRONMENT_PLAN_v1.md`, `BROWSER_PRODUCTION_PLAN_v1.md`. Not repeated in full; this file organises them into a practical production guide and adds what is missing. |
| Audience | DES (what must stay fixed, what is open), ENG (what the art will need), ART (painted stage O1-O5, which is **not authorised**) |
| Labels | `EXISTING` = already written elsewhere (PROPOSED there) · `NEW` = added here, PROPOSED · `MEASURED` = measured on the current placeholder world · `DES` = DES owns the decision · `[VERIFY]` = source or measure first |

---

## 1. Identity (EXISTING)

> **REVIEW TAG** **[A]** painted 2D top-down, **not pixel art** (GDD §14.1, CLIENT-APPROVED). **[B]** warm hand-painted look, light from the upper left, `style_guide.md` §1 (PROPOSED). **[B]** D-ART-006 "push simpler" is a director direction of 2026-12-21. The UI-layer sentence refers to the PROPOSED Naturebound Futurism (D-ART-021, never formally approved).

> **REVIEW TAG** **ARCHITECTURE CLARIFICATION FLAG:** the phrase "Philippine-inspired wilderness" is quoted from `style_guide.md`; the director's guidance says Filipino inspiration is **selective** and must not constrain the overall identity. Not changed here. No English-first signage rule exists yet in this document (gap).

A warm, hand-painted, Philippine-inspired wilderness, like an illustrated field journal: you are a small figure in a large, generous, slightly mysterious natural world. Painted 2D, **not pixel art, not glossy 3D, not flat vector, not photographic**. Light from the **upper left** on every asset. Director direction D-ART-006 (2026-12-21): **"push simpler"** (large simplified masses, a few deliberate marks, fewer hues per object, soft painterly edges, picture-book feel). The UI (see `DESIGN_SYSTEM_SPEC_v1.md`) is a separate, cleaner layer and never tints the world.

## 2. Colour and environmental colour relationships

> **REVIEW TAG** Section mixes **[B]** (2.1), **[C]** (2.2, 2.3).


### 2.1 Habitat palettes (EXISTING, `style_guide.md` §4, all PROPOSED)

> **REVIEW TAG** **[B]** all hex values are PROPOSED in `style_guide.md` §4; none approved. The hub row states that no hub palette exists yet (**[C]** gap, see 2.3).

| Habitat | Anchors |
|---|---|
| Hub | not yet specified in `style_guide.md` (see §2.3) |
| Dense forest | canopy `#1F3D2B`, leaf `#4C7A3A`, sunlit leaf `#A6C44A`, bark `#5B4128`, soil `#8A6A45`, accent `#E7B94A`; key warm morning `#FFE2A0`, fill cool green-teal `#2F5A55` |
| River / lake | deep `#1B4A63`, shallow `#3F9AA6`, foam `#D9F1EE`, wet stone `#6C7A80`, reeds `#7E9A4A`, sand `#CDB88A`; key bright midday `#FFF1CC`, fill sky `#6FA8C8` |
| Cave | rock dark `#2A2530`, mid `#5A5160`, warm `#8A7A6A`, crystal glow `#6FD6E6`, deep violet `#4B3A78`, torch `#F0A04B`; key a small warm source upper left, cool crystal fill; no lava in VS-1 |

### 2.2 Relationships between habitats (NEW, PROPOSED)

> **REVIEW TAG** **[C]** new ART recommendations (one temperature story, shared neutrals, saturation budget, rationed accents). **Affects:** gameplay readability (what reads as habitat), future asset production (shared neutral set).

1. **One temperature story across the world:** warm highlights, cool shadows (EXISTING global rule), with the habitat decided by the **dominant hue family**: forest = green, river = teal-blue with yellow-green banks, cave = violet-grey with warm points of light, hub = warm neutral. A player should name the habitat from a blurred thumbnail.
2. **Shared neutrals:** soil, bark and wet stone appear in every habitat in the same colour so the world feels like one place. Transitions (forest to hub, bank to bridge, mouth to cave) blend through a shared neutral.
3. **Saturation budget:** terrain is the quietest, props and landmarks are medium, Beasts and the Tamer are the most saturated things on screen. UI and VFX may exceed this only briefly.
4. **Accent colours are rationed:** one accent per habitat scene (forest gold flowers, river foam white, cave gold-lit points) so the eye knows where to look.

### 2.3 Gaps and corrections to the current placeholder (information from the subagent review, PROPOSED, MEASURED where stated)

> **REVIEW TAG** **[C]** new ART recommendations drawn from **advisory** subagent output (not approvals). Items: hub palette missing, teal-blue water, less lime, two crystal colours with gold or torch accents, Beasts lighter than the ground behind them. **Affects:** readability (water vs forest), production (re-key of the placeholder palette before any painted stage). **[DES]** the hub identity words are DES's to confirm (see PW-D1).

- **Hub palette is missing from the guide.** Proposal: warm neutral stone and packed earth, lower in value than the current placeholder (see §3.2), with roofs and cloth as the only saturated warm accents. `[DES]` confirm hub identity words.
- **Water:** the placeholder is neon cyan. Re-key to teal-blue between `#1B4A63` and `#3F9AA6`.
- **Green:** the placeholder lime is too strong; shift toward the Beast portraits' warm, earthy greens and keep `#A6C44A` for highlights only.
- **Cave crystals:** the placeholder uses three crystal colours; use **two** (cool glow `#6FD6E6` plus one violet deep tone) with small gold or torch accents.
- **Beast portrait palette (EXISTING art):** warm earthy tones with a gold rim light. The painted world must sit next to the Beasts without clashing: Beasts stay lighter and more saturated than the wall or ground behind them (EXISTING cave rule, extended to all habitats).

## 3. Value structure, contrast, readability

> **REVIEW TAG** Section mixes **[B]** (3.1, 3.4 method), **[M]** (3.2), **[C]** (3.3).


### 3.1 Rules (EXISTING from `environment_art_standards.md`, summarised)

> **REVIEW TAG** **[B]** `environment_art_standards.md` v0.1 is PROPOSED; its technical items (collision alignment, layering, occlusion) are **[E]** and unconfirmed by ENG. **Affects:** gameplay readability (the walkable / blocked contract).

Ground is the quietest value on screen (mid value, low contrast); walkable path is lighter than its surroundings by 10-15 % in value and has lower detail; blocked obstacles are darker, higher contrast with a hard value edge and a base shadow; deep water is darker and cooler than walkable ground with a defined edge; no ground mark may look like an obstacle; shallow vs deep water differ by value and a visible edge; boundaries align to the 64 px grid within +-8 px. The six readability questions (where is the Tamer, where can I walk, where can't I, where does the path lead, what is the landmark, what is in front of what) must be answerable in 5 seconds at 1080p and at about 6 inches.

### 3.2 Measured values on the current placeholder (MEASURED, 2026-12-22)

> **REVIEW TAG** **[M]** measured facts about the **placeholder** world (luma not linearised, a guide only), not about painted art. **Affects:** readability: hub brightest (82), road (66) barely above forest (60), water (58) and forest (60) separated only by hue. **[E]** a real-device check of these is not done.

Mean luma (0.2126 R + 0.7152 G + 0.0722 B on the displayed sRGB values, not linearised; a relative guide only):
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
**Findings (NEW):** (a) the hub paving is the brightest area and competes with the Tamer and the hall; (b) **road (66) is barely lighter than forest ground (60)**, short of the 10-15 % rule, so paths rely on hue not value; (c) water (58) and forest (60) are near equal in value and are separated only by hue, which fails for colour-blind players and in greyscale; (d) blocked rock (38) is correctly the darkest.

### 3.3 Proposed value targets for the painted set (NEW, PROPOSED, to be tested in a greyscale and a colour-blind pass)

> **REVIEW TAG** **[C]** new ART recommendation: luma bands per class. Untested on any painted asset; `[VERIFY]` on a real phone panel (**[E]**). **Affects:** readability, and the repaint effort if painted tiles miss the bands.

Ordering from lightest to darkest in each habitat: **path > open ground > roadside decals > blocked obstacles > deep water / void**, with props and landmarks carrying the strongest local contrast. Targets as luma bands: path 62-72, open ground 48-58, obstacles 25-40, deep water 30-42, hub paving at most 70 (lower than now). Water and forest ground must differ by at least 12 luma points **and** in hue. `[VERIFY]` on a real phone panel.

### 3.4 Greyscale and device tests (EXISTING method, extended)

> **REVIEW TAG** **[B]** method from the standards, **[C]** the extension (deuteranopia and phone-size passes). No painted scene exists to test.

Every scene passes: a 5-second readability test, a greyscale test, a simulated-deuteranopia test, and a phone-size preview (about 6 inch). Failure on any is a failed scene and is reported as such.

## 4. Shape language and silhouettes

> **REVIEW TAG** Mixed: **[B]** silhouette-first, large simplified masses, scale ladder (Tamer 1.0, door 1.2, small house 3-4, large tree 3-8, bush 0.5-1). **[C]** three shape families, distinct tree silhouettes, landmark rule, prop-variation rule. **Affects:** readability and production cost (more prop variants).

> **REVIEW TAG** **ARCHITECTURE CLARIFICATION FLAG:** the "native species as a design source" wording reads as a requirement; under the director's guidance Filipino inspiration is **selective**. Sourcing questions are in PW-D9 (**[D]**). Not changed here.

EXISTING: silhouette first (a Beast reads as a solid black shape at 64 px); large simplified masses; foliage as readable clumps; rocks as chunky facets; no hard black outline; 3 values per material (light, mid, shadow).
NEW, PROPOSED world rules:
| Rule | Detail |
|---|---|
| Three shape families | **Round and soft** for living things (canopies, bushes, reeds); **blocky facets** for stone (rocks, cave walls); **flowing curves** for water and paths |
| Scale ladder | Tamer 1.0 (about 112 px) · door 1.2 · small house 3-4 · large tree 3-8 · bush 0.5-1 (EXISTING) |
| Distinct silhouettes per tree type | at least three readable tree outlines (broad crown, tall slender, palm-like); the current placeholder trees share one outline. Native species are a design source: **sources must be cited in `data/_sources.md` and flagged `[VERIFY]`** (DESIGN.md §4) |
| Landmarks | taller and more distinctive than any ground prop, with a unique silhouette: Tamer Center, Cave Gate, footbridge, Eel Pool, Glimmer Hollow |
| Upright objects | draw the front and top, base at the bottom of the sprite; one apparent camera angle for all (3/4 top-down) |
| Prop silhouettes | readable at 64 px; props do not repeat identically side by side (variants or flips) |

## 5. Terrain, vegetation, water, rocks, structures (what the painted set must contain)

> **REVIEW TAG** Section mixes **[B]** and **[C]**; see each subsection.


### 5.1 Terrain and ground (EXISTING + NEW)

> **REVIEW TAG** **[B]** two base textures per habitat, decals, 128 px blend strips. **[C]** seamless-at-scale-1.0 requirement and the gutter note. **[E]** tile seams, filtering and gutters need ENG confirmation (E2, E4, E6 in the companion).

Two base textures per habitat plus a hand-placed decal layer (EXISTING). Painted ground is soft and low contrast, with a painted blend strip at least 128 px wide at every transition (EXISTING). Elevation only as a painted ledge paired with an obstacle. NEW: ground tiles stay **seamless in the browser at scale 1.0** (current placeholder seam ratio 0.74-1.12); painted tiles must be re-measured, and tile edges need the 2 px extruded gutter or an equivalent so linear filtering never bleeds neighbours (EXISTING art-layer convention).

### 5.2 Vegetation (NEW)

> **REVIEW TAG** **[C]** new ART recommendations. Species sourcing is **[D]** (PW-D9) and must be cited and `[VERIFY]`.

Forest: layered far / mid / near with three value steps, canopy shadow masses, sunlit rim on the upper left, clumps not single leaves. Dense growth that blocks the player reads as a tight cluster of large overlapping shapes at higher contrast. Riverbank: reeds and wet-edge grasses, yellow-green. Cave: sparse, pale roots and moss only. Visual sources for any Philippine species `[VERIFY]` and cited.

### 5.3 Water (NEW)

> **REVIEW TAG** **[C]** teal-blue water, shallow/deep rule, foam rule. **[B]** the seamless 4-frame loop at about 5 fps matches the current ENG-integrated convention (**[E]** animated-tile approach). **Affects:** readability, mobile performance (water animation cost).

Teal-blue (see §2.3), shallow vs deep separated by value and a foam or stone rim, a few painted streaks (no mirror reflection), a **seamless 4-frame loop** at about 5 fps (EXISTING technical convention: water_0..3). Foam only at edges and the bridge posts. Bridge reads walkable before decorative: wider than the path, rail or edge stones.

### 5.4 Rocks and cave (NEW, PROPOSED)

> **REVIEW TAG** **[C]** chunky facets, base shadow, limestone karst preferred over amethyst-style crystals, at most two crystal colours. **[D]** the DES confirmation the text asks for is open (cave identity). No lava in VS-1 is **[B]** (`style_guide.md`). **Affects:** cave readability and cave kit production.

Chunky facets, three values, a visible base shadow on every blocking rock. Cave walls: violet-grey with warm lit faces. **Prefer limestone karst forms** for cave walls and formations over amethyst-style crystal clusters, with at most two crystal colours as small accents `[VERIFY with DES]`. No lava in VS-1.

### 5.5 Structures (NEW, PROPOSED)

> **REVIEW TAG** **[A]** Tamer Center footprint 4 x 3 tiles at (44-47, 47-49), entrance (46,50), roof-taper invariant (D-DES-062); PS-3 is director-approved, conditional on ENG. **[C]** all appearance proposals. **[B]** sign emblem is a leaf, never a cross or religious symbol (cultural-integrity rule).

> **REVIEW TAG** **ARCHITECTURE CLARIFICATION FLAG (direct conflict):** the Tamer Center bullet recommends a **Philippine-vernacular** feel (steep hipped roof, woven or bamboo materials, shell-pane windows). The director's guidance: original fantasy architecture, global appeal, **no** defining Philippine-vernacular direction, English-first signage. **Not changed in this edition.** Glimmer Hollow wording (natural glow only, no shrine or religious imagery) is a **[C]** proposal pending **[D]** PW-D2.

- **Tamer Center:** footprint 4 x 3 tiles (256 x 192 px) with entrance at (46, 50) (see §9); a painted building may be taller than its footprint but must keep the DES roof-taper invariant (D-DES-062). The placeholder hall (red roof, round emblem, flag) can read as a franchise "centre" building: the painted version should be **Philippine-vernacular in feel** (for example a steep hipped roof, woven or bamboo materials, shell-pane windows), as a visual language only, not a claim about any real culture, **subject to DES and director approval and cited sources `[VERIFY]`**. The sign emblem stays a leaf, never a cross or religious symbol.
- **Cave Gate:** two states (closed, open), about 384 x 192 px, natural stone and wood, no religious symbols.
- **Footbridge:** 7 x 3 tiles (448 x 192 px), wood or bamboo, rails.
- **Glimmer Hollow:** restrained, a **natural glow** from the rock and moss only; **no shrine, altar, offering, deity or religious imagery** (DESIGN.md §4 and the cultural-integrity rules).
- **Eel Pool and signposts:** simple, readable, on the walkable language.

## 6. Lighting, atmosphere, texture, depth

> **REVIEW TAG** **[B]** warm key upper left, cool fill, per-habitat key light, simplicity check. **[C]** shadow shape, atmosphere by value steps, no parallax or depth blur or full-screen filters, ambient effects below 3 Hz. **[D]** time of day (PW-D5). **[E]** filters and parallax limits are browser-budget claims for ENG. **Affects:** mobile performance.

EXISTING: warm key from the upper left, cool fill; forest dappled light, river bright midday with a few specular streaks, cave lit by a small warm source and crystal fill. NEW:
| Topic | Rule |
|---|---|
| Shadow shape | one soft painted contact shadow under every upright object, same direction (lower right) everywhere |
| Atmosphere | forest light haze **by value steps, not by a gradient overlay**; river airy and higher contrast; cave darker but with the Beast and path staying lighter than the wall |
| Texture | brush texture only in a few places; "if individual leaves, pores or fur strands show at 100 %, it fails" (EXISTING simplicity check) |
| Depth | value steps (far lighter and cooler, near darker and warmer), size, and overlap; **no parallax, no depth-of-field blur, no full-screen filters in VS-1** (browser budget) |
| Ambient effects | fireflies, leaves, sparkles, motes are data in the art layer; they are small, slow and below 3 Hz |
| Time of day | fixed per habitat in VS-1; a day-night system is not specified (`[DES]`) |

## 7. Consistency across the three VS-1 habitats and the hub

> **REVIEW TAG** **[C]** new ART recommendation (the whole table and the two-failures rule). Landmark row mentions "the Warden's gate approach": landmark choices are **[D]** where they touch DES's layout.

| Aspect | Forest | River / lake | Cave | Hub (connector) |
|---|---|---|---|---|
| Dominant hue | green | teal-blue + yellow-green | violet-grey | warm neutral |
| Overall value | mid | brighter, airier | darker, mid-readable | lightest, but below the Tamer's contrast |
| Contrast | medium | highest | medium, point-lit | low, calm |
| Path language | earth and roots | packed sand and stepping stones | pale rock lane with a guide light | paved or packed, widest |
| Obstacle language | trunks, dense growth | deep water, rocks | walls, stalagmites | buildings, fences |
| Landmark | the Warden's gate approach | the footbridge and Eel Pool | Glimmer Hollow | the Tamer Center |
**Consistency checks (NEW):** same light direction, same shadow style, same edge softness, same scale ladder, same walkable/blocked contract (EXISTING), one shared neutral set, one saturation budget, and the same decal density target (low). A scene fails if it breaks any two.

## 8. Asset production requirements and browser performance

> **REVIEW TAG** Section mixes **[B]**, **[C]** and **[E]**.


### 8.1 Asset requirements (EXISTING, DERIVED, PROPOSED)

> **REVIEW TAG** **[B]** 64 px grid, naming and validator rules, the 30-image plan O1-O5 at 35 / 46 / 60 credits (**all unauthorised**). **[C]** replacement-rule wording, per-asset documentation list. **Affects:** production: ids, sizes and anchors must stay stable.

- **Tile:** 64 px logic grid; terrain atlas tiles 64 px with a 2 px extruded gutter (pitch 68); transitions as feathered overlays; `world_ph__` naming and the validator rules (`^[a-z0-9]+(?:_[a-z0-9]+)*__...`, a `_licenses.md` row per file).
- **Painted kit plan:** 30 images in stages O1-O5 (35 / 46 / 60 credits, **all unauthorised**), described in `OVERWORLD_ENVIRONMENT_PLAN_v1.md`. Replacement keeps ids, sizes, anchors and the art-layer JSON so ENG's integration does not change.
- **Replacement rule:** the painted set replaces placeholders one-for-one; nothing is promoted to "final" without visual validation in the engine.
- **Documentation per asset:** source, prompt or method, licence, size, anchor, sort point, status (concept-selected, produced, imported, integrated, visually validated, device-verified: kept separate).

### 8.2 Browser performance (EXISTING plan, subagent review, `[VERIFY]` where marked)

> **REVIEW TAG** **[B]** the plan figures (about 3 MB art share, texture RAM formula). **[E]** every row needs ENG confirmation: first-load budget (DES BR-31 is a DES proposal ENG must confirm), atlas and compression behaviour, draw model, filtering and mipmaps, device performance. Subagent-derived items are advisory. **Affects:** mobile performance.

| Topic | Guidance |
|---|---|
| First-load world art | proposed under about **3 MB** (DES BR-31 proposes a 30 MB first load in total; the engine already uses about 24 MB gzip, ENG to confirm) |
| Texture memory | RAM = width x height x 4 (+ about 33 % with mipmaps); the three world atlases and sprites are about 11 MB RAM today, small compared with Beast cards (about 3 MB each) which must load on demand |
| Atlases | one terrain atlas, one overlay atlas, one props atlas; keep props in a single atlas so draw batching holds; keep overlay atlas free of VRAM block compression (alpha feathering) `[VERIFY]` browser format support |
| Draw model | ground as one tile layer, overlays in up to three layers, decals batched, only the sorted props, landmarks and characters y-sorted (data supports it; **ENG decides**; no request here) |
| Filtering | linear filter with gutters, integer-pixel camera, no mipmaps at scale 1.0 (the current ENG import uses mipmaps; `[VERIFY]` the visual effect on painted art) |
| Detail budget | painted detail that cannot be seen at about 6 inch and 64 px per tile is wasted bytes; prefer large simple shapes (also the "push simpler" rule) |
| Animation | water 4 frames at about 5 fps; nothing else animates by default; no full-screen shaders |
| Device | Redmi 14C and Windows validation are **not done**; every number is unverified on a device |

## 9. What must remain consistent with the existing approved world layout

> **REVIEW TAG** **[A]** PS-3 layout and its invariants: DIRECTOR-APPROVED, conditional on ENG confirmation (D-DES-064); DES-owned. ART changes none of it. Item 6 (collision only from DES map letters) and item 7 (art-layer conventions) are **[E]**-adjacent: ENG owns the data format.

The PS-3 tile map is **DIRECTOR-APPROVED, conditional on ENG confirmation** (D-DES-064): `documentation/design/world/tilemap/region_ph_01_tilemap_v1.txt` and `.json`. ART changes none of it. The painted art must keep:
1. **Region 96 x 64 tiles at 64 px**, spawn (48, 51), hub x40-55 y46-58.
2. **Habitat rects:** forest x10-39 y24-63; river x60-87 y24-59; cave x33-62 y0-23; Cave Gate x45-50 at y24 with walls x33-44 and x51-62.
3. **Forest and river walkable shares and connectivity**; the **7 x 3 footbridge** (x66-72 y44-46) as the only river crossing, with water reaching the south edge.
4. **Reachability of the four NPCs and two POIs:** Scout (28,51), Angler (70,45), Prospector (52,30), Warden (47,26); Eel Pool (86,40), Glimmer Hollow (48,3).
5. **Three-tile roads** with no obstacle adjacent, and the Tamer Center footprint x44-47 y47-49 (256 x 192 px), entrance (46,50), with the **roof taper** (rows y44-46 opaque only at x <= 46; eaves in rows 47-50 at most 2 tiles west and 1 east; row 50 and the entrance clear).
6. **Collision comes only from the DES map letters** (`# T ~ C G` blocked); painted art draws to match and never defines walkability.
7. **Art-layer data conventions** (grid indices, anchors, sort points) stay stable.

## 10. Unresolved questions

> **REVIEW TAG** Question tables are **original and unchanged**.


### For DES (design content or rules; ART decides none of these)

> **REVIEW TAG** **[D]** all rows PW-D1..PW-D10 are DES-owned. **ARCHITECTURE CLARIFICATION FLAG:** PW-D1 (Philippine-vernacular wanted?) is **answered in direction** by the director's guidance (not adopted); PW-D9 remains open for selective use. Not changed here.

| ID | Question |
|---|---|
| PW-D1 | **Hub identity and architecture words.** Is a Philippine-vernacular visual language wanted for the Tamer Center, and what may it reference? (DESIGN.md §4: cite sources, no real group as an enemy category, no sacred reference.) |
| PW-D2 | **Glimmer Hollow wording:** confirm a purely natural glow, no shrine or ritual imagery. |
| PW-D3 | **Walk-behind and canopy occlusion:** is canopy overlay wanted in VS-1, and how should the Tamer show behind it? |
| PW-D4 | **Slow or special terrain** (shallow water, mud): any in VS-1? Needs a distinct shape language if yes. |
| PW-D5 | **Time of day / weather:** fixed per habitat, or any change? |
| PW-D6 | **Habitat backdrops for battles** (R-ART-040/042 items still open): which backdrop for NPC and POI battles. |
| PW-D7 | **Forest start vs hub edge and road boundary** (carried from R-ART-035 section 4): where a road ends and the habitat begins, for edge painting. |
| PW-D8 | **Bridge width and road widths:** confirm 3 tiles or the actual values; painted bridge art needs them. |
| PW-D9 | Which native species and landforms may inform tree and rock designs (source list for `data/_sources.md`, flagged `[VERIFY]`). |
| PW-D10 | NPC appearance briefs (Scout, Angler, Prospector, Warden): outstanding from R-ART-035, needed before NPC sprites. |

### For the director

> **REVIEW TAG** **[DIR]** PW-X1..X3 await the director. PW-X1 lists "vernacular architecture" in the direction to approve; the director's guidance has since rejected it as a defining direction. Not changed here.

| ID | Question |
|---|---|
| PW-X1 | **Approve or change the painted-stage direction** (palette re-key, value targets, karst, Philippine-vernacular architecture). Everything here is PROPOSED. |
| PW-X2 | Painted production (O1-O5) and any credit spend stay **unauthorised** until the director decides per stage. |
| PW-X3 | Whether the "push simpler" level (D-ART-006) applies to the world exactly as to Beasts. |

### For ENG (information; ART requests no new work here)

> **REVIEW TAG** **[E]** `[VERIFY]` items only; ART requests no new ENG work.

`[VERIFY]` only: mipmap effect on painted tiles, browser texture compression support, real-device performance, camera scale and snapping.

## 11. Not done

> **REVIEW TAG** Original text. Confirms: no image generated, no painted asset, no device test, no decision recorded, credits untouched.

No image generated, no painted asset, no palette swatches rendered, no greyscale or colour-blind test run on a painted scene (none exists), no device test, no change to the placeholder world, no decision recorded or implied. Credits untouched.
