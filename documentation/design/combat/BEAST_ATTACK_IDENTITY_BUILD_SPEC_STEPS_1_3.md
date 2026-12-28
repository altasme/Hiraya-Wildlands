# Build spec: Beast attack identity, steps 1–3 (DES, 2026-12-28) — PROPOSED values, approved scope

**Approved scope** (Director typed "Approve steps 1-3", relayed by QA; D-DES-097): numberless cards (step 1), Wait replacing Basic Attack and Defend (step 2), all 8 signature moves plus a **test-build-only** set-level tool (step 3), with: signatures **4 AP**, basic physical attacks **1 AP**, rarity changes style not damage, signature unlock **level 10**, no damage numbers on cards but still shown after a hit, the client-approved card **category** list kept in data (the card face shows Type: Physical / Skill / Defence / Special), and the engine support the three dual-side signatures need.
**NOT approved:** steps 4–5 (level-8 choice, card library, levels 15/20/25), new art credits, any change to the damage formula. Source proposal: `BEAST_ATTACK_IDENTITY_v2.md` (Hiraya-Phaser `claude/sleepy-johnson-94tfy2` @8f1c5ba); DES review: `beast_attack_identity_review.md`.
Every number below is **PROPOSED** (D-09 class): derived from the card pricing curve in `cards.md` where it prices the effect, a placeholder where it does not (marked **UNPRICED**). A balance simulation is required before any of it reaches testers as final. The approval was relayed, not typed in the DES session; ENG implements, DES has not verified any code.

## 1. Wait (step 2)
- New command `{ type: "wait", seq, uid }`. Cost **0 AP**. The Beast does nothing, **keeps its AP**; AP regeneration at its next turn start is unchanged (CR-05). It deals no damage, gives no Guard, applies no status (it is not Defend).
- Always legal on the Beast's own turn. This replaces the "always a legal action" guarantee that Basic Attack and Defend gave (GDD §8.6, CR-06).
- **Removed:** command `basic_attack`, `card_basic_attack`, the Defend action and the Defend damage rule (CR-12, `defending`). Guard (status) stays and is the only defensive effect.
- **Timeout:** the turn timer's default action becomes **Wait** (was Defend); three consecutive timeouts still forfeit (GDD §8.12 / §8.8).
- Events: a `wait` event in the log (uid, AP kept). Battle state version bumped; **ENG decides** how an in-progress battle that contains `basic_attack`/`defending` resumes. DES requirement: nobody may be stuck in an unresumable battle; recommend ending any such battle as a flee with no loss at deploy.
- AI (`ai.ts`, all profiles): if no equipped card is legal (AP or cooldown), **Wait** (replaces Basic Attack/Defend fallbacks). `aggressive` may also Wait to reach a signature, but a simple rule is acceptable for step 2: use the best affordable card, else Wait.
- Tests: every test, vector and replay that uses `basic_attack` or Defend is updated; add: Wait keeps AP; Wait with 0 legal cards; timeout default; AI never returns an illegal action.

## 2. Existing level-1 cards (basic physical attacks, all 1 AP)
Curve (`cards.md`): cost 1 = power 9; bypass ×0.85. Today five species pay 2 AP for power 14.
| Species | Card | Today (cost / power) | **Proposed** |
|---|---|---|---|
| Sprigdeer | `card_leaf_dart` | 2 / 14 | **1 / 9** |
| Mudhorn | `card_horn_ram` | 2 / 14 | **1 / 9** |
| Hoodfang | `card_venom_spit` (`row_back`) | 2 / 12 | **1 / 8** |
| Scalewall | `card_plate_bash` | 2 / 14 | **1 / 9** |
| Glimmerbat | `card_star_mote` | 2 / 14 | **1 / 9** |
| Sailback, Sparkeel, Stinkbloom | `tail_lash`, `static_bite`, `petal_slap` | 1 / 9 | unchanged |
All have no cooldown. Rule: every species keeps at least one equipped card with cost ≤1 and no cooldown (ENG validates in the loadout check). **Vector change:** `combat_rules.md` X1 (Horn Ram) becomes 9×11/9 = 11, ×80/100 = **8** (was 13). Other vectors do not use a changed card; ENG re-runs all.
AP behaviour check (DES simulation, one Beast): Special 4 AP, Physical 1 AP, cooldown 2 gives `S P P S P P …`, **0 Waits** in 18 turns; AP income 2/turn, cap 6.

## 3. Other existing cards (unchanged cost/power)
Levels 5 and 12 cards stay as they are, including the **existing level-12 cards**, which remain at level 12 (they fill the 4th slot: L1 Physical · L5 · L10 Special · L12). Nothing is removed from any owned Beast. Level-up behaviour: the Special unlocks at level 10 and is **auto-equipped into a free slot** (a Beast has 3 cards until level 10, so a slot is free); a Beast already above level 10 gets it on next load. If all 4 slots are used, it replaces nothing and waits in the unlocked list for the Tamer to equip.

