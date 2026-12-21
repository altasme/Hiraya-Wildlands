# World Art Bible — Hiraya Wildlands (ART-012a)

| Field | Value |
|---|---|
| Owner | ART |
| Status | PROPOSED v0.1. Extends `style_guide.md` v0.1 (palettes, lighting, proportions and QA tests there are **kept as is** and are not repeated here) |
| Approved by director | Sequence ART-012a–d approved 2026-12-21, with the conditions in `handoff/art.md` H-ART-0014 |
| Labels | CLIENT-APPROVED (CA) · PROPOSED (P) · TBD · TECHNICAL REQUIREMENT (TR) · `[VERIFY]` = must be sourced before final · `[ENG]` / `[DES]` = needs that department |

## 0. How to read this document
1. **Visual proposal ≠ lore.** Everything here describes how things *look and feel*. Nothing here establishes a settlement, faction,
   people, culture, history, religion or architectural tradition as a fact of the game world. Where a sentence could be read as lore, it is
   phrased as a visual idea ("could read as…") and labelled P. Lore belongs to DES and the client.
2. **Approved facts (CA, GDD v2.1):** painted 2D top-down RPG, not pixel art, original identity (§14.1); 3/4 overworld (P, D-17); regions each
   have an environmental identity, landmarks, NPC Tamers, quests (§3.1); environment types: forests, caves and mineral areas, rivers/lakes/
   coasts, volcanic, frozen, "future specialized habitats" (§3.1); POIs: shrines, nests, crystals, abandoned structures, hidden areas (§5.3);
   NPC Tamers near roads, camps, bridges, settlements, landmarks (§5.4); Trainer Center exists (GDD §9).
3. **Scope:** VS-1 habitats (forest, river/lake, cave) are the only ones with production plans. Volcanic, frozen, coastal and anything
   "future" are **concept direction only, no asset commitment** (§6). Architecture (§3) is a P visual language, with no VS-1 asset commitment
   beyond the Trainer Center exterior and 2 POIs already counted (`design/world/vs1_art_counts.md`).

## 1. World visual identity (P)
### 1.1 One-line identity
*A handcrafted, warm, living wilderness painted like an illustrated field journal: you are always a small figure in a large, generous,
slightly mysterious natural world.* (Direction statement, not lore.)

### 1.2 The four pillars
| Pillar | Meaning | Practical test |
|---|---|---|
| **Handpainted warmth** | Visible gentle brushwork, soft edges, warm key light, nothing sterile | Zoom to 100%: you can see paint, not vector edges or noise |
| **Natural-first** | Nature is the architecture of the world; built things are small, humble and overgrown | Count: in a typical screen, natural forms outnumber built forms ≥ 4:1 |
| **Readable at a glance** | Shape and value tell the player where to go before detail does | Squint test: path, blocked areas, landmark identifiable |
| **A hint of wonder** | One uncommon, quietly magical detail per scene (a glow, an unusual plant, a crystal) | Each habitat has a defined "wonder accent" (§5) |

### 1.3 Originality (TR, GDD §14.1; CLAUDE.md)
No names, shapes, UI, terms, environment layouts or signature visual devices from existing creature-collection franchises. Concretely for
the world: no single-tile "tall grass patch = encounter" device, no stylised town-and-gym layout, no glowing-orb pickup
language, no capsule/ball shapes in props. Prompts never name franchises, studios or living artists.

### 1.4 Painterly rendering and texture treatment
| Topic | Rule (P) |
|---|---|
| Brush | Medium soft brush look; larger shapes first, smaller marks only near focal areas |
| Edges | Soft on organic forms, slightly crisper on built and stone forms; **no hard black outline** (style_guide §2) |
| Texture | Subtle canvas/paper grain in shadows only, never a visible repeating noise overlay |
| Detail density | Highest at points of interest and the walkable path edge; lowest at map edges and far background |
| Value range | Keep darkest dark ≈ 15% and brightest light ≈ 95%; avoid pure black and pure white |
| Saturation | Midtones moderately saturated; the most saturated colour is reserved for the element accent, landmark or wonder accent |
| Variation | Three scales of marks (large mass, medium clump, small accent); every repeated asset family has ≥ 3 variants (see pipeline) |

