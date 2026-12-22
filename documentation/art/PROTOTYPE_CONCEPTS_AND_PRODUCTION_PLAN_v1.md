# NPC and first-region concept sketches, asset list, production sequence and credit estimate (H-ART-0114, PROPOSED)

Director approval (2026-12-22, D-DES-058, ART D-ART-066): NPC briefs (4 + one Warden portrait), region-art clarifications, 3-tile roads, 7x3 footbridge, Tamer Center footprint 256x192 px with painted size up to 512x384 for concept exploration. ART may make concept sketches and must submit asset list, concepts, production sequence and credit estimate. **No credits spent (153 left), nothing generated, nothing placed in `client/`, no production commissioned.** Everything below is PROPOSED until the director approves a plan and budget.

## 1. What the "concept sketches" are (honest scope)
At zero credits ART can only draw flat-colour **construction sketches with code** (`documentation/art/concepts/prototype_phase3/`). They test the DES briefs (silhouette hooks, palette direction, layer budget, sizes) and the layout; they are **not painted concept art** and show no final style. Painted concepts need generation credits; a quote is in section 6 (option P) and is not requested.
| Sketch | File (under `concepts/prototype_phase3/`) |
|---|---|
| Four NPC figures at 4x of the 112 px Tamer, with hook and palette notes | `npc/npc_tamer_sketches_v1.png` |
| Silhouette / colour / palette-block test at 112, 84 and 168 px, with metrics | `npc/npc_silhouette_test_v1.png`, `.json` |
| Region overview, 96x64 tiles, DES zones, 3-tile roads, river and lake, cave halls, illustrative obstacles | `world/region_concept_layout_v1.png` + four habitat/hub crops `habitat_concept_*_v1.png` |
| DES-rule satisfiability checks | `world/region_concept_checks_v1.json` |
| Tamer Center envelope options against the hub and north road | `world/tamer_center_envelope_study_v1.png`, `tamer_center_envelope_options_v1.json` |
| Landmark thumbnails with proposed sizes (Tamer Center, Cave Gate closed/open, footbridge, Eel Pool, Glimmer Hollow, tile families) | `world/landmark_concept_thumbnails_v1.png` |
Obstacle clusters on the region sheets are ART's illustrative placement, seeded, inside DES's rules; the authoritative layout and collision remain DES-owned and ENG-derived.

## 2. NPC findings (answers to DES brief section 6)
**(1) Mapping to the layer set.** Only `body_ph_a` exists in the placeholder kit (56x112 frame); body B, hair 2-3 and outfit layers do not exist yet, so the mapping is by intent. ART's convention (PROPOSED, to be fixed when the player layers are made): body A lean, body B broad; hair 1 short, 2 medium, 3 long; outfit 1 light/short-sleeve, outfit 2 heavy/long.
| NPC | Body | Hair (colour) | Outfit | Skin (of 6) | Things the brief adds beyond the layers |
|---|---|---|---|---|---|
| Scout | A | 1 short (dark) | 1 | mid-warm | neckerchief, satchel + strap, map tube |
| Angler | B | 3 long, tied back (grey) | 2 | deep | wide-brim hat, diagonal rod, folded net |
| Prospector | B (sturdy; stooped pose) | 2 medium under cap (grey/white-streaked) | 2 | light-medium | close cap, pack hump, tool handle, hooded lamp |
| Warden | B or A, taller | 1 or 2 neat/tied (dark) | 1 plus coat and mantle | medium-deep | long coat, shoulder mantle, key-headed staff |
**(4) Lines that do not fit the layer budget (flagged, not dropped).** The budget is "at most one unique accessory or outfit variant" per NPC. As written the briefs need **2 / 3 / 4 / 2** unique elements (Scout: neckerchief variant + satchel/tube; Angler: hat + rod + net; Prospector: cap + pack + tool + lamp; Warden: coat/mantle variant + staff). The director's "no additional character layers" means this needs a ruling: **N-A** approve the extra unique layers per NPC, or **N-B** paint each NPC as one flattened sprite (no layers, so the count is moot; NPCs are never customised). ART prefers N-B for cost and consistency, **unproven**: run a one-NPC pilot (the Warden, section 6) before committing.
Also: the sprite frame. Measured on the sketches at 1 px per unit: Scout 42x112, Angler 86x118 (hat and rod), Prospector 67x104 (pack and tool), Warden 57x122 (staff). The 56x112 player frame cannot hold the Angler or Prospector; propose an **NPC frame of 96x128** (ENG to confirm; the collision footprint stays one tile). The Warden at 122 px is 9 % taller than the 112 px Tamer; the brief says height comes from the character, so ART draws him at 122 (not scaled), staff inside the frame.
**(3) Silhouette test (distinction rule, section 0 of the brief).** Whole-figure overlap is high (0.59 to 0.66) because all four are the same human body, so it is not comparable with Beast pairs. The hooks are what differ: hook-region overlap outside the shared body column is 0.19 to 0.40 (Scout vs Warden lowest 0.19, Angler vs Prospector highest 0.40). Silhouette-only at 112, 84 and 168 px: the four stay distinguishable by eye on the sheet (wide hat and diagonal rod, pack hump and tool, tall vertical staff and coat, narrow lean figure). Palette-only: mean-colour distances (Lab, delta-E76) range from 17.9 (Scout vs Prospector, the weakest) to 32.0; the Scout/Prospector pair is the one to watch (greens vs browns/amber). No threshold exists in any DES document; none is adopted. **Weakest element: the Scout's hook** (hook area 378 px vs 845 to 1,303): neckerchief and map tube are a few px at 112 px.
**Size caveat (unmeasured, nominal 153.7 game px per cm, canvas 2460x1080):** a 112 px Tamer is about **0.73 cm** tall on the Redmi 14C; the map tube is about 4 px wide (0.03 cm) and will not read. At 168 px (camera 1.5x, a DES/ENG decision, not changed here) it is about 1.09 cm. Hooks that survive 0.73 cm: hat and rod, pack hump, vertical staff, coat length, palette. Face and small props do not. Recommended for ENG: evaluate camera zoom when the real tiles exist; ART proposes the Tamer minimum height 112 px with the above hooks and asks for a device read before any claim.
**Cultural integrity (DESIGN.md section 4):** the sketches follow the brief: no emblem on the staff, key, gate or coat, no real-group garment, hair/skin varied across roles; to be re-checked on painted concepts.

