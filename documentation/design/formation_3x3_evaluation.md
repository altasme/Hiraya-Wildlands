# Formal evaluation: 3×3 battlefield (nine positions per side, eighteen total)

Owner: DES. Date: 2026-12-21. Requested by the director. **Evaluation only. No rule or value is changed**; the approved rules stay in force until a separate decision (D-DES-030 records this evaluation, not an approval).
Labels: **CA** client-approved · **P** proposed · **DIR** director-approved · **TBD** · **ANALYSIS** (abstract model, not the engine).

> **DIRECTOR DECISION 2026-12-21 (D-DES-031): Q-F1 approved in principle.** The staged ladder in §8a is approved as a framework: board capacity is a data-driven ceiling, independent of active count and party capacity. **Stage 0 (VS-1) is the only stage in force.** Stages 1 and 2 are **future proposals, not implementation authorization**; each needs its own design, balance, technical and playtest validation before adoption. Unchanged: Front → Mid → Back target priority; reserves stay in the party panel, never on the battlefield; no change to combat rules, card costs or party limits for VS-1. **Q-F2–Q-F6 remain unresolved; nothing is inferred from the Q-F1 approval.** The "Recommended path" below is superseded where it differs from §8a (Stage 1 and 2 numbers are the director's).


## 0. Summary and recommendation
- **The 3×3 concept does not contradict a CLIENT-APPROVED item.** CA fixes *three rows* (Front/Mid/Back), first-occupied-row target priority, bypass cards, per-Beast AP. "One slot per row", "active 3", "party 6" are **PROPOSED** (GDD §8.3, D-09). The NPC cap 3 is director-approved (D-DES-016) and is a per-NPC data field.
- **Nine active Beasts per side is not recommended for VS-1 or as the first expansion.** It roughly triples player decisions per battle (ANALYSIS: 10.8 → 32.4), needs at least nine tamed Beasts, invalidates every balance result so far (all validated at ≤3 active), and the engine and card set do not support it yet.
- **Recommended path (PROPOSED, needs director approval):** make the grid a **data-driven ceiling**, not a rule. Positions per row, active cap and party cap become parameters. **VS-1 keeps 1 / 3 / 6.** The stage and UI are built to render 1–3 slots per row so the visual direction is not locked to three slots. A later, separately approved **Stage 1** trial uses 2 slots per row with active cap 4 and party 6. A **Stage 2** (3×3, active 6, party 9) is considered only if playtests show battles feel too small. Details in §8.
- Every stage change requires: approval, engine generalisation, re-run balance, a legibility test on Android landscape, and an economy review (§6, §8).

## 1. What "3×3" has to mean (definitions)
| Term | Meaning here |
|---|---|
| Position | one cell: (row, column), row ∈ Front/Mid/Back, column ∈ 1–3. Nine per side |
| Active combatant | a Beast in a position: has a turn, AP, can be targeted |
| Reserve | in the party, not in a position: keeps AP, cannot act or be targeted (GDD §8.5, CR-13) |
| Party capacity | Beasts carried into battle (P: 6) |
| Active cap | maximum Beasts placed at once (P: 3). Board size is only the geometric ceiling |
So a board of nine positions does **not** mean nine combatants. Position count, active cap and party capacity are three separate numbers. Today they are 3 / 3 / 6.

## 2. Q1: all nine active, or some reserve/formation positions?
| Model | Description | Verdict |
|---|---|---|
| A | 3×3 board, active cap 3 (nine positions, three used) | Free to adopt, but nine positions then carry no rule value. Columns are cosmetic. Acceptable as a visual shell only |
| B | Active cap = party (6), no reserves | **Reject.** Removes Switch, reserve and replacement (CR-13/15), the GDD "all Beasts fainted" defeat path, and a core tactical loop |
| C | Nine active, party ≥ 9 | **Not recommended now.** See §3 and §6 |
| D | Active cap 4–6 inside a larger board, party 6–9, rest reserve | **Recommended family** (staged, §8). Keeps Switch/reserve, adds scale gradually |
Reserve positions need no board cells: reserves stay in the party panel as today. DES does **not** recommend putting reserve Beasts visibly on the board.

## 3. Q2: party capacity and the cost of raising it
- Nine active needs a party of at least nine to avoid every fight being all-in with no reserve; a party of 9 + reserves would be 12. Player Beasts are acquired by PHP taming (CA, ₱300 initial; rarity price tiers in data). **More required Beasts = more spending or grinding.**
- PROPOSED risks to flag, not decided: pay-to-win perception (a larger roster is stronger on a bigger board), BE/harvest pacing (Beast-only progression: EXP is shared by survivors, rule A, so more participants dilute per-Beast EXP and slow levels), and Trainer Center recovery load (P: 2 min per fainted Beast). All three need an economy/progression re-run before any increase.
- A party cap is also a **server-side data limit** (`party_size`) and a UI list length. Raising it costs little in code; the cost is design and economy.
- Recommendation: keep party **6** through VS-1 and Stage 1. Consider 9 only at Stage 2.

## 4. Q3: targeting
Current (CR-08): `priority` = the first occupied row, Front → Mid → Back; `any` = player chooses; `row_back`; `all_enemies`; `self`; `ally`; `all_allies`; capture picks any wild Beast.
With up to three Beasts per row, these gaps appear:
1. **Which Beast in the first occupied row?** PROPOSED: the player **chooses among the occupied cells of that row** (auto if one). This keeps CA row priority intact (you cannot skip to Mid) and adds a small, readable decision. AI profiles choose by their existing profile logic. Alternatives rejected: always leftmost (exploitable, invisible), seeded random (no skill, hard to teach).
2. **`all_enemies` / `all_allies` scale with occupancy.** A card tuned for 3 targets hits up to 9. Cards must be re-costed or capped (for example power × 3 / occupied targets, or a max target count). Six current cards use these target types (`card_bloom_haze`, `card_ground_stomp`, `card_iron_guard`, `card_rune_boon`, `card_veil_pierce`, `card_venom_spit`): all need review at any stage above 3.
3. **Status AoE** (Poison, Burn) spreads wider: tick load and screen clutter.
4. Optional new target types (`row`, `column`, adjacent splash) would give columns meaning. **Not in VS-1; not recommended before columns are justified.** Until then **columns carry no rule**.
5. Capture (CR-16) still picks any wild Beast; with multi-Beast wild packs the "others flee" rule and capture UI need a re-check (§6).

## 5. Q4: AP and action economy
- AP is **per-Beast (CA)**. Nine active Beasts = nine AP pools, nine turns per side per round. No shared pool exists, so nothing breaks, but throughput grows.
- ANALYSIS (`balance/grid_abstract.py`, `balance/out/grid_abstract.md`; abstract single-target model, identical units, **not the engine**):
| Active per side | mean rounds | player decisions per battle |
|--:|--:|--:|
| 3 | 6.5 | 10.8 |
| 4 | 7.2 | 14.4 |
| 6 | 7.7 | 21.5 |
| 9 | 8.5 | 32.4 |
  Rounds grow slowly (+31 % from 3 to 9) but **decisions grow about 3×**. At an assumed 4–6 s per decision (TBD, playtest), a battle would take about 1 minute at 3 active against 2.5–3 minutes at 9, before animations. Combat duration analysis already shows battles lengthen with level, so this stacks.
- PvP/NPC turn timer is 30 s per turn with 3 timeouts = forfeit (CR-21): nine Beasts per side raise time-out risk and total PvP duration.
- Switch (1 AP, uses turn) and Reposition (1 AP) keep their costs. They scale poorly in value: a free move is cheaper relative to a 9-unit turn queue.
- Mitigations are new features, not rules: "Auto" per Beast, "repeat last card", a planning phase. **Each needs separate approval**; DES does not recommend a round-planning phase because it changes the turn structure (CR-03/04).

## 6. Q5: formation, switching, repositioning
- **Pre-battle setup:** formation is free (director rule). With a grid, setup becomes drag-to-cell. Default arrangement: auto-fill Front → Back, left → right.
- **Row effect stays the only positional rule** (target priority). Wider rows dilute "tank in front": a Front row of three shares hits. Back-row `row_back` cards gain value. Bypass cards (`any`) keep theirs.
- **Reposition (CR-14)** needs a grid definition (PROPOSED): 1 AP, move to an empty cell or swap with an ally in a 4-neighbour cell (row up/down, column left/right). Front↔Back stays non-adjacent.
- **Switch (CR-13)** is unchanged: the reserve enters the same cell, acts next round.
- **Faint replacement (CR-15)** fills vacated cells Front → Back, left → right at round start; with a bigger board this needs a clear UI prompt for several vacated cells (30 s timer).
- A bigger grid makes positioning a real puzzle only if cells matter. With "columns carry no rule", the only meaningful decision is who stands in which **row**, so a 3×3 adds screen clutter without adding strategy. That is the main design argument against adopting nine cells before a column rule is justified.

## 7. Q6: balance, encounters, performance
**Balance.**
- Every balance result so far (combat duration, Warden L7, regular NPCs, progression, EXP, capture) is validated at ≤3 active per side. None transfers. Focus-fire strength grows roughly with the **square** of the unit count, so a 9 v 3 (player v NPC/wild) is a rout, and encounter design must change: wild packs, bigger NPC rosters (data allows 1–6, ≤3 active), POI guardians.
- Wild encounters are 1 Beast (P: 15 % two). On a 3×3 board they would look empty; larger packs change capture dynamics (others flee, more capsule decisions) and EXP rule A.
- ENG's engine hard-codes one unit per row (`rows: { front, mid, back }` in `server/packages/core/src/combat/engine.ts`); `tools/balance_sim` has the same shape. **Needs a core change** (cells as arrays), new tests, protocol update, and re-run of all DES NPC checks. DES's evidence would need the generalised engine, not my abstract model.

**Encounter difficulty.** Difficulty is controlled by NPC roster (`player_party_cap`, levels, AI profile). The existing per-NPC `player_party_cap` field already supports "early NPCs cap 3, later NPCs cap 6, boss 9" without a global change.

**Performance (PROPOSED, to be tested):**
| Area | Assessment |
|---|---|
| Server | Negligible: integer rules; 18 units v 6; event stream roughly 3× per round. PvP bandwidth fine |
| Client rendering | Static battlers (no rig) keep 18 sprites cheap; risk is VFX on AoE (nine simultaneous hit effects, shader masks) and damage-number overdraw. **Mid-range Android device test required** |
| Legibility | Back-row scale 0.52 with three sprites per row and status strips (Q3 of the tracker is already untested at one per row). Likely to fail the strip criteria; fallback is the acting/targeted-only strip |
| Input | Target taps on 0.52-scale back-row cells: 9 mm minimum touch target (TBD) needs a hit-area larger than the sprite |

## 8. Q7: can six-Beast capacity and the NPC cap coexist with 3×3?
**Yes.** Board size is a ceiling; party capacity and the active cap are independent numbers. A 3×3 board with party 6, active 3 and NPC cap 3 is legal but wasteful (six empty cells). Coexistence is clean if the layout shows only the cells the active cap needs.

**Staged ladder (PROPOSED, each stage needs its own approval and re-balance):**
| Stage | Cells per row | Active cap | Party | NPC cap | Gate to enter |
|---|--:|--:|--:|---|---|
| 0 VS-1 (approved, unchanged) | 1 | 3 | 6 | 3 | none |
| 1 trial | 2 | 4 | 6 | per NPC data, up to 4 | engine generalised; VS-1 playtest shows battles feel small; sim re-run; legibility test |
| 2 3×3 | 3 | 6 | 9 | per NPC data, up to 6 | Stage 1 playtest; economy/progression review; card AoE re-costing; director decision on party 9 |
| 3 full | 3 | 9 | ≥ 9 | up to 9 | only with a clear gameplay case; not recommended |

### 8a. Approved ladder (D-DES-031, director)
| Stage | Slots (per side) | Active Beasts | Party capacity | Status |
|---|---:|---:|---:|---|
| Stage 0: VS-1 | 3 (1 per row) | 3 | 6 | **in force (baseline)** |
| Stage 1: Expansion | 6 (2 per row) | 4 | 6 | future proposal, not authorized |
| Stage 2: Advanced | 9 (3 per row) | 6 | 9 | future proposal, not authorized |
Conditions: separate design, balance, technical and playtest validation per stage (gates in §8 and §9); Front → Mid → Back priority preserved; reserves in the party panel; VS-1 rules, card costs and party limits unchanged. Stage 3 (nine active) from §8 is **not** part of the approved ladder.

## 9. Implementation implications
1. **ENG (core):** generalise `rows` to cells; add parameters `slots_per_row`, `active_cap`, `party_cap` read from data; target selection within a row; reposition on a grid; replacement order; tests; balance_sim support. No change is made until approved.
2. **ART/UI (presentation, can start without approval):** build the stage and battler layout so the number of slots per row comes from server state (1–3), keep row scale 0.8/0.64/0.52 as depth only, reserve space for damage numbers, and test legibility. **VS-1 renders one slot per row.** Do not draw nine cells in VS-1.
3. **DES:** re-run NPC and progression checks on a generalised engine before any value changes; re-cost `all_*` cards; update GDD §8.3 only after approval.
4. **Data:** no change now. `player_party_cap` exists per NPC.

## 10. Decisions and questions
| ID | Question | Owner | Interim |
|---|---|---|---|
| Q-F1 | **APPROVED IN PRINCIPLE 2026-12-21 (D-DES-031).** Approve the staged ladder (§8) and its principle "board size is a ceiling, not a rule"? | director | rules stay 1 / 3 / 6 |
| Q-F2 | **UNRESOLVED.** Within a row, does the player choose the target (§4.1)? | director (design) | not needed until Stage 1 |
| Q-F3 | **UNRESOLVED.** Do columns ever carry a rule (adjacency, column cards)? | director | no: row only |
| Q-F4 | **UNRESOLVED.** Acceptable battle length and decisions per battle (target, e.g. ≤ 2 min, TBD from playtest) | director / playtest | VS-1 playtest data |
| Q-F5 | **UNRESOLVED.** Party above 6 (taming cost and pay-to-win perception) | director / client | party 6 |
| Q-F6 | **UNRESOLVED.** Is "Auto/repeat last card" acceptable if boards grow? | director | none |
The earlier "nine per side" exploration is now treated as an **intended concept under evaluation, not a rule** (KI-DES-031 replaces KI-DES-029's "file not found").

## 12. Review of ART's 3×3 mockups (H-ART-0058, `documentation/art/ui/ui_battle_3x3_{desktop,android,bg_compare}_v3.png`)
ART labels them "PROPOSED, not a combat rule, extra positions have no defined targeting, movement or AP": correct and kept. DES findings (presentation only, no rule change):
| # | Finding | DES position |
|---|---|---|
| 1 | Nine cells per side drawn with all nine occupied | Acceptable as an **exploration**. It must not appear in VS-1 screens or marketing as a rule (VS-1 = 1 slot per row, 3 active, party 6) |
| 2 | Plates show HP only; statuses, AP and turns need tap-to-inspect | **Fails** the tracker requirements (C2, GDD §14.5: statuses with remaining turns on the field). Minimum for any grid: a persistent status icon with turn badge for every Beast, or for the acting and targeted Beast plus a detail panel (Q-VFX-2). Not decided until the Android legibility test |
| 3 | Beasts overlap the cell below and cover HP plates (middle and lower cells) | Overlap hides state. Plates must stay visible; reduce sprite size or stagger cells |
| 4 | Row names Front/Mid/Back and the default target marker are absent | Required (vfx_review §6): row labels always visible, default target marked |
| 5 | Target = tap + confirm ring | Reasonable for dense boards; it adds a tap per decision, which is the cost already counted in §5. Confirm only when the choice is ambiguous |
| 6 | Beasts about 100–150 px tall on a 2340×1080 canvas; legibility "NOT tested on a real phone" | Agreed; device test is a gate (§7, §8) |
| 7 | Which axis is the row | The mockup lays rows as columns of depth (Front nearest the enemy). Keep that: it matches Front-first priority; the three cells inside a row stack vertically |
Verdict: **useful as a layout study, not approved as a direction.** Until Q-F1 is answered, ART continues to build slot-count-agnostic layouts and VS-1 shows one slot per row.

## 13. Not done
No engine run (the engine cannot place more than one unit per row); numbers in §5 are from an abstract model. No playtest, device legibility test, economy re-run or card re-costing. Nothing is approved.
