# Formation setup and confirmation (VS-1)

Owner: DES. Date: 2026-12-21. Source: director decisions D-DES-035 and D-DES-036 (answers to Q-FM1, Q-FM2, Q-FM3 (reposition part), Q-FM4, Q-FM5). Labels: **DIR** director-approved · **EXISTING** already in the approved/proposed rules before this decision · **P** new DES proposal (flagged) · **TBD** unresolved question. Server authority: the client sends a formation and renders the server's answer; every rule below is enforced in `server/packages/core` (TECHNICAL REQUIREMENT). No position bonus, stat modifier or restriction is added.

## 1. Approved VS-1 formation (DIR)
| Rule | Value | Status |
|---|---|---|
| Active Beasts per side | 3 | DIR (= EXISTING P) |
| Formation positions per side | 3: Front, Mid, Back | DIR (= EXISTING CA rows) |
| Beasts per position | 1 | DIR (= EXISTING P) |
| Party capacity | 6 (3 active + up to 3 reserve) | DIR (= EXISTING P) |
| Arrange before combat | the player chooses which active Beasts and in which position | DIR; formation is free, no row roles (EXISTING director rule) |
| During combat | positions are **locked**: no manual repositioning, no row swap, no rearrangement | **DIR, NEW** (removes Reposition in VS-1) |
| Targeting | Front → Mid → Back priority; default-target presentation as is | EXISTING CA; unchanged |
Position gives **no bonus and no stat change**; a row is target priority only (EXISTING).

## 2. Setup flow (P: DES proposal of the screens; the lock itself is DIR)
There are two moments. Both use the same formation view.
1. **Formation screen (out of battle).** Reached from the party/Beast menu. The player sees the 6 party Beasts (name, level, HP, element, "Fainted" or "Needs rest" state) and three position cells (Front, Mid, Back) plus the reserve list (up to 3, in order).
   - Assign: select a Beast, then a position cell (or drag). A Beast can occupy at most one position; assigning to an occupied cell swaps the two Beasts **in this screen only**.
   - A Beast that is not battle-ready (fainted, or not `tamed`) can be listed but **cannot** be placed in a position or in the reserve order slots used for entry.
   - **Save** stores the formation as the player's default (server-side). No cost, no cooldown, not limited by AP (out of battle).
2. **Pre-battle confirmation** (wild encounter, NPC challenge). Before the first round the server sends the formation it will use (the saved one, corrected by the rule in §4). The player may adjust it here for this battle, then presses **Confirm**. On Confirm the server validates (§5), records the formation for this battle and the battle starts. After Confirm the formation is locked.
   - Opening line: "Your formation for this battle. Positions cannot change once the battle starts." (final wording TBD; no mention of repositioning as a missing feature).
   - **Enemy preview (DIR, Q-FM4):** the view shows the encounter information **already available to the player** and reveals **no hidden enemy information and no undiscovered details**. What counts as available for each encounter type, and how an undiscovered entry is shown, are unresolved implementation details (U2).
   - **Cancel / return (DIR, Q-FM5):** before Confirm the player may **cancel** (leave the confirmation view) or **return** to the formation screen to change it. **Once the server accepts the confirmation and locks the formation, the battle proceeds under the existing encounter rules.** What cancel does to the encounter itself is unresolved (U1).
3. **No timer** for PvE setup in VS-1 (EXISTING: only PvP has a 30 s timer, and PvP is out of VS-1).

