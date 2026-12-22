# Town v2 — minimum changes for the first playable demo

Owner: DES. 2026-12-22. D-DES-076, H-DES-0086. **PROPOSED.** Nothing applied. Companion to `TOWN_V2_ADAPTATION_PACKAGE.md`. Content gate unchanged and mandatory: 1 playable region, 3 habitats, 8 Beasts, 24 combat cards. None of the changes below touches Beasts, cards, rules, rates, prices, currencies or services; forest, river and cave all remain, and every habitat remains reachable (verified: forest 440, river 442, cave 429 reachable walkable tiles on the revised map).

## A. Required for the demo (7 data edits, all DES-owned, after director approval)

| # | Change | Why it is demo-critical | Evidence |
|---|---|---|---|
| M1 | `size` [96,64] → [96,70] | the approved town blueprint does not fit 64 rows | DQ-1 |
| M2 | `blocked` = 153-rect exact cover of the revised map | correct walkable and blocked areas on the server; without it the player walks through houses and water | `checkStep` 26 548 pairs, 0 mismatches |
| M3 | Forest and river rects re-cut | otherwise encounters fire inside the town and on the bridge | DQ-2; hub, spawn, entrance and bridge outside all habitat rects |
| M4 | West lane (17..22, 46) in the tile map and painted by ART | without it 342 forest tiles (first habitat) are unreachable | BFS: 98/440 → 440/440 |
| M5 | Angler (npc_ph_02) tile (70,45) → (68,55) | the old tile is now inside the river; the bridge moved | reachable, 24 steps |
| M6 | Scout facing `right` → `down` | otherwise the Scout's on-sight challenge never fires | `inSight` port: 0 → 7 tiles |
| M7 | Update `verify_layout.py` row count to 70, or retire it in favour of `verify_town_v2.py` | the DES gate must run on the new map | DES tool |

ENG after approval: re-run the full suite (test lanes at y=46 cross the new town) and G1. ART: paint the west lane. Tamer Center entrance (46,50), spawn, Cave Gate, Prospector, Warden, Scout tile and all route limits are unchanged or pass.

## B. Needed only as documentation (no data change)

Gate approach limit 40 → 56 (55 steps measured); recording it needs no file but `decisions.md`. Requirement changes R1–R7 (forest 32 steps and river 29 steps from spawn) are noted in the package; first-session timing must be checked in the first human playtest.

## C. Not required for the demo (optional polish, kept separate)

- East lane (37-step gate approach); needs an ART art change.
- Moving the three ambient NPCs (NPC-05, 06, 09): art-layer only, no server effect (they are not in the server cover); do it when ART paints them, it avoids a blocked cafe door and dock end.
- House doors, interaction tiles and sorting origins beyond the Tamer Center: doors have no function; validation is complete but nothing consumes it yet.
- Cave-arch as second gate, new services, signposts, extra NPC dialogue, streaming and asset budget (ART/ENG), any phase B+ art.

## D. Not done

No approval, no application, no live/Godot/encounter simulation on the new zones, no human playtest. Demo acceptance still requires an integrated playable build and platform validation, not documents or tests alone.
