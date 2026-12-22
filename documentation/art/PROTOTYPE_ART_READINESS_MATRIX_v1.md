# Art readiness matrix for the playable prototype (H-ART-0110, PROPOSED)

Director direction 2026-12-22: a connected prototype with (1) pick 1 of 4 starter Beasts, (2) roam the first area, (3) wild habitat encounters and battles, (4) NPC Tamer battles. Sources reviewed: approved Beast files and manifest, Batch 1 candidates and manifest, ENG `vs1_playable_roadmap.md` and H-ENG-0069/0070, DES `vs1_region.md`, `vs1_art_counts.md`, `vs1_roster.md`, `vs1_first_session.md`, `data/` (habitats, NPCs, POIs, SKUs). **No credits spent or requested; no approved asset touched; no redesign, VFX or unrelated production.** Status words are kept apart: approved / produced (candidate or stand-in) / imported / integrated / visually reviewed / device-verified.

> **RESOLVED (director, H-ART-0111): keep three starters. The fourth-starter analysis below is moot and kept as a record.**

## 0. Finding that needs a decision first: the data has THREE starters, the direction says FOUR
DES roster, first-session flow, SKU comment and ENG's pick screen all say **pick 1 of 3** (Sprigdeer, Mudhorn, Hoodfang; D-23 / Q-B1, all forest Common). I found no decision for a fourth starter. ART will not invent one. The three are the approved Beasts 01, 02, 03 and need no new art. If a fourth is wanted, DES must name it (and re-run the starter parity, `starter_parity.md`). Art facts for that choice (64 px silhouette overlap with the trio, concept set; no thresholds adopted):
| 4th candidate | Element, rarity, habitat | Max overlap with the three | Note |
|---|---|---|---|
| Sailback 04 | Aqua, Common, river | 0.479 (Mudhorn) | Common like the trio; new element; red-green-brown vs teal reads distinct |
| Sparkeel 05 | Volt, Rare, river | 0.429 (Mudhorn) | Most different silhouette (long eel), Rare |
| Scalewall 06 | Mecha, Rare, cave | 0.524 (Mudhorn) | worst pair with Mudhorn (B-3 pair) |
| Glimmerbat 07 | Arcane, Epic, cave | 0.413 (Sprigdeer) | flyer, Class L; Epic as starter is a DES economy call |
| Stinkbloom 08 | Flora, Rare, forest | 0.517 (Hoodfang) | same element as Sprigdeer |
ART view only for art: Sailback or Sparkeel keep four visually distinct options; the element chip (UI) carries element, not body hue. Gameplay choice is DES's.