### 1.5 Colour philosophy
1. **Warm light, cool shadow** in every habitat (style_guide §4). Shadows are tinted with the habitat fill colour, not grey.
2. **Shared warm "thread":** each habitat palette contains one warm earth tone (soil, sand, torch glow) so the three feel like one region.
3. **Saturation hierarchy:** background desaturated and cooler; middle ground at base saturation; foreground a little deeper and warmer.
   Interactive/priority things (path, landmark, POI) are the only items allowed full habitat saturation.
4. **Element accents live in creatures and VFX, not terrain.** The ground may hint (cyan crystal in caves) but must not be recoloured to a
   Beast's element.
5. **Colour never alone:** distinguishing information also needs shape or value (accessibility).

### 1.6 Lighting and shadow principles
| Principle | Rule |
|---|---|
| Direction | Key from upper left on every painted asset (CA-consistent with asset_spec §6; P) |
| Painted vs real-time | Shadows and highlights are **painted into assets**; real-time lighting is limited to a soft global tint/overlay per habitat and the encounter cue `[ENG]` |
| Ground shadows | Painted contact shadow inside each prop/tree sprite pointing right/down-right; no separate hard shadow sprites unless ENG asks |
| Time of day | One fixed "golden" lighting key per habitat in VS-1. Day/night cycles are TBD (no GDD requirement found) and need DES/ENG before ART draws variants |
| Contrast | Highest contrast at the focal point; value steps of ≥ 15% between near, mid and far layers |

### 1.7 Environmental depth and composition
- **Three planes:** *far* (silhouette, low contrast, cool), *mid/play* (full detail, where the Tamer walks), *near* (occluding foliage and rocks at the
  screen edge, slightly deeper value, never covering the path or a POI).
- **Shape language:** large-curve flowing masses for nature (S-curves for paths and rivers, rounded canopies), angular facets only for rock,
  crystal and built forms, so natural and made things separate by shape.
- **Rule of three:** each screenful has a clear primary (path or landmark), a secondary (side detail) and ambient filler.
- **Negative space:** keep ≥ 30% of a screen as calm, low-detail ground so the Tamer and path read.
- **Landmarks:** one large silhouette visible from afar per area (tall tree, rock arch, crystal cluster), distinct per habitat (§5).

### 1.8 Materials and surfaces (what each reads as in paint)
| Material | Visual cues |
|---|---|
| Foliage | Layered leaf masses, lighter sunlit top-left rims, darker underside; occasional translucent edge glow |
| Bark/wood | Vertical streaks, warm mid-brown, moss on north/lower side; rope/lashing as simple wrapped bands |
| Bamboo/cane | Segmented vertical forms with knuckle rings, pale green→straw colour, matte |
| Thatch/palm leaf | Overlapping long leaf shapes, straw-gold, uneven edges |
| Stone | Chunky facets, cool grey/umber, lichen speckle, chipped edges |
| Limestone/karst | Smooth melted-wax forms, drips, pale warm grey; stalactite shapes |
| Water | Layered translucency (shallow = lighter, deep = darker), simple streak highlights, no mirror reflections |
| Crystal | Faceted, cyan-white core, soft bloom, restrained (no neon) |
| Metal (Mecha-adjacent props) | Brushed, bronze rivets, dull sheen, no bright emissive |
| Soil/sand | Warm mid-tone, small pebble and leaf-litter marks |

### 1.9 Consistency between regions and habitats
1. **Shared constants (never change per habitat):** light direction, brush treatment, edge rules, value range, saturation hierarchy, shape language.
2. **Per-habitat variables:** palette, material mix, detail density, mood, wonder accent.
3. **Bridges between habitats:** every habitat includes **transition assets** (ground blends and 2–3 "cross-over" props) from its neighbours,
   so the forest has a few stones/reeds, the river bank has leaf litter, the cave mouth has roots and ferns.
