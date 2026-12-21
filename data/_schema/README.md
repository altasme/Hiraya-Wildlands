# data/_schema — JSON Schemas (owner: ENG; values in `data/` are owned by DES)

Run `npm run validate:data` (Node 26, see `.nvmrc`) before every commit that touches `data/`. CI runs it too.
It prints `ERROR <file> <json path>: <what is wrong>` and exits 1 on any error. Warnings never fail.

## Registered files (ENG-002a/b). Anything else under `data/` that ends in `.json` is an error.
| File | Schema | Notes |
|---|---|---|
| `data/elements/attack_table.json` | `attack_table.schema.json` | 12×12 `matrix[attacker][defender]` in percent: 125 / 80 / 100 (CA). Warns if A→B is 125 but B→A is not 80 or 125 (GDD §7.2) |
| `data/economy/taming.json` | `economy.schema.json#/$defs/taming` | PHP centavos by rarity. CA prices checked |
| `data/economy/harvest.json` | `economy.schema.json#/$defs/harvest` | BE micro-units by tier (`"10"`, `"30"`) and rarity. CA rewards checked, Epic L30 stays 12 BE (Q-E2) |
| `data/economy/withdrawal.json` | `economy.schema.json#/$defs/withdrawal` | `fee_bps` 1000, `min_gross_centavos` 100000 (CA) |
| `data/economy/conversion.json` | `economy.schema.json#/$defs/conversion` | `{"be_to_php": null}` until the client answers Q-E1 |
| `data/economy/referral.json` | `economy.schema.json#/$defs/referral` | `level_rates_bps` (CA 500,100,100,100,50,50); basis, currency, settlement, threshold stay `null`/absent (Q-R1..R4) |

## Units (D-30)
PHP = integer **centavos** (₱300 = `30000`). BE = integer **micro-BE** (1 BE = `1000000`). Percentages that need
precision are **basis points** (5% = `500`). No decimals anywhere in money fields.

## CLIENT-APPROVED values are checked as errors
`tools/validate_data/ca_values.ts` holds the CA numbers (taming, harvest, withdrawal, referral, element modifiers).
A different value fails validation. To change one: client approval → decision row → edit `ca_values.ts` and the data in the same change.

## Example `data/economy/withdrawal.json`
```json
{ "fee_bps": 1000, "min_gross_centavos": 100000, "payout_currency": "PHP" }
```
Every file may carry an optional `"comment": "..."` string. Unknown fields are rejected so typos are caught.

## Changing a schema
Only ENG edits files here. A schema change is logged in `engineering.md` with *Affects: DES* and a migration note.
