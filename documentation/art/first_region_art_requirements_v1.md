# First region and NPC Tamers: what DES has delivered, what ART derives, what is still missing (H-ART-0112, R-ART-035)

Director priority (2026-12-22): close R-ART-034 so first-region art and NPC production can start. The request belongs to DES (design content is DES-owned); ART wrote **no** design content here. This file reads DES's new `documentation/design/prototype_requirements.md` (D-DES-053, commit `f9f6581`) and the data files, derives the art consequences, and lists the exact gaps. Nothing is produced, no credits are spent.

## 1. Delivered by DES (R-ART-034 item 3, region layout): yes, in `prototype_requirements.md` §2 (PROPOSED values)
Region 96 x 64 tiles (6,144 x 4,096 px at 64 px per tile), y grows southward. Spawn (48, 51). Hub rect x 40-55, y 46-58 (no encounters). Forest rect x 10-39, y 24-63. River/lake rect x 60-87, y 24-59. Cave rect x 33-62, y 0-23. Cave Gate x 45-50, y 24, walls x 33-44 and x 51-62 at y 24. Roads: west (40,52) to (28,51) to (14,44); east (55,50) via footbridge x 66-72, y 45 to (84,40); north (48,46) via Prospector (52,30) and Warden (47,26) to the gate and cave mouth (48,20) and chamber (48,3). Tamer Center x 44-47, y 47-49, entrance (46,50). NPCs: Scout (28,51), Angler (70,45), Prospector (52,30), Warden (47,26). POIs: Eel Pool (86,40), Glimmer Hollow (48,3). Optional signposts (38,51), (57,50), (48,44). Habitat entry banners are presentation only.
**Habitat pools** (`data/habitats` against DES `vs1_region.md` §2): consistent. Forest L2-7 Common 80 / Rare 20: 01, 02, 03, 08. River L3-8 Common 75 / Rare 25: 04, 05. Cave L5-12 Common 55 / Rare 37 / Epic 8: 02, 06, 07. All eight species appear; every habitat species has approved battler, portrait and card art. Locations of the pools are the three rects above.

## 2. Art sizes derived from DES's layout (ART arithmetic, PROPOSED, 64 px tiles, Tamer about 112 px tall)
| Piece | Layout fact | Derived art size |
|---|---|---|
| Hub ground | 16 x 13 tiles | about 1,024 x 832 px of ground + paths |
| Forest / river / cave ground | 30x40, 28x36, 30x24 tiles | 1,920x2,560, 1,792x2,304, 1,920x1,536 px; covered by tiling 512 px ground tiles and props, not painted whole |
| Tamer Center exterior | footprint 4 x 3 tiles, entrance (46,50) | footprint 256 x 192 px; the painted building may be taller (roof/top layer), but **the earlier ART plan assumed about 700-900 px wide; DES's footprint is 256 px**: ART will paint to the 256 px footprint unless DES widens it |
| Cave Gate | 6 tiles wide, 1 deep, two states (closed/open) | about 384 px wide; 2 images |
| Footbridge | 7 tiles long, east end holds the Angler | about 448 px long, width not given (see §4) |
| Roads | walkable open ground, visual guidance only | path tiles must read against ground at phone size |
| Spawn/hub signposts | optional, no art if the tile set has a sign tile | decide after the hub tile set exists |