4. **Review gate:** any new environment asset is placed next to an approved asset of another habitat at game scale; if it doesn't look like the
   same painter made it, it fails.

## 2. Environment art direction for all approved environment types
VS-1 types get a regional bible in §5. Other types are concept direction (§6). All share §1.

## 3. Architecture and structures — a visual language proposal (P; **not an established tradition or lore**)
### 3.1 Rule
Built forms are an **original fantasy visual language** derived from *materials, climate and construction logic*, not from any specific
community's design. **No carved motif, textile or tattoo pattern, ritual or sacred structure, traditional dress, or named style** is used.
Any later idea that draws on a real tradition needs: a cited reliable source, a `[VERIFY]` pass, DES sign-off and, where it belongs to a living
community, consultation with that community before use (`data/_sources.md` §C). Nothing below says who builds these things or why.

### 3.2 Design logic (why things could look this way)
| Logic | Visual outcome (P) |
|---|---|
| Heat and humidity | Raised floors, open sides, deep roof overhangs, shaded porches |
| Flooding and wet ground | Stilts/posts, platforms, boardwalk paths |
| Local materials | Timber, bamboo, palm-leaf thatch, stone footings, rope lashing |
| Weather | Steep roof pitches, broad eaves, rain channels |
| Small and humble | Built forms are low and small relative to the trees; nature dominates the silhouette |
Each structure is therefore "a shelter nature has partly reclaimed", with moss, vines and weathering.

### 3.3 Structure families (visual only; presence in VS-1 per `vs1_art_counts.md`)
| Family | Visual idea | VS-1 status |
|---|---|---|
| Settlements/villages | Clusters of small raised structures linked by boardwalks; clear central open space | **No** settlement in VS-1 (DES D-5 pending); future concept only |
| Houses/buildings | Single raised floor, pitched thatch roof, open porch, lantern hook | future concept; props only if DES places NPCs at a camp |
| Bridges/roads | Rope-and-plank bridges, log bridges, stepping stones; roads as worn earth with edge stones; boardwalk over wet ground | bridge/road use depends on DES-009 map `[DES]` |
| Camps/outposts | Lean-to tarp or leaf roof, fire ring, logs, crates, rope lines | allowed as environmental props if DES approves; no implied faction |
| **Trainer Center** | Exterior only (CA existence; exterior-only per DES). Visually the most welcoming structure: warmest lantern light, clear entrance and a readable silhouette; sized ≈ 1.5–2× a house | **1 asset, already counted** (ART-009) |
| Research facilities | Visual concept: a covered field station of timber and canvas with instruments and notebooks, plain and practical. **No implication of an organisation** | concept only, 0 assets |
| Ancient ruins | Moss-covered stone footings, fallen blocks, roots through walls; **invented forms only**, no real temple/burial/ritual architecture | concept; may be 1 of the 2 POIs if DES chooses |
| Shrines/discovery locations | Visual cue only: a small clearing with a distinctive stone or tree, a faint glow or offering-free altar; must not copy a real shrine, burial or sacred form | the 2 POIs per DES-009; look TBD `[DES]` |

### 3.4 Do and don't (architecture)
**Do:** small human scale, visible construction (posts, lashing), weathering, consistent roof pitch language, readable entrances.
**Don't:** carved faces, geometric "tribal" patterns, totem-like poles, skulls/bones as decoration, real symbols or script, any named
community's house type, castle/stone-fortress language, neon sci-fi panels.