## 3. Region findings (checked on the concept layout; all values DES's unless marked)
Satisfiable by an illustrative layout: forest walkable 73.8 % (rule >= 70 %), river and lake 61.2 % (rule >= 60 %, tight), all walkable forest tiles connected to the west road, west road unblocked, west bank / bridge / east bank / Eel Pool one component, cave gate to Glimmer Hollow connected. Cave floor 60.4 % of the cave rectangle.
Gaps and conflicts found (**flagged for DES/director, not resolved**):
1. **The bridge is not the only crossing as specified.** The river rectangle ends at y 59 and the rows y 60-62 east of x 60 are open ground; a player can walk round the river's south end. Rules say "the only crossing". ART's concept assumes the river continues off the south edge (water to y 62), which makes the bridge the only crossing (tested: with the bridge removed the east bank is unreachable). This is an ART assumption needing DES's confirmation.
2. **Tamer Center envelope 512x384 vs the north road.** Painted bottom-aligned on the footprint, the 384 px height puts a 3-row band (y 44-46) above the footprint, exactly on the start of the north road (lanes x 47-49). Options (computed, `tamer_center_envelope_options_v1.json`): the envelope must cover the 4-tile footprint, so with left/right extensions L+R = 4 tiles: L=0/1/2 cover **all three** road lanes under the roof band, L=3 two lanes, L=4 one lane (the player would walk behind the roof). DES's own check ("at least 3 free plaza tiles on each side") holds only for L <= 1 (left free 4 or 3). So **no 512x384 placement is clear of the road start**. Options for DES/director: (a) taper the roof band so the part above the footprint stays west of x 47 (art solution, no layout change); (b) reduce the painted height (a 320 px envelope still covers rows 45-46); (c) move the north road start two tiles east (layout change, separate approval). ART recommends (a) if the roof silhouette can be designed that way; the painted width stays at most 512 and ART does not request the larger 700-900 px width.
3. **River rectangle bank figures are approximate.** DES gives east bank x 73-87 and west bank x 60-65 but the river bends +-2 tiles around its centre line (river 7 wide); at the north end water reaches x 73 and at the south end the west bank is only 3 tiles (x 60-62). The concept uses DES's centre line and bump of about 1.5 tiles; DES to confirm that is the intended band.
4. The river walkable share (61.2 %) leaves little room for obstacles on the banks; a lake larger than 10x8 or more bank boulders would break the 60 % rule.
5. `OPEN-2` (bridge wild-check and Scout priority) is ENG's, `OPEN-3`/`OPEN-4` are outside ART; none changes an art asset.

## 4. Existing assets ENG can use now (unchanged from H-ART-0110)
Eight approved Beast battlers, portraits and cards (three starters need nothing more); Tier 0 forest backdrop stand-in; candidate anchors. Everything else below is missing.

