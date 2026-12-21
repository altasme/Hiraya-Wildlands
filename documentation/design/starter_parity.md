# Starter parity pass and guided first battle (DD-2, D-DES-040)

Owner: DES. Date: 2026-12-21. Director authorisation: "DD-2 APPROVED TO PROCEED" (propose adjustments; do not promote to CLIENT-APPROVED; the director reviews before anything is final).
**Status: every change below is PROPOSED. Nothing in `data/` was edited.** The patch lives in `balance/starter/make_after.py` and is applied to a scratch copy only. Evidence: `balance/out/starter_parity_*.md`, `balance/out/bc_session.md`. Scripts: `balance/starter/parity.ts`, `bc_session.ts`, `make_after.py`; Warden sweep `balance/npc/warden_level.ts` (now takes `DATA_DIR`).
Related: `vs1_content_package.md` §8a (finding S1), `bc_economy_vs1.md`, `vs1_first_session.md`.

## 1. Result in five lines
1. The cause was bigger than "Sprigdeer is weak": **every starter loses 45 % of its first ten fights** against the real forest pool (L2–7), and **Sprigdeer loses essentially all of them** (3 % chance of any win in the first three encounters, median 107 encounters to reach L3).
2. Stat changes that keep Sprigdeer's identity (Flora, Support cards, speed no lower than 10, ATK no higher than 10) raise a solo win in the first three encounters from 3 % to 39 %, not to parity. Stat changes that reach parity (HP 44, ATK 12, DEF 11, SPD 6) make it the slowest Beast and break the identity, so I do **not** propose them.
3. Parity of the *first hour* comes from three layers together: **(A) a small retune of Sprigdeer, (B) a guided first fight against the species the starter beats, (C) a short new-account early band (first six encounters at L2–3).** With all three the first ten fights cost 3.2 / 4.2 / 3.8 losses (Sprigdeer / Mudhorn / Hoodfang) against 9.8 / 4.5 / 4.5 today, and the longest loss streak is 2.4 / 3.1 / 2.9.
4. The retune has two side effects the director must see: wild PH_Sprigdeer becomes tougher for the other two starters (their first-ten losses rise from 4.5 to 6.1–6.2 without layer C), and the **Warden gets easier by about 14 points at the same player level** (57 % → 71 % at L8), so the recommended level should read 7.
5. **Separate finding, not caused by this pass:** a player with one or two Beasts cannot win a Tamer battle at parity level (0 % with one Beast, 0–6 % with two); three Beasts win 47–57 % today and 68–83 % after the retune. Reaching the Scout, the Angler and the Warden needs **three battle-ready Beasts**, that is ₱900 in sandbox purchases (starter ₱300 plus two Common tamings ₱300 each, CA prices). §7 and `known_issues.md` KI-DES-044.

## 2. Method and limits (read before trusting any number)
- Real engine (`tools/balance_sim`), real data, deterministic seeds. Player AI `elemental`, wild AI `aggressive`, NPC AI as in their data. Full HP at the start of every fight (the Trainer Center is free; time cost not modelled). A lost or fled fight gives no EXP.
- Wild pool = `data/habitats/hab_dense_forest.json` (rarity first, then species, then level uniform 2–7). The server creates **single** wild Beasts only; the data parameter `wild_two_chance_percent` (15 %) is not used by the server, so it is not simulated (KI-DES-043).
- A "one-Beast campaign" fights every encounter once. Real players can flee (75 %) or rest, so these are pessimistic for a player who plays carefully and optimistic for one who never flees.
- Results are near-deterministic per matchup (KI-DES-016): most single matchups are 0 % or 100 %, so pool-weighted rates are mostly a count of matchups. Cells use 30 engine runs; the grid search used 12–30; differences under 5 points are noise.
- Multi-Beast teams use same-level Beasts and the four forest/river Commons (01–04). Captured Beasts are only battle-ready after taming (sandbox ₱300 each), which the model ignores except in §7.
- Not tested: a human player (humans use Defend, Guard and target choice better than the AI), a phone, the real capture flow, hint cards.

