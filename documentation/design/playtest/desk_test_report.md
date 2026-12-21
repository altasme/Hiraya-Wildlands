# VS-1 desk test report (DES-013 plan §9)

Date: 2026-12-21. Run by: DES (the author of the documents). **Limit:** no independent reader or second person was available, so steps 1 and 3 of the plan could only be done as a self-review and as simulation. This report earns **no exit-criteria credit** (plan §9) and does **not** replace a test with real players. Method, what was checked and what was found are below. Severity: S0 blocks the loop · S1 loses progress or money or misleads · S2 slows or confuses · S3 polish.

## 1. What was run
| # | Check | How | Result |
|---|---|---|---|
| DT-A | ID cross-check across the UX, quest and region documents | script: every `beast_`, `card_`, `hab_`, `item_`, `sku_`, `npc_`, `poi_`, `region_`, `quest_` id is in `data/` or defined in `vs1_region.md` | pass; only two known gaps: `item_capsule` (not yet defined) and `npc_ph_00` (keeper, not yet defined) |
| DT-B | CA values in the UX text | read against GDD §4.5, §6.4, §9, §10.5, §12 and `data/economy`, `data/items`, `data/skus` | pass: ₱300/350, 500 BC, 10 % fee, ₱1,000 minimum, harvest tiers, referral rates all match |
| DT-C | Rate leak scan: any BE and ₱ pair that implies a conversion | grep + read of all UX files | **1 found (DT-02)**, fixed |
| DT-D | Wording scan (earn, income, passive) | grep | 1 reworded (BE card text), referral and withdrawal clean |
| DT-E | Quest chain read-through (M01…M06, side quests) | read against the region and combat docs | 2 findings (DT-04, DT-05) |
| DT-F | Quest pacing vs the Warden | EXP arithmetic from `progression.md` + engine run (`tools/balance_sim`) | **1 finding (DT-01, S1)** |
| DT-G | Reward arithmetic | main chain 47 R, side 29 R recomputed; potion 10 R, capsule 2 R at R ≈ 50 BC | consistent |
| DT-H | UX capture bands vs the CR-16 clamp 5–95 | read | consistent |
| DT-I | Paper battle readability (two-person) | **not run** (no second person) | open |
| DT-J | Non-team walkthrough of the six flows | **not run** (no independent reader) | open |

## 2. Findings
| ID | Sev | Finding | Action |
|---|---|---|---|
| **DT-01** | **S1** | **Quest pacing gap before the Warden.** By M05 a player has fought about 12 battles (M01 1, M02 3, M03 a Tamer, M04 river visits) and sits around L5–6 on EXP arithmetic (116 EXP per forest battle split over 3 Beasts: 10 battles → L5, 15 → L6, 25 → L7, 30 → L8). The Warden is L8 and the engine says player win rates are L5 ≈ 1 %, L6 ≈ 9 %, L7 ≈ 22 %, L8 ≈ 59 % (5 team sets, all orders, 10 seeds). So the chain's regional challenge arrives about 18 battles (≈ 35–60 min) too early, and the only guard is a recommended-level hint | **No value changed.** Options for the director (all PROPOSED): (a) lower PH_Warden to **L6** (engine: player L6 59 %, L7 75 %, L5 7 %); (b) keep L8 and raise battle counts in M02 and M04 (e.g. 8 forest and 8 river wins) so the player reaches ~L7–8; (c) keep as is and rely on the hint (risk: playtesters stuck, KI-DES-021). Recommended: (a)+(b) lite: Warden L7, M02 win 5 forest battles, M04 win 5 river battles; then re-run the NPC checks (`balance/npc/engine_check.ts`). Logged KI-DES-026 |
| **DT-02** | S2 | The withdrawal quote wireframe showed ₱3,000 gross for 10 BE, which implies ₱300 per BE, a rate nobody approved (Q-E1) | **fixed**: wireframe uses `x,xxx` placeholders and states why |
| **DT-03** | S2 | Trainer Center text said a Healing Potion "finishes recovery instantly" but the potion heals only 30 % (D-DES-010), and the GDD does not say whether a potion can revive a fainted Beast | **fixed in text**: interim P rule: a potion cannot revive a fainted Beast; the Beast Candy restores fully; client question wanted (KI-DES-026) |
| **DT-04** | S1 | **No capsule source exists after the gifts.** The chain gives 3 capsules (M01) and 1 (S01). A capture costs 1.5–3 capsules (plan target), S01 alone needs 3 species. `item_capsule` and a shop price do not exist (DES-008 phase 2, blocked on R-DES-007/008), so a normal player runs out of capsules after the first catch and cannot continue the CA core loop (capture → tame) | not fixable in DES-only files. Raised priority of R-DES-007 and the capsule item; interim: a sandbox build must hand out capsules (a staff or quest grant) or the playtest cannot test capture. Logged KI-DES-026, plan §2 now lists `item_capsule` as a precondition |
| **DT-05** | S3 | The guided first battle was defined twice (creation flow step 6 and quest M01 step 2) | **fixed**: creation ends by starting M01; the battle is defined in the quest |
| **DT-06** | S3 | The BE card said "Earned by harvesting" and BC "Earned in play": "earned" for BE can read as income | **fixed**: "From harvesting", BC "Gained in play" |
| DT-07 | S3 | Quest S02 needs four forest landmarks that do not exist until the tile map does | already stated in the quests (§5); no change |
| DT-08 | S3 | The keeper NPC `npc_ph_00` is an extra NPC sprite for the art count | already open (art handoff question) |

