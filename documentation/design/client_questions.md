# Client Question & Decision Log — Hiraya Wildlands

Owner: Game Design (DES). Task: DES-002. Source of questions: GDD v2.1 §19 (+ §10.7, §12), and
Q-P2 (added 2026-12-21, referenced by `TECHNICAL_ARCHITECTURE.md` §9).

**How to read this file**
- Every question is **TBD** until the client answers. A *Recommendation* is a development suggestion
  (**PROPOSED**), never an approval. *Interim* is what development builds meanwhile, so the
  question doesn't block work. Interims never change a CLIENT-APPROVED (CA) item.
- No recommendation here invents an economic value. Where a value is needed (BE→PHP rate,
  settlement window, thresholds), the client sets it and the recommendation is about the *form*.
- **Recording an answer:** the director appends a `D-CLI-###` row to `documentation/decisions.md`
  quoting the client's answer → DES updates the GDD and this file (*Status* = ANSWERED, with the
  D-CLI ID) → DES logs it in `documentation/handoff/design.md` with *Affects*.

**Priority** = the earliest task that needs the answer. `—` means nothing is blocked yet.

## Summary
| ID | Question (short) | Needed by | Interim | Status |
|---|---|---|---|---|
| Q-B1 | ₱300 initial Beast vs normal capture/taming | ENG-015 (M2) | D-23 | TBD |
| Q-B2 | Release of Beasts; collection limit | ENG-015 (M2) | No release; cap 100 (D-24) | TBD |
| Q-B3 | Is the initial purchase required before any capture? | DES-010, ENG-015 (M2) | Yes, as written | TBD |
| Q-B4 | Is Level 30 the cap? | DES-007 (M1) | Cap 30 (D-11) | TBD |
| Q-B5 | Traits / variations | — (post-VS-1) | None in VS-1 | TBD |
| Q-C1 | Approve element fixes E1–E9; review Umbra/Lux | ENG-008 (M1) | GDD §7.4 table (D-07a) | TBD |
| Q-C2 | Card acquisition beyond level unlock | DES-006 (M1) | Level unlock only | TBD |
| Q-E1 | BE→PHP conversion `be_to_php()` | ENG-021 (M4) | Unset; withdrawals `not_configured` (D-32) | TBD |
| Q-E2 | Epic L30: 12 BE vs ₱3,750 | DES-003 (M0) | Kept as written (D-13) | TBD |
| Q-E3 | Meaning of "Reference Multiplier" | — | Display only, unused in formulas | TBD |
| Q-E4 | ₱1,000 minimum on gross? BE divisibility on withdrawal | ENG-021 (M4) | Gross; whole BE not assumed | TBD |
| Q-E5 | 10% fee taken in PHP from the payout | ENG-021 (M4) | As the GDD examples show | TBD |
| Q-E6 | Can BE be bought with PHP? | DES-008 (M1) | No; harvest is the only source | TBD |
| Q-E7 | Player-to-player BC/BE transfers | — (M5) | None | TBD |
| Q-R1 | Commission basis | ENG-020 (M4) | Price paid (TECH ARCH §11) | TBD |
| Q-R2 | Commission payout currency | ENG-020 (M4) | Recorded in PHP centavos | TBD |
| Q-R3 | Commission withdrawal threshold | ENG-020 (M4) | Unset | TBD |
| Q-R4 | Settlement schedule (pending → available) | ENG-020 (M4) | Stay `pending` | TBD |
| Q-R5 | Refund after a commission was paid out | ENG-020 (M4) | Reversal entry recorded; no payout recovery | TBD |
| Q-R6 | Referral account eligibility | ENG-020 (M4) | All registered accounts accrue | TBD |
| Q-R7 | Rounding of commissions | ENG-020 (M4) | Floor per recipient (D-29) | TBD |
| Q-W1 | Habitats for Volt, Aero, Umbra, Lux, Arcane | DES-005 (M0) | D-25 additions | TBD |
| Q-W2 | Initial region count and map dimensions | DES-009 (M1) | 1 region (VS-1) | TBD |
| Q-M1 | PvP matchmaking, ranking, rewards | ENG-023 (M5) | Not in VS-1 | TBD |
| Q-M2 | Marketplace permissions, listings, limits | — (M5) | Not in VS-1 | TBD |
| Q-M3 | Chat and social features | — (M3/M5) | Not in VS-1 | TBD |
| Q-P1 | First payment provider; API docs + sandbox | ENG-022 (M4) | SandboxProvider (D-31) | TBD |
| **Q-P2** | **Refund of a taming payment after the Beast was tamed or used** | ENG-015 (M2), ENG-022 (M4) | Record + flag for operator review; no automatic Beast change | TBD — **new** |
| Q-A1 | Account verification method/provider for withdrawals | ENG-021 (M4) | Verification flag only | TBD |
| Q-T1 | Target platforms | ENG-018 (M2) | Windows + Android landscape (D-03) | TBD |
| **Q-V1** | Essence Capsule appearance and activation (CA: activated, not thrown; nothing else decided) | ART/ENG VFX (M2) | No device drawn; "Capsule activated" light motes; constraints in `vfx_review.md` §5 | TBD — **new** |