## 3. Before: what the numbers say (current data)
**T1 pool-weighted win rate, one Beast alone, by its level**
| Starter | L1 | L2 | L3 | L4 | L5 | L6 |
|---|--:|--:|--:|--:|--:|--:|
| Sprigdeer | 1% | 2% | 6% | 12% | 23% | 29% |
| Mudhorn | 35% | 36% | 56% | 64% | 73% | 80% |
| Hoodfang | 41% | 43% | 53% | 60% | 61% | 67% |
**T5 one-Beast campaign (the first hour of a new account)** and the effect of each layer are in §5. **T4 multi-Beast teams (the same Beasts after the player owns more than one)**
| Starter | 2 Beasts L3 | 2 Beasts L5 | 3 Beasts L3 | 3 Beasts L5 |
|---|--:|--:|--:|--:|
| Sprigdeer | 86% | 96% | 99% | 100% |
| Mudhorn | 92% | 97% | 99% | 100% |
| Hoodfang | 91% | 100% | 100% | 100% |
So with two or three Beasts all starters are fine (86–100 %); the problem is only the **one-Beast stretch**, which lasts until the player pays for a second and third Beast.
**T7 guided first fight and the identity cycle (Venom → Flora → Terra → Venom)**
| Starter | guided opponent | L1 vs wild L2 | L1 vs wild L3 | vs advantage species, L3 v L3 | vs disadvantage species, L3 v L3 |
|---|---|--:|--:|--:|--:|
| Sprigdeer | Mudhorn | 0% | 0% | 0% | 0% |
| Mudhorn | Hoodfang | 100% | 100% | 100% | 23% |
| Hoodfang | Sprigdeer | 100% | 100% | 100% | 0% |
PH_Sprigdeer does **not** beat PH_Mudhorn even with the element advantage (0 % at L3 v L3), so the first lesson of the element cycle would be false for one of three starters.

