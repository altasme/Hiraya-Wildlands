# VS-1 BC economy: complete proposed reward and spending table (DD-1, D-DES-040)

Owner: DES. Date: 2026-12-21. Director response to DD-1: **HOLD pending review**; the capsule price (100 BC) and the starter kit (3 capsules + 1 Healing Potion) are kept as proposals, nothing is approved. This file gives the complete table and worked examples so the director can judge whether a player can play the core loop without being resource-starved.
Labels: **CA** CLIENT-APPROVED · **DIR** director-approved structure · **P** PROPOSED value. Units: integer BC. BC is never converted to BE or PHP (CA); no BE or PHP value appears here. Companion: `starter_parity.md` (the first-hour model that feeds the examples), `bc_rewards_analysis.md` (the approved structure D-DES-014).
Evidence: `balance/starter/bc_session.ts` (real engine win rates; 500 simulated accounts per starter; output `balance/out/bc_session.md`). The model uses the **proposed starter retune and onboarding of `starter_parity.md` (package C)**; without them the numbers for Sprigdeer are not meaningful.

## 1. The complete table
### 1.1 Starting balance and starter kit
| Item | Value | Status | Reason |
|---|---|---|---|
| Starting BC balance | **0 BC** | P | GDD §10.2 lists the BC sources (quests, defeating wild Beasts, boss raids, exploring, selling); a sign-up grant is not one of them, so DES does not add BC from nowhere. Alternative needing director/client approval: 100 BC welcome grant |
| Starter kit items (not BC) | **3 Essence Capsules + 1 Healing Potion**, once per account, after the starter purchase | **starter grant DIRECTOR-APPROVED 2026-12-22 (D-DES-044, `starter_kit_spec.md`); DD-1 otherwise on hold** | capture must work before the first capsule can be bought; the potion teaches the item |
### 1.2 Income (everything that pays BC in VS-1)
| Source | Amount | Damped by level gap? | Frequency | Status |
|---|---|---|---|---|
| Wild Beast defeated (KO) | `floor(enemy_level × bc_yield ÷ 5)`; `bc_yield` **Common 50 · Rare 75 · Epic 125** (so Common 10 × level, Rare 15 × level, Epic 25 × level) | yes (below) | every win | structure DIR, values P |
| Wild Beast **captured** | **0 BC** (the reward is the Beast; EXP is still paid) | n/a | — | P (resolves analysis §4.1) |
| Fled, lost, expired | 0 | n/a | — | P |
| NPC Tamer, **first defeat** (fixed amount, replaces the per-Beast formula) | **Scout 100 · Angler 250 · Prospector 250 · Warden 1,000** | never | once per account | structure DIR, values P |
| NPC Tamer **rematch** (24 h; the Warden has none) | per defeated Beast, same formula as wild: Scout 100, Angler 210, Prospector 280 | yes | once per 24 h each | P |
| Discovery location, **first visit** | **Eel Pool 100 · Glimmer Hollow 250** | never | once per account | structure DIR, values P |
| First defeat of each species (optional, **default off**) | 50 each (8 species = 400) | never | once per species | P, OPTIONAL |
| Quests | none (the quest system is deferred, D-DES-023) | — | — | — |
| Selling items | none in VS-1 | — | — | CA source, later milestone |
Gap damping (repeat income only): `gap = average active level − enemy level`; `m = clamp(100 − 10 × (gap − 5), 25, 100) %`; BC = floor(base × m / 100), at least 1. Gap 5 or less pays in full. Never applied to first-time rewards.
**Battle BC by wild level (full rate):**
| Wild level | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 |
|---|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| Common | 20 | 30 | 40 | 50 | 60 | 70 | 80 | 90 | 100 | 110 | 120 |
| Rare | 30 | 45 | 60 | 75 | 90 | 105 | 120 | 135 | 150 | 165 | 180 |
| Epic | | | | 125 | 150 | 175 | 200 | 225 | 250 | 275 | 300 |
**One-time BC available in VS-1:** NPC first defeats 1,600 + discovery 350 = **1,950 BC** (plus 400 if the optional species bonus is on).
### 1.3 Spending (everything BC can buy in VS-1)
| Sink | Price | Status | Note |
|---|---|---|---|
| Essence Capsule (Tamer Center shop) | **100 BC** | P | `data/items/item_essence_capsule.json` |
| Healing Potion (Tamer Center shop) | **500 BC** | **CA** | heals 30 % of max HP (P); cannot revive a fainted Beast (P default) |
| Beast recovery at the Tamer Center | **free** (30 s per damaged Beast, 2 min per fainted, P) | CA principle | not a sink |
| Taming, starter Beast, Beast Candy (₱350) | PHP only, never BC | CA | not BC |
| Other VS-1 BC expenses | **none**: no entry fees, no fast travel, no repair, no crafting, no equipment, no training, no NPC service. Those are CA BC uses of later milestones | CA (later) | stated so nobody assumes a hidden sink |
Capsule price in battle terms: a Common L3 win pays 30 BC, so one capsule is 3–4 early wins; at the forest average (L4.5, 55 BC mean) it is 2 wins.