**Answers wanted first** (they block M0/M1 design work): Q-E2, Q-W1, Q-C1, Q-B4, Q-C2.

---

## Beasts

### Q-B1 — How does the ₱300 initial Beast relate to normal capture and taming?
- **CA facts:** new players can acquire an initial usable Beast for ₱300; it introduces capture,
  taming and collection (GDD §4.6). Common taming is also ₱300 (§4.5).
- **Options:**
  a. **Starter pick (D-23):** after Tamer creation, choose 1 of 3 starter species, pay ₱300, the
     Beast is created `tamed` at L1, then a guided first battle.
  b. **Guided capture:** a scripted first encounter; the player captures a Common, then pays the
     ₱300 Common taming price. The "initial Beast" is just the first normal taming.
  c. Both: (a) is the default path, (b) is available later as the normal process.
- **Recommendation (P):** (a). It gives the player a battle-ready Beast immediately, and that is
  needed for capture (see Q-B3). It's a separate purchase type (`sku_initial_beast`) that qualifies
  for HIRAYA NETWORK commissions as the client listed (§12).
- **Also confirm:** may a player buy more than one initial Beast? (P: once per account.)

### Q-B2 — Can captured or tamed Beasts be released? Is there a collection limit?
- **Options:** a. No release. b. Release `captured` Beasts only. c. Release both.
  Limit: a. none; b. fixed cap; c. cap expandable (e.g. premium service, later).
- **Recommendation (P):** (b) release of `captured` Beasts only, with a confirmation step; `tamed`
  Beasts leave only by harvest, so every paid taming keeps a clear record. Cap 100 for VS-1 (D-24).
- **Interim:** no release; cap 100, enforced by the server.

### Q-B3 — Is the initial purchase required before any capture?
- **Why it arises:** capture happens in battle (§5.5, P); only `tamed` Beasts battle (CA). A player
  with no tamed Beast can't battle, so can't capture.
- **Options:**
  a. **Confirm as intended:** the ₱300 initial Beast is the entry to capture.
  b. Capture without battle for players with no tamed Beast (a capsule on encounter). This changes
     the capture flow.
  c. A loaned, non-owned tutorial Beast for the first capture only.
- **Recommendation (P):** (a), consistent with the client's stated purpose of the initial Beast.
  (b) and (c) are listed only so the client sees the alternatives.
- **Interim:** (a). Encounter checks are skipped while the player has no battle-ready Beast
  (`documentation/design/combat_rules.md` CR-01).

### Q-B4 — Is Level 30 the cap?
- **Options:** a. 30 is the permanent cap. b. 30 for now, higher later (with or without new
  harvest tiers). c. No cap.
- **Recommendation (P):** (b): cap 30 in VS-1; any later levels must not change the L10/L30
  rewards (CA).
- **Interim:** cap 30 (D-11); the cap is data.

### Q-B5 — Can Beasts have traits or variations? (v1 §19.1)
- **Recommendation (P):** none in VS-1. Revisit after the balance sim (DES-007), because traits
  multiply balancing and art work.

---

## Cards and elements

### Q-C1 — Approve element fixes E1–E9; review Umbra/Lux
- **Context:** v1's strong/weak lists disagree in 9 places. The proposal adds each missing reciprocal
  and removes nothing (GDD §7.3). The director approved the GDD §7.4 table as the development source
  (D-DES-001). **This is not client approval.**
