# Formation setup and confirmation (VS-1)

Owner: DES. Date: 2026-12-21. Source: director decisions D-DES-035, D-DES-036, D-DES-037 (U1 encounter persistence) and D-DES-038 (approval of the §9 lifecycle, U2, U3–U5, U6) (answers to Q-FM1, Q-FM2, Q-FM3 (reposition part), Q-FM4, Q-FM5). Labels: **DIR** director-approved · **EXISTING** already in the approved/proposed rules before this decision · **P** new DES proposal (flagged) · **TBD** unresolved question. Server authority: the client sends a formation and renders the server's answer; every rule below is enforced in `server/packages/core` (TECHNICAL REQUIREMENT). No position bonus, stat modifier or restriction is added.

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
   - **Enemy preview (DIR, Q-FM4):** the view shows the encounter information **already available to the player** and reveals **no hidden enemy information and no undiscovered details**. **Approved (D-DES-038, U2):** the view shows **only the information visible in the first battle frame**. It never reveals hidden reserves, undisclosed stats, cards, rarity, capture chance or rewards. An unknown entry appears as a **silhouette with a question mark**. Field list in §8.
   - **Cancel / return (DIR, Q-FM5):** before Confirm the player may **cancel** (leave the confirmation view) or **return** to the formation screen to change it. **Once the server accepts the confirmation and locks the formation, the battle proceeds under the existing encounter rules.**
   - **Encounter persistence (DIR, U1, D-DES-037):** cancelling or exiting does **not** end the encounter. The encounter stays persisted on the server; returning to it presents the **same** wild Beast and the **same encounter identity**; cancelling never generates a new encounter and never rerolls species, rarity, level, number of Beasts or any other attribute. The player may resume the same encounter and go on to confirm the formation. Lifecycle in §9.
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
6. On failure the server rejects with a reason code and the saved formation is unchanged; a formation that became invalid since the last save (for example a Beast fainted) is **auto-corrected by the server** (EXISTING CR-01.3: first battle-ready reserve in party order) and **shown to the player in the confirmation view before the battle** (**approved U6, D-DES-038**: the corrected formation is displayed, the changed position is highlighted, a neutral explanatory line is shown, and the **player must confirm it**); the formation is never silently changed and never altered after Confirm.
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
| U1 | ~~What cancel does to the encounter~~ **ANSWERED by the director 2026-12-21 (D-DES-037): the encounter persists; same Beast and identity on return; no reroll.** The lifecycle and expiry rules in §9 are **approved (D-DES-038)** | persistence as decided | approved in §9; ENG must not implement a cancel that rerolls |
| U2 | Per encounter type (wild, NPC, POI), exactly which fields count as "available to the player", and how an undiscovered entry is shown (for example an unknown placeholder). No new reveal is allowed | show only what the overworld already shows | director / ART / ENG |
| U3 | Exact wording of the confirmation text and of the Cancel/Return buttons ("Return" = back to the formation screen; "Cancel" = leave) | placeholders | director / ART |
| U4 | Reason codes and message names for `formation_locked`, invalid formation and rejected Confirm | ENG chooses | ENG |
| U5 | Timing of the Faint effect against the logical removal and the next event (the fade may overlap the next turn) | follow the VFX spec | ENG / ART |
| U6 | Whether the player is told when the server auto-corrects a saved formation (CR-01.3) beyond showing the corrected formation | show the corrected formation | DES / ENG |
### Separate item kept open: client expectation about in-battle formation changes
**Q-FM3 (client)** is a **client-facing** question, independent of every direction above: does the client expect any in-battle formation change (repositioning, row swap)? It is **unanswered** and is not answered by the director's VS-1 decision. **The VS-1 implementation decision stays: no manual repositioning** (D-DES-035/036). GDD §19 Q-FM3 carries the question.

### Defaults for U2–U6: **APPROVED by the director 2026-12-21 (D-DES-038)**
U2 (field list), U3, U4, U5 and U6 are approved as recommended below. U2 and U6 were class **D**, now decided; the remaining items are implementation-level (class **I**) and ENG/ART execute them. The table keeps the proposal wording as the approved text.
Class: **D** = needs director approval (design/content/behaviour); **I** = implementation-level clarification (ENG/ART decide, DES checks).
| ID | Recommended default | Class | Why this class |
|---|---|---|---|
| U2 preview fields | Show exactly what the first battle frame already shows for the enemy side and nothing more. **Wild:** the Beast(s) as they will appear (portrait or sprite), species name, level, number of Beasts (1 in VS-1; the field stays so a later rule can show 2). **NPC:** the NPC's name and portrait and the Beasts that would be on stage at round 1 (up to 3 active) as the battle shows them. **Never shown:** reserve or bench Beasts of an NPC, stats, equipped cards, rarity, capture chance, HP beyond what the battle plates show, loot, rewards, hidden POI conditions. An undiscovered or unknown entry is shown as an **unknown silhouette with "?"** (final look I). No new reveal beyond the battle screen | **D** (content that is revealed) for the field list; **I** for the unknown-entry visual | what a player may know before a fight is a design decision; how "?" looks is art/UI |
| U3 wording | Title "Your formation". Line "Positions cannot change once the battle starts." Buttons: **Fight** (Confirm), **Edit formation** (Return), **Not now** (Cancel; for a wild encounter add "The Beast will still be here."). Final English and Filipino copy to be set with the localisation pass | **I** (copy); **D** only if the director wants to own the final strings | text, no rule |
| U4 reason codes | snake_case, consistent with ENG's existing codes (`formation_locked`, `battle_not_started`, `not_found`): add `formation_invalid`, `beast_not_battle_ready`, `beast_duplicate`, `too_many_active`, `no_active_beast`, `party_cap_exceeded`, `encounter_not_found`, `encounter_expired`. DES maps each to a UX text in `ux/README.md` after ENG lists the final set | **I** | internal API naming |
| U5 Faint timing | The state change applies at the `faint` event (immediate, CR-15.1); the Faint effect (about 0.8 s) never blocks input and may overlap the next event; a **refill** cue waits until the vacated position's fade ends, so two Beasts are never visible in one position; no hidden state change | **I** (ENG/ART), DES requirement as stated | presentation timing |
| U6 auto-correction | The confirmation view shows the corrected formation and one neutral line, e.g. "Your formation was adjusted: PH X is fainted, PH Y took its place.", with the changed position highlighted. No change is ever made after Confirm | **D** for showing/telling the player (behaviour the player sees); **I** for the exact copy | it is player-visible behaviour, small |
**Status:** U1 lifecycle (§9), U2 field list and U6 behaviour: **approved**. U3 wording (use the proposed strings), U4 codes (snake_case consistent with ENG conventions), U5 timing (Faint state applies immediately, the fade never blocks input, the refill cue waits for the fade): **approved as recommended**. Still implementation-level: the look of the unknown silhouette, final localised copy, the final code list (ENG lists it; DES maps UX texts). **U6 addition:** the player must confirm the corrected formation; nothing changes silently.

