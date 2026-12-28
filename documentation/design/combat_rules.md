# Combat Rules — Specification with Worked Examples

Owner: Game Design (DES). Task: DES-004. Implements GDD v2.1 §5.5, §7, §8 (and the battle parts of
§5.6, §6.2, §9). Engineering builds `server/packages/core/combat` (ENG-008) from this file.

## 0. Status of this document — read first
- The client approved the **system**: formation-based, turn-based card combat; three rows (Front,
  Mid, Back), with Front → Mid → Back as the default target priority; per-Beast AP; each Beast has
  its own cards; 12 elements with +25% / −20% / neutral; no regeneration after battle; Tamer Center
  and recovery items. These are marked **CA**.
- **Every number and most procedures are PROPOSED (P)** (D-09, D-10, and D-DES-005 for details added
  here). They are a development baseline to build and balance against. **They are not client
  approvals**; the client is asked to approve the model in `client_questions.md` (D-09 row).
- **TBD** items are listed in §24 with their client question.
- **TR** = implementation requirement that doesn't change mechanics.
- Where this file adds detail the GDD doesn't state, the rule is tagged **[new P]**. All [new P]
  rules are listed in §23 for review.
- Every tunable number is data (TR). Parameter names in `code` are suggestions; ENG fixes the
  schema in ENG-002 and DES fills values in DES-006.

### 0.1 Conventions (TR)
- Integer math only. `floor` = round toward zero for non-negative values (all values here are ≥ 0).
- Percentages are integers: 125 means ×1.25, so `x × 125 / 100`, floored.
- RNG: named seeded streams `combat`, `capture`, `encounter`, `ai` (TECH ARCH §5). `roll(n)` returns
  an integer in `0 … n−1`. A battle replays exactly from seed + commands.
- "Turn" = one Beast's turn. "Round" = every active Beast acting once.

### 0.2 Example Beasts used below (example values only, not roster data)
| Ref | Side/row | Element | Lv | max HP | ATK | DEF | SPD |
|---|---|---|---:|---:|---:|---:|---:|
| A | Player / Front | Flora | 5 | 52 | 13 | 10 | 12 |
| B | Player / Mid | Aqua | 5 | 50 | 12 | 11 | 9 |
| X | Enemy / Front | Aqua | 6 | 54 | 12 | 10 | 12 |
| Y | Enemy / Mid | Pyro | 6 | 48 | 14 | 9 | 15 |

A's stats come from GDD Appendix B's example species at L5 (§4.3 growth formula):
HP 40 + floor(30×4/10) = **52**; ATK 10 + floor(8×4/10) = **13**; DEF 8 + floor(7×4/10) = **10**;
SPD 9 + floor(6×4/10) = **11**; the table uses SPD 12 instead so CR-03 can show a tie.

---

