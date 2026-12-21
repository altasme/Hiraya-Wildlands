# Economy Config — CLIENT-APPROVED values and what is left unset (DES-003)

Owner: Game Design (DES). Files: `data/economy/*.json`, `data/skus/*.json`, `data/items/*.json`.
Server config only (TECH ARCH §4.1); the client never sends a price. Units (D-30): PHP centavos, BE micro-BE
(1 BE = 1,000,000), BC integers, rates in basis points. Validate with `npm run validate:data`.

**Rule applied:** every CLIENT-APPROVED (CA) number below is copied exactly from the GDD; a different value
fails the validator (`tools/validate_data/ca_values.ts`). Anything the client has not decided is `null` and
is **not defaulted** (CLAUDE.md §4, D-32). No rate was invented.

## 1. Values written (all CLIENT-APPROVED unless marked)
| File | Value | Source | Status |
|---|---|---|---|
| `economy/taming.json` | Common ₱300 · Rare ₱600 · Epic ₱1,500 · Mythic ₱4,500 · Legendary ₱15,000 (30000, 60000, 150000, 450000, 1500000 centavos) | GDD §4.5 | CA |
| `economy/harvest.json` tier 10 | 1 / 2 / 5 / 15 / 50 BE (Common … Legendary), PHP reference ₱300 / 600 / 1,500 / 4,500 / 15,000 | GDD §6.4 | CA |
| `economy/harvest.json` tier 30 | 2 / 4 / **12** / 45 / 150 BE, PHP reference ₱600 / 1,200 / **3,750** / 13,500 / 45,000 | GDD §6.4 | CA; the Epic row is kept as written, **Q-E2** |
| `economy/withdrawal.json` | `fee_bps` 1000 (10%), `min_gross_centavos` 100000 (₱1,000), payout currency PHP | GDD §10.5 | CA |
| `economy/referral.json` | `level_rates_bps` 500, 100, 100, 100, 50, 50 (total 900 = 9%) | GDD §12 | CA |
| `skus/sku_starter_beast.json` | fixed ₱300 (30000), qualifies for referral | GDD §4.6, §12 | CA price; the flow (pick 1 of 3) is PROPOSED, D-23, Q-B1 |
| `skus/sku_tame.json` | `taming_by_rarity` (price read from `taming.json`), qualifies for referral | GDD §4.5, §12 | CA |
| `skus/sku_beast_candy.json` | fixed ₱350 (35000), qualifies for referral, grants `item_beast_candy` | GDD §9, §12 | CA |
| `items/item_healing_potion.json` | 500 BC, heals 30% of max HP | GDD §9 | price CA; **30% is PROPOSED** (client said "a small portion"), D-DES-010 |
| `items/item_beast_candy.json` | full restore (100%), PHP only (no BC price) | GDD §9 | CA |

The PHP reference values in `harvest.json` are reference values only and never a payout (CA, GDD §6.4).

## 2. Left unset on purpose (the server returns `not_configured`)
| Field | File | Question | What ENG does meanwhile |
|---|---|---|---|
| `be_to_php` | `economy/conversion.json` = `null` | **Q-E1** | withdrawals return `not_configured` (D-32); the 10% fee and ₱1,000 minimum are ready |
| `commission_basis` | `referral.json` = `null` | Q-R1 | ENG's documented interim is "price paid" (TECH ARCH §11); DES does not set it in data |
| `payout_currency` | `referral.json` = `null` | Q-R2 | commissions are recorded in PHP centavos |
| `settlement_days` | `referral.json` = `null` | Q-R4 | commissions stay `pending` |
| `withdrawal_threshold_centavos` | `referral.json` = `null` | Q-R3 | no commission withdrawal |
The validator reports these five as warnings, which is the intended state.

## 3. Not in this task
| Item | Where |
|---|---|
| Essence Capsule item and its BC price, BC rewards, faucet/sink sheet | DES-008 (the capsule price is PROPOSED, not CA) |
| Cosmetic and service SKUs | not designed; no values invented |
| Q-E4 (whole BE or fractional BE, minimum on gross) and Q-E5 | open; the config stores both fee and minimum on the gross amount as the GDD examples show |
| Epic L30 change after Q-E2 | change `harvest.json` **and** `ca_values.ts` together (needs a decision row) |

## 4. Worked examples (integer math, centavos)
| Case | Calculation | Result |
|---|---|---|
| Withdrawal fee, gross ₱1,000 (100000) | floor(100000 x 1000 / 10000) = 10000 fee | net 90000 = ₱900 (GDD example) |
| Gross ₱5,000 (500000) | fee 50000 | net 450000 = ₱4,500 (GDD example) |
| Gross ₱10,000 (1000000) | fee 100000 | net 900000 = ₱9,000 (GDD example) |
| Commissions on ₱1,000 (100000) | 5000, 1000, 1000, 1000, 500, 500 | total 9000 = ₱90 (GDD example) |
| Commissions on the ₱300 Initial Beast (30000) | 1500, 300, 300, 300, 150, 150 | total 2700 = ₱27 |
| Commissions on Beast Candy ₱350 (35000) | 1750, 350, 350, 350, 175, 175 | total 3150 = ₱31.50 |
| Commissions on ₱333.33 (33333), floor per recipient (D-29, Q-R7) | 1666, 333, 333, 333, 166, 166 | total 2997 of an exact 2999.97; 2.97 centavos stay with the operator |
Whether the basis is the price paid is Q-R1; these examples assume it only to show the arithmetic.

## 5. Verification (2026-12-21)
The numbers were parsed back out of the GDD §4.5 and §6.4 tables and compared with the JSON (15 rows, 0 mismatches);
referral rates, withdrawal fee and minimum, and the three fixed prices were checked against the GDD text.
`npm run validate:data`: 0 errors, 5 warnings (the unset fields above).

## Change log
| Date | Change |
|---|---|
| 2026-12-21 | DES-003: created |