## 4. Proposed adjustments (PROPOSED, DD-2)
| # | Change | From | To | Why |
|---|---|---|---|---|
| S-1 | `beast_ph_01` base stats | HP 44 · ATK 8 · DEF 9 · SPD 12 | **HP 44 · ATK 10 · DEF 9 · SPD 10** | budget `hp/4 + atk + def + spd` stays 40 (D-22); only ATK +2 and SPD −2 move; growth values unchanged |
| S-2 | `card_leaf_dart` | cost 1 · power 9 | **cost 2 · power 14** | a cost-1 card is strictly worse than a cost-2 card when it is the only attack: one action per turn, +2 AP per turn, so the saved AP is wasted. 14 matches Horn Ram and the pricing curve (`cards.md` §1: cost 2 = 14) |
| S-3 | `beast_ph_02`, `beast_ph_03` | — | **unchanged** | their solo rates are acceptable; fewer changes means fewer re-tests (NPC rosters use both) |
| S-4 | Warden recommended-level hint | "Beasts around Level 8" | **"around Level 7"**; Warden stays L7 (D-DES-024) | after S-1/S-2 the 30–60 % first-attempt band sits at player L7: L6 24 %, **L7 50 %**, L8 71 %, L9 91 % (before: 19 / 33 / 57 / 80) |
| N-1 | Guided first fight (rule, §6) | none | fixed L2 wild Beast the starter beats | teaches the element cycle; makes the first win certain (100 % in all three starters after S-1/S-2) |
| N-2 | New-account early band (rule, §6) | none | first 6 encounters at wild levels 2–3 | takes the L5–7 wild Beasts out of the first minutes |
S-1/S-2 are numbers in PROPOSED data. N-1/N-2 are **new encounter rules** and need the director's approval; they change no combat rule, EXP rule or CA item.
**Identity check.** Kept: Flora element, Support role (Sprout Guard on an ally, Soft Bloom heal), three cards unlocked L1/L5/L12, Leaf Dart is still a Flora ranged hit (`cast` clip), SPD still second of the three starters (10; Hoodfang 11, Mudhorn 7). **Changed and for the director's eye:** ATK tendency Low → Mid (10 vs Mudhorn 8, Hoodfang 13) and SPD 12 → 10 (was fastest, now second). Leaf Dart is no longer the cheap card (cost 2); the brief's card concept "fast low-cost" no longer holds for that one card (ART art is unaffected; the cost gem changes). I judge this inside the identity; the alternatives that keep more stats do not work (§4a).
**After: T1 and the equal-level identity cycle (L3 v L3), multi-Beast and Tamer battles**
| Starter | L1 | L2 | L3 | L4 | L5 | L6 |
|---|--:|--:|--:|--:|--:|--:|
| Sprigdeer | 14% | 16% | 35% | 51% | 63% | 75% |
| Mudhorn | 25% | 27% | 37% | 48% | 58% | 70% |
| Hoodfang | 25% | 27% | 39% | 50% | 52% | 62% |
| Starter | guided opponent | L1 vs wild L2 | L1 vs wild L3 | vs advantage species, L3 v L3 | vs disadvantage species, L3 v L3 |
|---|---|--:|--:|--:|--:|
| Sprigdeer | Mudhorn | 100% | 87% | 100% | 0% |
| Mudhorn | Hoodfang | 100% | 100% | 100% | 0% |
| Hoodfang | Sprigdeer | 100% | 43% | 100% | 0% |
| Starter | 2 Beasts L3 | 2 Beasts L5 | 3 Beasts L3 | 3 Beasts L5 |
|---|--:|--:|--:|--:|
| Sprigdeer | 95% | 99% | 100% | 100% |
| Mudhorn | 90% | 98% | 100% | 100% |
| Hoodfang | 94% | 100% | 100% | 100% |
| NPC (player level) | 1 Beast | 2 Beasts | 3 Beasts |
|---|--:|--:|--:|
| Trail Scout (L4) | 0% | 6% | 83% |
| River Angler (L6) | 0% | 0% | 68% |
| Cave Prospector (L8) | 0% | 0% | 79% |
| Gate Warden (L8) | 0% | 0% | 69% |
Before (T6):
| NPC (player level) | 1 Beast | 2 Beasts | 3 Beasts |
|---|--:|--:|--:|
| Trail Scout (L4) | 0% | 0% | 52% |
| River Angler (L6) | 0% | 0% | 53% |
| Cave Prospector (L8) | 0% | 0% | 57% |
| Gate Warden (L8) | 0% | 0% | 47% |
The Tamer rows count 4 Commons in all combinations and formations; the 3-Beast column for the Warden rose from 47 % to 69 % because Sprigdeer is now a useful team member. The proper 13-set Warden sweep (L7 Warden) is the table in S-4.

### 4a. Why not stats alone (grid, 12–30 runs per cell; `starter` tuning scripts are throwaway, results summarised)
| Variant (Sprigdeer) | win in first 3 | losses in first 10 | note |
|---|--:|--:|---|
| current | 3 % | 9.9 | |
| HP 40 ATK 11 DEF 9 SPD 10 (card unchanged) | 9 % | 9.6 | stats alone barely move it |
| card cost 2 / 14 only | 24 % | 9.1 | the card is half the problem |
| **S-1 + S-2 (proposed)** | **39 %** | **7.6** | identity kept |
| HP 40 ATK 11 DEF 8 SPD 11 + card | 40 % | 7.7 | same result, more drift |
| HP 44 ATK 12 DEF 11 SPD 6 + card | 77 % | 3.6 | parity, but SPD 6 is the slowest Beast: **rejected** |
Forest range 2–5 instead of 2–7 raises Mudhorn and Hoodfang to 85–90 % but leaves Sprigdeer at 5 % (50 % with a similar retune): the habitat lever cannot replace the retune.