## CR-01 Battle readiness and start — P
1. **Battle-ready Beast:** `tamed`, HP > 0, in the party (CA: `captured` Beasts can't battle).
2. **Party:** up to 6 tamed Beasts (`party_size` = 6). **Active:** up to 3, one per row (Front, Mid,
   Back). The rest are **reserve**.
3. **Formation at start [new P]:** the saved formation is used. If a row's assigned Beast is fainted,
   the server fills the row with the first battle-ready reserve in party order; if none, the row
   stays empty. Empty rows are allowed; at least 1 active Beast is required.
4. **No battle-ready Beast [new P]:** wild encounter checks and NPC sight challenges are skipped
   (the player can't be pulled into a battle they can't fight). NPC interaction shows "Your Beasts
   need rest" and offers no battle. Relates to Q-B3.
5. **Battle start state:** every party Beast starts with AP = `starting_ap` (2), no statuses, no
   cooldowns; HP is carried over from the overworld (CA: no automatic regeneration).
6. **Wild side:** 1 wild Beast in Front; with 15% chance (`encounter` stream, decided at encounter
   creation) 2 Beasts in Front and Mid. Wild Beasts start at full HP with `starting_ap`.
7. **NPC side:** team from NPC data (1–6 Beasts, up to 3 active, formation from data).
8. **Formation lock [DIR, D-DES-035]:** the formation the player confirms (`documentation/design/ux/formation_setup.md`) is copied into the battle; positions are **locked** for the whole battle in VS-1. The saved formation is never changed by combat. The server validates the formation at Save and at battle start. **[DIR, D-DES-036]** Before Confirm the player may cancel or return from the confirmation screen; once the server accepts the confirmation and locks the formation, the battle proceeds under the existing encounter rules. Enemy preview: only information already available to the player.
9. **Encounter persistence [DIR, D-DES-037]:** cancelling or exiting the confirmation never ends or rerolls a wild encounter: it stays persisted on the server with the same identity and the same rolled attributes (number of Beasts, species, rarity, level, battle seed); the player may resume it and confirm the formation. Lifecycle (Pending → Setup → Active → Resolved: Captured, Won, Fled, Lost or Expired), one unresolved encounter per account, expiry (leave the habitat zone or 10 minutes without Confirm, then the four-step spacing), the battle seed stored at creation, cancellation ≠ expiration, and idempotent resolution and reward settlement: **approved (D-DES-038)**, `formation_setup.md` §9.

**Example:** party [A (fainted), B, C, D]; saved formation Front A, Mid B, Back empty → A is fainted,
so Front gets the first battle-ready reserve in party order: C. Result: Front C, Mid B, Back empty;
reserve D (and A, fainted, which can't enter).

## CR-02 Layout — CA
Player Beasts on the left, enemies on the right; Front, Mid, Back rows per side.
The client renders positions sent by the server; the server's state is the truth (TR).

## CR-03 Rounds and turn order — P
1. At **round start** the server (a) fills empty rows (CR-15), (b) computes **effective SPD** for
   each active Beast: `spd × 70 / 100` if Slowed, else `spd`, (c) orders all active Beasts of both
   sides from high to low effective SPD.
2. **Ties (TR):** each active Beast draws `roll(1,000,000)` from the `combat` stream in a fixed
   order (player side Front→Mid→Back, then enemy side Front→Mid→Back); higher draw goes first.
   Draws are made only when a tie exists, so replays are deterministic.
3. The order is **fixed for the round**. SPD changes (Slow applied, Slow expired) count from the
   next round (GDD §8.7).
4. A Beast that faints before its turn, or is switched out before its turn, loses that turn.
   A Beast **switched in** mid-round acts from the next round (GDD §8.8). A Beast **placed by
   replacement** at round start (CR-15) is already in that round's order.
5. The order follows the Beast, not the row: Reposition doesn't change it.

**Example (round 1):** A 12, B 9, X 12, Y 15. Y is first. A and X tie at 12 → draws: A 731,044,
X 204,119 → A, then X. Order: **Y, A, X, B**.
**Example (round 2):** during round 1, B applied Slow to Y. Y's effective SPD = floor(15×70/100) =
**10**. Order: A/X (tie → draw again), then **Y (10)**, then B (9).

## CR-04 Structure of one turn — P
1. **Turn start**, in this order:
   a. AP regeneration (CR-05).
   b. Damage-over-time ticks (Burn, Poison; CR-11). If the Beast faints, its turn ends → CR-15, CR-18.
   c. **Stun [new P detail]:** if Stunned, the turn is skipped (no action). Steps a–b still happen.
2. **Action:** the owner (player, AI, or PvP opponent) submits exactly one legal action (CR-06).
   The server validates and resolves it.
3. **Turn end:** durations of the Beast's statuses and cooldowns of its cards go down by 1 (CR-11,
   CR-07), except those applied or started during this same turn. Then victory/defeat is checked
   (also checked after every damage event).

## CR-05 Attack Points (AP) — CA (per-Beast pools) / P (values)
> **SUPERSEDED IN PART by D-DES-097 (2026-12-28; Director "Approve steps 1-3", relayed by QA; ENG building, not yet verified):** The example below uses Basic Attack and Defend; read them as Wait (0 AP, AP kept). Level-1 attacks cost 1 AP; signatures cost 4 AP. See `design/combat/BEAST_ATTACK_IDENTITY_BUILD_SPEC_STEPS_1_3.md`.
| Parameter | Value | Name |
|---|---:|---|
| AP at battle start | 2 | `starting_ap` |
| Regeneration at the start of the Beast's own turn | +2 | `ap_regen` |
| Maximum | 6 (species may override) | `max_ap` |
| Card costs | 0–5 | per card |
| Switch / Reposition | 1 each | `switch_ap_cost`, `reposition_ap_cost` |

- AP belongs to the Beast and is spent only by that Beast's actions (CA).
- Regeneration happens at the start of each of the Beast's turns, including a stunned turn, and
  caps at `max_ap`.
- Reserve Beasts keep their AP and don't regenerate (GDD §8.5).
- **Consequence to note [new P]:** with these values a Beast has **4 AP on its first turn**
  (2 + 2). If Design wants 2 on the first turn, set `starting_ap` = 0; no rule change is needed.

**Example (A, max 6):**
| Turn | Start AP | Regen | Available | Action | Cost | End AP |
|---:|---:|---:|---:|---|---:|---:|
| 1 | 2 | +2 | 4 | 3-AP card | 3 | 1 |
| 2 | 1 | +2 | 3 | Basic Attack | 0 | 3 |
| 3 | 3 | +2 | 5 | Defend | 0 | 5 |
| 4 | 5 | +2 | 7 → **6** (cap) | 5-AP card | 5 | 1 |

## CR-06 Actions and legality — P
> **SUPERSEDED IN PART by D-DES-097 (2026-12-28; Director "Approve steps 1-3", relayed by QA; ENG building, not yet verified):** Rows Basic Attack and Defend are replaced by **Wait** (0 AP, always legal). Wait gives the "always a legal action" guarantee. See `design/combat/BEAST_ATTACK_IDENTITY_BUILD_SPEC_STEPS_1_3.md`.
On its turn, a Beast takes **one** of these actions:
| Action | AP | Available in | Legal when |
|---|---:|---|---|
| Use an equipped card | card cost | all battles | AP ≥ cost; card unlocked, equipped, off cooldown; a legal target exists |
| Basic Attack | 0 | all | always (a legal target always exists while the battle is running) |
| Defend | 0 | all | always |
| Switch | 1 | all | AP ≥ 1; at least one battle-ready reserve |
| Reposition | 1 | **not available in VS-1** (DIR, D-DES-035; CR-14 disabled) | rejected with a reason code (for example `formation_locked`) |
| Essence Capsule | 0 | wild only | capsule in inventory; collection not full; a wild Beast on the field |
| Flee | 0 | wild only | always in wild battles |

- Basic Attack and Defend guarantee that a Beast always has a legal action (GDD §8.6).
- Essence Capsule and Flee are the **Tamer's** action, taken on one of the player's Beast turns,
  and they use that Beast's turn (GDD §5.5, §8.8). They may be used on any player Beast's turn,
  so more than once per round.
- Using items (e.g. Healing Potion) in battle: **not an action in VS-1** [new P]. GDD §8.8 lists
  none; Potions and Beast Candy are used outside battle (GDD §9).
- An illegal command is rejected with a reason code; the turn doesn't advance (TR).

## CR-07 Cards — CA (own cards per Beast) / P (model)
> **SUPERSEDED IN PART by D-DES-097 (2026-12-28; Director "Approve steps 1-3", relayed by QA; ENG building, not yet verified):** Clause 2 (Always available: Basic Attack, Defend) is replaced by Wait; card fields gain `type`, `description`, `effect_words`; `apply_to` accepts `target|self|allies` for status and heal; the Special unlocks at level 10. See `design/combat/BEAST_ATTACK_IDENTITY_BUILD_SPEC_STEPS_1_3.md`.
1. **Loadout:** each species has a card list with unlock levels (P: 1, 5, 12, 20). Up to **4**
   unlocked cards equipped per Beast, chosen outside battle. No deck, no draw, no random
   availability.
2. **Always available:** Basic Attack (0 AP, element `none`, low power) and Defend (0 AP). They
   don't use an equipped slot.
3. **Card fields (P, final in DES-006):** `cost`, `element` (default: the Beast's element; standard
   attacks `none`), `target` (CR-08), `power` (0 for non-damage), `effects[]` (status, heal),
   `cooldown` (turns, default 0).
4. **Cooldown:** after use, the card is unavailable for the Beast's next `cooldown` turns. The use
   turn doesn't count down.

**Example (cooldown 2):** used on turn 1 → unavailable on turns 2 and 3 → available on turn 4.

## CR-08 Targeting — CA (priority, bypass) / P (types)
"Occupied" means a non-fainted Beast is in that row; fainted Beasts are removed from rows (CR-15).
| Target type | Who is hit / chosen |
|---|---|
| `priority` (default) | the enemy in the first occupied row Front → Mid → Back (CA). No choice |
| `any` (bypass) | the player chooses any enemy (CA: formation-bypassing) |
| `row_back` | first occupied row Back → Mid → Front |
| `all_enemies` | every enemy, resolved Front → Mid → Back |
| `self` | the acting Beast |
| `ally` | the player chooses an active ally (including self), non-fainted |
| `all_allies` | every active ally, Front → Mid → Back |

- The UI highlights valid targets and shows bypass conditions (CA).
- Wild-battle **capture** targets any wild Beast on the field (choice), not by priority.

**Examples:** enemy Front empty (fainted), Mid X, Back Y: `priority` → X; `row_back` → Y.
Enemy Front X, Mid empty, Back empty: `row_back` → X.

## CR-09 Element modifier — CA (+25/−20/0) / P (reading, D-07; table D-DES-001)
Attack element = the card's element. Defender element = the defending Beast's element.
```
attack_mod(att, def):
  if att == none                       → 100
  if def ∈ strong_against[att]         → 125   (attacker is strong)
  if att ∈ strong_against[def]         → 80    (defender is strong vs attacker: resisted)
  otherwise                            → 100
```
`strong_against` = GDD §7.4 (v1 + fixes E1–E9). Umbra↔Lux: both rows list each other, so the first
rule gives 125 both ways (CA). The engine and all UI read `data/elements/attack_table.json`
(DES-001, held until ENG-001).

| Attacker → Defender | Why | Mod |
|---|---|---:|
| Flora → Aqua | Flora strong vs Aqua | 125 |
| Flora → Pyro | Pyro strong vs Flora | 80 |
| Aqua → Terra | Aqua strong vs Terra (fix E8) | 125 |
| Terra → Aqua | Aqua strong vs Terra | 80 |
| Pyro → Aqua | Aqua strong vs Pyro | 80 |
| Volt → Terra | Terra strong vs Volt | 80 |
| Volt → Pyro | no relationship | 100 |
| Umbra → Lux and Lux → Umbra | mutual | 125 |
| Basic Attack (`none`) → Pyro | neutral card | 100 |

## CR-10 Damage — P (D-09)
GDD §8.10 formula, with the order of later modifiers made explicit [new P]:
```
base    = floor(card.power × ATK / max(1, DEF))
elem    = floor(base × attack_mod / 100)
varied  = floor(elem × variance / 100)          variance = 90 + roll(21)   (90…110, `combat` stream)
if attacker Empowered:   varied = floor(varied × 120 / 100)
if defender Guarded:     varied = floor(varied × 70 / 100)
if defender Defending:   varied = floor(varied × 50 / 100)
damage  = max(1, varied)
HP      = max(0, HP − damage)
```
- With no Empower/Guard/Defend this is exactly the GDD formula. The single final `max(1, …)` means a
  hit always does at least 1 damage, even through Defend.
- ATK is the attacker's, DEF the defender's. Multi-target cards roll variance once per target, in
  target order.
- Non-damage cards (`power` 0) skip this.

| # | Case | Steps | Damage |
|---|---|---|---:|
| D1 | A (ATK 13) Flora card power 12 → X (Aqua, DEF 10), variance 97 | 12×13/10 = 15.6 → 15; ×125 → 18; ×97 → 17 | **17** |
| D2 | Same card → a Pyro with DEF 10, variance 110 | 15; ×80 → 12; ×110 → 13 | **13** |
| D3 | A Basic Attack power 6 → DEF 10, variance 90 | 6×13/10 = 7; ×100 → 7; ×90 → 6 | **6** |
| D4 | power 4, ATK 5 → DEF 30, variance 100 | 20/30 → 0; 0; 0 → max(1, 0) | **1** |
| D5 | D1 + A Empowered; then X Guarded; then also Defending | 17 → ×120 = 20 → ×70 = 14 → ×50 = 7 | **20 / 14 / 7** |
| D6 | Umbra power 10, ATK 14 → Lux DEF 14, variance 100 | 10; ×125 = 12; 12 | **12** |
| D7 | power 4, ATK 10 → DEF 30, variance 90, defender Defending | 40/30 → 1; 1; ×90 → 0; ×50 → 0 → max(1, 0) | **1** |

## CR-11 Status effects — P (VS-1 set, values in data)
| Status | Effect | Duration (holder's turns) | Name |
|---|---|---:|---|
| Burn | at turn start lose `max(1, floor(max_hp × 6 / 100))` | 3 | `status_burn` |
| Poison | at turn start lose `max(1, floor(max_hp × 8 / 100))` | 3 | `status_poison` |
| Stun | skip next turn | 1 | `status_stun` |
| Guard | damage taken ×70/100 | 2 | `status_guard` |
| Empower | damage dealt ×120/100 | 2 | `status_empower` |
| Slow | effective SPD ×70/100 (from next round) | 2 | `status_slow` |

Timing rules [new P detail]:
1. Duration counts down by 1 at the **end of each of the holder's turns** (a skipped Stun turn
   counts). A status applied **during the holder's own turn** (e.g. a self-Guard card) doesn't
   count down at the end of that turn. At 0 it's removed (`status_expired` event).
2. Reapplying a status the Beast already has **refreshes** its duration to full; no stacking (GDD).
3. Different statuses coexist. Burn and Poison both tick at turn start (Burn first).
4. The "min 1" on DoT damage [new P] keeps low-HP Beasts from being immune.
5. All statuses end when the battle ends.

**Examples:**
- Burn on A (max HP 52): floor(52×6/100) = 3 per tick. Poison: floor(52×8/100) = 4. A Beast with
  max HP 10: floor(0.6) = 0 → **1**.
- **Burn timeline:** X burns A during round 1, after A acted. Round 2, A's turn start: −3, end
  2 left. Round 3: −3, 1 left. Round 4: −3, 0 → removed. **3 ticks, 9 damage.**
- **Self-Guard:** A uses a Guard card on its round-1 turn → no countdown at the end of that turn
  (2). Protected for the rest of round 1; round 2 turn end → 1; round 3 turn end → 0 → removed.
- **Stun:** Y stuns B (B hasn't acted in round 1). B's round-1 turn: AP regen, DoT, then skipped;
  end → 0 → removed. B acts normally in round 2.
- **Refresh:** A has Burn with 1 turn left; Burn is applied again → 3 left.

## CR-12 Defend — P
> **SUPERSEDED IN PART by D-DES-097 (2026-12-28; Director "Approve steps 1-3", relayed by QA; ENG building, not yet verified):** **Defend is removed** (replaced by Wait); Guard status is the only defensive effect. See `design/combat/BEAST_ATTACK_IDENTITY_BUILD_SPEC_STEPS_1_3.md`.
Defend (0 AP) uses the turn. Until the **start of the Beast's next turn**, damage it takes is
×50/100 (CR-10 order: after Guard). Not a status: it doesn't show a duration and isn't refreshed.
**Example:** A Defends in round 1. X acts after A in round 1 and hits A: halved. In round 2 an
enemy that acts before A also hits a Defending A: halved. At the start
of A's round-2 turn, Defend ends.

## CR-13 Switch — P
1. Cost 1 AP from the acting Beast; uses its turn.
2. The acting Beast goes to reserve, keeping its AP (after paying) and its statuses
   [new P: statuses stay but don't count down in reserve], cooldowns paused.
3. The chosen battle-ready reserve enters **the same row**. It **acts from the next round**, even
   if its SPD is higher than Beasts still to act.
4. A Beast that has been active at any point counts as a participant for EXP (CR-18).
5. **[DIR, D-DES-036] Allowed in VS-1** while formations are locked: the replacement occupies the **same formation position**; Switch never rearranges or moves any other Beast.

**Example:** B (Mid, 3 AP) switches with reserve C (2 AP, never active). B pays 1 → reserve with
2 AP. C enters Mid and doesn't act in this round. Next round C's turn start: 2 + 2 = 4 AP.

## CR-14 Reposition — P · **DISABLED IN VS-1 (DIR, D-DES-035)**
> Director decision 2026-12-21: formations are arranged before combat and locked during combat. This rule is kept below as a record and for future stages (open question, not decided); it must not be executable in VS-1 (`reposition` is rejected). Switch (CR-13) and faint refill (CR-15) are unchanged and move no position.
1. Cost 1 AP; uses the turn. The acting Beast swaps rows with the active ally in an **adjacent**
   row (Front↔Mid, Mid↔Back). Front↔Back isn't adjacent.
2. **[new P]** If the adjacent row is empty, the Beast moves into it.
3. Turn order is unchanged (CR-03.5). The moved ally doesn't lose or gain a turn.
**Example:** A (Front) repositions with B (Mid): B is now Front and the `priority` target. If B
hasn't acted this round, it still acts in its normal place.

## CR-15 Fainting and replacement — P
1. A Beast at 0 HP **faints**: it's removed from its row immediately (`faint` event), can't act and
   can't be targeted, switched in or healed in battle (GDD §8.10).
2. **Replacement [new P]:** at the **next round start**, for each empty row on a side that has
   battle-ready reserves, a reserve is placed: the player chooses (UI prompt, 30 s PvP timer;
   default = first in party order); AI and wild sides take the first in party order. Rows fill
   Front → Mid → Back. Placed Beasts act in that same round (they are in the round's order because
   placement happens before ordering).
   *Why this rule exists:* without it, reserves could never enter after their active Beasts
   fainted (Switch needs a living acting Beast), and GDD defeat ("all party Beasts fainted") could
   never be reached.
3. Fainted Beasts stay at 0 HP after battle (CA) until recovered (GDD §9).
4. **[DIR, D-DES-035] No movement:** surviving Beasts never change position when a Beast faints (rows do not collapse); the refill in item 2 is the only way a position is occupied again; the saved formation is never changed by combat.
5. **[DIR, D-DES-036] Presentation and party panel:** the battlefield Faint effect (grey, sink, fade to 0, about 0.8 s) is the same for every Beast and may finish after the logical removal in item 1; a fainted **player** Beast stays visible, dimmed and labelled "Fainted" in the party panel until recovered. The replacement mechanic in item 2 is **unchanged**; any change needs separate documentation.

**Example:** round 3, X faints. Enemy side: Front empty, Mid Y, reserve Z. Round 4 start: Z goes to
Front. Y is still at Mid. Order is computed with Z included.

## CR-16 Capture (Essence Capsule) — CA (in-battle activation, `captured` result) / P (rules, D-10)
1. Wild battles only; target one wild Beast on the field. NPC and player Beasts can never be
   captured. Disabled with a message if the collection is full (`collection_cap` = 100) or no
   capsule is owned.
2. Uses the acting Beast's turn, 0 AP. One capsule is consumed whether it succeeds or fails.
3. Chance:
   ```
   hp_percent = floor(100 × hp / max_hp)
   chance     = clamp(floor(base_capture × (200 − hp_percent) / 100), 5, 95)
   success   ⇔ roll(100) < chance          (`capture` stream)
   ```
4. **Success:** Beast created server-side as `captured` at its current level (CA); battle ends as a
   **capture victory**; other wild Beasts flee. **[new P]** The captured Beast counts as defeated
   for EXP (CR-18).
5. **Failure:** the battle continues; the next Beast in order acts.
6. Each attempt is written to `capture_log` (chance, roll) (TR).

| Case | hp / max | hp% | Raw | Chance |
|---|---|---:|---:|---:|
| base 35, weakened | 13 / 52 | 25 | floor(35×175/100) = 61 | **61%** |
| base 35, full HP | 52 / 52 | 100 | 35 | **35%** |
| base 60, nearly down | 1 / 50 | 2 | floor(60×198/100) = 118 | **95%** (cap) |
| base 3, full HP | 40 / 40 | 100 | 3 | **5%** (floor) |
Roll example: chance 61, `roll(100)` = 60 → success; = 61 → failure.

## CR-17 Flee — P
Wild battles only. Uses the acting Beast's turn. `roll(100) < 75` (`flee_percent`, `combat` stream) →
battle ends, **no rewards** (no EXP, no BC). Failure → battle continues. Not available against NPC
Tamers or in PvP.

## CR-18 End of battle, rewards and EXP — P
| Result | Condition | Outcome |
|---|---|---|
| Victory | all enemy Beasts fainted, or a capture succeeded | rewards below |
| Defeat | all of the player's party Beasts fainted (active and reserve) | CR-19 |
| Fled | successful Flee | no rewards |
| Draw (wild only, **director-approved D-DES-087; NOT implemented**) | round 40 finished with no winner | no rewards; details in `combat/wild_round_cap_spec.md` |
Checked after every damage event and at turn end. The first condition met ends the battle at once.

**EXP (GDD §6.2):**
```
exp_per_enemy = floor(enemy_level × species.exp_yield / 5)       per defeated (or captured) enemy
total         = sum over defeated enemies
```
**Split (D-DES-095, Director "Approve EXP rules", 2026-12-28; supersedes the equal split among survivors; IMPLEMENTATION BY ENG, not yet verified by DES):**
```
r_i   = rounds the Beast was on the field at a round start, counted until its first faint
R     = rounds of the battle
w_i   = max(25, floor(100 × r_i / R))                                 (integer percent)
exp_i = total × w_i / Σw       integer, largest-remainder rounding (ties: lower uid); Σ exp_i = total
```
Participants: a player Beast that **fainted** after being on the field at a round start (always at least the floor,
even if knocked out in round 1 before acting), or a **surviving** Beast on the field at 2+ round starts that acted at
least once. Reserves that never entered, and survivors with fewer than 2 rounds or no action, get nothing. Defeat, flee, PvP:
no EXP (unchanged). Wild and NPC identical. Wild Beasts that fled after a capture give no EXP. Worked examples
(pool 60, R = 6): two Beasts, one KO in round 2 → 45 / 15; three Beasts → 31 / 8 / 21. If nobody qualifies (e.g. the battle ends in round 1) the pool is split equally among the surviving Beasts that entered. Full text: `exp_sharing_proposal.md`.
**The "N = participants not fainted" formula and the X-cases below that assume it are the PREVIOUS rule (Option A) until the
cases are re-derived; where they differ, this block wins.**
```
(old formula, kept for the record)
share         = floor(total / N)     N = participants not fainted at the end
```
Previous rule: fainted participants got nothing; remainders were discarded.
BC rewards: DES-008. Tamer battles also give quest progress and `defeated` flags (GDD §5.4).

| Case | Steps | Each gets |
|---|---|---:|
| 1 enemy L6, yield 50; A and B survive | 6×50/5 = 60; 60/2 | **30** |
| 1 enemy L7, yield 45; 2 survive | 7×45/5 = 63; 63/2 = 31.5 | **31** |
| 2 enemies (60 + 63); 3 survive | 123/3 | **41** |

**Option A edge cases (director retained Option A on 2026-12-21; B and C are not implemented; P).**
Reasoning: A pays only Beasts that are still standing, so fainting costs EXP and protecting Beasts matters; it is simple to
explain and to audit in the ledger, and the sim (`progression_balance_review.md` §2) shows rule C creates risk-free
power-levelling while B differs little from A in wild fights.

| # | Case | Rule | Example (enemy EXP total T, N recipients) |
|---|---|---|---|
| X1 | **One survivor** | N = 1; that Beast gets the whole total | T = 123 → **123** |
| X2 | **Several survivors** | `floor(T / N)` each; remainder discarded, never carried over | T = 100, N = 3 → **33** each (1 lost) |
| X3 | Participant switched out and alive | still a participant and a survivor, counts in N | A out, Z in, B stays: N = 3 |
| X4 | Participant fainted (even if it dealt the last hit or killed earlier enemies) | gets nothing; not in N | A faints, B, Z live: N = 2 |
| X5 | Reserve that never entered | not a participant; not in N | 6 Beasts, 3 fielded: N ≤ 3 |
| X6 | Capture victory | the captured enemy counts as defeated for T; the captured Beast itself gets nothing; survivors split T | T = 140, N = 2 → **70** |
| X7 | T < N | everyone gets 0 | T = 2, N = 3 → **0** |
| X8 | A survivor at the level cap (30) | still counts in N; its share is lost (**N14**, open alternative: exclude capped Beasts from N) | L30 + two others, T = 90 → 30 each, 30 lost |
| X9 | Defeat, Flee, PvP, disconnect timeout | no EXP at all (EXP is paid once, at victory) | 0 |
| X10 | Two enemies, one defeated, one captured | both count in T | T = 60 + 63 |
| X11 | At least one survivor at every victory | a victory needs a living Beast (the last player Beast fainting is a defeat at once; capturing needs a living active Beast), so **N ≥ 1** | never divide by 0 |
| X12 | Level-ups | EXP is applied after the battle; stats do not change mid-battle; the loop of CR-18 applies | – |

**Levelling (GDD §6.2, detail in DES-007):** `exp_to_next(L) = 20 + 6 × L²` (L1 → 26, L2 → 44).
A L1 Beast with 20 EXP gains 41 → 61; 61 − 26 = 35 → **L2 with 35/44**. Multiple level-ups in one
award are applied in a loop. **[new P]** On level-up, current HP rises by the max-HP increase
(e.g. L5 → L6: max HP 52 → 55, current 30 → 33); a fainted Beast stays at 0.

## CR-19 After battle — CA / P
- **HP persists** (CA: no automatic regeneration). AP, statuses, cooldowns and Defend reset (P).
- **Defeat (P):** the Tamer returns to the last Tamer Center visited; fainted Beasts stay at 0 HP;
  no Beasts, BC or BE are lost.
- Return to the saved overworld position; 2 s of no encounter checks and NPC sight immunity (GDD §5.6).
- Recovery: Tamer Center (P: 2 min per fainted Beast, 30 s per damaged Beast), Healing Potion
  500 BC (CA price; P: 30% max HP, e.g. 52 → +15), Beast Candy ₱350 full restore (CA).

## CR-20 Persistence and disconnects — TR
- The server persists a snapshot (state + RNG stream positions + `seq`) after every resolved action.
- On reconnect the client resumes from the snapshot.
- Wild battle disconnected > 10 min → ends as Fled (P).
- **[D-DES-037]** A wild encounter that is only pending or in setup is persisted: disconnect does not delete or reroll it; expiry rules in `ux/formation_setup.md` §9 (approved, D-DES-038: leaving the habitat zone or 10 minutes without Confirm; resolution and reward settlement are idempotent).
- NPC battle on disconnect (P): kept until reconnect; the NPC doesn't act out of turn.

## CR-21 PvP differences — P (D-27); matchmaking/ranking/rewards TBD (Q-M1)
Same rules as above (CA). No Capsule, no Flee. Turn timer 30 s; on timeout the Beast Defends;
3 consecutive timeouts = forfeit. 60 s reconnect window, timer keeps running. Commands carry battle
ID + sequence number; stale or duplicate commands are rejected.

## CR-22 AI — P (ENG-009 builds the profiles)
Wild Beasts use `aggressive`; NPC Tamers use the profile in their data (`aggressive`, `defensive`,
`elemental`). AI chooses only from `legalActions` and uses the `ai` stream. Wild Beasts never flee
or switch in VS-1 [new P].

## CR-23 Healing in battle (support cards) — P
`heal = floor(max_hp × heal_percent / 100)`, capped at max HP. Can't target fainted Beasts.
**Example:** heal_percent 25 on A (max 52, HP 40): floor(13) = 13 → 52 (capped from 53).

---

## 22. Parameters ENG should read from data (names are suggestions)
`party_size` 6 · `active_slots` 3 · `starting_ap` 2 · `ap_regen` 2 · `max_ap` 6 · `switch_ap_cost` 1 ·
`reposition_ap_cost` 1 · `variance_min` 90 · `variance_max` 110 · `defend_percent` 50 ·
`flee_percent` 75 · `wild_two_chance_percent` 15 · `capture_min` 5 · `capture_max` 95 ·
`collection_cap` 100 · statuses per CR-11 · `element_mods` 125/80/100 (CA) · `exp_divisor` 5 ·
`exp_to_next` (20, 6) · `level_cap` 30 · `card_slots` 4 · `pvp_turn_seconds` 30 ·
`pvp_timeout_forfeit` 3 · `pvp_reconnect_seconds` 60 · `wild_disconnect_minutes` 10.

## 23. Rules added by this spec — [new P], for director/client review (D-DES-005)
| # | Rule | Where |
|---|---|---|
| N1 | Fainted Beasts in the saved formation are replaced from reserve at battle start | CR-01 |
| N2 | No encounters / NPC battles while the player has no battle-ready Beast | CR-01 |
| N3 | Stun still allows AP regen and DoT; the turn is skipped | CR-04 |
| N4 | First turn has 4 AP with current values (consequence, not a new value) | CR-05 |
| N5 | Items not usable in battle in VS-1 | CR-06 |
| N6 | Order of Empower → Guard → Defend after variance; one final `max(1, …)` | CR-10 |
| N7 | Status timing: count down at the holder's turn end, not in the turn applied; DoT min 1 | CR-11 |
| N8 | Switched-out Beasts keep statuses, paused | CR-13 |
| N9 | Reposition into an empty adjacent row | CR-14 (**disabled in VS-1**: vector now expects rejection, D-DES-035) |
| N10 | Faint replacement at next round start | CR-15 |
| N11 | A captured Beast gives EXP as if defeated | CR-16, CR-18 |
| N12 | Level-up raises current HP by the max-HP gain | CR-18 |
| N13 | Wild Beasts never flee or switch | CR-22 |
| N14 | A survivor at the level cap still counts in N (its share is lost); alternative: exclude capped Beasts. Not decided | CR-18 X8 |
| N15 | EXP is paid once, at victory only; none for defeat, flee, PvP, timeout | CR-18 X9 |

## 24. TBD and client dependencies
| Item | Question | Effect on this spec |
|---|---|---|
| Element fixes E1–E9; Umbra/Lux review | Q-C1 | CR-09 uses GDD §7.4 meanwhile |
| Card acquisition beyond level unlock | Q-C2 | CR-07 assumes level unlock only |
| Initial purchase needed before capture | Q-B3 | CR-01.4 |
| Level cap | Q-B4 | CR-18 levelling stops at 30 |
| PvP matchmaking, ranking, rewards | Q-M1 | CR-21 covers the battle only |
| Combat model approval | D-09 / D-10 (`client_questions.md`) | Whole spec stays PROPOSED |

## 25. Test vectors for ENG-008 (all from the examples above)
| ID | Input | Expected |
|---|---|---|
| T-ORD-1 | SPD A12 B9 X12 Y15; tie draws A 731044, X 204119 | Y, A, X, B |
| T-ORD-2 | Y Slowed (SPD 15) | effective 10 |
| T-AP-1 | A 4 turns: 3-cost, 0, Defend, 5-cost | end AP 1, 3, 5, 1; turn 4 available 6 |
| T-ELM-1 | pairs in CR-09 table | 125, 80, 125, 80, 80, 80, 100, 125/125, 100 |
| T-DMG-1…7 | D1–D7 | 17, 13, 6, 1, 20/14/7, 12, 1 |
| T-STS-1 | Burn, Poison on max HP 52; Burn on max HP 10 | 3, 4, 1 |
| T-STS-2 | Burn timeline | 3 ticks, 9 damage, removed after round 4 |
| T-STS-3 | Self-Guard on round 1 | active through round 3 turn end |
| T-CAP-1…4 | CR-16 table | 61, 35, 95, 5 |
| T-CAP-5 | chance 61, roll 60 / 61 | success / failure |
| T-EXP-1…3 | CR-18 table | 30, 31, 41 |
| T-EXP-4 | X1: one survivor, T = 123 | 123 |
| T-EXP-5 | X2: T = 100, three survivors | 33 each, 1 discarded |
| T-EXP-6 | X4: A faints after dealing the last hit; B, Z live; T = 60 | 30 each for B, Z; 0 for A |
| T-EXP-7 | X6: capture victory, T = 140, two survivors | 70 each; captured Beast 0 |
| T-EXP-8 | X7: T = 2, three survivors | 0 each |
| T-EXP-9 | X8: L30, L12, L9 survive, T = 90 | 30 each; the L30 share is lost (N14) |
| T-LVL-1 | L1, 20 EXP, +41 | L2, 35 EXP |
| T-CD-1 | cooldown 2 used turn 1 | unavailable turns 2–3, available turn 4 |
| T-HEAL-1 | 25% heal on 40/52 | 52 |
| T-REP-1 | X faints in round 3, reserve Z | Z in Front at round 4 start, acts in round 4 |

## Change log
| Date | Change |
|---|---|
| 2026-12-21 | DES-004: created |
| 2026-12-21 | D-DES-035: formation locked in combat; Reposition (CR-14) disabled in VS-1; CR-01.8 and CR-15.4 added; vector N9 now expects rejection. Director decision, no client-approved item changed |
| 2026-12-21 | D-DES-036: Switch allowed (same position, CR-13.5); CR-15.5 faint presentation reconciled with the VFX spec and the party panel; CR-01.8 cancel/return and enemy preview. Replacement mechanic unchanged. Director decisions |
| 2026-12-21 | D-DES-037: CR-01.9 encounter persistence after cancel (director); CR-20 pending encounters persisted; lifecycle values proposed. No combat value changed |
| 2026-12-21 | D-DES-038: encounter lifecycle values approved (CR-01.9, CR-20); idempotent resolution required; U2/U6 behaviour approved. No combat value changed |