## 1. Readiness matrix by capability
Legend: **A** approved asset in repo · **C** Batch 1 candidate (separate) · **S** stand-in/placeholder · **M** missing. "ENG now" = can be integrated without new ART work.
### 1. Starter selection
| Asset | State | ENG now | Priority | Depends on |
|---|---|---|---|---|
| Portraits 01, 02, 03 (512x512) | A (approved), `.import` committed | **yes** | P1 | ENG pick screen (exists, uses placeholders), real display names (R-ENG-018 item 3, DES) |
| Cards 01, 02, 03 (512x720) | A | yes (optional on the pick screen) | P1 | DES wireframe: role text, 3 card names, element hints are data/UI, not art |
| Element chips (Flora, Terra, Venom) and role icons | M (UI kit not produced) | ENG placeholder glyphs | P2 | DES element colours (D-DES-046), UI kit step |
| A fourth starter | undecided | n/a | P1 once named | DES (section 0) |
| Starter "selection" frame / banner art | M | placeholder | P3 | none; cosmetic |
### 2. First playable area (region, three habitats)
| Asset | State | ENG now | Priority | Depends on |
|---|---|---|---|---|
| Terrain tiles, paths, props per habitat | S only (`_pipeline/placeholder_kit/world/hab_*`); no final art | placeholder | P1 (largest visible gap) | ENG ground method and budget; DES tile layout N3 |
| Forest battle backdrop | **S Tier 0** (1920x1080 RGBA stand-in, `env_tier0/`); loader path not yet filled | yes (ENG places it) | done as stand-in | ENG path |
| River and cave battle backdrops | M (river concept B exists at 1280x720; no cave concept) | flat colour/forest stand-in | P2 | ART may make river Tier 0 from concept B at 0 credits on request; cave needs generation |
| Hub: Tamer Center exterior | M | placeholder | P1 (spawn and healer) | DES (exterior only, confirmed) |
| Cave Gate (closed/open), footbridge, two POIs (Eel Pool, Glimmer Hollow) | M | markers/placeholders | P1 for gate (blocks progression), P2 others | DES positions; ENG marker convention |
| Navigation cues: path vs ground contrast, region landmarks per habitat, habitat transitions | M | none | P1 | DES layout; ENG tile method |
| Player Tamer (2 bodies, 3 hair, 2 outfits, recolour) and walk/idle | S (`placeholder_kit/tamer`) | placeholder | P1 for the feel | ENG recolour shader owner; DES counts (`vs1_art_counts.md`) |
### 3. Habitat encounters and battles
| Asset | State | ENG now | Priority | Depends on |
|---|---|---|---|---|
| Eight Beast battlers | A, **integrated in the battle scene on desktop render (ENG, H-ENG-0069)**; not device-verified | done | P1 | R-ENG-015 layout (DES/ENG/director) |
| Eight portraits + cards | A, `.import` committed | yes | P1 | Collection/Details screens exist (ENG) |
| Batch 1 candidates (8x3) | C, imported to `_candidates` for review only | review tool only | P3 (not substituted) | director approval to replace anything |
| Stinkbloom masks | A (for approved file) | yes | n/a | candidate cannot reuse them |
| Battle HUD art, element/status icons, card kit | M (ENG text/placeholder) | placeholder | P2 | UiScale, DES-1..6/ENG-1..5 |
| VFX | existing set for Sprigdeer and Mudhorn only; others neutral | yes | frozen by director | none |
### 4. NPC Tamer battles
Data: four NPCs (`npc_ph_01..04`: Trail Scout forest, River Angler bridge, Cave Prospector cave road, Gate Warden = regional challenger).
| Asset | State | ENG now | Priority | Depends on |
|---|---|---|---|---|
| NPC overworld sprites (4; reuse Tamer body layers with own outfit and hair, facing and idle) | S (placeholder kit) | placeholder | P1 | **DES character briefs** (appearance, role cues, names are `PH_`); ENG layer/shader |
| Warden dialogue portrait (DES: challenger only) | M | placeholder | P2 | DES brief; DES may extend to all four |
| Trigger cues: sight cone indicator, "!" and battle-start cue | M | ENG placeholder | P2 | ENG/DES |
| NPC battle presentation: opponent Tamer in battle? | not specified | none | TBD | DES: existing battle shows Beasts only; no Tamer art in battle is assumed |
ART makes no character-specific asset before DES confirms briefs (director rule).