## 5. Before and after, per package (T5, 600 simulated accounts; "A" = retune only)
| Configuration | Starter | win in first 3 | losses in first 10 | longest loss streak | encounters to L3 | to L5 |
|---|---|--:|--:|--:|--:|--:|
| Before, current data | Sprigdeer | 3% | 9.8 | 96.0 | 107 | 155 |
|  | Mudhorn | 72% | 4.5 | 3.0 | 3 | 7 |
|  | Hoodfang | 77% | 4.5 | 2.9 | 2 | 6 |
| Before + guided fight (B) | Sprigdeer | 2% | 9.9 | 96.1 | 108 | 155 |
|  | Mudhorn | 100% | 3.9 | 2.7 | 3 | 7 |
|  | Hoodfang | 100% | 3.9 | 2.6 | 3 | 6 |
| Before + guided + early band (C) | Sprigdeer | 9% | 9.7 | 90.7 | 97 | 144 |
|  | Mudhorn | 100% | 2.6 | 1.8 | 2 | 7 |
|  | Hoodfang | 100% | 3.3 | 2.4 | 2 | 7 |
| After retune only (A) | Sprigdeer | 39% | 7.6 | 8.0 | 9 | 15 |
|  | Mudhorn | 61% | 6.2 | 4.7 | 4 | 10 |
|  | Hoodfang | 56% | 6.1 | 4.7 | 4 | 8 |
| After + guided (B) | Sprigdeer | 100% | 6.3 | 6.1 | 6 | 12 |
|  | Mudhorn | 100% | 5.3 | 4.2 | 4 | 9 |
|  | Hoodfang | 100% | 5.3 | 4.1 | 4 | 8 |
| After + guided + early band (C) | Sprigdeer | 100% | 3.2 | 2.4 | 3 | 7 |
|  | Mudhorn | 100% | 4.2 | 3.1 | 3 | 8 |
|  | Hoodfang | 100% | 3.8 | 2.9 | 3 | 7 |
- **Layer B alone** makes the first win certain but not the next ten fights (Sprigdeer 6.3 losses, streak 6.1).
- **Layer C** brings all three starters to 3.2–4.2 losses in the first ten and a streak of at most 3.1: the first hour reads the same for every starter. Without S-1/S-2, layers B and C do nothing for Sprigdeer (its guided fight is lost).
- Pacing: median 3 encounters to L3, 7–8 to L5 (the old curve for Mudhorn/Hoodfang, kept).

