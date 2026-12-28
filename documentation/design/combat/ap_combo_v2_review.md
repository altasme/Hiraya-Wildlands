# DES review of AP_COMBO_v2 (Hiraya-Phaser `claude/sleepy-johnson-94tfy2` @8d42c6f) — 2026-12-28

Status: **REVIEW ONLY. Neither the proposal nor its section 7 is approved; nothing to build** (QA: "Send v2 to Design", relayed). DES-run analytic checks only (damage-equivalent model of `cards.md` §4); I did not run the engine and did not re-run QA's simulation.

## 1. Answers to QA's four questions
1. **+2 AP (live today) vs the Director's original +1: keep +2.** QA's sim (Specials per fight 0.2 under +1, 1.9 under +2) matches what the AP arithmetic says: at +1 a 1 AP card every turn already uses all income, so a 4 AP Special needs a pure-saving streak. Under D-DES-097 (Special 4 AP, basics 1 AP) +2 is the value that makes both a Special and a basic per turn reachable.
2. **Capsule, Switch and Flee as first action only (ending the turn): yes.** Capture odds and the Tamer's turn cost stay as today (GDD §5.5, §8.8). Add one line to the proposal: Wait is also first-action-only; after a card the same button is End Turn (as v2 says), and a Beast with no legal card at turn start still gets Wait.
3. **Long fights at L20 (40+ rounds 7 % → 14 %): the existing wild 40-round cap (D-DES-087) already ends wild fights in a Draw (implemented in the pinned backend, `engine.ts`: `kind === "wild" && round >= wild_round_cap`).** NPC, Warden, POI-guard and PvP have **no cap** (only wild was approved), so doubling long fights matters there. DES recommendation: do not add a cap now; track "fights over 40 rounds" for NPC battles in the real-engine sim, and ask the Director only if it appears. The cause QA names (heals and guards outlasting damage) is real: heal and Guard values were priced for one card per turn.
4. **Is "each card once per turn" enough without a cap? Yes, with the bounds that already exist, plus one condition (section 2).** A turn is bounded by: ≤ 4 equipped cards, each once; AP ≤ 6 (cap) with +2 regeneration. Largest turn: bank 6 AP, then e.g. Special (4) + basic (1) = 5, or basic (1) + two 2 AP cards = 5; about 44–48 DE against about 21 in a normal 2-AP turn, and only after saving. Stun cannot chain (cooldown 2). An action cap would add a rule for no measured gain (QA's sim agrees).

## 2. The issue the proposal does not cover: card prices were built for ONE card per turn
`cards.md` prices damage by AP cost per **card** (power 9 / 14 / 20 / 27 / 35 for cost 1…5) assuming the turn is the limit. With several cards per turn **AP is the limit**, and then the cheapest card wins:
| Card (cost) | DE per use | **DE per AP** |
|---|---:|---:|
| Basic physical (1) | 10.8 | **10.8** |
| 2 AP attack (e.g. Leaf Dart, power 14) | 16.8 | 8.4 |
| 3 AP card (Ground Stomp, 3 AP, 2 targets) | 24 | 8.0 |
| Signature (4) | 28–38 (spec §6) | **7–9** |
So under combos with +2 AP, two basics per turn (21.6 DE) beats a Special-and-basic pattern, and the signatures lose their reason to exist. QA's sim shows exactly that symptom: Specials per fight 4.5 → 1.9 (with a greedy AI). Also the status values change: a Stun skips a whole multi-card turn, so Stun (16 DE) and Slow are worth more than priced; Guard and Empower last "turns", which are now bigger.
**Condition for approval:** re-price before building. Options for the Director (DES recommends A): **A.** make the curve convex, higher power per AP at higher cost, so a Special is the best use of AP (DES then re-prices 8 signatures and ~24 cards); **B.** a combo tax (each extra card in a turn costs +1 AP); **C.** keep one card per turn and let the proposal go. Whichever is chosen needs a real-engine sim with an AI that saves AP and orders buff-before-attack (v2 section 6 step 2 says this; it must come **before** any Director playtest, not after).

## 3. Other checks
- **EXP (D-DES-095):** the `actions` counter must count **turns acted**, not cards played (v2 says so); the "acted at least once" rule is unchanged.
- **Cooldowns:** v2's "cards used this turn do not count down at turn end" matches CR-07 clause 4.
- **Statuses tick once per turn** and **buff then attack in the same turn:** consistent with CR-10; the order of effects inside a turn needs one deterministic rule in the spec (cards resolve in the order played).
- **Sequencing:** do not stack this on D-DES-097 steps 1–3, which are still being built; the numbers there assume one card per turn. Recommend: finish and playtest steps 1–3, then re-price, then test combos behind a switch.
- **Documents that change if approved:** GDD §8.8 ("One of:" actions) and the CR-04 turn structure, CR-06, CR-10, CR-18 (EXP counter), `cards.md` price curve; §8.8 is in the P part.
- **Not checked by DES:** QA's simulation itself, the real engine, the client End Turn flow, PvP timing.

## 4. Positions on the three decisions in v2 section 7
1. Allow several cards per turn? **Not yet.** Yes in principle ("test it") only after the re-pricing in section 2 and after steps 1–3 are playtested.
2. +2 or +1? **+2.**
3. Capsule, Switch, Flee only as the first action? **Yes** (add Wait to the first-action list).
**Still for the Director:** the re-pricing choice A / B / C in section 2.

## 5. Update 2026-12-28 — correction after the real-engine simulation
See `ap_combo_repricing_proposal.md`. The claim in section 2 that "the cheapest card wins on damage per AP" and that option A (convex curve) is the fix was **wrong in emphasis**: cards can be used once per turn and a Beast has four cards, so cheap cards cannot be spammed. In the simulation a convex curve alone leaves 0.3 Specials per 1v1 fight (today 5.0). The working fix is signatures at 3 AP plus about 15–25 % lower attack power and an AP cap of 4 (option P1), or the rule-only option B. Section 1 answers 1–4 and section 4 positions stand.