## 2. What ENG can integrate immediately (no new ART work)
1. The eight approved Beasts (already shown in the battle scene) with portraits and cards for starter pick (01-03), Collection and Details (all eight). Manifest: `eng_handoff/APPROVED_BEAST_MANIFEST.md`.
2. The Tier 0 forest backdrop stand-in (path is ENG's to set; `env_tier0/README_TIER0_BACKDROP.md`), usable for all habitats until river and cave backdrops exist.
3. Candidate anchors for the review tool (`ENG_INTEGRATION_PACKAGE_BEASTS_v1.md`, method note).
4. Existing VFX textures, brand and fonts.

## 3. Battlefield readability and R-ENG-015 (ART review)
Row scale (ENG) 0.8 / 0.64 / 0.52 of the class height gives these Beast heights on the 1080 stage, and the nominal Redmi 14C size (153.7 game px per cm, unmeasured):
| Class | Front | Mid | Back |
|---|---|---|---|
| S 360 (Sprigdeer, Sailback) | 288 px, 1.87 cm | 230, 1.50 | 187, 1.22 |
| M 420 (Mudhorn, Hoodfang, Sparkeel, Scalewall) | 336, 2.19 | 269, 1.75 | 218, 1.42 |
| L 480 (Glimmerbat, Stinkbloom) | 384, 2.50 | 307, 2.00 | 250, 1.62 |
- All eight silhouettes stay distinct down to 32 px; faces and fine detail do not (Scalewall pilot: eye glow 37 / 26 / 17 px at 284 / 231 / 184). At the Back row the first read is silhouette and colour, so the B-3 pairs (Mudhorn/Scalewall 0.52, Sailback/Scalewall 0.56) matter most there. Unmeasured on the phone; recognisability of the Back row is the main art risk, and any further scale cut (DES v2: 20 to 30 %) lowers it.
- R-ENG-015: ENG applied Option 1 and ART anchors (HUD overlap down to 423 / 3,268 pixels), but Beast-to-Beast overlap remains, while DES D-DES-052 requires none. That conflict is for the director (see H-ART-0109). ART answers to DES v2 are in R-ART-033.
- ART fix list from integration so far: none reported.

## 4. Tier 0 backdrop and the prototype
It gives every battle a real forest scene now. Limits: soft (1.5x), forest only, composition not tuned to the three rows; river and cave battles would show a forest. Cheap 0-credit extension, **not started**: a river Tier 0 from concept B (also 1280x720); no cave source exists, so cave needs a generated image or stays on the forest stand-in or a flat dark colour. Final backdrops are part of environment production (not authorised).

## 5. Missing assets, priority order, and rough credits (PROPOSED; only measured rate is 1 credit per generated image)
Prototype-minimum scope (functional first, no cosmetic extras):
| Order | Package | Images (first attempt) | Credits (min / expected / max, PROPOSED) |
|---|---|---:|---|
| 1 | Forest navigable kit: ground, path, 2 trees, rock, bush, log (= the proof set) | 7 | 7 / 9 / 11 |
| 2 | Hub: Tamer Center exterior (2 attempts), Cave Gate closed + open, 2 hub props | 6 | 6 / 8 / 10 |
| 3 | River kit: water, bank strip, reeds, bank rock, footbridge; Eel Pool | 6 | 6 / 8 / 10 |
| 4 | Cave kit: floor, wall edge, stalagmites, crystals; Glimmer Hollow | 5 | 5 / 7 / 9 |
| 5 | Battle backdrops: river and cave finals (forest later) | 2 to 4 | 2 / 4 / 6 |
| 6 | Player Tamer layers (2 bodies, 3 hair, 2 outfits, 4 directions, walk/idle; recolour in shader) | per earlier plan | 30 / 39 / 48 |
| 7 | 4 NPC outfits/hair + Warden portrait (after DES briefs) | per earlier plan | 30 / 39 / 48 |
| 8 | UI kit, icons, ability cards (Option A, composed) | | 0 / 3 / 6 |
| | **Total prototype-minimum** | | **about 86 / 117 / 148** |
Against 153 left this fits even at the maximum (5 spare), unlike the full VS-1 plan (expected 188). Packages 6 and 7 are the least certain (earlier ranges, never measured); package 1 is the proof that measures the real rate. **Nothing is authorised; the director holds the forest proof and the credit use (the 185 authorisation named Beasts).**

## 6. Technical integration requirements and dependencies
- ENG: ground method (tiling polygon vs TileMap), tile size, y-sort and collision hint, prop pivot rule, texture memory budget on the Redmi 14C, UiScale, tamer layer and recolour shader, backdrop path and loader constant, candidate anchors (done).
- DES: tile layout (N3), landmark positions, NPC briefs and names, Tamer Center and Cave Gate presentation, the starter count, element/role text for the pick screen, real display names.
- Director: credit use, the 4-starter question, R-ENG-015 direction, B-3 remains a separate open gate.
- Formats: PNG 8-bit RGBA straight alpha, lossless, mipmaps on for painted art, 4 px (props) or 8 px (battlers) transparent padding, `<owner>__<kind>.png` names, a `_licenses.md` row per asset, `npm run validate:assets` clean.

## 7. Proposed production sequence (follows ENG's roadmap M2 to M7)
| ENG milestone | ART work that supports it | Credits | Gate |
|---|---|---|---|
| M2 first full loop (taming, party, result) | none new; approved portraits/cards for pick, Collection, Details | 0 | DES starter decisions |
| M3 Tamer Center | exterior sprite (package 2) | yes, small | director credit approval |
| M4 R-ENG-015 layout | anchors and scale review (done); Back-row recognisability check on a device | 0 | director decision, device |
| M5 world presentation | packages 1, 2, 3, 4 in that order (forest, hub, river, cave) | yes | proof set approval, DES layout |
| M5b people | packages 6, 7 | yes | DES briefs, shader owner |
| M6 devices | measure texture memory and Back-row legibility with the real tiles and Beasts | 0 | phone |
| M7 content gate | packages 5, 8 and fixes from ENG findings | small | integration results |
Delivery is batch by batch with preview sheet, manifest, checklist and known limits, as in Batch 1.

## 8. Not done
No new asset produced this step, no credits, no imports, no device check, no NPC or Tamer design (waiting for DES briefs), no fourth starter chosen, B-3 open, handoff drafts uncommitted.