## 4. Environmental storytelling (visual mood only; DES owns narrative)
**Boundary:** ART may place *traces* (objects and wear) that suggest "someone was here" or "time has passed". ART must not label who, when or
why. Any traces that imply a named history are DES-owned lore and need a DES brief.
| Device | Visual treatment | Allowed without DES? |
|---|---|---|
| Abandoned camps | Cold fire ring, a leaning lean-to, a few crates | Yes, as unlabelled mood, ≤ 1 per area |
| Forgotten structures | Overgrown stone footings, broken posts | Yes, unlabelled |
| Ancient landmarks | A huge tree, rock arch or crystal cluster | Yes, as natural landmark |
| Unusual vegetation | One oversized/glowing plant per habitat (wonder accent) | Yes |
| Geological formations | Arches, sinkholes, mineral veins | Yes |
| Traces | Footprints, claw marks, shed items, cairns | Yes, but **no human-grave or ritual cairn** forms |
| Hidden locations | Gaps behind roots/waterfall curtains/narrow crevices | Placement needs DES (POIs) |
Rule: **No text, script, symbols or inscriptions** on any trace. A mystery without a stated answer is allowed; an answer is not.

## 5. VS-1 Regional Environment Art Bible
The three habitats are parts of **one coherent region** (visual proposal; the region has no name or lore yet `[DES D-1]`). Palettes and keys come from
`style_guide.md` §4 and are not redefined here.

### 5.0 Region coherence
| Shared | How it is shown |
|---|---|
| Warm earth thread | Soil/sand/bark/torch tones recur in all three |
| Same flora family | Ferns, large-leaf plants and vines appear in forest, at river edges and at cave mouths |
| Same stone | The river stones and cave walls are the same warm-grey rock family |
| Same light | Upper-left key; fill tints differ |
| Transition zones | Forest→river bank (roots into reeds), forest→cave mouth (roots, ferns into rock), river→cave (wet rock, spring) |

### 5.1 Dense forest (Beasts 01, 02, 03, 08)
| Item | Direction (P) |
|---|---|
| Palette/lighting | style_guide §4.1. Key: warm filtered morning, dappled patches; fill green-teal |
| Mood / gameplay identity | Safe, curious, humid, "starting" feel; a first habitat with the three starters `[DES to confirm identity]` |
| Terrain materials | Soil, moss, leaf litter, exposed roots, a worn earth path, scattered stones |
| Vegetation/formations | Layered canopy (3 depth planes), buttress roots, tree ferns, vines, bamboo clumps, large-leaf undergrowth, mushrooms, flowers (warm accent `#E7B94A`) |
| Props | Fallen logs, stumps, mossy rocks, hanging vines, small wooden signposts/markers, rope-lashed fences (sparingly) |
| Background/foreground | Far: soft blue-green canopy silhouettes. Near: framing trunks and leaves at screen edge, never on the path |
| Effects | Light shafts through canopy, drifting pollen/motes, slow leaf fall, mild ground mist |
| Landmark opportunities | Giant ancient tree (huge buttress roots, light-catching canopy); a rock-and-root arch |
| Storytelling | A cold camp ring near a clearing; an overgrown stone footing (unlabelled) |
| Wonder accent | A few softly glowing mushrooms/bloom clusters |
| Encounter cue (visual direction) | Light shifts toward deeper green, leaves swirl, soft vignette (≤ 1.0 s, GDD §5.1) |
| Reusable assets needed | 4+ tree variants, 3 undergrowth bushes, 3 ferns, 3 rock sizes, 2 logs, 3 mushroom clusters, 2 flower patches, 2 ground textures + path + transitions |

