# Browser-first VS-1: DES rulings, proposals and open decisions (D-DES-064)

Owner: DES. Date: 2026-12-22. Source: director decision "first playable delivery target is a browser-based VS-1 build". Everything below is **PROPOSED** unless it restates an approved item. No approved rule, data file or price is changed; nothing is promoted. Companion: `browser_ux_requirements.md` (BR-01…BR-56), `vs1_requirements_matrix.md` (browser rows BRW-01…), `dependency_register.md`.

## 1. PS-3: region layout, CONDITIONALLY APPROVED by the director
Status now: **DIRECTOR-APPROVED, conditional; not implementation-final until ENG confirms.** DES preserves these validated invariants and treats any change to them as needing DES re-verification (the script in `world/tilemap/` re-checks them):
| # | Invariant (from `world/tilemap/README.md`) |
|--:|---|
| 1 | Logical size 96×64 tiles; spawn (48,51); hub rectangle x40–55, y46–58, no encounters |
| 2 | Forest walkable ≥ 70 % (72.9 %), river-and-lake rectangle ≥ 60 % (61.8 %); every walkable forest tile connected to spawn |
| 3 | Bridge 7×3 at x66–72, y44–46 is the only crossing to the east bank; water reaches the south edge |
| 4 | Scout (28,51), Angler (70,45), Prospector (52,30), Warden (47,26), Eel Pool (86,40), Glimmer Hollow (48,3) reachable with the gate open; Hollow unreachable with the gate closed |
| 5 | 3-tile roads with no obstacle adjacent; west road clear to (14,44); Tamer Center footprint x44–47, y47–49, entrance (46,50) |
**ENG confirmation list (before "implementation-final"):** (a) ENG collision data built from the tile map letters; (b) OPEN-2 eligibility defaults (bridge not eligible; Scout sight beats a wild roll on the same step); (c) browser tap-to-walk path rules on this map (BQ-4); (d) region data size and load time in the browser (BR-31); (e) the obstacle clusters are guides and may move only while the five invariants hold. ENG answers in its handoff; DES re-verifies any change. ART may start only concept-level work from it (D-ART-068 rule: no placement final without DES).

## 2. DD-2: record reconciliation (no data change)
Facts from the repository: D-DES-041 (2026-12-21) records "Director approval of DD-2a, DD-2b and DD-2c" and the application of S-1/S-2 to `data/`; D-DES-046 (2026-12-22) is a **director clarification** that D-DES-041 "remains approved for the VS-1 build and is not withdrawn". The 2026-12-22 director message describes DD-2a–c as awaiting approval. DES **cannot settle this from the record alone** (KI-DES-051). DES's reading: the two decision entries are the later and more specific records, so the data currently stands as "approved for the VS-1 playtest, simulation-validated only, NOT client-approved". This reading is a proposal, not an approval.
Exact changes and what each status would mean:
| Item | Exact change | Where it stands today | If the director says "not approved" (exact reversal, DES applies only on instruction) |
|---|---|---|---|
| DD-2a / S-1 | PH_Sprigdeer base ATK 8→10 and SPD 12→10 (HP 44, DEF 9 unchanged) | applied in `data/beasts/beast_ph_01.json` | ATK 8, SPD 12 |
| DD-2a / S-2 | Leaf Dart (`card_leaf_dart`) cost 1→2, power 9→14 | applied in `data/cards/card_leaf_dart.json` | cost 1, power 9 |
| DD-2b | Guided first fight: fixed L2 wild Beast the starter beats (Sprigdeer→Mudhorn, Mudhorn→Hoodfang, Hoodfang→Sprigdeer), 3 attempts, capture allowed, no quest | built by ENG (`data/onboarding/onboarding_vs1.json`, D-ENG-062) | ENG sets `guided_fight` off |
| DD-2c | Early band: first 6 wild encounters at level 2–3 | built by ENG (same file) | ENG sets the band off |
| DD-2d | Warden stays level 7; hint "around Level 7" (provisional) | no data change; **no separate approval on record** | n/a |
| DD-2e | Wild two-Beast encounters are not built; `wild_two_chance_percent` unused | no code; **no explicit approval on record** | n/a |
| DD-2f | Tamer-battle party size: information only (superseded in effect by X-4, no minimum) | approved by X-4 | n/a |
Effects the director should see if kept: first-ten-encounter losses 3.2–4.2 for all three starters (before: 9.8 for Sprigdeer); wild Sprigdeer becomes tougher for Mudhorn and Hoodfang starters (KI-DES-045); Warden 50 % first-attempt at L7 (before 33 %). All simulated, none human.
**Ask (one line is enough):** "DD-2a, DD-2b and DD-2c are approved for the VS-1 playtest as recorded" or "…are not approved". DES also asks for an explicit yes or no on DD-2d and DD-2e. Until then nothing changes and ENG keeps the current build.