## 3. What the test did **not** show (honest limits)
- Whether a first-time reader understands any screen: untested; one person cannot judge their own writing.
- Whether battles are fun, fair or readable: only simulation numbers exist.
- The paper battle readability check and the independent walkthrough remain to do with two people. Suggested next step: the director, or any one non-team person, reads the six flows in `documentation/design/ux/` and the quest chain and circles anything unclear (15 minutes).
- EXP-per-battle figures use the model (116 EXP per battle, 30 battles per hour), not measured play.

## 4. Updates made in this task
`documentation/design/ux/{withdrawal,trainer_center,tamer_creation,wallet}.md` (text fixes DT-02, 03, 05, 06), `documentation/design/playtest/vs1_playtest_plan.md` (precondition `item_capsule`, status of the desk test), this report, `decisions.md`, `known_issues.md` (KI-DES-026), handoffs. No data file, rule or CA value changed.

## 5. Addendum: Warden L7 against free-play pacing (quest system deferred, D-DES-023)
Run: `documentation/design/balance/npc/warden_level.ts` on the real engine (`tools/balance_sim`), output `balance/out/npc_warden_level.md`: 13 player team sets × 6 formations (free formation), party cap 3, both sides `elemental`, 10 seeds each. Acceptance (P): mean player win 40–60 % and at least 85 % of team sets with a winning formation.
| Warden L | player L5 | L6 | L7 | L8 | L9 | L10 |
|--:|--:|--:|--:|--:|--:|--:|
| 6 | 13 | 49 | 65 | 79 | 93 | 100 |
| 7 | 6 | 19 | 33 | 57 | 79 | 96 |
| 8 | 6 | 11 | 22 | 50 | 72 | 83 |
Mean player win %. Share of sets with a winning formation: Warden L7 is 15 / 54 / 69 / 100 / 100 / 100 % for player L5…L10; Warden L8 is 15 / 38 / 62 / 100 / 100 / 100 %; Warden L6 is 46 / 92 / 100 / 100 / 100 / 100 %.
**Pacing (model, not measured):** EXP is conserved under rule A; at 116 EXP per forest battle split over three fielded Beasts, 10 battles ≈ L5, 15 ≈ L6, 20–25 ≈ L7, 30 ≈ L8, 40 ≈ L9 (30 battles per hour, so L8 ≈ 1 hour, L9 ≈ 1.3 hours). River battles are about as fast (Rare yield 180).
**Result:**
1. Warden L7 meets the acceptance rule for a player at **L8** (57 %, 100 % of sets): the same expected level as the current Warden L8 (50 %, 100 %), because both are reached at about 30 battles (≈ 1 hour). So **L7 does not change the time to the Warden**; it makes it a little more forgiving.
2. Warden L7 is the only option with two player levels in the 30–60 % first-attempt band (L7 33 %, L8 57 %); Warden L8 has one (L8 50 %, L7 22 %, L9 72 %); Warden L6 has one (L6 49 %, L7 65 %).
3. Warden L7 at parity (player L7) is hard (33 %, only 69 % of sets can win): a quirk of the stat table and card unlocks, since L6 and L8 Wardens are near 50 % at parity. Treat "Warden level + 1" as the intended player level for L7 and L8.
4. A player who goes early (L5–6) loses with L6–19 %, which is a free retry (CR-19, no penalty). With quests deferred nothing pushes players to the Warden early, so a recommended-level hint ("Beasts around Level 8") is enough.
**Recommendation (P, REQUIRES DIRECTOR DECISION, no data changed):** set `npc_ph_04` to level 7 (and keep `hint_level` 8 in the future quest/NPC text); re-run the playtest metric "Warden first attempt 30–60 %" (plan §3). Regular NPCs keep their levels. Re-run `engine_check.ts` after any change. Cost of the change: a one-line edit of `data/npcs/npc_ph_04.json` roster levels (3 values) and the region document.