### 5.2 River / lake (Beasts 04, 05)
| Item | Direction (P) |
|---|---|
| Palette/lighting | style_guide §4.2. Key: bright midday, specular streaks; fill sky-blue |
| Mood | Open, airy, lively; higher contrast and more sky than the forest |
| Terrain materials | Shallow water, deep water, wet stones, sand, mud, pebbles, reed beds |
| Vegetation | Reeds, cattail-like stalks, lily-pad-like leaves, mangrove-like roots at the edges (shape cues only; no species claim `[VERIFY]`) |
| Props | Stepping stones, driftwood, a simple log bridge or plank crossing `[DES]`, small jetty (concept) |
| Background/foreground | Far: lighter haze and distant trees. Near: foreground reeds at screen edge |
| Effects | Sparkling water highlights, gentle ripples, drifting mist at dawn tone, small insects/motes |
| Landmark opportunities | A rock island, an old leaning tree over water, a small waterfall into the pool |
| Storytelling | A half-sunk boat-shaped log (no vessel implication) or old posts in the water, unlabelled |
| Wonder accent | Faint cold-blue glints in the deep water (ties to Volt without a literal effect) |
| Encounter cue | Water ripple + brightness lift + drops of spray |
| Reusable assets | 2 water textures + shoreline transitions, 3 reed clusters, 3 stones, 2 lily/leaf clusters, 1 bridge/stepping-stone set, 2 driftwood |

### 5.3 Cave (Beasts 02, 06, 07)
| Item | Direction (P) |
|---|---|
| Palette/lighting | style_guide §4.3. Key: small warm torch/ember source upper-left, plus cool crystal fill |
| Mood | Quiet, awe, slight tension; readable and never murky (value rule: Beast and Tamer lighter than wall) |
| Terrain materials | Dark mineral floor, wet rock, gravel, crystal flecks, shallow puddles |
| Formations | Stalactites/stalagmites, flowstone, crystal clusters, pillars, ledges, narrow crevices (**invented caves only**, no real named cave) |
| Props | Rubble, bones-free debris, a few old wooden supports (unlabelled), lantern hook |
| Background/foreground | Far: dark rock and hazy depth. Near: stalactite silhouettes at the top edge, never covering the path |
| Effects | Drips, slow dust motes in light shafts, crystal glints, faint mineral haze |
| Landmark opportunities | A huge crystal cluster, a rock pillar, a cave mouth with roots (links to the forest) |
| Storytelling | An old cold lantern, a collapsed ledge, scratch marks |
| Wonder accent | Cyan crystal glow that gently pulses (Arcane tie-in) |
| Encounter cue | Dim, cool-violet shift with crystal flare, drips echo (visual part only) |
| Reusable assets | 2 floor textures + transitions to wet and rubble, 4 formations, 3 crystal cluster sizes, 3 rock sizes, 2 supports, cave-mouth transition set |

### 5.4 Gameplay identity per habitat `[DES]`
Questions on encounter zone appearance, region identity, POIs and map layout are filed as D-1…D-6 in `handoff/art.md`. Until answered, ART
treats all habitat identities above as P and does not set walk/encounter zone visuals beyond readable-path rules (standards doc).

## 6. Future environments — concept direction ONLY (no asset commitment, no lore)
These share §1 and use the *same constants* so any future region still feels like the same world. Palettes are exploratory (P/TBD).
| Environment | Visual direction | Material/colour cues | Wonder accent idea | Risks |
|---|---|---|---|---|
| **Volcanic** (CA type) | Dark basalt terraces, ash-grey slopes, warm glow from fissures, sparse hardy plants; heat shimmer | `#2B2524` rock, `#7A5A48` ash, `#E4572E` ember accent (Pyro), `#F0A04B` glow | Slow-flowing glow cracks | Don't copy fire-region tropes of other franchises (no lava-cave-with-bridges template); keep it painterly warm, not red-black menace |
| **Frozen** (CA type) | Pale blue-white snowfields, wind-sculpted drifts, ice shelves, dark evergreen-like shapes (no species claim) | `#DCEBF2` snow, `#A8D8F0` ice, `#4A5F73` shadow, `#E8C9A0` warm thread | Aurora-like soft light band | Avoid pure-white overexposure; keep warm light and the earth thread |
| **Coastal** (CA type: "rivers/lakes/coasts") | Sand, tidal flats, rock pools, wind-bent trees, sea-haze horizon, lagoon turquoise | `#E3CFA0` sand, `#3FB5B0` lagoon, `#2C6F8E` sea, `#6C7A80` rock | Bioluminescent tide edge | Avoid any named real coast or sacred sea site; no vessels/boats implying cultures |
| **Shrines/ruins habitat** (GDD §5.2 P, D-25) | Overgrown clearing of weathered stone and big trees; quiet | `#8A7A6A` stone, forest greens | A single faint light source | Highest cultural risk: all forms invented, no ritual/sacred forms (§3.1), DES/director sign-off first |
| Other "future specialised habitats" | TBD | — | — | none planned |
Production note: none of this has a budget or a task. If the director schedules one, it is costed from the measured VS-1 rates (ART-013).

