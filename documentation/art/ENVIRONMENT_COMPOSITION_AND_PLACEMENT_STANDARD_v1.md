# Environment Composition and Prop Placement Standard v1 (ART, 2026-12-22, H-ART-0158, D-ART-091)

**Status:** DIRECTOR-DIRECTED rules (from the director's E1 feedback) with PROPOSED numeric values. Applies to **every** Hiraya Wildlands region, habitat and town. Not "attractive props scattered by hand": every object is placed by a template and checked by a validator.
**Ownership:** ART owns this standard, the prop specs and the placement tooling (`documentation/art/placement/`). **DES owns real maps, collision, walkability and footprints** and confirms or overrides the footprints and zones below. **ENG owns** sorting, collision and placement-data implementation in Godot. Nothing here changes a DES or ENG file.
**Files:** `documentation/art/placement/placement_lib.py` (spec table, 9 templates, validator, navigation check), `prop_specs_v1.json` (machine-readable specs), example run `documentation/art/source/e1_ground_road/place_e1.py` and `placement_review.py`.

## 1. Scale: the Tamer is the reference
Tamer visible height **H = 1.9 tiles (120 logical px)**. Every prop is sized in H or tiles, never by eye. Current table (PROPOSED; the bench, planter, shrub and board were reduced from the earlier table because the bench measured 2.4 tiles wide, larger than a Tamer-sized object should be):
| Prop | Class | Visual size | Footprint (w x d tiles) | Min gap | Apron (clear, in front) | Allowed ground |
|---|---|---|---|---|---|---|
| lamp | blocking | 1.6 H tall (3.0 tiles) | 0.4 x 0.3 | 1.0 | none | grass, plaza |
| bench | blocking | 0.85 H wide (1.6 tiles) | 1.4 x 0.5 | 0.4 | 1.6 x 0.7 | grass, plaza |
| planter | blocking | 0.7 H wide (1.3 tiles) | 1.1 x 0.5 | 0.3 | none | grass, plaza |
| shrub | blocking | 0.9 tile wide | 0.8 x 0.5 | 0.3 | none | grass |
| notice board | interactive | 1.0 H tall (1.9 tiles) | 0.8 x 0.4 | 0.8 | 1.4 x 0.9 | grass, earth, plaza |
| direction sign | interactive | 1.1 H tall (2.1 tiles) | 0.4 x 0.3 | 0.8 | 1.2 x 0.9 | grass, earth |
| tree | landmark | 2.6 H tall (4.9 tiles, crown 4.6 wide) | 0.9 x 0.5 (trunk) | 1.5 | none | grass, forest |
Classes: **decorative** (no collision, flat or tiny: decals, flowers, pebbles), **blocking** (footprint collides), **interactive** (blocking plus a clear apron the player must be able to reach), **landmark** (defines the space: medallion, trees, monuments, buildings). Medallion, decals and flat inlays do not collide.
**Anchor (ground contact) and sorting origin:** every prop's anchor is the bottom centre of its footprint, **measured from the sprite's lowest opaque rows**, not the bitmap centre (the lamp pole sits 0.21 of its width left of centre; the sign post 0.10). **Sorting origin = anchor; draw order by anchor y ascending, ties by x.** The Tamer's origin is its feet centre. The footprint box stands at the anchor and extends north (up the screen).
**Orientation:** every prop faces the camera (front-facing rule). Seating faces the space it overlooks; signs and boards stand on the **near (south, camera) side** of the junction or path so they read from the player's approach.

## 2. Placement rules per object (director rules, made checkable)
- **Benches:** only along plaza edges, viewpoints, rest areas or designated seating; never on a route, entrance, on a landmark or its clear zone, nor in front of a door. Pairs with a shrub between. Apron kept clear.
- **Bushes and planters:** frame spaces, soften building edges, decorate corners, define boundaries. **At most one vegetation neighbour within 2 tiles** (no clusters). Never hide an important object (rule R3, R6).
- **Signboards:** only at entrances, intersections, habitat transitions or points of interest; on the near side; clear apron; never in the middle of a route.
- **Trees:** frame the space and define a habitat; **trunk footprint only blocks**; the crown never hides a route, entrance, NPC, building or interactive object. Tall crowns hide what is north of the trunk, so trees stand on the far side of E-W paths and 3.2 tiles off N-S paths.
- **Decorative props** must support the composition (frame, soften, mark, define); a prop with no purpose tag is rejected.
- **Lamps:** frame corners of plazas and intersections; never on a route.
- **Habitat dressing (flowers, tufts, leaves, stones):** procedural decals are allowed, but only outside the exclusion mask (footprints + aprons + 0.3 tile, the focal clear zone, routes, entrances), with min spacing and variant spacing (same variant never within 6 tiles).

## 3. Composition rules (decide these BEFORE placing anything)
1. **Primary focal point** (one per space; e.g. plaza medallion) with a **clear zone** (radius = landmark radius + 0.4 tile) in which no prop footprint or visual may stand.
2. **Main walking routes and secondary paths** as rectangles; footprints never enter; visual occlusion of a route is at most 0.6 tile wide.
3. **Entrances and interaction spaces** (door aprons, plaza openings, board and bench aprons) clear and reachable.
4. **Hierarchy:** landmark > building > interactive prop > blocking furniture > vegetation > ground decals. A lower tier never visually covers a higher tier.
5. **Grouping:** props come in deliberate groups (a rest area is two benches plus a shrub; a door is two planters plus a lamp), separated by clear ground. No more than 14 props in one 17 x 9 view as a starting limit.
6. **Frame, do not fill:** decoration sits on the edges of the playable space.

## 4. Reusable templates (`placement_lib.TEMPLATES`)
| Template | Arrangement | Use |
|---|---|---|
| `plaza_frame` | planters on the two far corners (opposite the entrance); focal point and entrance clear | town plazas |
| `intersection_frame` | lamps on the outer corners, direction sign on the near (south) corner; skip a corner where an entrance or path joins | roads and intersections |
| `rest_area` | two benches with a shrub between on the strip beside a plaza or road edge | rest areas, viewpoints |
| `building_entrance` | planters flank the door, one lamp, shrubs hug the foundation; door apron clear | building entrances |
| `habitat_entrance` | notice board beside the path mouth, framing tree further back | habitat entrances |
| `forest_path` | trees on the far side (E-W) or 3.2 tiles off (N-S), shrubs on the near side, nothing on the path | forest paths |
| `point_of_interest` | one board or monument with a clear apron | points of interest |
| `edge_frame`, `edge_soften` | corner tree; shrub that softens a hard edge | region corners, road edges |
All seven main templates are validated automatically on synthetic layouts (`e1_v2_placement_template_gallery.png`, all PASS).

## 5. Validation gates (an environment is not accepted until these pass)
Automated by `placement_lib.validate` and `nav_check` (R1 to R9): footprints off routes and entrances; landmark clear zones free; no prop visually covers a landmark; props stand on allowed ground; minimum spacing; no visual competition and aprons clear; route occlusion at most 0.6 tile; no vegetation clusters; object count; **navigation** (breadth-first search on a 0.25-tile grid between required waypoints) after footprints are applied. Image checks: gameplay-scale review (17 x 9), greyscale hierarchy, scale lineup beside the Tamer, sorting test (Tamer in front of and behind props).
**Needs other departments and is NOT proven by ART tools:** real collision shapes (DES), real sorting in Godot with the walking Tamer (ENG), a Godot render, and device performance. The final acceptance is the director's.

## 6. How to add a region
1. DES supplies the layout (routes, entrances, plaza, habitat edges). 2. ART lists the focal point(s), routes, entrances and clear zones as the validator context. 3. Instantiate templates, never single props. 4. Run `validate` and `nav_check`; fix until clean. 5. Scatter decals with the exclusion mask. 6. Gameplay-scale review, sorting test, then ENG integration and a Godot review.

## 7. Open items
DES to confirm footprints, aprons and zones (R-ART-054). ENG to confirm anchor/sorting-origin data format, collision shapes and a placement-data layer (R-ART-055). Building footprints and door aprons await DES. New prop classes (stalls, fences, bridges, stairs, monuments) need a spec row before use. Footprint values are PROPOSED and unverified in Godot.