## 3. NPC Tamer briefs (R-ART-034 item 2): NOT delivered
DES's files give each NPC an id, placeholder name, generic title, position, trigger, roster and dialogue lines, and say sprites are ART-owned ("looks only", D-8). They contain **no** appearance, clothing, distinguishing features or personality, and the Warden has no portrait brief (DES counts: one portrait, challenger only). `PH_Trail Scout`, `PH_River Angler`, `PH_Cave Prospector`, `PH_Gate Warden` are role names only. ART will not invent identities. **Please have DES (with the director) answer per NPC; defaults ART proposes if DES prefers to review rather than author are marked PROPOSED and need approval.**
| Field DES to supply | Trail Scout (forest, challenges on sight) | River Angler (bridge) | Cave Prospector (cave road) | Gate Warden (challenger) |
|---|---|---|---|---|
| Role cue in the art (what tells the player who this is) | scout / path | angler / water | prospector / digging | gate guard |
| Body type from the 2 player body types, build, age impression | ? | ? | ? | ? |
| Outfit from the 2 outfit layers plus unique details | ? | ? | ? | ? |
| Hair style (3 options) and colour; skin tone (6) | ? | ? | ? | ? |
| Distinguishing feature / prop (a hat, a rod, a lamp, a staff) | ? | ? | ? | ? |
| Personality in one line (posture, idle behaviour) | confident, direct (from the challenge line) | patient (from the lines) | cautious (from the lines) | firm (from the lines) |
| Portrait | no (DES) | no | no | yes, 1 |
| Cultural integrity (DESIGN.md §4): no real group, no sacred reference | to be checked on the brief | same | same | same |
The "personality" row is the only content already implied by DES's lines; everything else is open. Constraints already in force: NPCs reuse the Tamer body layers with their own outfit and hair (`vs1_art_counts.md` §2), so each NPC's appearance must be expressible from the 2 bodies, 3 hair styles, 2 outfits plus at most one unique accessory/outfit variant per NPC.

## 4. Discrepancies and gaps found (flagged, not resolved)
1. **"Existing set piece" in DES's art column (L1 Tamer Center, L2 Cave Gate, L3 footbridge, P1/P2 props) is not true**: ART has produced none of them; only placeholder kits exist. They are production work (credits).
2. **Forest starts at the hub edge.** DES `vs1_region.md` §1 says the forest starts 8 tiles from the hub; the rect x 10-39 touches the hub (x 40). The Scout at (28,51) and the whole west road to (14,44) lie **inside** the forest rect, yet the text says roads outside the rects never trigger encounters. Needs a DES/ENG clarification before the road and forest edge are painted (where does the hub road end and the habitat begin?).
3. **No obstacle/collision map, water layout or river course.** The river/lake rect has no description of where water, banks, the bridge approaches and shallows are; the forest has no tree-wall/clearing layout; the cave has no tunnel layout beyond key points. ART and ENG need at least: blocked/walkable zones per habitat, the river's course, bridge width, cave chamber outline. This is the main missing content for terrain art.
4. **Footbridge width, hub road widths and path width** unspecified (ART plan assumes >= 128 px path width).
5. **Cave Gate placement relative to walls**: walls x 33-44 and 51-62 at y 24 are solid but the cave mouth (48,20) is 4 tiles north of the gate; cave interior shape is open.
6. **Backdrop use**: which habitat backdrop is shown for NPC battles and POI battles (R-ART-020 earlier) is not stated.
7. Hint: coordinates differ slightly between DES `vs1_region.md` (hub spawn drawn centre-south) and the rect table only by convention note; not a conflict.

## 5. What ART can start when
| Item | Can ART start now? | Needs |
|---|---|---|
| Hub/forest/river/cave terrain kit, Tamer Center exterior, Cave Gate, footbridge, POI props | design inputs are enough for a **first kit** (ground, path, props, building footprint) | director credit approval (forest proof held), the §4 clarifications for edges and water |
| Tier 0 river backdrop from concept B (0 credits) | yes | director go-ahead (not unrelated, but is production) |
| Player Tamer layers | yes in principle (counts known) | ENG recolour shader owner, credit approval |
| NPC sprites and the Warden portrait | **no** | DES visual briefs (section 3) |
| Anything character-specific | no | same |

## 6. Requests (also on ART's rows in `handoff/art.md`)
R-ART-035 to DES: answer section 3 for the four NPCs; clarify section 4 items 2, 3, 4, 6; confirm the Tamer Center footprint (256 x 192 px) or enlarge it. To the director: authorise DES to write the NPC appearances or approve ART's PROPOSED defaults, and decide credit use for the terrain kit (separate decision). No design content was altered; decision IDs and ownership preserved.