- **Options per fix:** keep the proposed fix, or the listed alternative (remove the v1 entry instead).
- **Recommendation (P):** approve all nine as proposed. Review Umbra/Lux (mutual +25%) and Flora
  (weak to 4 elements) after balance sim runs (DES-007). Any change after that comes back as a new
  question.
- **Interim:** GDD §7.4 table.

### Q-C2 — Can cards be acquired other than by level unlock?
- **Options:** level unlock only; plus quest rewards; plus items (e.g. card scrolls bought with BC);
  plus premium (BE/PHP) sources.
- **Recommendation (P):** level unlock only in VS-1. Any premium card source would be a new
  monetization stream and needs explicit client approval.

---

## Economy (GDD §10.7)

### Q-E1 — What is `be_to_php()`?
- **Fact:** 9 of 10 harvest rows imply ₱300 per BE; v1 says the conversion formula is undefined.
- **Options:** a. fixed rate (the client chooses the value; ₱300 is what the tables imply); b. a
  variable rate set by the operator from time to time; c. tiered by amount or account status.
- **Recommendation (P):** none on the value. The client's financial model sets it (CA §10.6). On
  the form: a single server-config value with an effective-from date, so changes are auditable.
- **Interim:** unset; the withdrawal endpoint returns `not_configured` (D-32).

### Q-E2 — Epic L30: 12 BE or ₱3,750?
- **Fact:** ₱3,750 ÷ 12 BE = ₱312.50/BE; every other row is ₱300/BE.
- **Options:** a. 12.5 BE (the PHP value stands; the ledger stores micro-BE, so 12.5 is possible);
  b. ₱3,600 (the BE value stands); c. both as written (₱312.50/BE intended).
- **Recommendation (P):** client choice; any of the three is implementable. Needed before the
  economy config (DES-003) is final.
- **Interim:** 12 BE and ₱3,750 exactly as written (D-13).

### Q-E3 — What is the "Reference Multiplier"?
- **Fact:** in every row it equals L30 PHP reference ÷ taming price.
- **Recommendation (P):** confirm it is descriptive only and not used in any formula. Store it in
  config for display, unused by rules.

### Q-E4 — Does the ₱1,000 minimum apply to gross? Is BE divisible on withdrawal?
- **Fact:** if Q-E1 is ₱300/BE, ₱1,000 gross = 3.333… BE, which no BE unit represents exactly.
- **Options for divisibility:** a. whole BE only (the effective minimum becomes the smallest whole
  BE whose gross is ≥ ₱1,000); b. any amount down to 0.000001 BE with a stated rounding rule; c. the
  player enters a PHP gross amount and the server derives the BE.
- **Recommendation (P):** minimum on gross (as the examples show); (a) whole BE, the simplest to
  audit. Final choice after Q-E1.

### Q-E5 — Is the 10% fee taken in PHP from the payout?
- **Recommendation (P):** confirm, as the GDD examples show (₱1,000 gross → ₱100 fee → ₱900 net).
  The fee is computed on gross in centavos, rounded down (TECH ARCH §10).

### Q-E6 — Can BE be bought with PHP directly?
- **Recommendation (P):** no. v1 lists harvesting and "other explicitly approved future sources"
  only. Any direct BE purchase would be a new source and needs explicit client approval.

### Q-E7 — Which player-to-player transfers are permitted, for BC and BE?
- **Recommendation (P):** none until the marketplace is designed (Q-M2). Transfers are excluded from
  referral commissions in any case (CA §12).

---

## HIRAYA NETWORK (GDD §12) — rates 5/1/1/1/0.5/0.5 are CA and not open

### Q-R1 — Commission basis
- **Options:** a. price paid by the player (after any discount); b. list price; c. net of payment
  provider fees; d. net of fees and taxes.
- **Recommendation (P):** (a). It's known at fulfillment, independent of provider fee schedules, and
  verifiable from the purchase record.
- **Interim:** price paid (TECH ARCH §11).

### Q-R2 — Payout currency
- **Options:** PHP; BE; BC; other.
- **Recommendation (P):** PHP. The commission ledger is in centavos, and commissions on PHP
  purchases stay separate from gameplay currencies (CA principle §11).

### Q-R3 — Commission withdrawal threshold
- **Recommendation (P):** client sets the value. For a consistent player message it could match the
  ₱1,000 BE withdrawal minimum, but that's only a suggestion.