## 3. Warden progression: non-commercial sandbox route (PROPOSED, needs director authorisation)
Problem: the Cave Gate opens only after the Warden (L7, three Beasts) and a new player has one starter. Extra Beasts come from capture, but a captured Beast cannot battle until tamed, and taming is a PHP purchase; payments are off (X-3). **Keep the gate (the director's instruction).** Options, all without real payments:
| Option | What it is | Tests the real flow? | Risks |
|---|---|---|---|
| **A (recommended): simulated test provider** | A server flag `sandbox_taming` (default off, never on in production) lets the existing taming purchase complete against an internal simulated provider that moves no money, calls no external service and marks the purchase `sandbox`. Price still comes from `taming.json`; the confirm sheet says "Test build: nothing is charged." | yes, end to end (capture, confirm, simulated pay, tamed) | must not look like a price waiver for real players: flag off outside test builds; sandbox rows excluded from referral, commission, withdrawal and revenue reports; purged on test-account reset |
| B: provisioned test accounts | An admin or seed script gives named test accounts two extra tamed Beasts (no gameplay route) | no | not a player route; fine for CI and quick demos, weak for the human playtest |
| C: lighter Warden or loaners | change the NPC roster or lend Beasts | n/a | **not proposed**: changes an approved-for-VS-1 NPC and the director rejected loaners |
DES recommends **A for the browser playtest and B for automated tests.** Rules for A (all PROPOSED): (1) purchase row marked `sandbox`, provider name `sandbox`; (2) never BC, never real money; (3) the Beast gets the ordinary `tamed` state and the ordinary harvest rules (the free starter exception is unchanged); (4) one confirmation, same idempotency rules; (5) visible banner "Test build: payments are simulated." (A-7); (6) no commission, no ledger entry other than the sandbox purchase; (7) a test-account reset removes sandbox purchases and the Beasts they tamed. Acceptance: SBX-1 with the flag off the purchase says "Purchases are not available yet."; SBX-2 with the flag on, capture then tame completes in under 5 s with no external call; SBX-3 a reconciliation query shows zero sandbox rows in any commercial report; SBX-4 a new tester in the browser reaches three battle-ready Beasts and beats the Warden. **This overrides nothing until you authorise it.** It conflicts with the earlier "no sandbox payments" rule (X-3), so it needs your explicit yes; ENG builds nothing before that (R-ENG-023). Text for the sandbox sheet (PROPOSED): "Test build: nothing is charged." Text with the flag off: "Purchases are not available yet."

## 4. R-ENG-019, R-ENG-023, R-ENG-016
- **R-ENG-019 (starter kit):** ruling PROPOSED as in D-DES-062: the kit applies to the free starter; grant once, atomic, `grant_id` `starter_kit_v1`, items `item_essence_capsule` ×3 and `item_healing_potion` ×1, no BC, BE or PHP. The data file is **not created**; DES creates it only on your go-ahead (DD-1 stays on hold, so the capsule's BC price is untouched). Exact file text is ready in `decision_report_2026_12_22.md` §6.
- **R-ENG-023 (taming):** confirmed PHP by rarity (CA prices) through `sku_tame`, not BC; the BC currency is not involved in taming. The flow is `ux/taming_purchase.md`. The sandbox route is §3; payments stay disabled until you decide. Player text with payments off: "Purchases are not available yet." (OPEN-5 answered as PROPOSED).
- **R-ENG-016 (reason-code texts):** the exact texts of D-DES-062 §5 are the DES ruling (PROPOSED, class I). For the browser, add connection texts from `browser_ux_requirements.md` §5. ENG may use them as placeholders; wording stays unapproved until you approve the whole set after seeing it in the build (OPEN-7).

## 5. Remaining ART layout and card-interaction items
| Item | Ruling (PROPOSED) |
|---|---|
| R-ART-036 river/roof/footprint | as D-DES-062 §1; bridge crossing and invariants in §1 above; Tamer Center roof stays off lanes x47–49 |
| R-ART-037 NPC frame | no DES objection to 96×128 with one-tile collision (ENG decides loader); browser limit: texture budget BR-31 |
| R-ART-023 card dock (DES-1…6) | restated and kept; for the browser add: no hover-only text, info control always visible (BR-23), dock must clear HP bars at 1366×768, 1920×1080 and 1640×720 |
| R-ENG-015 battlefield layout | **remains paused** (D-DES-059); the browser makes wide windows the first view, so the first review uses 1366×768, 1920×1080 and 1640×720 screenshots of the current layout, no new composition work |
| NPC art route N-A / N-B and credits | director's decision (DEP-03); ART must not spend credits |
| Browser load budget for art | ART assets obey BR-31 (BQ-3); the eight Beast sets may load before the first battle |

## 6. Decisions needed from the director
1. Confirm DD-2a–c approved or not approved; yes or no on DD-2d and DD-2e (KI-DES-051).
2. Authorise or refuse the sandbox taming route (Option A), and say whether Option B may be used for tests.
3. Go-ahead for `starter_kit.json` (R-ENG-019).
4. Browser scope questions BQ-1 (iOS Safari) and BQ-5 (hosting and who may test); ENG answers BQ-2, BQ-3, BQ-4.
5. N-A or N-B (DEP-03).
6. Approve or edit the PROPOSED texts (R-ENG-016, OPEN-5…7).
DD-1 stays on hold; DD-3…DD-6 stay on hold.
