# Hub composition: reference analysis and first preview on the real DES hub (ART, 2026-12-22, H-ART-0159, D-ART-092)

**Credits: 0 spent, nothing generated.** Reference used for layout and composition only; no style, building, icon or motif is copied. **This is NOT the requested Godot scene.** It is an offline PNG preview on the real DES tilemap, plus a gap analysis. Status: composited and rule-validated only; not imported, not integrated, not visually validated, not device-verified.

## 1. What the real VS-1 hub contains (DES `region_ph_01_tilemap_v1`, PROPOSED by DES, read only)
Hub rectangle x 40-55, y 46-58 (16 x 13 tiles). Open neutral ground around the spawn (48,51) and Tamer Center entrance (46,50). **One building only:** the Tamer Center, footprint 4 x 3 tiles (44-47, 47-49). Three-tile roads: N spine (x 47-49), west road (to the Scout), east road to the footbridge (river band x 66-72, bridge 7 x 3). Forest tree clusters (T) on the west side. Cave Gate far north (y 24), river and Eel Pool east. No shops, houses, stairs, fences or terraces exist in the DES map.

## 2. Reference elements against VS-1 scope
| Reference element | In the VS-1 map? | ART action now |
|---|---|---|
| Central Tamer Center | yes (footprint fixed) | placeholder envelope only; approved painted art (Stage A G7 variant) not yet integrated here |
| Plaza with medallion landmark | plaza surface is decoration; no DES plaza | proposed 12 x 6 paved plaza south of the Tamer Center, medallion focal point (PROPOSED, DES to accept) |
| Lamps, planters, benches, signs | props allowed under the standard | placed by templates, validator clean |
| Connected paths | roads exist | existing 3-tile roads reused |
| River, bridge, waterfront | river and bridge exist at x 60-86, outside this window | not in this preview window |
| Cave entrance, exploration paths | Cave Gate at y 24, north | outside the hub window |
| Surrounding shops/houses/services, stairs, terraces, fences, NPC activity | **no, not in the DES map** | **not added.** Future composition ideas; needs a DES decision (new buildings, footprints, NPCs) |
| Waterfalls, cliffs, fishing pier | not in map | future idea only |

## 3. Preview and validation (all measured by `placement_lib`, 0 failures)
`documentation/art/overworld/hub_composition_preview/`: `hub_gameplay_view_17x9_1920x1080.png`, greyscale, `hub_overview_20x16_tiles.png`, `hub_preview_validation.json`. Props: 2 corner planters (front of the Tamer Center), 2 plaza-end lamps, 2 benches (rest area on the east grass), 1 direction sign (west road mouth), tree props on DES T clusters. Rules R1-R9 pass; navigation 8 of 8 pairs reachable with the DES footprints blocked. The validator was extended (new `building_front` template; DES tree clusters exempt from pair-spacing checks as a continuous canopy).

## 4. Honest assessment
The hub is **sparse, not rich**: one building and open ground cannot reproduce the reference's density. Richness needs more buildings/POIs than the approved map holds. Placeholders: Tamer Center box, water tiles, NPC slot markers. Props are earlier graded sprites, not final modular assets; modular buildings do not exist yet. No collision shapes, sorting or navigation have been run in Godot.

**Director update (D-ART-093): the hub is completed within current scope; no expansion request goes to DES; R-ART-056 is a narrow review only.**

## 5. Not done / blockers
1. Godot scene (ENG owns integration; needs the placement data layer, R-ART-057). 2. Approved Tamer Center art in the hub. 3. Shops, houses, services (need a DES decision on buildings, footprints, entrances, NPCs: R-ART-056). 4. Building assets (each would need credits; none authorised; E2/E3 not authorised). 5. NPC placement (DES). 6. Water, bridge, cave and waterfall art.
