# Hiraya Wildlands — Lead Developer Review of GDD v1

> **Status update, 2026-12-21 — client direction received.** The client has decided that
> regulatory and business-model concerns are outside development scope. Recommendations C1–C3
> (economy redesign, legal gate, free starter) and the GDD v2 changes based on them are **withdrawn**;
> GDD v2.1 restores every client system as CLIENT-APPROVED. This file is kept as the historical
> review record. The findings that still apply to development (elements M1–M2, combat M3, harvest
> M4, number questions M5, capture M8) are carried into GDD v2.1 as fixes or client questions (§19).

**Reviewed:** `HIRAYA WILDLANDS.txt` ("Initial Development Design Baseline")
**Output:** `documentation/gdd/HIRAYA_WILDLANDS_GDD_v2.md` (the improved GDD; this file explains why it changed)
**Date:** 2026-12-21

This review is written to the working agreement in `CLAUDE.md`: honest assessment over optimism.
Findings are ranked. Every fix that needed a number or rule I could not source is tagged **PROPOSED**
in GDD v2 and logged in `documentation/decisions.md`, so the departments can keep moving while the
director confirms or overrides.

---

## Verdict in one paragraph

The creative core is good and buildable: habitat encounters (which avoid needing overworld Beast
animation), Beast-only progression, per-Beast AP, three-row formations, and the harvest-or-keep
decision are a coherent, original loop. The document is not yet buildable because (1) almost every
combat and progression number is undefined, (2) the elemental table contradicts itself in 9 places,
and (3) the economy as written is financially insolvent and sits squarely in regulated territory
(investment contracts, pyramid/chain-distribution rules, e-money/payouts, games of chance). The scope
("MMORPG") does not match the budget (₱18,200, mostly AI tooling) or the team (one director plus AI
sessions). GDD v2 keeps the vision, but re-sequences the work into a single-player vertical slice
first, with all real-money systems behind a legal gate.

---

## Critical findings (block development or launch)

### C1. The harvest economy pays out more than it takes in
Taming price equals the Level 10 PHP reference value, and the Level 30 value is 2–3× the taming
price (this is what the "Reference Multiplier" column in §3.4 actually is: L30 value ÷ taming price).

| Rarity | Player pays to tame | L30 reference | Net to player after 10% fee | Operator keeps after 9% referral + ~3% payment fee (assumed) | Operator result per L30 harvest |
|---|---:|---:|---:|---:|---:|
| Common | ₱300 | ₱600 | ₱540 | ₱264 | **−₱276** |
| Rare | ₱600 | ₱1,200 | ₱1,080 | ₱528 | **−₱552** |
| Epic | ₱1,500 | ₱3,750 | ₱3,375 | ₱1,320 | **−₱2,055** |
| Mythic | ₱4,500 | ₱13,500 | ₱12,150 | ₱3,960 | **−₱8,190** |
| Legendary | ₱15,000 | ₱45,000 | ₱40,500 | ₱13,200 | **−₱27,300** |

Every Beast taken to Level 30 and cashed out is a guaranteed loss for the operator. The only money
that can cover it is newer players' purchases. That is the structure of a Ponzi scheme regardless of
intent, and it will also attract bot farms, because levelling a Beast to 30 is a guaranteed 80–170%
return. The payment-fee figure is an assumption; the conclusion holds even at 0%.