## 4. Card data changes (`data/cards/*.json`, `data/beasts/*.json`; no parallel schema)
New fields on every card: `type` (`physical|skill|defence|special`), `description` (1–2 sentences, effect words), `effect_words` (e.g. `["Hits all enemies","Guard"]`), `species_id` (signatures only), `unlock_level`. `category` stays unchanged (client-approved list). `power` stays **server-side only**: the client card payload must not contain it. Display: name, art, type, element, AP, cooldown, description, effect words; after a target is chosen **Strong** or **Resisted**; floating damage number after a hit stays.
Type of the 24 existing cards (PROPOSED display grouping): **Physical:** `leaf_dart, horn_ram, venom_spit, tail_lash, static_bite, plate_bash, star_mote, petal_slap, fang_strike`; **Defence:** `sprout_guard, mud_guard, iron_guard, echo_plate`; **Skill:** `splash_dash, shock_coil, veil_pierce, pollen_mend, soft_bloom, ground_stomp, rile_up, murk_spray, murk_charge, rune_boon, bloom_haze`.

## 5. Engine support for the three dual-side signatures (step 3)
Today: one `target` per card; `status` effects `apply_to: target|self`; `heal` applies to the card's targets only.
Add (deterministic, integer, order-stable): `apply_to` on **both** `status` and `heal` accepts `target` (default), `self` (the acting Beast) and `allies` (all non-fainted active allies of the actor, **including** the actor, in row order Front → Mid → Back). Effects apply in the listed order after the damage step; an effect aimed at a fainted Beast is skipped; heal caps at max HP (CR-23). Needed by Stinkbloom (self heal), Sprigdeer (team heal) and Glimmerbat (team Empower). Tests: each `apply_to` for status and heal; ordering; fainted ally skipped; no change to existing cards' results (regression on all 24 vectors).

## 6. The eight signature moves (`type: special`, cost **4**, unlock level **10**, cooldown **2** for all; names are drafts for the Director)
Power from the curve: cost 4 = 27; `all_enemies` ×0.6; bypass (`any`) ×0.85; a status is "paid for" by subtracting its value from the power (DE values in `cards.md`: Poison 8, Slow 3, Stun 16, Guard self 9, Guard team 23, Empower self 6). **UNPRICED** = no DE value exists.
| Species (element) | Signature | Target | Power | Effects | Pricing note |
|---|---|---|---|---|---|
| Sprigdeer (Flora) | Verdant Tempest | `all_enemies` | 12 | heal `allies` 8 % | UNPRICED heal; team heal at 8 % matches `card_bloom_haze` |
| Mudhorn (Terra) | Seismic Ruin | `all_enemies` | 11 | Guard `self` | (27 − 9) × 0.6 = 10.8 |
| Hoodfang (Venom) | Venomous Eclipse | `any` | 16 | Poison `target` | (27 − 8) × 0.85 = 16.2 |
| Sailback (Aqua) | Breaker Crest | `all_enemies` | 14 | Slow `target` | (27 − 3) × 0.6 = 14.4 |
| Sparkeel (Volt) | Stormcoil | `priority` | 11 | Stun `target` | 27 − 16 = 11 |
| Scalewall (Mecha) | Bastion Protocol | `all_allies` | 0 | Guard `target`, Empower `self` | DE 23 + 6 = 29 vs budget 27 (+7 %): flagged |
| Stinkbloom (Flora) | Miasma Bloom | `all_enemies` | 10 | Poison `target`, heal `self` 8 % | UNPRICED self heal |
| Glimmerbat (Arcane) | Starfall Sigil | `any` | 16 | Empower `allies` | UNPRICED team Empower (existing `rune_boon` is a whole 2-AP card) |
Observations the sim must settle: Mudhorn's Seismic Ruin (power 11, all enemies, 4 AP) is weaker than its existing level-12 `card_ground_stomp` (power 10, 3 AP, cd 1) plus Guard; the signature may need a higher power or Ground Stomp may need lowering. Rarity changes **style only** (effects, animation): no rarity multiplier on any value above.

## 7. Set-level tool (test builds ONLY)
Server route behind a flag that is **false in every release build** (e.g. `ALLOW_TEST_TOOLS`); the release gate must fail if the route is reachable in a release build. It sets the level of a Beast owned by the calling account, server-validated, logged. **Economy guard (required):** a Beast set this way gets a permanent `test_leveled` mark and is **ineligible for harvest** and for any BE/BC reward, because level 10 and 30 are the harvest tiers (CA); otherwise the tool would mint harvest rewards. No client UI in release.

## 8. Document updates (DES; applied with this commit as markers, full text edits as ENG lands code)
GDD §8.6 (always-available row), §8.8 (Defend), §8.12 (timeout), CR-05 example, CR-06 (rows), CR-07 (always available, card fields, unlock levels), CR-12 (Defend removed), `cards.md` (new fields, signatures), X1 vector. Banners marking them superseded by D-DES-097 are added now; the full rewrite follows the verified build.

## 9. Acceptance checks (steps 1–3)
No card face shows a number other than AP and cooldown; client card payload has no `power`; Wait always legal and keeps AP; no `basic_attack`/Defend anywhere; every species has a ≤1 AP no-cooldown card; each signature is castable (4 AP, cooldown 2) and applies its effects (all 8, incl. the three `apply_to` ones); existing Beasts keep every card; set-level tool absent from the release build and its Beasts cannot be harvested; damage formula unchanged; all existing vectors pass or are re-derived with DES (X1).
## 10. Not decided / not done
Signature balance (needs the sim), final names, effect-word text, art for 8 signature cards (credits not approved), steps 4–5. DES has not run the real engine for any of this.
