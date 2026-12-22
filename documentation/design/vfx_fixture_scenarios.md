# R-ENG-017: living VFX regression fixture, scenarios N1–N9

Owner: DES. Date: 2026-12-22. Status: **PARTIALLY APPROVED 2026-12-22 (D-DES-045): N2–N9 are director-approved for the living fixture. N1 (guided first fight) is HELD as a living-fixture scenario: its test setup, assertions, recordings and validation requirements need independent director review before being added to the fixture (D-DES-046). The guided first-fight feature itself stays approved for VS-1 under D-DES-041 and is not withdrawn; fixture approval does not change or expand it.** The frozen fixture and historical evidence stay unchanged. The frozen `client/test/fixtures/vfx_sequence.json` stays as review evidence (D-ENG-048/049/050, KI-DES-049) and is not repointed. This list says **which situations the CURRENT gameplay fixture must cover, from current `data/`**. ENG decides file format and generation.
Data under test: Sprigdeer 44/10/9/10, Leaf Dart cost 2 / power 14 (D-DES-041); all other data as in `data/`. Seeds are fixed per scenario; outcomes below are rule-level and must hold for the recorded seed, not for other seeds.

## From the frozen set
| Frozen scenario | Keep? | Reason |
|---|---|---|
| Mudhorn vs Sprigdeer | **Keep** as N2 (retuned data) | starter pair with the element advantage (Flora beats Terra, +25 %); checks AP spend and damage numbers |
| Capture fail then success | **Keep** as N9a | CR-16, one roll per attempt |
| Foe faints | **Keep** inside N1/N5 | faint presentation |
| Statuses (Guard, Poison, Slow, Stun) | **Keep** as N8 | cues must be distinct |
| Empower, Slow | **Keep** inside N8 | |
| Two-wild capture | **Retire** from the living fixture | server creates single wild Beasts only (KI-DES-043); revive only if two-Beast encounters are built |

## Scenarios
| ID | Scenario | Setup | Expected outcome (must hold) | Rule protected | Validation requirement |
|---|---|---|---|---|---|
| N1 | Guided first fight, all three paths | starter L1 vs the fixed L2 guided wild Beast: Sprigdeer vs Mudhorn path, Mudhorn vs Hoodfang path, Hoodfang vs Sprigdeer path (`guided_first_battle_spec.md` G3–G5) | player wins (engine: 100 % of 100 runs, about 4.4 / 2.1 / 3.0 rounds); capture is offered and allowed; guided state becomes done on win or capture; foe faint plays once | D-DES-041 G1–G9 | assertions on winner, capture offered, state transition; one recording per path; also one loss/flee case that leaves the state pending (G5) |
| N2 | Retuned Sprigdeer duel | Sprigdeer vs Mudhorn, equal level | Leaf Dart costs 2 AP and uses power 14; AP display drops by 2; damage per `combat_rules.md` formula | D-DES-041 | numbers in log equal data; `card_fx.json` equals `data/` (generated-data check) |
| N3 | Formation lock | pre-battle: choose 3 of 6, confirm | order locked at confirmation; a same-position Switch accepted; a Reposition request refused (ENG names the server reason code; no new text is proposed here) | D-DES-035/036 | server test titles + client capture |
| N4 | Faint with reserve | active Beast faints, reserve exists | replacement enters the **same position**; player Beast stays visible, dimmed | D-DES-035, C7 (D-DES-036) | frame check: not alpha 0 |
| N5 | Tamer battle 3 v 3 | player party vs PH_Scout roster | no capture action, no flee action offered; winner by faint count | D-DES-016, CR-19 | UI action list has no Capture/Flee |
| N6 | Defeat | all player Beasts faint | defeat screen; no BC, EXP, item or Beast loss; return to the Tamer Center | CR-19 | ledgers unchanged |
| N7 | Card with cooldown | Ground Stomp, Bloom Haze, Shock Coil, Iron Guard or Rune Boon used | cooldown counter shown after use; card unusable until it ends | `cards.md` | counter value matches `data/cards/` |
| N8 | Status cues | Guard (Defend), Poison tick, Slow, Stun, Empower | each cue distinct; status chip with turns persists; `guarded`/`defending` flags set | D-ENG-036, D-DES-025/032 | flag assertions + screenshots |
| N9 | Capture and flee | (a) fail then success; (b) wild flee fail then success | one roll per attempt; chance within 5–95 %; capsule is activated, never thrown (no throw arc, no "threw" string); flee 75 % | CR-16/17, CA capsule rule | grep strings + recording |
Android capture for current device validation should use this living data (DES agrees; it changes no rule). `vfx_demo` writes new outputs only to new directories with provenance and never over existing review evidence (DES agrees; ENG already implements, D-ENG-050).
## Not decided
How many seeds per scenario; screenshot comparison tolerance; scenarios for harvest, shop and Tamer Center (not part of the VFX fixture).