## 9. Encounter persistence and lifecycle (**APPROVED by the director, D-DES-037 principle and D-DES-038 values**)
Principle (DIR): a cancelled or exited confirmation never loses or rerolls the encounter. The rules below are **approved** (D-DES-038).
**Applies to:** wild habitat encounters (a new random event, so persistence prevents rerolling). **NPC challenges and POI fixed encounters** are deterministic authored content: cancel leaves their state unchanged (no flag, no use), so the same NPC/POI is simply available again. EXISTING.
1. **Identity.** On a successful encounter check the server creates one pending encounter with a stable **encounter id** and stores everything that was rolled: habitat, number of Beasts (always 1 in VS-1: no two-Beast roll is made, KI-DES-043; the stored field stays so a later rule can use it), species, rarity, level, and the **battle RNG seed** (so a cancelled-and-resumed encounter plays out from identical inputs; the seed is not drawn at Confirm). Nothing is rolled again at resume.
2. **States (approved):** `pending` (created, shown) → `setup` (confirmation open) → `active` (server accepted Confirm, formation locked, battle exists) → `resolved`, with exactly one outcome: **Captured, Won, Fled, Lost or Expired**. Only these five outcomes exist.
   **Cancellation is not expiration (explicit):**
   | | Cancellation | Expiration |
   |---|---|---|
   | Trigger | the player cancels or exits the confirmation (`setup`) | the player leaves the habitat zone, or 10 minutes pass without Confirm (`pending`) |
   | Result | the encounter **returns to `pending`**; it is **not consumed and not resolved** | the encounter is **resolved as Expired** |
   | Reroll | never | n/a: a later check is a new encounter |
   | Rewards, EXP, defeat | none | none |
   | Counters | pity and step counters unchanged | the four-step spacing applies afterwards (item 5) |
   | Timer | the 10-minute clock keeps running from creation (cancelling does not reset it) | n/a |
3. **One at a time.** An account holds at most one unresolved encounter; while it exists no new habitat encounter check runs and the pity and step counters do not change (no reroll, no refund).
3b. **Counters (approved):** pity and encounter-step counters stay unchanged while an encounter is unresolved.
4. **Resume.** The client may reopen the same encounter (and only that one) from `pending` and proceed to formation confirmation; the formation can be edited again before Confirm (saved default unchanged until the player saves).
5. **Expiry (approved):** a `pending` encounter expires, with no rewards, EXP or defeat, when (a) the player leaves the habitat zone it was created in, or (b) **10 minutes** pass without Confirm (aligned with the existing `wild_disconnect_minutes` = 10), or (c) the player starts another conflicting activity the server defines (NPC challenge). Disconnect and logout do not expire it before (b). An expired encounter follows the existing four-step spacing rule: no encounter check in the first 4 steps after it, as after a battle (approved).
6. **After Confirm** the existing encounter rules apply unchanged: capture, flee, defeat, disconnect (CR-20: wild battle disconnected more than 10 minutes ends as Fled). Resolution closes the encounter; resolved encounters are kept for the history/audit trail, not reused.
7. **Server-only truth.** The client sends a resume or cancel command with the encounter id; it never supplies attributes. Repeated commands are idempotent.
7b. **Idempotent resolution and reward settlement (REQUIRED, approved):** an encounter resolves **exactly once**. Resolving it, settling its EXP, BC and capture results, and marking it resolved happen in one atomic server transaction keyed by the encounter id; a repeated or concurrent resolve (retry, reconnect, double command) returns the stored outcome and **pays nothing twice**. A resolved encounter can never be resumed, resolved again or paid again.
8. **Seed (approved):** the battle seed is stored at encounter creation and preserved unchanged through any number of cancel and resume cycles.
9. **Still implementation-level:** notification wording when an encounter expired; telemetry fields; storage and cleanup of resolved encounters. A pending encounter is **not** resumable after the player changes habitat zone (rule 5a).

**Wording correction 2026-12-22 (D-DES-067):** §9 item 1 and the U2 wild preview field no longer mention a 15 % two-Beast roll; the value is always 1 in VS-1. Wording only: the lifecycle, identity, states, expiry values, seed rule and U2 field list are unchanged, and runtime behaviour is unchanged (the server never made the roll).
