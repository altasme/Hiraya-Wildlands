# Art dependency register (kept by ART; the other departments are asked to add or answer rows on their own handoff pages)

Owner of this file: ART. It does not edit DES or ENG files; requests go on ART's rows in `documentation/handoff/art.md` and replies are read from the DES/ENG handoffs and `decisions.md`. Date of last review: 2026-12-22 (main at `e3d7bc3`, DES `e4e144d`). Status words: OPEN / ANSWERED / DECIDED / BLOCKING.
Rule (director, 2026-12-22): work in parallel; when a row needs the director, stop only the affected work, document the options, continue the rest.

## A. Blocking rows (affected work stops; everything else continues)
| ID | Needs | From | Blocks | Status and latest evidence | Workaround while waiting |
|---|---|---|---|---|---|
| DR-01 | (H-ART-0120, D-ART-071: all production HELD; G1 not approved; production authorised only after ENG's working browser build confirms art needs) Credits beyond the 153, or staged release; which of alternatives 1/2/3/5 in the audit §3 | Director | every generation-dependent pack (forest kit, hub, gate, river, cave, backdrops, NPC painting, card art) | OPEN; gap expected 20 to 76 credits for the full scope | procedural and documentation work only |
| DR-02 | (director prefers N-B flattened, D-ART-070; facings count still open) N-A or N-B NPC production (and facings D1/D3/D4) | Director (DES supports either, D-DES-062) | NPC painting, Warden portrait, player-layer sequencing | OPEN; comparison in `NPC_SPRITE_APPROACH_COMPARISON_v1.md` | none; no painting is authorised anyway |
| DR-03 | Card interaction and layout confirmed (DES-1..6 standing rulings restated; ENG-1..5 feasibility; device) | DES (rulings done, no layout approved), ENG (feasibility), device | bulk combat card production (24 + Basic Attack) | PARTLY: DES rulings in D-DES-062 §4; ENG not answered; no device | keep the four Option A cards as the baseline, 0 production |
| DR-04 | Card art source: generate, or reuse portraits and tints | Director with DES | cost line of 0 or 24 to 48 credits | PROOF SUBMITTED (H-ART-0118, 0 credits), awaiting DES approval | none |
| DR-05 | PS-3: confirm the layout tiles as the approved VS-1 layout | Director (DES asked) | treating landmark tiles as approved for final placement | OPEN | use tiles as proposals |
| DR-06 | Physical Redmi 14C and Windows validation | ENG with the director's phone | every "device-verified" claim; 112 px readability (KI-ART-013); Back-row recognisability | OPEN; no measurement exists | nominal numbers only, never evidence |
| DR-07 | Approval to clean near-zero-alpha key colour in 15 approved files (KI-ART-014) | Director (changes approved files), ENG re-import | nothing urgent | OPEN, minor | leave as is |

## B. Cross-department rows awaiting an answer
| ID | Request | To | Status |
|---|---|---|---|
| DR-10 | R-ART-037: NPC frame 96 x 128, facings shown (1, 3 or 4), ground method (tile map or polygon fill), camera zoom, texture budget, Tamer Center placement per DES ruling | ENG | OPEN, no ENG answer; DES side ANSWERED (no objection, conditions in D-DES-062 §2) |
| DR-11 | R-ART-038: validator rules for NPC, Tamer and world assets; `.import` for the two brand logos; Tier 0 backdrop placement status; obsolete rig/parts warnings (R-ART-011) | ENG | OPEN (new) |
| DR-12 | Palette-map shader owner (only if layered NPCs) | ENG | OPEN, conditional on DR-02 |
| DR-15 | R-ART-039: Godot Web compatibility (compressed VRAM, mipmaps, premultiplied alpha, backdrop format, memory, per-habitat loading) | ENG | OPEN (H-ART-0118); ENG shared register DR-09 covers world/NPC art |
| DR-16 | R-ART-040: card-art look approval; PS-3 layout and landmark placement adoption; obstacle-map author | DES, director for PS-3 | OPEN (H-ART-0118); DES register DEP-02, DEP-06, DEP-12 |
| DR-17 | R-ART-041: overworld art integration (tile size, TileMap, import, y-sort, collision, loading, staging swap) | ENG | OPEN (H-ART-0121) |
| DR-18 | R-ART-042: Cave Gate footprint, cave clusters, signposts, Glimmer Hollow wording | DES | OPEN (H-ART-0121) |
| DR-19 | Authorise stage O1 (5 images, expected 8 credits, cap 10) | Director | OPEN; plan only, nothing spent |
| DR-20 | R-ART-043: ENG integrates the placeholder world (layer JSON location, draw order, validator kinds) | ENG | OPEN (H-ART-0122) |
| DR-21 | R-ART-044: placeholder Tamer review, frame/pivot, step timing, import, recolour, test hook | ENG | OPEN (H-ART-0124) |
| DR-22 | R-ART-045: VS-1 minimum appearance set | DES | OPEN (H-ART-0124) |
| DR-23 | Authorise Tamer stage S1 (4 images, expected 6 credits, cap 8) after ENG review | Director | OPEN; plan only |
| DR-13 | Capsule item icon appearance | DES / director | OPEN (blocks one UI icon) |
| DR-14 | Real display names and wording for NPC/world text (string keys exist, D-DES-060/061) | DES | OPEN, no art impact |

## C. Answered or decided (history; do not reopen without cause)
| ID | Item | Answer |
|---|---|---|
| DR-20 | River south end (R-ART-036 item 1) | DES D-DES-062: river water continues to the south edge; bridge is the only crossing (P). ENG must test "east bank unreachable without the bridge" |
| DR-21 | Tamer Center vs north road (item 2) | DES: roof tapered, opaque art at x <= 46 in rows y 44-46, eaves limits for rows 47-50, entrance (46, 50) clear, envelope ceiling 512 x 384; footprint and layout unchanged (P). ENG confirmation still wanted (DR-10) |
| DR-22 | River band (item 3) | accepted with fixed invariants (bridge x 66-72 at y 45, 7 wide, 60 % floor, lake <= 10 x 8) |
| DR-23 | NPC unique elements (item 4) | briefs stand as written; the budget binds only under N-A |
| DR-24 | Starter count | director: three (D-ART-063) |
| DR-25 | NPC designs, landmark direction | accepted as visual-direction baseline (D-ART-067); not final painted approval |
| DR-26 | Painted proofs | none approved (D-ART-068) |
| DR-27 | Handoff migration | held; drafts uncommitted until the director authorises |
| DR-28 | B-3 reader test | deferred, OPEN, separate gate |