## 7. Environmental effects (P; all `[ENG]` for implementation approach)
| Effect | Visual treatment | Technique to confirm with ENG |
|---|---|---|
| Fog and depth | Value/saturation fade with distance; one soft ground-mist layer with slow drift; mist stays low so it never hides the path | Painted overlay sprite or CanvasModulate; avoid full-screen blur on mobile |
| Rain and weather | Thin short streaks angled with the wind; ground gets darker/more saturated; sparse ripples on water | `CPUParticles2D` preferred on Android; **no weather in VS-1 unless DES asks** (TBD) |
| Water and waterfalls | Layered translucent water, streak highlights; waterfalls as vertical streak sprites with spray particles at the base | Animated sprite sheet or shader; keep tile-friendly |
| Wind and vegetation | Subtle sway on tall plants and canopy leaves (small rotation/skew, ≤ 3°), staggered phases | A simple vertex-sway shader or AnimationPlayer; budget-check on mobile |
| Glowing plants and crystals | Painted glow core + additive soft halo; pulses at 3–5 s, low amplitude; restrained | Additive blend sprite or light texture |
| Ambient particles | Habitat-specific: pollen (forest), sparkles (river), dust/crystal motes (cave); sparse (≤ ~30 visible) | CPUParticles2D `[ENG]` |
| Environmental lighting | Per-habitat tint/overlay; light shafts as soft additive wedge sprites | Overlay sprites rather than real-time lights where possible |
| Habitat encounter effects | Each habitat's cue (§5) ≤ 1.0 s (GDD §5.1), ties to `vfx/cue_<hab_id>/` in asset_spec §7 | Existing spec; no change proposed |
All effects: must not reduce path, landmark or Tamer readability; respect a per-scene performance budget set by ENG `[ENG E-5/E-6]`.

## 8. Quality and consistency gates (apply to all world assets)
1. Light from upper left; palette within ±15% of habitat hex guide; shared constants (§1.9) honoured.
2. Silhouette/value read at actual gameplay scale (1080p and ~6" phone preview).
3. No text, script, symbols, ritual forms, franchise resemblance, or implied lore.
4. Transparent assets: no halo on the target ground (T-001 issue), edge test recorded.
5. Provenance recorded: prompt, size, flags, job id, credits (style_guide §8) and licence note.

## 9. Open items and dependencies
| ID | Item | Owner | Status |
|---|---|---|---|
| W-1 | Region name/identity, mood, first-impression goal | DES (D-1) | open |
| W-2 | Encounter-zone appearance | DES (D-2) | open |
| W-3 | POI identity and look | DES (D-3) | open |
| W-4 | Roads/bridges/camps/Trainer Center placement | DES (D-4) | open |
| W-5 | Any in-world history that environment traces may reference | DES (D-6) | open, **ART assumes none** |
| W-6 | Day/night or weather requirement | DES/ENG | TBD |
| W-7 | Rendering/effects techniques and budgets | ENG (E-5, E-6) | open |
| W-8 | Cultural/architectural references need a reliable source and `[VERIFY]` | DIR/DES | **not researched**, see reference log (ART-012d) |
| W-9 | Director approval of this bible | DIR | pending |

## Change log
| Date | Change |
|---|---|
| 2026-12-21 | ART-012a: created v0.1 |
