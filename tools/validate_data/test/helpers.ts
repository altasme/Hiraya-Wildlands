import { cpSync, mkdirSync, mkdtempSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { dirname, join } from "node:path";
import { afterEach } from "vitest";
import { validateData } from "../validate.ts";
import type { Report } from "../validate.ts";

const REPO_SCHEMAS = join(import.meta.dirname, "..", "..", "..", "data", "_schema");
const ELEMENTS = ["pyro", "aqua", "terra", "volt", "aero", "cryo", "umbra", "lux", "arcane", "venom", "flora", "mecha"].map((e) => `elem_${e}`);
export const BE = 1_000_000;

function attackTable(): object {
  const matrix: Record<string, Record<string, number>> = {};
  for (const a of ELEMENTS) { matrix[a] = {}; for (const b of ELEMENTS) matrix[a]![b] = 100; }
  matrix["elem_pyro"]!["elem_flora"] = 125; matrix["elem_flora"]!["elem_pyro"] = 80;
  matrix["elem_umbra"]!["elem_lux"] = 125; matrix["elem_lux"]!["elem_umbra"] = 125; // mutual (CA)
  return { modifiers: { strong: 125, resisted: 80, neutral: 100 }, matrix };
}
const tier = (be: number[], php: number[]) =>
  Object.fromEntries(["common", "rare", "epic", "mythic", "legendary"].map((r, i) => [r, { be_micro: be[i]! * BE, php_reference_centavos: php[i]! * 100 }]));

/** A complete, valid data set equal to the CLIENT-APPROVED values. */
export function goodData(): Record<string, unknown> {
  return {
    "elements/attack_table.json": attackTable(),
    "economy/taming.json": { price_centavos: { common: 30000, rare: 60000, epic: 150000, mythic: 450000, legendary: 1500000 } },
    "economy/harvest.json": { tiers: {
      "10": tier([1, 2, 5, 15, 50], [300, 600, 1500, 4500, 15000]),
      "30": tier([2, 4, 12, 45, 150], [600, 1200, 3750, 13500, 45000]),
    } },
    "economy/withdrawal.json": { fee_bps: 1000, min_gross_centavos: 100000, payout_currency: "PHP" },
    "economy/conversion.json": { be_to_php: null },
    "economy/referral.json": { level_rates_bps: [500, 100, 100, 100, 50, 50] },
  };
}

const dirs: string[] = [];
// Registered once per test file that imports this module.
export function run(files: Record<string, unknown | string>): Report {
  const dir = mkdtempSync(join(tmpdir(), "hw-data-"));
  dirs.push(dir);
  cpSync(REPO_SCHEMAS, join(dir, "_schema"), { recursive: true });
  for (const [rel, content] of Object.entries(files)) {
    mkdirSync(dirname(join(dir, rel)), { recursive: true });
    writeFileSync(join(dir, rel), typeof content === "string" ? content : JSON.stringify(content));
  }
  return validateData(dir);
}
afterEach(() => { for (const d of dirs.splice(0)) rmSync(d, { recursive: true, force: true }); });

export const messages = (r: Report) => r.errors.map((e) => `${e.file} ${e.path} ${e.message}`);


// ---- entry types (ENG-002c) ----
export const statusDoc = (id: string, over: object = {}) => ({ id, name: "PH_" + id, kind: "dot", percent: 6, duration_turns: 3, ...over });
export const cardDoc = (id: string, over: object = {}) => ({ id, name: "PH_" + id, category: "elemental", cost: 2, element: "elem_flora", target: "priority", power: 12, ...over });
export const beastDoc = (id: string, over: object = {}) => ({
  id, name: "PH_" + id, element: "elem_flora", rarity: "common", habitats: ["hab_dense_forest"],
  base: { hp: 40, atk: 10, def: 8, spd: 9 }, growth_tenths: { hp: 30, atk: 8, def: 7, spd: 6 },
  max_ap: 6, exp_yield: 50, cards: [{ id: "card_vine_lash", unlock_level: 1 }], capture: { base_percent: 35 },
  art: { rig: `${id}__rig`, portrait: `${id}__portrait`, card: `${id}__card` }, ...over,
});
export const habitatDoc = (id: string, over: object = {}) => ({
  id, name: "PH_" + id, base_chance_percent: 10, pity_percent: 3, min_steps_after_battle: 4, level_range: [2, 5],
  rarity_weights: { common: 100, rare: 0, epic: 0, mythic: 0, legendary: 0 },
  species: [{ beast: "beast_ph_vine", weight: 1 }], ...over,
});
export const paramsDoc = (over: object = {}) => ({
  party_size: 6, active_slots: 3, starting_ap: 2, ap_regen: 2, max_ap: 6, switch_ap_cost: 1, reposition_ap_cost: 1,
  variance_min: 90, variance_max: 110, defend_percent: 50, flee_percent: 75, wild_two_chance_percent: 15, wild_round_cap: 40,
  capture_min: 5, capture_max: 95, collection_cap: 100, exp_divisor: 5, exp_to_next: { base: 20, per_level_squared: 6 },
  level_cap: 30, card_slots: 4, harvest_levels: [10, 30], pvp_turn_seconds: 30, pvp_timeout_forfeit: 3,
  pvp_reconnect_seconds: 60, wild_disconnect_minutes: 10, ...over,
});

/** goodData() plus one consistent beast, card, status, habitat, items, SKUs and combat params. */
export function goodEntries(): Record<string, unknown> {
  return {
    ...goodData(),
    "combat/params.json": paramsDoc(),
    "statuses/status_burn.json": statusDoc("status_burn"),
    "cards/card_vine_lash.json": cardDoc("card_vine_lash", { effects: [{ type: "status", status: "status_burn" }] }),
    "beasts/beast_ph_vine.json": beastDoc("beast_ph_vine"),
    "habitats/hab_dense_forest.json": habitatDoc("hab_dense_forest"),
    "items/item_healing_potion.json": { id: "item_healing_potion", name: "PH_Healing Potion", kind: "heal", heal_percent: 30, shop_price_bc: 500 },
    "items/item_essence_capsule.json": { id: "item_essence_capsule", name: "PH_Essence Capsule", kind: "capsule", shop_price_bc: 200 },
    "skus/sku_starter_beast.json": { id: "sku_starter_beast", name: "PH_Starter", kind: "starter_beast", pricing: { mode: "fixed", centavos: 30000 }, qualifies_for_referral: true },
    "skus/sku_beast_candy.json": { id: "sku_beast_candy", name: "PH_Candy", kind: "recovery", pricing: { mode: "fixed", centavos: 35000 }, qualifies_for_referral: true },
    "skus/sku_tame.json": { id: "sku_tame", name: "PH_Tame", kind: "tame", pricing: { mode: "taming_by_rarity" }, qualifies_for_referral: true },
  };
}
