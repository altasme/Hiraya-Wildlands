# Consolidated DES decision report: ART and ENG requests (2026-12-22)

Owner: DES. Directed by: the director's "prioritize the outstanding design decisions and dependencies" message. **Every ruling below is PROPOSED until the director approves it** unless it restates an earlier approved decision (cited). Nothing in `data/` was changed; ENG implements nothing from a PROPOSED line. Labels: CA = CLIENT-APPROVED, DA = DIRECTOR-APPROVED, P = PROPOSED, TBD. Decision ID: D-DES-062. Evidence is documents, data files and the existing server code read by DES; no client run.

## 0. Summary table
| # | Request | Ruling (short) | Status | Unblocks |
|---|---|---|---|---|
| 1 | R-ART-036 (1) river off-map | river water continues to the south edge; bridge is the only crossing | P | ART terrain, ENG collision |
| 2 | R-ART-036 (2) Tamer Center vs north road | taper the roof so no opaque art covers lanes x 47–49 above y 46; entrance clear; layout unchanged | P | ART concepts |
| 3 | R-ART-036 (3) river band | band and bank figures confirmed as approximate tolerances with fixed invariants | P | ART terrain |
| 4 | R-ART-036 (4) NPC unique elements | briefs stand as written; the budget rule binds only under N-A; DES takes no position on credits; director chooses N-A/N-B | P / director | ART production plan |
| 5 | R-ART-037 NPC frame | no DES objection to 96×128; conditions listed | P | ART, ENG sprite loader |
| 6 | Landmark dimensions CA versus proposed | table in section 3 | record | ART |
| 7 | R-ART-023 card interaction | DES-1…6 restated as standing rulings; "Foe" dropped on resting card, kept as words in the expanded card; no layout approved | DA (DES-1…6, D-DES-048) + P (words) | ART, ENG |
| 8 | R-ENG-016 reason codes | exact texts for all 24 codes and shared groups | P | ENG |
| 9 | R-ENG-019 starter kit for free starter | yes (amended trigger); file not written without your go-ahead | P | ENG |
| 10 | R-ENG-023 taming BC or PHP | PHP (approved direction and current implementation agree); flow listed | CA + record | ENG |
| 11 | R-ENG-022 first region, pools, NPCs, rewards | already delivered; remaining gaps listed | record | ENG |
| 12 | DD-2a…c status | **record conflict flagged**; no data change; nothing promoted | question | everything starter-related |
| 13 | KI-DES-043 / KI-DES-044 | reconciled; single-Beast wild fights; no minimum party; no rule changed | P | ENG, balance |