## 5. Proposed asset list for the prototype (production, NOT authorised). Sizes are PROPOSED
Image counts are first attempts; the credit estimate applies the same retry factors as the earlier forest-proof quote (about 1.14 / 1.43 / 1.86 for min / expected / max); the only measured rate is 1 credit per generated image.
| Pack | Assets | First-attempt images |
|---|---|---:|
| W1 Forest kit | ground 512 tile, 3-tile road tile, 2 trees, bush, rock, fallen log | 7 |
| W2 Hub | plaza tile, Tamer Center (<= 512x384), 2 hub props | 4 |
| W3 Cave Gate | closed 384 wide, open | 2 |
| W4 River | water tile, bank/shallows tile, reeds, bank rock, footbridge 448x192, Eel Pool | 6 |
| W5 Cave | floor tile, wall edge, stalagmites, crystals, Glimmer Hollow | 5 |
| W6 Battle backdrops | river, cave (forest stays the Tier 0 stand-in) | 2 |
| N1 NPCs (option N-B flattened) | 4 NPCs x 3 directions, Warden portrait 512x512 | 13 |
| N1 NPCs (option N-A layered) | outfit + hair x 3 directions x 4, plus unique layers | about 30-48 credits |
| T1 Player Tamer layers | 2 bodies, 3 hair, 2 outfits x 3 directions (recolour in shader) plus rig fills | credits per the earlier plan |
| U1 UI kit | composed, no generation | 0 |
Names: `hab_forest__<family>_<name>_<variant>.png`, `npc_ph_0N__sprite_<dir>.png`, `npc_ph_04__portrait.png`; all PNG 8-bit RGBA, with licence rows, `validate:assets` clean.

## 6. Credit estimate (PROPOSED; min / expected / max; 153 left)
| Pack | Credits |
|---|---|
| W1 forest kit | 8 / 10 / 13 |
| W2 hub | 5 / 6 / 7 |
| W3 Cave Gate | 2 / 3 / 4 |
| W4 river | 7 / 9 / 11 |
| W5 cave | 6 / 7 / 9 |
| W6 backdrops | 2 / 3 / 4 |
| N1 NPCs, N-B | 15 / 19 / 24 (a one-NPC pilot, the Warden: 3 directions + portrait = 5 / 6 / 8) |
| N1 NPCs, N-A | 30 / 39 / 48 |
| T1 player layers (least certain, earlier range) | 30 / 39 / 48 |
| U1 | 0 / 3 / 6 |
| **Total with N-B** | **75 / 99 / 126** |
| **Total with N-A** | **90 / 119 / 150** |
Both fit within 153 even at the maximum (N-A leaves 3, N-B leaves 27). Packs W1-W6 alone (26 first-attempt images) cost 30 / 38 / 48. **Option P, painted concepts first** (not requested): one painted concept per NPC (4) plus Tamer Center, gate, bridge (3) = 7 images, about 8 / 10 / 13 credits; it would show real style before the production spend.

> **Correction (H-ART-0116):** the layered NPC figure above (30 / 39 / 48) matches only option A1 at three facings and omits the portrait; separate prop layers (A2) cost about 63 / 79 / 103. See `NPC_SPRITE_APPROACH_COMPARISON_v1.md`; no approach is chosen.

## 7. Proposed production sequence (follows ENG M2-M7; every step needs approval and a batch report)
| Step | Content | Credits (expected) | ENG milestone | Needs |
|---|---|---:|---|---|
| 0 now | this plan reviewed; DES answers section 3 gaps 1-3; director rules N-A/N-B | 0 | M2 first loop (no art) | decisions |
| 1 | Warden pilot (N-B) or W1 forest proof | 6 or 10 | M5 | director approves budget; ENG ground method |
| 2 | W2 hub + W3 gate (Tamer Center first) | 9 | M3 Tamer Center, M5 | gap 2 ruling |
| 3 | W4 river + W6 river backdrop | 11 | M5 | gap 1 and 3 |
| 4 | W5 cave + cave backdrop | 8 | M5 | none |
| 5 | rest of N1 | 13 | M5 | pilot result |
| 6 | T1 player layers | 39 | M5b | shader owner |
| 7 | fixes from ENG integration | reserve | M6, M7 | device |
Delivery as Batch 1: preview sheet, manifest with hashes, checklist, known limits. Status ladder stays: concept-selected / produced / imported / integrated / reviewed / device-verified.

## 8. Not done
No painted concepts, no generation, no assets in `client/`, no player Tamer layers, no device evidence. Open for others: DES (section 3 items 1-4, N-A/N-B ruling support), ENG (frame size, ground method, camera zoom, OPEN-2/4), director (budget and plan approval). B-3 stays open; handoff drafts uncommitted.
