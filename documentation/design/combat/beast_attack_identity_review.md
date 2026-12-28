# DES review of BEAST_ATTACK_IDENTITY_v2 (Hiraya-Phaser `claude/sleepy-johnson-94tfy2` @8f1c5ba) — 2026-12-28

Status: **REVIEW ONLY. The proposal is PROPOSED and nothing here approves or builds it.** Not sent to ENG (QA's instruction). Checked by DES against the GDD, `combat_rules.md`, `data/` and the engine types/`engine.ts` on this branch; the AP simulation below was run by DES (scratch script, a deliberately simple one-Beast model).

## 1. What changes in the rules documents if approved
| Document | Change |
|---|---|
| GDD §8.6 | "Always available: Basic Attack and Defend" is in the **P** part (proposed value table) → removable with approval. **But the card category list ("standard, elemental, defensive, support, formation-bypassing, other") is marked CA.** Replacing it with Physical/Skill/Defence/Special needs the Director's approval as a change to a CA list. DES recommendation: keep `category` in data unchanged and add the new `type` as a display grouping only. |
| GDD §8.8 (actions) and §8.12 (PvP timer) | "Defend" is one of the Beast's actions; §8.12: "on timeout the Beast Defends" → becomes **Wait** (new default). |
| GDD §6.2 | card unlock levels P 1/5/12/20 → 1/5/8/12/15/20/25. |
| CR-05 | The worked AP example uses Basic Attack and Defend: rewrite. |
| CR-06 | Rows Basic Attack and Defend removed, add **Wait**; the "always a legal action" guarantee moves to Wait. |
| CR-07 | "Always available" clause and the unlock levels. |
| CR-12 | Defend (−50 % until next turn) disappears; its job moves to Defence cards (Guard statuses already exist). |
| Engine / tests | The `basic_attack` command and every test, replay and AI profile that uses it; stored battles that contain it need a compatibility rule (ENG). |
| Cards, species data | 24 existing cards + up to 40 new; NPC rosters already name cards per entry (`data/npcs/*.json`) and must be updated to new card ids. |

## 2. Facts checked against the data and engine
- **Level 1 cards:** all 8 species already have a level-1 card costing 1–2 AP with no cooldown (read from `data/beasts/*` and `data/cards/*`). So v2's "Level 1 Physical ≤ 2 AP, no cooldown" needs **no data change**.
- **Existing level-12 cards** (max cost 3): Mudhorn `card_ground_stomp` (all enemies, cd 1), Scalewall `card_echo_plate`, Glimmerbat `card_rune_boon` (all allies Empower, cd 2), Stinkbloom `card_bloom_haze` (all allies heal, cd 1). Some could grow into the signatures (v2 says so); no card today costs more than 3 AP, though CR-05 allows 0–5.
- **Level-curve figures in v2 are right:** EXP to level 12 = Σ(20 + 6L²) for L = 1…11 = 3,256 (v2: "about 3,300"); level 10 = 1,890 (19 wins ≈ 58 % of 33); level 25 = 29,880 (v2: "about 30,000"). The EXP sharing change (D-DES-095) does not change the pool.
- **Engine model for the signatures** (`CardDef`: one `target`; effects `status` with `apply_to: target|self`, and `heal` applied to the card's targets only):
  - Fit today: **Mudhorn** (all enemies + Guard on self), **Hoodfang** (any enemy + Poison), **Sailback** (all enemies + Slow), **Sparkeel** (priority + Stun), **Scalewall** (all allies Guard + Empower on self).
  - **Do not fit (need an engine extension, ENG):** **Stinkbloom** (damage/poison all enemies **and heal itself**: `heal` has no `apply_to: self`); **Sprigdeer** (damage all enemies **and heal the team**); and a third one QA's note did not list, **Glimmerbat** (heavy strike on one enemy **and Empower the whole team**: statuses support only `target` or `self`, not "all allies"). Proposed minimum extension: `apply_to` accepts `self` and `allies` for both `status` and `heal`; deterministic, tests required. Until then those three cannot ship as written.

## 3. AP simulation with Wait (DES-run, simple greedy model)
Rules as in CR-05: AP 2 at start, +2 at the start of each own turn (4 on turn 1), cap 6; Wait keeps AP; Physical 2 AP no cooldown; one Special; Skill ignored (conservative); 18 turns.
| Policy | Result (S = Special, P = Physical, W = Wait) |
|---|---|
| Always spend (never Wait) | `KKPPPPPPPPPPPPPPPP`: the **Special is never cast** (0 in 18 turns) |
| Save for the Special, Special 5 AP, cd 2 | `WSPWSPWWSPWSPWWSPW`: 5 Specials, **8 Waits of 18 turns (44 %)** |
| Same, cd 3 | 4 Specials, 6 Waits (33 %) |
| Special 4 AP, Physical 2 AP, cd 2 | 6 Specials, 6 Waits (33 %) |
| Special 5 AP, **Physical 1 AP**, cd 2 | 6 Specials, 5 Waits (28 %) |
| Special 4 AP, **Physical 1 AP**, cd 2 | `SPPSPPSPP…`: 6 Specials, **0 Waits** |
Findings: (a) v2's claim "no dead turns" is false in its own numbers: **Wait is a dead turn**, and a 5 AP Special with 2 AP Physicals makes a third to nearly half of a Beast's turns Waits. (b) Without Wait the Special is unreachable, as v2 says. (c) The lever is the AP economy, a P value: Special at **4 AP** with a **1 AP** Physical removes the dead turns in this model. Three species already have a 1 AP level-1 card (Sailback, Sparkeel, Stinkbloom). Values here are PROPOSED, not decided.

## 4. DES position on the 5 decisions (section 11 of v2)
1. **Remove Basic Attack and Defend, add Wait:** yes, **only together with an AP-economy decision** (section 3); also change the timeout default to Wait; Defence cards must give each species a cheap self-guard (today 4 defensive cards exist for 8 species).
2. **Rarity changes identity, not damage:** yes. Rarity already adds +0/5/10 % stat budget (P).
3. **Level 8 choice permanent:** yes. (Consistent with v2's library: the chosen card stays in the library; the unchosen one is never unlocked, so a respec rule is a separate, later question.)
4. **Signature at level 10:** yes for testing (19 wins instead of 33), and the "set Beast level" tool must exist **only in test builds, never release, with server checks**. Note level 10 is also the first harvest tier (CA); no conflict, just a coincidence to remember.
5. **Floating damage number after a hit:** yes (cards stay numberless). Accessibility: keep the "Strong/Resisted" words.

## 5. Other risks and gaps
- **Content volume and art cost** (risks #1 and #3): 40 new cards with artwork, text, balance. Recommend building **steps 1–3 only** (hide numbers, Wait, 8 signatures) and gating 4–5 on playtest evidence.
- **Reads as "no numbers" but `power` still exists server-side:** fine; the client must not receive it (v2 §9), and the existing card screen and journey tests that show "Power" need updating.
- **Existing Beasts and saved loadouts** need the migration v2 promises; test with real saved data.
- **NPC and wild parity:** NPC rosters list `cards` explicitly; the new loadouts must be defined per roster entry.
- **Wait and the turn order / AI:** `aggressive` AI must learn when to Wait; ENG.

## 6. What the Director still must decide
1. Approve the five decisions, **each separately** (my positions above; none is approved by this review).
2. **AP economy:** Special at 5 AP (44 % Waits in the sim), Special at 4 AP, Physical at 1 AP, or `ap_regen` 3? (Recommend Special 4 AP and level-1 Physical 1–2 AP; DES to re-run the sim for the chosen values.)
3. **Change the CA card-category list**, or keep the categories and add Type only for display (recommend the latter).
4. **Approve the engine extension** for Stinkbloom, Sprigdeer and Glimmerbat (heal/status to self or all allies in the same card), or redesign those three signatures to fit today's engine.
5. **Scope and order:** steps 1–3 for VS-1, steps 4–5 later (recommended)?
6. **Art credits** for new card artwork (typed approval in the ART session).