## 1. R-ART-036 (concept findings), answers
**(1) River south end.** Ruling (P): the river is **water to the south map edge**: water tiles continue at the band's centre line through y 59, 60, 61, 62 to the blocked row y 63; the river rectangle's y 59 limit is the **encounter and bank area**, not the extent of the water. The bridge is the only crossing. No new rectangle, blocker row or layout change: water tiles are blocked terrain, which `region_art_answers_r_art_035.md` §2 already allows. ENG's collision must test "east bank unreachable without the bridge".
**(2) Tamer Center envelope and the north road.** The footprint (x 44–47, y 47–49, blocked; entrance (46, 50)) and the north road start (lanes x 47–49 from (48, 46) northward) are **unchanged** (layout, DA). Ruling (P), choosing ART's preferred option (a): **taper the roof.** Constraints for the painted top layer:
1. Rows y 44–46 (above the footprint): opaque art only at x ≤ 46, so lanes x 47–49 stay visible and walkable at every row.
2. Rows y 47–50: eaves may extend at most 2 tiles west (x 42–43) and 1 tile east (x 48) as a non-blocking top layer; the entrance tile (46, 50) and the row y 50 stay fully visible and unobstructed; no extension covers a walkable tile with opaque art that hides the player's feet.
3. The envelope ceiling stays 512 × 384 px (DA, D-DES-058); the constraints above shape the silhouette inside it. The earlier DES check ("at least 3 free plaza tiles on each side") was a fit estimate and is **superseded** by these constraints.
4. Not chosen: moving the north road (a layout change, needs a separate proposal); a lower painted height (ART may use it if the taper does not work).
**(3) River band.** Ruling (P): ART's band (7 wide, centre line from (70, 24) through (69, 45) to (66, 59), about ±1.5 tile bend) is **accepted**; bank ranges are approximate by design. Fixed invariants: the bridge x 66–72, y 44–46 crosses water at y 45; water is 7 tiles wide at the bridge; river-and-lake walkable share ≥ 60 % (61.2 % is accepted); lake ≤ 10 × 8 tiles; west and east banks and the pool form one walkable component. Extra bank boulders are allowed only while the 60 % floor holds.
**(4) NPC unique-element budget.** DES finding: the briefs need 2 / 3 / 4 / 2 unique elements, against the earlier DES counts rule "at most one unique accessory or outfit variant" (`vs1_art_counts.md` §2, PROPOSED). The rule was written for **layered** NPCs that share the player-Tamer layers (option N-A). Under **N-B (flattened, each NPC drawn whole)** nothing is shared, so the rule does not bind and the briefs stand exactly as approved (D-DES-058). Ruling (P): DES **does not drop any approved brief element** to fit a budget. The choice between N-A and N-B, and the credits, are the director's (ART plan §6; no credits authorised). If the director picks N-A, DES will propose which elements become layers and which are merged, for approval, before ART starts. I found no recorded director ruling on N-A or N-B in the repository; if one exists, please point DES to it.