## 6. Recommended onboarding: the guided first battle without the quest system
Quest M01 is held (D-DES-023). This flow uses **no quest**; it is data on the account and the existing hint cards (`vs1_first_session.md`).
| Step | Rule (all PROPOSED) |
|---|---|
| 1 | Account state `first_fight_done = false` until the first wild battle ends in a win |
| 2 | In the dense forest the **first encounter** is a fixed **wild Beast L2, capture allowed**: Sprigdeer starter → PH_Mudhorn; Mudhorn starter → PH_Hoodfang; Hoodfang starter → PH_Sprigdeer (each is the species the starter beats; the match is data: a 3-row table in the habitat or a new `first_encounter` field, ENG's choice). The normal encounter check (10 %, pity, spacing) still decides *when* it appears |
| 3 | Pre-battle confirmation as approved (U2/U3): one position; the enemy is shown by species and level only |
| 4 | Hint H2 (formation, Fight / Not now), H3 (AP and cards), then **H3b** (new): "This Beast is weak to your element. Use your first card." shown when the card dock opens, naming the card |
| 5 | When the wild Beast falls under half HP, H5 (capture); the player owns 3 Essence Capsules (starter kit, DD-1). **Capture is optional**: winning by KO is the same win |
| 6 | On a win `first_fight_done = true`; hint H6 if captured (taming is optional and priced), H7/H8 at the first faint or Trainer Center visit |
| 7 | If the guided fight is lost or fled, the same fixed encounter is offered again at the next check (up to 3 times); after that the account continues as normal |
| 8 | **Early band (layer C):** encounters 2–6 of an account use wild levels 2–3 from the normal species pool; from the 7th on the habitat's own range applies. The counter is the number of resolved wild encounters |
| 9 | Everything else is the standard flow: no extra rewards, no extra EXP, no hidden stat help. Captured Beasts, taming, formation and persistence follow the approved rules |
Cancelling the confirmation returns the guided encounter to Pending (approved persistence); it is never rerolled. The fixed species and level are disclosed only as the preview allows (species and level).
**Without approval of N-1/N-2:** the build keeps S-1/S-2, shows the starter difficulty on the pick screen (§7) and uses hints only. Measured for that case (row "After retune only (A)"): Sprigdeer 7.6 losses in the first ten, streak 8.0.

## 7. Other findings and recommendations
1. **Tamer battles need three Beasts (new, measured).** T6 above. For testers this means the Scout, Angler and Warden are out of reach until two more Beasts are tamed (sandbox: free, but each purchase flow must be completed). Recommended (all P): the pre-battle confirmation for a Tamer shows an information line "Tamers bring up to 3 Beasts. Bring 3 of your own." (no hidden enemy information, no change to U2); the first-session path in `vs1_first_session.md` §2 tells testers; the playtest brief lists it. Whether needing three paid Beasts to pass the gate fits the client's "paying is optional convenience" is a question for the director/client (it follows from CA taming prices; nothing here changes it).
2. **Starter pick screen:** add one honest line per starter ("Easy to start", "Easy to start", "Needs a team: strongest with 2–3 Beasts") only if S-1/S-2 are *not* approved; with S-1/S-2 the three are comparable in the first hour and no label is needed. Wording is class I.
3. **Wild two-Beast encounters (15 %) are not built** although `params.json` has the value. Either ENG implements them (then rerun this study: two-wild fights are harder for a solo Beast) or DES removes the parameter. Decision for the director: default **do not build for the playtest**.
4. **Sprigdeer's L12 heal and L5 guard are self-targetable** (`ally` includes the user, CR-08): solo play from L5 uses Sprout Guard on itself. Confirmed by the rule text, not tested here.
5. Re-run the NPC and Warden sweeps on `tools/balance_sim` for the **final** data after the director decides; the Warden formation sweeps are still not re-run at L7 (KI-DES-021).

## 8. Decisions requested
| ID | Decision | Recommended default |
|---|---|---|
| DD-2a | Approve S-1 (Sprigdeer ATK 10 / SPD 10) and S-2 (Leaf Dart cost 2, power 14) as PROPOSED data | approve |
| DD-2b | Approve N-1 (guided fixed first fight) | approve |
| DD-2c | Approve N-2 (early band, 6 encounters at L2–3): a new encounter rule | approve; without it Sprigdeer keeps 6.3 first-ten losses |
| DD-2d | Warden stays L7 and its hint becomes "around Level 7" | approve |
| DD-2e | Wild two-Beast encounters: not built for the playtest | approve |
| DD-2f | Tamer-battle party size: info line only, or a minimum | info line only |
If DD-2a is approved, DES applies S-1/S-2 to `data/` in a separate task with the validator and a re-run of this study on the real data; until then `data/` is unchanged.

## 9. Reproduce
```bash
python3 -I documentation/design/balance/starter/make_after.py /tmp/data_after
node documentation/design/balance/starter/parity.ts --runs 30 --out before.md
node documentation/design/balance/starter/parity.ts --data /tmp/data_after --runs 30 --guide --prot 6,2,3 --out after_C.md
DATA_DIR=/tmp/data_after node documentation/design/balance/npc/warden_level.ts 8
node documentation/design/balance/starter/bc_session.ts --data /tmp/data_after --starter beast_ph_01
```

## Change log
| Date | Change |
|---|---|
| 2026-12-21 | Created (D-DES-040) |