## 2. Worked example 1: the first six encounters (hand-traceable; Sprigdeer starter after the proposed retune; early band L2–3)
EXP rule: `floor(level × exp_yield ÷ 5)` (Common 100, Rare 180), one Beast gets all of it; level-ups need `20 + 6 × L²` (L1 → 26, L2 → 44, L3 → 74, L4 → 116). Start: **0 BC, 3 capsules, 1 potion, L1**.
| # | Encounter | Result | BC | EXP | Beast level after | BC total | Capsules |
|--:|---|---|--:|--:|--:|--:|--:|
| 1 | PH_Mudhorn L2 (guided, Common) | win by KO | +20 | 40 | **L2** (14 left) | 20 | 3 |
| 2 | PH_Hoodfang L3 (Common) | win by KO | +30 | 60 | **L3** (30 left) | 50 | 3 |
| 3 | PH_Stinkbloom L2 (Rare) | win by KO | +30 | 72 | **L4** (28 left) | 80 | 3 |
| 4 | PH_Sprigdeer L3 (Common, new species) | **captured** with 1 capsule | 0 | 60 | L4 (88/116) | 80 | **2** |
| 5 | PH_Mudhorn L3 | lost (rests at the Tamer Center, free) | 0 | 0 | L4 | 80 | 2 |
| 6 | PH_Hoodfang L2 | win by KO | +20 | 40 | **L5** (12 left) | **100** | 2 |
After six encounters (about 10–15 minutes): **100 BC, 2 capsules, 1 potion, Beast L5, one captured Beast** (needs taming, sandbox ₱300). The player can buy 1 capsule now (back to 3) and still has the potion.

## 3. Worked example 2: a first session and several encounters (simulation)
Median (10th–90th percentile) over 500 simulated accounts per starter; policy: try to capture each *new* species on a win (up to 3 capsules, 60 % wild HP), buy a capsule whenever BC ≥ 100 and stock < 3, never buy a potion, no Tamer and discovery rewards (added below).
**Sprigdeer starter**
| After N encounters | wins | Beast level | BC earned | BC spent on capsules | BC balance | capsules in stock | species owned (of 8, captured but untamed) |
|--:|--:|--:|--:|--:|--:|--:|--:|
| 10 | 7 (4–9) | 6 (4–7) | 160 (50–260) | 100 (0–200) | 45 (5–85) | 1 (0–2) | 3 (2–4) |
| 30 | 25 (19–29) | 10 (9–11) | 944 (651–1152) | 500 (300–800) | 407 (59–744) | 3 (2–3) | 4 (3–4) |
| 60 | 55 (49–59) | 14 (13–14) | 2107 (1848–2314) | 500 (300–900) | 1577 (1091–1905) | 3 (3–3) | 4 (4–4) |
| 100 | 95 (89–99) | 17 (16–17) | 3080 (2878–3255) | 500 (300–900) | 2560 (2150–2832) | 3 (3–3) | 4 (4–4) |
**Mudhorn starter**
| After N encounters | wins | Beast level | BC earned | BC spent on capsules | BC balance | capsules in stock | species owned (of 8, captured but untamed) |
|--:|--:|--:|--:|--:|--:|--:|--:|
| 10 | 6 (3–9) | 5 (4–6) | 140 (50–225) | 100 (0–200) | 50 (0–85) | 1 (0–3) | 2 (2–3) |
| 30 | 22 (16–26) | 9 (8–10) | 736 (510–925) | 500 (300–700) | 225 (38–494) | 3 (2–3) | 4 (3–4) |
| 60 | 50 (43–54) | 13 (12–13) | 1821 (1573–2055) | 500 (300–900) | 1273 (872–1615) | 3 (3–3) | 4 (4–4) |
| 100 | 88 (81–93) | 16 (15–16) | 2853 (2652–3021) | 500 (300–900) | 2334 (1906–2612) | 3 (3–3) | 4 (4–4) |
**Hoodfang starter**
| After N encounters | wins | Beast level | BC earned | BC spent on capsules | BC balance | capsules in stock | species owned (of 8, captured but untamed) |
|--:|--:|--:|--:|--:|--:|--:|--:|
| 10 | 6 (4–8) | 5 (4–7) | 150 (60–260) | 100 (0–200) | 50 (5–90) | 1 (0–3) | 3 (2–3) |
| 30 | 21 (16–25) | 10 (9–10) | 821 (580–1026) | 400 (200–700) | 379 (79–668) | 3 (3–3) | 3 (3–4) |
| 60 | 46 (40–52) | 13 (12–14) | 1833 (1570–2050) | 500 (300–900) | 1285 (853–1591) | 3 (3–3) | 4 (4–4) |
| 100 | 83 (76–89) | 16 (15–16) | 2790 (2575–2977) | 500 (300–900) | 2255 (1837–2528) | 3 (3–3) | 4 (4–4) |
How to read it: a 60-minute session is about 30 encounters. By then a player has **about 740–950 BC earned**, has spent **400–500 on capsules**, holds **3 capsules**, and keeps a **balance of 220–410 BC**. Even the unlucky tenth percentile keeps 38–79 BC and 2–3 capsules. By 100 encounters the balance is **2,250–2,560 BC and unused**: BC is in **surplus** in VS-1, because the only BC shop items are capsules and potions.
**Same session with the one-time rewards a thorough tester can add** (a tester with three battle-ready Beasts, `starter_parity.md` §7): Scout +100, Eel Pool +100 (river), Glimmer Hollow +250 and the Angler +250, Prospector +250, Warden +1,000 when reached. By the end of a first session that reaches the Scout and the Eel Pool: about **400 + 200 = 600 BC**; reaching the Warden adds 1,000 and opens the cave.