## 2. R-ART-037 (NPC sprite frame)
Ruling (P): **no DES objection to a 96 × 128 NPC frame** (the player frame stays 56 × 112), because the frame is a packing size and not a character size. Conditions: (a) collision stays one tile (64 px); (b) the feet anchor sits at the tile centre for both frames; (c) the Warden is drawn about 122 px tall **not scaled** (the briefs' "tallest" comes from the character); (d) other NPCs are not larger than their brief implies (Angler 86 wide with hat and rod, Prospector 67 wide fit the frame). DES sets **no centimetre floor for Tamers** (the 1.2 cm A1 floor is for Beasts); camera zoom 1.5× and the ground method are ART/ENG decisions, to be evaluated with real tiles on the Redmi 14C. Ownership: frame and loader are ENG/ART; DES only states the design conditions.

## 3. Landmark and dimension status (CLIENT-APPROVED versus the rest)
| Item | Value | Status |
|---|---|---|
| One region with identity, pools, NPC Tamers, landmarks (GDD §3.1); Tamer Center as a named place (GDD §9); three habitats, 3–4 NPC Tamers incl. one regional challenger (GDD §2.2) | counts and names | **CA** (names still `PH_`) |
| Region size 96 × 64 tiles, tile 64 px | | P (Q-W2) |
| Spawn (48, 51), hub rect, habitat rects, Cave Gate, walls, NPC and POI tiles | `data/regions` and `prototype_requirements.md` §2 | in the data files; **PS-3 (adopt as the VS-1 layout) has no explicit director answer on record**; D-DES-058 approved the items below |
| Forest/hub boundary and encounter eligibility; obstacle, river, lake and cave layout; 3-tile roads; 7×3 footbridge | `region_art_answers_r_art_035.md` | **DA for concept design** (D-DES-058) |
| Tamer Center footprint 256 × 192 px and painted up to 512 × 384 px | | **DA for concept design** (D-DES-058) |
| Tamer sprite about 112 px tall; NPC frame 96 × 128; zoom | ART arithmetic | P (ART) |
| Cave Gate 6 tiles wide, two states; Eel Pool and Hollow prop sizes | layout | P |
**No landmark dimension is CLIENT-APPROVED.** Request to the director: confirm PS-3 so ENG and ART can treat the layout tiles as approved and not only in use.

## 4. R-ART-023 (card interaction): standing rulings
DES-1…DES-6 were ruled in `art_requests_r_art_027_029_des_1_6.md` (D-DES-047) and approved by the director as **proof requirements, not completed acceptance gates** (D-DES-048). They are restated here as the rulings ART works to:
| # | Question | Ruling |
|---|---|---|
| 1 | select versus inspect | tap selects; long-press inspects; the same details are also reachable from an on-screen info control (no hidden-gesture dependency) |
| 2 | expanded size and anchor | anchored above the selected card; ART's 340 × 420 game px is acceptable **only if** it fits without covering any HP bar, row label, status chip, default-target marker or the action bar; if it does not fit it may shrink but never below the text floor (em ≥ 1.9 mm); it may cover other stage areas temporarily and is dismissed by tapping outside |
| 3 | target selection | when target choice starts the expanded card collapses to a compact "selected" chip; legal targets highlighted, tap area ≥ 48 dp; all Beasts, plates and statuses visible |
| 4 | resting-card overlap | decorative borders only; name, cost gem, element cue, value, glyphs and cooldown are never covered; each card keeps ≥ 48 × 48 dp |
| 5 | **"Foe" text** | **dropped on the resting card** (default target needs no glyph and no text); **kept as words in the expanded card on every card** (below) |
| 6 | resting-card content | name (≤ 16 characters), AP cost gem, element medallion or frame (shape cue, not hue alone), power or effect value with glyph, target glyph **only** when non-default, cooldown badge **only** when present; state text for selected, not enough AP, on cooldown; **not** Beast art, full description or the text target label |
**Expanded-card target line (P, class I wording; derived from the `target` field in the data):**
| `target` | Expanded text | Cards |
|---|---|---|
| `priority` | "Foe, front first" | 16 |
| `any` | "Any foe" | 1 |
| `row_back` | "Back-row foes" | 1 |
| `all_enemies` | "All foes" | 1 |
| `ally` | "One ally" | 3 |
| `all_allies` | "All allies" | 3 |
| cards whose effect applies to the user (`apply_to: self`) | "Self" (for a damaging card that also affects the user: the foe line plus "and self") | by data |
ENG should generate these from data, not store per-card text. **Space:** DES approves the interaction rules, **not a pixel layout.** The dock and battlefield space depend on ENG's measurements (ENG-1…5, still unanswered) and on R-ENG-015 (paused). No layout that hides an enemy Beast, an HP plate or an action control is approved; ART must check its composites against the real dock before bulk production, which stays held.
**Open:** the long-press duration (device), whether one confirmation tap on a default-target card is too slow (playtest).

## 5. R-ENG-016 (reason-code wording), exact messages (P, class I)
Shared messages are named; ENG must not paraphrase. `not_adjacent` is a movement rule violation by the client's anti-cheat path: **no player text** (log only), as ENG already holds it.
| Code(s) | Player text |
|---|---|
| `blocked` | "Something is in the way." |
| `occupied` | "Someone is already there." |
| `out_of_bounds` | "That is the edge of the map." |
| `not_adjacent` | none (log only) |
| `cooldown` | "You're moving too fast. Wait a moment." |
| `locked`, `done` | "You can't move right now." (shared; ENG to confirm that `done` means the move is no longer possible) |
| `gated` | "That way is closed for now." (the Cave Gate uses its own text, `world.landmark.cave_gate.closed`) |
| `in_battle`, `battle_in_progress` | "You're already in a battle." |
| `too_far` | "Move closer first." |
| `no_tamer` | "Create your Tamer first." |
| `no_beasts` | "You have no battle-ready Beast. Rest your Beasts at the Tamer Center." |
| `npc_unavailable` | "They can't battle right now." |
| `poi_unavailable` | "Nothing happens here right now." |
| `unknown_npc`, `unknown_poi` | "That isn't available right now." (shared) |
| `unknown_region` (full-screen notice) | "This area isn't available right now. Please try again later." |
| `battle_not_started` | "The battle hasn't started yet." |
| `battle_over` | "This battle is over." |
| `not_your_turn` | "Wait for your turn." |
| `invalid_battle` | "That battle isn't available any more." (same text as `not_found`) |
| `not_supported` | "That can't be done in this battle." |
| `unknown_position` | "That position can't be used. Check the formation." |
| `beast_not_ready` fallback (no species name) | "That Beast can't be placed: it is fainted or resting." |
| any code not listed | keep ENG's neutral placeholder; never a raw code |
Plus the new `starter_not_harvestable`: "Your starter Beast can't be harvested." (already in `design/text/prototype_strings_v1.json`). ENG adds these as keys in the D-6 file under `ui.reason.<code>`; DES will add them there on request after approval. Meaning of a code is ENG's; if a code's meaning differs from its name, ENG tells DES before using the text.

## 6. R-ENG-019 (starter kit and the free starter)
Ruling (P): **yes, the free starter receives the starter kit** (3 Essence Capsules + 1 Healing Potion, once, atomic, no backfill, contract C1–C9 of D-DES-044), with the one amended clause C2: the trigger is the successful **free starter grant** (it was fulfilment of the ₱300 purchase). Without capsules a new player cannot capture, so the kit is required for capability 3. Reason for caution: D-DES-044 approved the kit for the purchased starter; the director's later decisions (X-1…X-4) did not mention the kit, so the amended trigger is **PROPOSED, not explicitly approved.** DES did **not** create `data/economy/starter_kit.json`: the director's latest instruction says not to change data. Exact content for ENG and for the director's go-ahead: `{ "grant_id": "starter_kit_v1", "items": [ { "item": "item_essence_capsule", "qty": 3 }, { "item": "item_healing_potion", "qty": 1 } ] }` (field names per ENG's `economy.schema.json#/$defs/starter_kit`; DES adds the file only on your instruction). The success screen text is wanted and shows only after the confirmed server-side grant (D-DES-061). Commercial flow: unchanged.