### Q-R4 — Settlement schedule (when does pending become available?)
- **Recommendation (P):** after the payment provider's refund/chargeback window for that purchase
  closes. The client sets the window per provider once one is chosen (Q-P1).
- **Interim:** commissions stay `pending`.

### Q-R5 — What happens on a refund or reversal after the commission was paid out?
- **CA fact:** commissions are adjusted on refund or reversal (§12 step 7).
- **Options:** a. a negative entry offsets the beneficiary's future commissions; b. the operator
  absorbs paid-out amounts; c. recover from the beneficiary's other balances.
- **Recommendation (P):** (a), and never debit BC or BE to recover commissions.
- **Interim:** a reversal entry is recorded; nothing is recovered from paid-out amounts.

### Q-R6 — Referral account eligibility
- **Options:** any registered account; only verified accounts; age/region limits.
- **Recommendation (P):** any registered account accrues; withdrawing commissions requires the same
  verification as BE withdrawal (Q-A1).

### Q-R7 — Rounding
- **Recommendation (P):** confirm D-29: floor per recipient in centavos; remainders stay with the
  operator. Example: ₱333.33 purchase → L1 5% = 1,666.65 → 1,666 centavos.

---

## World

### Q-W1 — Habitats for Volt, Aero, Umbra, Lux, Arcane
- **Fact:** v1's habitat table gives these five elements no habitat, so they can't be encountered.
- **Options:** a. approve D-25 (Cave + Arcane, River/Lake + Volt, Coastal + Aero, a new
  Shrines/Ruins habitat for Umbra and Lux); b. Discovery-only (POIs) for some or all five; c. a mix.
- **Recommendation (P):** (a) for habitats; the rarest of these may also appear at Discovery POIs.
  **Needed for the VS-1 roster (DES-005):** VS-1's cave and river habitats would add Arcane and Volt.
- **Interim:** D-25.

### Q-W2 — Initial region count and map dimensions
- **Recommendation (P):** 1 region for VS-1 (GDD §2.2). Dimensions are proposed in DES-009 from the
  art budget once ART's per-asset quote (R-DES-003) is in.

---

## Multiplayer

### Q-M1 — PvP matchmaking, ranking, rewards
- **Recommendation (P):** defer to M5. VS-1 has no PvP. Before design starts, confirm whether PvP
  may award EXP (CA lists PvP as an EXP source) and whether it may award any currency.

### Q-M2 — Marketplace permissions, listing rules, limits
- **Recommendation (P):** defer to M5. It depends on Q-E7.

### Q-M3 — Chat and social features
- **Recommendation (P):** M3 adds presence only. Chat (and its moderation needs) is decided before M5.

---

## Payments and accounts

### Q-P1 — Which provider first? API docs and sandbox credentials
- **Fact:** KantoPay, SikatPay and QuickPay PH were not found by a web search (2026-12-21); please
  confirm names/URLs. Coins.ph Business is the only listed provider with possible payouts.
- **Recommendation (P):** pick one provider that supports both purchases and payouts if possible.
  Integration starts on receipt of API docs and sandbox credentials.
- **Interim:** `SandboxProvider` (D-31).

### Q-P2 — Refund of a taming payment after the Beast was tamed or used (new)
- **Why it arises:** a taming is fulfilled when payment is confirmed: the Beast becomes `tamed` and
  can battle, gain levels and be harvested for BE. A provider can later report a refund or chargeback
  on that payment. GDD §11 (CA) requires handling refunds and reversals, and §12 (CA) requires
  commission adjustment, but nothing defines what happens **to the Beast**. This is a client
  decision; development won't invent an automatic rule.
- **The client is asked to decide each case:**
  1. **Refund while the Beast is still `tamed`, never used** (no battle, no EXP).
  2. **Refund after the Beast has been used** (battled, gained EXP/levels, equipped cards).
  3. **Refund after the Beast was harvested** (BE already credited), and the sub-case where that BE
     was spent or withdrawn.
  4. **Refund while the Beast is in a battle**, queue or pending trade.
  5. Does the same policy apply to the **₱300 initial Beast** (Q-B1)?
  6. Related, same principle: a refund of **Beast Candy** after the heal was used, and of a
     **cosmetic** after it was equipped.