## 4. Can the player play the core loop without being starved?
| Question | Answer (model, P values) |
|---|---|
| Can a new player capture before earning anything? | yes: 3 capsules in the kit; a Common takes about 2.2 capsules at full HP, 1.5 at half HP; a Rare 3.3 / 2.2; an Epic 6.7 / 4.5 (CR-16, `bc_rewards_analysis.md` §2) |
| How long until the first capsule is paid for? | the first 100 BC arrives around encounter 5–6 (example 1); the median account has re-bought one capsule by encounter 10 |
| Is there a stretch with 0 capsules and 0 BC? | only in the unlucky tail of the first 10 encounters (10th percentile: 0–2 capsules, 5–85 BC). A player can always keep fighting: capsules are optional, EXP and BC do not depend on them |
| Does BC block anything outside capture? | no. Recovery is free, taming and Candy are PHP, the Warden and the gate need Beasts, not BC |
| Is the potion worth 500 BC? | it costs about 10 average wins (about 15–20 at L2–4), heals 30 % of one Beast and cannot revive; the free Tamer Center is the main loop, so it stays a convenience, never a requirement |
| What does a Rare or Epic capture cost? | Stinkbloom L4 at 50 % HP: 45 % chance, 2.2 capsules on average = about 220 BC; Glimmerbat L9 at 50 % HP: 22 %, about 4.5 capsules = about 450 BC; the first Epic is also a free POI encounter once |
**Sensitivity (Sprigdeer starter, same model; median balance / capsules in stock at 30 encounters):**
| Capsule price | Battle BC | balance | stock | verdict |
|---|---|--:|--:|---|
| 100 | 100 % | 407 | 3 | proposed |
| 150 | 100 % | 176 | 3 | still comfortable |
| 100 | 60 % | 91 | 3 | thin but playable |
| 150 | 60 % | 87 | 1 | **starved** (stock 1, 10th percentile 0 capsules) |
So the proposed pair (100 BC, yields 50/75/125) has **a margin of roughly 40 % less income or a 50 % higher price before capture starts to bind**. If the director wants more safety, keep yields and set the capsule at 80–100 BC.

## 5. Design risks and open points
1. **BC surplus.** After about 60 encounters BC has nothing to buy but capsules and 500-BC potions (crafting, equipment, training and services are CA but later). The playtest should watch the balance; do not add a sink in VS-1.
2. **Early band and guided fight** (`starter_parity.md`) matter here: without them the Sprigdeer starter wins almost nothing and earns almost nothing, so the BC examples above would not hold.
3. **First defeat vs rematch.** Scout first defeat (100) equals one rematch (100). That is intentional: no farm at first, a modest daily top-up later. Angler first 250 vs rematch 210, Prospector 250 vs 280 (a rematch pays slightly more than the first: raise the Prospector first defeat to **300** if the director prefers monotonic rewards; DES default keeps 250).
4. **Not decided:** the optional species bonus (default off), a welcome grant, anti-bot fatigue (deferred), capsule drops from wild Beasts (none in VS-1).
5. **ENG needs:** schema fields (`bc_yield` per Beast; one-time rewards on NPC and POI; starter kit config; shop price already exists as `shop_price_bc`), BC reward settlement inside the existing idempotent battle settlement (D-ENG-041), the capsule shop, the kit grant, and a UI line "BC +N" in the result screen. The capsule's loader (`items.ts`) ignores non-heal items today.

## 6. Decision requested
| ID | Decision | Default |
|---|---|---|
| DD-1 | Approve §1 as playtest starting values, or return it with changes (price, yields, starting balance, species bonus, Prospector 250/300) | stays on HOLD until you answer; ENG builds nothing yet |
Nothing here is CLIENT-APPROVED except the Healing Potion price and the existence of BC sources and uses.

## Change log
| Date | Change |
|---|---|
| 2026-12-21 | Created (D-DES-040) in response to the DD-1 hold |
