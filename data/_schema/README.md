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

| `data/beasts/<beast_id>.json` | `beast.schema.json` | GDD Appendix B. File name = `id`. `art.rig/portrait/card` must be `<id>__rig` / `__portrait` / `__card`. Optional `starter` (D-23), `size_class` S/M/L |
| `data/cards/<card_id>.json` | `card.schema.json` | `cost` 0–5, `element` or `"none"`, `target` per combat_rules CR-08, `power`, optional `cooldown`, `effects[]` (`status` / `heal`), `always_available` for Basic Attack |
| `data/statuses/<status_id>.json` | `status.schema.json` | `kind`: `dot`, `skip_turn` (no `percent`), `damage_taken`, `damage_dealt`, `speed`; `duration_turns` |
| `data/habitats/<hab_id>.json` | `habitat.schema.json` | `base_chance_percent`, `pity_percent`, `min_steps_after_battle`, `level_range`, `rarity_weights` (rarity is rolled first), `species[{beast, weight}]` |
| `data/regions/<region_id>.json` | `region.schema.json` | ENG-013a. `size`, `spawn`, `habitat_zones[{habitat, rects}]`, `blocked` rects, `gates[{id, rect, requires_flag}]`, `movement` step-rate limit. Tile origin top-left, y grows down. Checks: habitats exist, rects inside the map, zones do not overlap, spawn walkable |
| `data/npcs/<npc_id>.json` | `npc.schema.json` | ENG-014. `region`, `pos`, `facing`, `challenges_on_sight`, `sight_range`, optional `patrol{route, step_ms}`, `roster[{beast, level, slot, cards}]`, `player_party_cap` (≤ 3), `ai_profile`, `rematch` (`once` or `cooldown_seconds`), `on_defeat.set_flag`. Cards must be unlocked at the Beast's level |
| `data/pois/<poi_id>.json` | `poi.schema.json` | ENG-014. `region`, `pos`, optional `requires_flag`, `outcome` (fixed wild encounter), `repeat` |
| `data/items/<item_id>.json` | `item.schema.json` | `kind` `capsule` or `heal` (`heal_percent`, 100 = full); `shop_price_bc`. Healing Potion price 500 BC is CA |
| `data/skus/<sku_id>.json` | `sku.schema.json` | `pricing`: `fixed` centavos, or `taming_by_rarity` (price from `economy/taming.json`; `sku_tame` must use it). `sku_starter_beast` ₱300 and `sku_beast_candy` ₱350 are CA |
| `data/combat/params.json` | `combat_params.schema.json` | the parameters of `combat_rules.md` §22; `active_slots` ≤ 3 and `harvest_levels` [10, 30] are CA |

## Cross-file checks
Unknown references are errors once the target type has at least one file (until then a warning), so types can be added in any order:
beast → habitat / card; habitat → beast; card → status; sku → item. A habitat's `rarity_weights` must match the rarities of its species
(a species whose rarity has weight 0 can never appear; a weight with no species finds nothing). Beast and habitat lists should agree (warning).
Fields marked PROPOSED in the schema descriptions (`apply_to`, status/item `kind` values, SKU `kind`) come from ENG, not the GDD: change them by asking ENG.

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