### C2. Real-money cash-out + paid entry + six-level commissions = regulated activity
In the Philippines this design touches, at minimum (needs a lawyer, not a game designer):
- **SEC** — investment contracts / unregistered securities. The SEC has issued advisories against
  play-to-earn platforms, e.g. [SEC advisory on unregistered P2E platforms (GMA)](https://www.gmanetwork.com/news/money/personalfinance/803125/sec-warns-public-vs-dealing-with-unregistered-play-to-earn-crypto-platforms-foreign-entities/story),
  [Gameloot advisory](https://www.sec.gov.ph/?p=109611), [Axie/Sky Mavis not registered (Manila Bulletin)](https://mb.com.ph/2021/08/24/axie-infinity-or-sky-mavis-not-registered-with-sec/).
- **DTI** — the Consumer Act (RA 7394) and [DAO No. 08 s. 2002](https://dti.gov.ph/sdm_downloads/department-administrative-order-no-08-s-2002)
  prohibit chain-distribution and pyramid sales schemes; see [DTI warning on online pyramid schemes](https://dti.gov.ph/archives/news-archives/online-pyramid-scheme).
  A 6-level, 9% commission tree is exactly what regulators examine.
- **BSP** — holding player value and paying it out in PHP likely needs e-money / payment-system
  registration, or a licensed partner. **[VERIFY with counsel]**
- **PAGCOR** — capture rarity is random; paying to tame a randomly obtained Beast that can be cashed
  out for more than it cost may be treated as a game of chance with prizes. **[VERIFY with counsel]**
- Also: AMLA reporting, BIR tax, Data Privacy Act (KYC data), minors (real money requires age checks).

GDD v1 already says these systems need legal review. GDD v2 makes that a hard gate (Legal Gate
LG-1): no withdrawal, referral, payment or PHP-reference-value code or UI is built before it passes.

### C3. There is no free way to play
Captured Beasts cannot battle until tamed with PHP; the starter Beast costs ₱300. So the game has a
mandatory paid entry, and every new Beast that can fight costs real money. Combined with C1 this
reads as "buy in, earn back more", which is the message regulators and app stores act on. It is
also a design problem: a player cannot try the core loop without paying. GDD v2 adds a free starter
Beast and a BC (soft currency) taming path for the slice; PHP pricing is a director decision (D-12).

### C4. Scope vs. budget and team
₱18,200 (≈ a few months of AI subscriptions plus ₱8,300 of art) cannot build an MMORPG, and the GDD
says so itself in §18. Ranked risk, consistent with `CLAUDE.md` §5: **art production** (painted 2D
Beasts with battle animation is the most expensive thing in this game), then combat balance, then
content volume, then server/multiplayer operations. GDD v2 adds an explicit vertical slice (§2) with
content counts sized to the art budget.

---

## Major findings (rules that contradict or are missing)

### M1. Elemental table has 9 contradictions
Read as "A is strong against B" ⇔ "B is weak against A", these rows disagree:

| Listed | But |
|---|---|
| Aero strong vs Flora | Flora's weak list has no Aero |
| Lux strong vs Venom | Venom's weak list has no Lux |
| Arcane strong vs Terra | Terra's weak list has no Arcane |
| Venom strong vs Flora | Flora's weak list has no Venom |
| Venom strong vs Aqua | Aqua's weak list has no Venom |
| Mecha strong vs Aero | Aero's weak list has no Mecha |
| Pyro weak to Terra | Terra's strong list has no Pyro |
| Terra weak to Aqua | Aqua's strong list has no Terra |
| Volt weak to Mecha | Mecha's strong list has no Volt |

Also: "weak against" is undefined (does it mean my attacks deal −20% to them, or their attacks deal
+25% to me?). Only the second reading makes the Umbra/Lux rows coherent. GDD v2 defines one 12×12
attack table as the single source of truth and uses the union of both lists as the PROPOSED
baseline. With the union, Flora is hit super-effectively by 4 elements while Umbra, Lux and Arcane
are hit by only 1 each; Design must rebalance (D-07).

### M2. Five elements have no habitat
Volt, Aero, Umbra, Lux and Arcane appear in no habitat (§4.2), so they cannot be encountered.

### M3. Combat is undefined
Team size, turn order, AP values, card model, switching, status effects, win/lose, capture-in-battle
and PvP sync are all open (v1 §7.7). Nothing in combat can be implemented without them. GDD v2
gives PROPOSED defaults for all of them (D-09, D-10) so Engineering can build a graybox and Design
can tune numbers in data rather than wait.

### M4. Harvest rules are ambiguous
"At Level 10 or Level 30": exactly, or at-or-above? Is there a level cap? Can a Level 30 Beast be
harvested for the L10 reward? GDD v2: L10–29 → L10 tier, L30 → L30 tier, cap 30 for the slice (D-11).

### M5. Number errors
- Epic Level 30: 12 BE vs ₱3,750. Every other row is ₱300 per BE; 12 BE would be ₱3,600 (or the
  reward should be 12.5 BE). Logged D-13.
- Minimum cash-out ₱1,000 = 3.33 BE at the implied rate; not a whole number of BE.
- Beast Candy (₱350) costs more than taming a Common (₱300). A heal should not cost more than the Beast.
- "Reference multiplier" column has no stated use. It is the L30 ratio; v2 labels it that way.

### M6. Systems referenced but never designed
Crafting, materials, equipment upgrades, "Beast training", NPC services, item selling, boss raids,
chat. They appear as BC sinks/sources but have no design. GDD v2 moves them to "post-slice, not
designed"; the slice economy uses only systems that exist.

### M7. Platform and "Web2"
No target platform is stated. "Web2" means "not blockchain", but a reader can take it as "runs in a
browser". GDD v2 states the PROPOSED platform (D-03) and defines Web2 in the glossary.

### M8. Capture flow unclear
Does capture happen inside a battle (weaken, then capsule) or on encounter? What do Essence Capsules
cost, and can capture fail? GDD v2 PROPOSES capture as an in-battle Tamer action against wild Beasts
with HP-scaled success (D-10).

---

## Minor findings

- "Trainer Center" — players are "Tamers", and the term is close to a well-known franchise's healing
  building. Renamed placeholder "Tamer Center" (D-16); Design to name it.
- The title "Hiraya" is Filipino, but nothing else in the world is. There's a strong, original
  identity available from Philippine wildlife and myth; if used, it needs cultural-integrity rules
  (Design brief §6).
- Rarity is defined only by money ("greater economic value"). It needs a gameplay meaning too.
- Overworld is top-down, battle is left-vs-right side view: two camera conventions. That is fine and
  actually cheap (Beasts only need battle art) but the GDD must say so for Art (D-17).
- Payment providers KantoPay, SikatPay and QuickPay PH could not be found in a web search.
  **[VERIFY]** they exist and are licensed before any integration work.
- 10–20 concurrent players on one VPS is a reasonable test target, not a launch target. Fine as written.

---

## What changed in GDD v2 (summary)

1. Added document control, RFC 2119 wording, PROPOSED / [VERIFY] tags, and a decision register.
2. Added §2 Scope Reality and the **Vertical Slice** definition with content counts.
3. Rewrote the elemental system as one attack table with a defined damage rule (integer math).
4. Filled every combat gap with PROPOSED defaults, owned by Design for tuning.
5. Defined capture, taming, harvesting windows, level cap and the free starter path.
6. Added the economy sustainability analysis and **Legal Gate LG-1** in front of all real-money systems.
7. Added production-ready art specs (perspectives, rig approach, asset counts, naming).
8. Added the technical architecture for a server-ready but offline-first build.
9. Re-sequenced milestones (M0–M5) around the slice; real money is last.
10. Converted "open decisions" into a register with an owning department per item.
