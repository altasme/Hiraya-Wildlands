# V1 Concept Validation: report (stage complete, generation stopped)

| Field | Value |
|---|---|
| Owner | ART |
| Date | 2026-12-22 (H-ART-0139) |
| Authorisation | Director: V1 only, 8 concept images, expected 12 credits, hard cap 15. |
| Status | **Concept studies only. Not production assets, not integrated, not approved.** Nothing selected until the director selects. Generation **stopped**; V2 and every other stage await explicit approval. |

## 1. Images (8 accepted; folder `documentation/art/concepts/v1_premium/`)
| # | File | Subject |
|---|---|---|
| 1 | `v1_01_tamer_center_A_beacon_tower.jpg` | Tamer Center silhouette A, "beacon tower" |
| 2 | `v1_02_tamer_center_B_living_canopy.jpg` | silhouette B, "living canopy" |
| 3 | `v1_03_tamer_center_C_terraced_crescent.jpg` | silhouette C, "terraced crescent" |
| 4 | `v1_04_habitat_hub.jpg` | hub key painting (second attempt) |
| 5 | `v1_05_habitat_forest.jpg` | forest key painting |
| 6 | `v1_06_habitat_river.jpg` | river / lake key painting |
| 7 | `v1_07_habitat_cave.jpg` | cave key painting |
| 8 | `v1_08_landmark_gate_and_footbridge.jpg` | Cave Gate and footbridge landmark language |
Also: `v1_contact_sheet.jpg` (all 8), `v1_beast_consistency_check.jpg`, `rejected/v1_rejected_hub_first_attempt.jpg`, `gen_v1.py` (exact prompts), `ledger.json` (job ids and debits). No credential was printed or stored.

## 2. Credits
| Item | Value |
|---|---|
| Jobs run | 9 (8 first-pass plus 1 retry) |
| **Credits spent** | **9** (1 per job, read from each response; no job debited more than 1) |
| Authorised expected / cap | 12 / 15 |
| **Balance remaining** | **144** of 153 |
| Resolution cost | 1536 x 1024, no transparency: 1 credit, same as earlier smaller jobs. **Only one resolution was tested; the cost of other resolutions is still unmeasured.** Turnaround about 30 s per job. |

## 3. Yield and retry
- 9 generated, 8 kept, 1 rejected: **yield 89 %, observed retry factor 1.125** (assumed minimum was 1.14; expected 1.43).
- Rejection: the first hub painting came back as a generic medieval village (half-timbered cottages, chimneys, a castle). It contradicted the approved direction. One re-prompt (explicit exclusions plus the grown-and-carved language) fixed it. Kept in `rejected/` for the record.
- **Caution:** this is one small sample of scene-level concepts. It does not predict yield for seamless tiles, transparent props or hero landmarks at game scale.

## 4. Quality and style observations (ART's view; the director is the judge)
- **Premium finish: achieved at concept level.** Strong lighting, atmosphere, depth and material, clearly above a basic indie look. The English sign "TAMER CENTER" rendered correctly in all three silhouettes.
- **Identity:** the grown-and-carved family (pale stone, living wood, teal-and-gold inlay, leaf emblem) holds across the Tamer Center, hub, gate and bridge, and reads as original fantasy, with no cross or religious symbol. The river key painting is the exception: its plain wooden bridge and rustic path do not belong to that family (compare image 8).
- **"Push simpler" is not met.** Every image carries large amounts of detail (scenic mountains, waterfalls, foliage texture). That is acceptable for a concept but would be unreadable at 64 px per tile and heavy for mobile. Production prompts must simplify masses; this is the main risk to the benchmark.
- **Camera:** the concepts are scenic, high-angle views, not the game's flat three-quarter top-down camera. They prove mood, palette and architecture only, not tile or sprite construction.
- **Readability:** forest path and cave lane read clearly against dark masses; river water reads teal against yellow-green banks; the hub plaza is warm and slightly bright but not brighter than the building in the second attempt. These are visual impressions, not measured luma bands.
- **Beast consistency:** the available Beast portrait is a tight head crop, a weak comparator (`v1_beast_consistency_check.jpg`). Qualitatively the Beast is smoother and more stylised than the dense, realistic-painterly concepts, though both share warm key light and cool shadow. A fair check needs a full-body Beast beside a world sample in the same scale (V2).

## 5. Tamer Center silhouettes for selection
| | A "beacon tower" | B "living canopy" | C "terraced crescent" |
|---|---|---|---|
| Outline | tall central spire with a luminous lantern crown, low wings | wide low building under one sweeping living-tree roof | stepped round terraces around an arched courtyard gate |
| Landmark readability from far | **strongest**: the beacon is visible over trees | weakest: green roof blends into the forest | strong but massive |
| Fit with DES footprint and roof taper (my reading; DES decides) | the best fit: a central tower can stay within the taper, eaves modest | likely breaks the 2 west / 1 east eave limit | likely needs more than a 4 x 3 footprint (PW-D1) |
| Care / sanctuary feel | good | **warmest** | formal, institutional |
| Detail load | medium | medium, canopy texture is heavy | highest |
ART's lean, offered for review only: **A**, optionally borrowing B's warmth (living growth, lanterns). The choice is the director's; nothing is selected.

## 6. Habitat concepts for review
Hub (4): warm plaza, three roads, a beacon sanctuary in the distance, lantern posts. Forest (5): light path, hero trees, light shafts, layered depth. River (6): teal water, bridge as leading line, foam-rimmed shallows and stepping stones. Cave (7): lit lane, limestone formations, two crystal colours plus torch, point-lit. Landmark frame (8): gate and bridge as one family. Open items: the cave concept has no walkable-versus-blocked check yet; the river bridge needs the grown-and-carved language.

## 7. Revised cost assumptions (PROPOSED; replace nothing until you decide)
| Stage | Images | Earlier (min / exp / max) | Revised after V1 |
|---|---|---|---|
| V2 in-engine slice | 8 | 10 / 12 / 15 | **9 / 12 / 15** (observed 1.125 floor; keep 1.5 expected because assets, not scenes, are harder to get right) |
| P1-P4 | 46 | 54 / 68 / 88 | **no change recommended**: 1.125 is too thin a sample to lower them; the expected factor stays 1.43 and the maximum 1.86 until V2 measures asset-level yield |
| Cost of other resolutions | | | still unmeasured; V2 should state the size it uses |
After V1 the balance is 144. The environment total (V2 plus P1-P4) stays about 63 / 80 / 103, within 144. The earlier warning about the whole VS-1 art set at maximum factor still stands.

## 8. Dependencies discovered
- **DES:** PW-D1 now has concrete cases (silhouette C footprint; B eaves; a tall central beacon above the taper rows). Also a decision on whether the building may show an "open" cue.
- **ENG:** large hero landmark sprites (size, layering, loading) PW-E5; whether the gutter and filtering suit very detailed painted tiles; baked light assumed (PW-E6).
- **Art pipeline:** production images must be prompted for the flat game camera, seamless tiles, transparent props and far fewer details; a cut-and-simplify step may be needed before atlases. Text: generated signs worked, but spelling must be verified per asset; procedural lettering is a fallback.
- **Director:** select the Tamer Center silhouette; confirm the habitat look; decide whether the river bridge adopts the grown-and-carved language; authorise V2 separately (not requested here).

## 9. Not done
No V2, no production asset, no extra concept beyond the one retry inside the 15 cap, no NPC, Tamer, card or VFX art, no integration, no ENG request, no change to approved Beast files. `decisions.md` unchanged (selection not made). The three handoff drafts remain uncommitted.