## 7. R-ENG-023 (taming BC or PHP)
| | Direction (approved) | Current implementation |
|---|---|---|
| Currency | **PHP.** Prices by rarity are **CA** (GDD §4.5): Common ₱300, Rare ₱600, Epic ₱1,500 (and higher rarities in `data/economy/taming.json`). A captured Beast cannot battle until the price is paid (CA). Processing is through a payment adapter (sandbox in VS-1, TR) | PHP in centavos, `sku_tame` priced by rarity from `taming.json`, one `purchases` row, provider checkout, signed webhook, Beast set `tamed` on confirmation, behind `payments_enabled` (off) |
| BC | **not used** for taming (BC buys capsules and potions, GDD §9) | no BC ledger entry |
The two agree. Transaction flow: `prototype_requirements.md` A2.1. **Test-only demonstrations:** T-1 and T-2 there; payments stay disabled and no waiver exists (D-DES-056). Fairness for parties under three: A2.2 (no minimum, no scaling, defeat costs nothing).

## 8. R-ENG-022 (first region, pools, NPCs, rewards): status of each item
| Item | State |
|---|---|
| (1) starters | **three** (D-DES-054) |
| (2) region layout and landmark/NPC positions | delivered: `prototype_requirements.md` §2 and `region_art_answers_r_art_035.md`; PS-3 confirmation requested (section 3) |
| (3) habitat pools, levels, rates | delivered, in `data/habitats/` (validated) and §3 of the requirements |
| (4) NPC configurations and gate | delivered in `data/npcs/` and §4; **rewards: EXP by rule A and the defeated flags only; BC amounts TBD (DD-1 HOLD)** |
| (5) `starter_kit.json` and guided fight spec | kit: section 6 (awaits your go-ahead); guided fight and early band: spec complete (`guided_first_battle_spec.md`), **ENG schema (KI-DES-048) then a DES data file**; see section 9 |
| (6) S1/DD-2 | see section 9 |
**R-ENG-018 (pick screen content), for completeness:** role text, the three card names and element hints are in the Beast data and `elements.md` (ENG derives, no new DES data); display names come from the `name` field verbatim (the "PH_" prefix stays until the placeholder-name decision DD-3, which is on HOLD).