- **Options the client may choose from (per case), for illustration only:**
  a. Beast returns to `captured` (keeps level/EXP); b. Beast returns to `captured` and progress
  resets; c. Beast stays `tamed` and the account is flagged for operator review; d. manual operator
  decision every time; e. account action (suspension) for chargebacks judged fraudulent.
- **Recommendation (P):** none on the outcome; this is a commercial and fraud-policy decision. We
  recommend that whatever is chosen is applied by the server through ledger and audit entries
  (never by deleting records) and that the player is told the outcome on screen.
- **Interim (TR, not a reversal rule):** the server records the refund on the purchase, applies the
  CA commission adjustment (§12 step 7), writes an `audit_log` entry, and flags the account and the
  Beast for operator review. **The Beast's state, level, EXP and any harvested BE are not changed
  automatically.**

### Q-A1 — Account verification method and provider for withdrawals
- **Recommendation (P):** decide with Q-P1. The payout provider may offer verification; choose
  before M4. Withdrawals stay behind `withdrawals_enabled` until then.

### Q-V1 — What does the Essence Capsule look like and how does it activate? (new)
- **CA facts:** the item is the **Essence Capsule**; it is **activated during the capture process, not thrown** (GDD §5.5, Appendix A). No appearance, shape, colour, origin point or animation has been approved.
- **Options (for the client to choose or replace):**
  a. A small object held and **opened/activated at the player's side of the battle**, releasing an energy that settles on the wild Beast (no arc, no flight).
  b. A **field effect** only: a glyph or ring forms on the wild Beast; the capsule item exists in the inventory but is not shown as a device in battle.
  c. A device **placed** on the ground at the Beast's feet (activated, then it resolves).
- **Recommendation (P):** (b) or (a): least risk of looking like a thrown ball and cheapest for ART. Whatever is chosen follows the 11 requirements in `documentation/design/vfx_review.md` §5 (one roll, no wobble count, no tier or element, original design, no sacred objects).
- **Interim:** no device is drawn; light motes on the target; text "Capsule activated" and "Captured!" or "It broke free!".

### Q-T1 — Target platforms
- **Recommendation (P):** Windows + Android landscape (D-03), with one codebase and both exports
  from M2.

---

## PROPOSED decisions that also need a client yes/no
These aren't questions in GDD §19 but are developer suggestions (never CA until approved).
| Decision | Summary | Ask |
|---|---|---|
| D-06 | Server in TypeScript/Node.js + PostgreSQL | Approve the stack |
| D-09 | Combat, stats, EXP, AP, cards, turn order, statuses (detail: `documentation/design/combat_rules.md`) | Approve the model; numbers stay tunable |
| D-10 | Capture as an in-battle capsule action; capsules bought with BC; chance 5–95% | Approve |
| D-11 | Harvest tiers L10–29 → L10 reward, L30 → L30 reward; highest tier only | Approve (with Q-B4) |
| D-17 | Overworld 3/4 top-down; battle side view; Beasts only in battle/UI | Approve |
| D-22 | Rarity base-stat lift +0/5/10/15/20% | Approve as a starting point |
| D-23 | Initial Beast flow | With Q-B1 |
| D-26 | Harvest confirmation: summary + 1.5 s press-and-hold | Approve |
| D-28 | Trainer Center: 2 min per fainted Beast, 30 s per damaged Beast | Approve |

## Q-FM6 — Tamer path without taming purchases (new, D-DES-041, status: open)
Context: with one or two Beasts no NPC Tamer can be beaten at its level; three battle-ready Beasts cost starter ₱300 + two Common tamings ₱300 each (CA). The director asked that Tamer progression not depend on ₱900. DES proposes **loaner Beasts** (not owned, no taming, no ledger) in `tamer_gate_access.md`. Questions: (1) Is a Tamer path reachable without paying any taming price acceptable? (2) If a free Beast or a free taming is acceptable, how does it enter the purchase ledger and referral rules? Default until answered: loaners, no change to taming. PROPOSED.

## Change log
| Date | Change |
|---|---|
| 2026-12-21 | Q-V1 added (capture device appearance) after the VFX prototype review |
| 2026-12-21 | DES-002: created; every §19 question with options, recommendation and interim; Q-P2 added |
| 2026-12-21 | Q-FM6 added (Tamer path without taming purchases, D-DES-041) |
