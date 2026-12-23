# World Art Design Specification and systems (WAD)

Owner: DES. 2026-12-23. D-DES-077, H-DES-0087. **PROPOSED** (nothing here is director-approved gameplay; applied data is untouched). Scope: **VS-1 region `region_ph_01` only**; no other region until this is validated in use.

Purpose: remove repeated design decisions and ART production friction. DES supplies spatial rules and checkable data; **ART keeps visual direction, style, asset design and artistic corrections** (`documentation/art/PAINTED_WORLD_STYLE_GUIDE_v2.md`, `ENVIRONMENT_COMPOSITION_AND_PLACEMENT_STANDARD_v1.md`); ENG keeps Godot, rendering and optimisation. Nothing below restates or overrides ART's style; where ART already owns a rule, this spec links to it.

## 1. What exists (WAD-1…7)

| WAD | Deliverable | File | State |
|---|---|---|---|
| 1 | This specification | `WORLD_ART_DESIGN_SPEC.md` | written |
| 2 | Map composition schema + instances for the VS-1 region (current layout v2, superseded v1) | `composition/map_composition.schema.json`, `composition/region_ph_01.composition.json`, `..._v1_superseded...` | working, validated |
| 3 | Reusable modules (20) and placement rules (12) | `modules/world_modules.json` | working, referenced by the validator |
| 4 | Standard ART production brief generator + 5 generated briefs | `make_art_brief.py`, `briefs/` | working |
| 5 | Central world asset registry (215 entries: 204 ART elements, NPCs, POIs, gate, region, 3 habitat zones) | `registry/build_registry.py` → `world_asset_registry.json` | generated, validated |
| 6 | Automated validation (DES layer) | `des_world_check.py`, `check_all.sh` | 331 checks (layout v2 against `data/`), 70 (superseded v1) |
| 7 | Biome library (hub, forest, river and lake, cave) | `biomes/biome_library.json` | VS-1 only |

Run everything: `bash documentation/design/world/art_systems/check_all.sh` (stdlib Python, read-only). It complements, and does not replace, ENG's `tools/validate_world` (package and data consistency) and ART's placement validator (R1–R9).

## 2. Specification

### 2.1 Scale (constants, from ART's standard and the town manifest)
Logical tile 64 px; authored 128 px per tile; Tamer 1.9 tiles tall; camera 17×9 tiles; movement 4-directional, 4 steps/s. Sizes of props are ART's (`ENVIRONMENT_COMPOSITION_AND_PLACEMENT_STANDARD_v1.md` §1). DES only fixes footprints in tiles and collision.

### 2.2 Terrain classes (tile-map letters, source of truth for collision)
`#` cliff/wall, `T` tree or boulder cluster, `~` water, `C` building footprint: **blocked**. `G` Cave Gate: blocked until `flag_ph_warden_defeated`. `B` bridge, `=` road, `.` neutral ground, `f` forest ground, `r` river ground, `c` cave floor, `e S s a p W H E` anchors: **walkable**. Rule PR-09 keeps ground letters inside their biome.

### 2.3 Composition (map-level)
Every region has: anchors (fixed gameplay tiles), **one primary focal point per space** and secondary ones, landmarks, **traversal paths with step limits**, **density zones** (open, medium, dense, with walkable minimum), **encounter spaces** (equal to the habitat rects in the region data) and **safe spaces** (no encounters). Prop-level composition (framing, clear zones, hierarchy, groups) stays ART's R1–R9.

### 2.4 Biomes and terrain targets
Forest dense, walkable ≥ 70 %; river and lake medium, ≥ 60 %; cave medium; hub and town open with no encounters. Hue family names come from ART's guide §3 and are references, not DES requirements. Details: `biomes/biome_library.json`.

### 2.5 Lighting (DES requirement only)
DES requires only gameplay readability: the Cave Gate reads as closed and as the goal from the cave road; Glimmer Hollow reads as a reward space; blocked and walkable ground stay distinguishable at gameplay scale; light may guide the player north in the cave. Palette, direction and mood are ART's.

### 2.6 Environmental storytelling (hooks, not lore)
Each biome carries hooks taken from the approved journey (hub first stop; forest gentle starter habitat; river = cross the bridge; cave earned by the Warden; Glimmer Hollow reward). No new lore, factions or places are invented; cultural rules of `DESIGN.md` §4 apply (placeholder names `PH_`, no real group as enemy, sources cited).

### 2.7 Asset placement rules
`modules/world_modules.json`: PR-01…PR-12, each mapped to the validator check that proves it.

## 3. Findings from first use (evidence)
- Approved 96×64 layout: **85/85 checks pass**, including cover equals blocked tiles exactly and all anchors matching `data/`.
- Layout v2 (D-DES-078, data applied on the DES branch): **331/331 pass** against `data/`; the superseded v1 composition still passes 70/70 at map level.
- The validator **fails** on ART's v2.0 map: it reports the 342 unreachable west-forest tiles (N2) and the 53-step gate approach against the 40-step limit (P1). So it catches the defects found by hand.
- The Cave Gate step limit (56) is the PROPOSED value of D-DES-075; it is not approved.

## 4. How a region (or a zone) is produced with this system
1. DES writes the tile map and composition instance; the validator must pass.
2. `build_registry.py` refreshes the registry; ART adds or proposes entries (stable ids, module, tile box, footprint, door, sorting origin).
3. `make_art_brief.py` emits the brief for the zone: coordinates, inventory, layering, readability needs, acceptance criteria.
4. ART produces under its own approved phase and credits; ART's R1–R9 and DES's checks both pass.
5. ENG integrates (G1/G2); the director accepts.

## 5. Not done
- No change to `data/`, ENG code or schemas, the approved tile map, ART files or rules; nothing applied from Town Package v2 (still awaiting the director).
- JSON schema is documentation: ENG may adopt it (ajv) later; the Python validator mirrors it. Proposal only.
- No second region, no biome beyond the 3 VS-1 habitats, no automated check of painted assets, sorting in Godot, or device performance.
- Registry holds ART's v2 elements as PROPOSED; the approved 96×64 layout has no per-prop registry entries (it is a placeholder map).
- Optional follow-ups: registry diff check in CI (needs ENG), a `--fix-hints` mode, width checks for main paths.