## 3. Fewer than three eligible Beasts
Eligible = battle-ready: `tamed`, HP > 0, in the party (EXISTING CR-01.1).
| Eligible count | What the player can do |
|---|---|
| 3 or more | choose any 3 for the three positions; the rest (up to 3) are reserve |
| 2 | choose which two positions to occupy (any two of Front/Mid/Back); the third stays **empty**; the server skips empty rows in targeting (EXISTING) |
| 1 | the Beast goes to any one position; two empty |
| 0 | no battle: encounter checks and NPC challenges are skipped, "Your Beasts need rest" (EXISTING CR-01.4) |
Rules: empty positions are allowed; at least 1 active Beast is required (EXISTING). The UI **suggests** an auto-fill (Front, then Mid, then Back, in party order) and the player may change it (P, convenience only). In NPC battles the player's party is capped by the NPC's `player_party_cap` (3 for all VS-1 NPCs, D-DES-016): all selected Beasts are active and there are no reserves (EXISTING).

## 4. A Beast faints in combat (DIR: its position must remain unchanged)
Existing rule CR-15 stays; this decision adds the "no movement" guarantee in plain words:
1. A Beast at 0 HP faints; it leaves combat (cannot act, be targeted or healed in battle; EXISTING).
2. **Surviving Beasts never change position.** The row does not collapse, nobody moves up or back (DIR).
3. The fainted Beast's position is **vacated**. At the next round start the position is refilled by the first battle-ready reserve in party order into **that same position** (EXISTING CR-15.2); if there is no reserve it stays empty. The refill is not a player rearrangement and gives no choice about position. (Whether the player chooses which reserve enters is EXISTING: the UI prompt of CR-15.2.)
4. **The saved formation is never changed by combat.** Faint, Switch and refill alter only the battle's own state; after the battle the player's saved default is exactly what the player saved (DIR reading of "position must remain unchanged"; confirm in Q-FM2).
5. After the battle the fainted Beast stays at 0 HP (EXISTING CA) and cannot be placed in a position until recovered.
**Fainted-Beast wording, reconciled across `combat_rules.md` CR-15, `combat_vfx_spec.md` and this file (D-DES-036).** Three separate things; none contradicts another:
| Layer | What is true | Source |
|---|---|---|
| Rules state | At the `faint` event the Beast is removed from its position at once: it cannot act, be targeted or healed. The position is vacated; nobody moves; replacement only per CR-15.2 | CR-15.1/.2/.4 |
| Battlefield presentation | The **Faint effect** plays for every Beast: desaturate to grey, sink 20–30 px, fade to 0, dust puff, about 0.8 s (`combat_vfx_spec.md` Faint row). The fade may finish after the logical removal. Afterwards nothing is drawn at the position until a reserve enters | VFX spec; vfx_review A8 |
| Party panel | A fainted **player** Beast **stays listed, visible and dimmed, labelled "Fainted"**, until recovered. It is never removed from the panel and is not lost (CA: no automatic regeneration) | vfx_review C7 |
Wording: Beasts **faint**; "defeat" is only a Tamer losing a battle. Wild and NPC Beasts use the same battlefield effect and have no party panel.
Presentation adds no mechanic.
**Switch (DIR, Q-FM1): allowed in VS-1**, provided the replacement occupies **the same formation position**. It is EXISTING CR-13 and unchanged (1 AP, the reserve enters the acting Beast's position and acts next round). A Switch never rearranges or moves any other Beast. The existing replacement mechanic (CR-15.2) is **not changed** by this decision; any change would be documented separately.

## 5. Saving and validation (TECHNICAL REQUIREMENT; ENG owns the schema)
Stored per account: `front`, `mid`, `back` (Beast id or none), `reserve` (ordered Beast ids), `updated_at`, a version counter. Validation, **always on the server**, at Save and again at Confirm / battle start:
1. Every Beast id belongs to the account, is in the party and `tamed`.
2. Beasts in positions have HP > 0; no Beast appears twice.
3. At most 3 positions occupied, at least 1; `front`/`mid`/`back` are the only position ids (no other slots exist in VS-1).
4. Party size ≤ 6, reserve ≤ 3, and ≤ `player_party_cap` in NPC battles.
5. Idempotent commands (EXISTING command sequence numbers): a repeated Confirm does not start two battles.
6. On failure the server rejects with a reason code and the saved formation is unchanged; a formation that became invalid since the last save (for example a Beast fainted) is **auto-corrected by the server** (EXISTING CR-01.3: first battle-ready reserve in party order) and **shown to the player in the confirmation view before the battle**; it is never silently changed after Confirm.
7. At Confirm the server **copies** the formation into the battle record; the battle uses only that copy. Combat commands that try to move a position (`reposition`) are rejected with a reason code (for example `formation_locked`) in VS-1. ENG chooses names.
8. `npm run validate:data` already validates NPC data: positions unique, ≤ 3 active per NPC.

## 6. NPC formations
NPCs use the **same three-position structure**: authored in data with one Beast per position (Front, Mid, Back), up to 3 active and a team of 1–6 (EXISTING, `data/npcs/`). Locked in combat like the player (their AI never repositions, EXISTING CR-22). Faint and refill follow §4. The player's side follows `player_party_cap` (3). No NPC gets a bonus for position.

## 7. Future proposals (NOT VS-1 requirements)
Six slots (2 per row, 4 active, party 6) and nine slots (3 per row, 6 active, party 9) are **future proposals**, approved only in principle as a ladder (D-DES-031; `formation_3x3_evaluation.md`): each stage needs its own design, balance, technical and playtest validation and a separate approval. Nothing here implements, tests or prepares them beyond keeping position ids data-driven where cheap. Whether in-battle repositioning returns at a later stage is an open design question, not decided.

## 8. Questions: answered and unresolved
### Answered by the director (D-DES-036, 2026-12-21)
| ID | Direction | Where applied |
|---|---|---|
| Q-FM1 | Switch allowed if the replacement occupies the same formation position; it must not rearrange or move other Beasts | §4, CR-13.5 |
| Q-FM2 | Positions stay fixed; rows do not collapse; the fainted Beast remains visible and dimmed in the party panel; battlefield fade-out stays consistent with the VFX spec | §4 table, CR-15.5 |
| Q-FM3 (reposition) | No manual repositioning, row swap or formation rearrangement in VS-1 combat; Reposition disabled | §1, CR-14 |
| Q-FM4 | Show encounter information available to the player; reveal no hidden or undiscovered enemy information | §2 |
| Q-FM5 | Player may cancel or return before confirming; once the server accepts and locks the formation the battle follows the existing encounter rules | §2 |
### Still unresolved
| ID | Question | Interim | Who |
|---|---|---|---|
| Q-FM3 (client) | Does the **client** expect in-battle formation changes? The director's direction does not answer this; it is not a client approval (GDD §19 Q-FM3 stays open) | locked in VS-1 | client (via director) |
| U1 | **What cancel does to the encounter.** Options: (a) the encounter is dismissed and the overworld continues; (b) the encounter persists as pending and re-entering shows the **same** encounter. Risk: cancel-and-reroll could let a player re-roll wild species (capture, BC value). DES leans to (b) (seeded, server-held, same encounter on re-entry) but this is a PROPOSAL, not decided. NPC challenges: does cancel make the NPC challenge again? | none; ENG must not implement a cancel that rerolls | director / ENG |
| U2 | Per encounter type (wild, NPC, POI), exactly which fields count as "available to the player", and how an undiscovered entry is shown (for example an unknown placeholder). No new reveal is allowed | show only what the overworld already shows | director / ART / ENG |
| U3 | Exact wording of the confirmation text and of the Cancel/Return buttons ("Return" = back to the formation screen; "Cancel" = leave) | placeholders | director / ART |
| U4 | Reason codes and message names for `formation_locked`, invalid formation and rejected Confirm | ENG chooses | ENG |
| U5 | Timing of the Faint effect against the logical removal and the next event (the fade may overlap the next turn) | follow the VFX spec | ENG / ART |
| U6 | Whether the player is told when the server auto-corrects a saved formation (CR-01.3) beyond showing the corrected formation | show the corrected formation | DES / ENG |
