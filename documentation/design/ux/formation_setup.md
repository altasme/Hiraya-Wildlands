# Formation setup and confirmation (VS-1)

Owner: DES. Date: 2026-12-21. Source: director decision D-DES-035. Labels: **DIR** director-approved · **EXISTING** already in the approved/proposed rules before this decision · **P** new DES proposal (flagged) · **TBD** unresolved question. Server authority: the client sends a formation and renders the server's answer; every rule below is enforced in `server/packages/core` (TECHNICAL REQUIREMENT). No position bonus, stat modifier or restriction is added.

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
   - The confirmation view shows what is EXISTING about the enemy (e.g. the Beast already visible in the overworld); how much more is revealed is **TBD (Q-FM4)**.
   - The player can **not** cancel the encounter from this screen unless the director decides otherwise (Q-FM5); EXISTING rules for fleeing (wild battles only, an in-battle action) are unchanged.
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
Presentation: the fainted player Beast stays dimmed in the party panel (EXISTING vfx C7); the position shows empty or the incoming reserve. No other cue is added.
**Switch** (1 AP, a reserve enters the acting Beast's position and acts next round) is EXISTING and **unchanged**; it does not move any position (Q-FM1 asks the director to confirm).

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

## 8. Unresolved questions (not decided; defaults only)
| ID | Question | Default until answered | Who |
|---|---|---|---|
| Q-FM1 | Is **Switch** (reserve enters the same position, 1 AP) still allowed in VS-1? | Yes (EXISTING, it moves no position) | director |
| Q-FM2 | Does "its position must remain unchanged" mean (a) survivors never move and the saved formation is untouched, as written in §4, and (b) CR-15 refill into the same position stays? | Yes to both | director |
| Q-FM3 | The client's GDD stresses "formation management"; locking positions in combat is a **director** decision, not a client-approved item. Does the client expect in-battle formation changes? | Locked in VS-1 | client (via director) |
| Q-FM4 | How much of the enemy team is shown at the confirmation step? | Only what the overworld already shows | director |
| Q-FM5 | May the player cancel an encounter at the confirmation step? | No | director |