## 9. DD-2a…c: a record conflict, flagged and not resolved
Your message says DD-2a to DD-2c remain awaiting your approval. The repository records the opposite: **D-DES-041 (2026-12-21) records your approval of DD-2a, DD-2b and DD-2c**, applied to `data/` (Sprigdeer base ATK 8→10, SPD 12→10, Leaf Dart cost and power, the guided fight, the early band), and **D-DES-046 (2026-12-22) records your clarification that D-DES-041 stays approved for VS-1** and that only the N1 fixture scenario is pending. None of these was ever labelled CLIENT-APPROVED; their label is DIRECTOR-APPROVED (FOR VS-1), PROPOSED balance values. DES has therefore: changed nothing in `data/`, promoted nothing to CLIENT-APPROVED, and not reverted the retune. **Decision needed (D-1):** confirm which is correct. If DD-2 was in fact not approved, the records D-DES-041/046 and `data/beasts/beast_ph_01.json` need a separate, explicit change that you instruct; DES will not do it silently. DD-1 (BC economy) stays on HOLD; nothing in this report touches it.

## 10. KI-DES-043 and KI-DES-044 reconciled
| Issue | Facts | Reconciliation (P) |
|---|---|---|
| KI-DES-043: `wild_two_chance_percent` 15 is not used; wild encounters are single | The server, the starter study, the guided fight (single L2 Beast) and every balance run assume **one** wild Beast. The parameter exists in `data/combat/params.json` (DES-owned, derived from a GDD value). No rule in the approved lifecycle describes two-Beast wild fights | **For VS-1 and the prototype: wild encounters are single-Beast.** The parameter stays in data **unused and unchanged**; DES records it as "reserved, not in force"; building it or removing it is DD-2e and a separate decision. A two-Beast wild fight would be harder for a one-Beast party and would need its own balance study |
| KI-DES-044: Tamer fights need three Beasts | Superseded in effect by X-4 (D-DES-056): no hard minimum; three recommended; no loaners (DR-8 not used); no scaling | Existing facts stay true and are stated honestly in the hint text: a one- or two-Beast party loses nearly always at parity; defeat costs nothing; the player tames two more Beasts over play (PHP, payments disabled until you authorise a route). No rule or commercial assumption changed |
Dependency created by both: a new player capturing and taming two Beasts needs the kit (section 6) and a taming route (X-3, test-only T-1/T-2). Until then, capability 4 is demonstrable only with test-fixture accounts.

## 11. Remaining dependencies
| # | Needs | Owner |
|--:|---|---|
| 1 | Confirm DD-2 record (section 9) | director |
| 2 | Confirm PS-3 (region layout adoption) | director |
| 3 | Approve or edit the PROPOSED rulings above (sections 1, 2, 4, 5, 6, 10) | director |
| 4 | N-A or N-B for NPC art, and credits | director |
| 5 | Go-ahead to add `data/economy/starter_kit.json` | director |
| 6 | Guided-fight schema (KI-DES-048) | ENG |
| 7 | OPEN-2, OPEN-4, OPEN-5, OPEN-6; ENG-1…5 dock measurements | ENG |
| 8 | ART composites against the real dock; concept sketches | ART |

## Change log
| Date | Change |
|---|---|
| 2026-12-22 | Created (D-DES-062), all rulings PROPOSED, no data changed |
