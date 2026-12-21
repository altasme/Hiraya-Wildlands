// CLIENT-APPROVED values the data must match exactly (GDD §0.1, D-12). ENG-002b.
// A mismatch is an ERROR: changing a CA value needs client approval, a decision row, and an edit here.
// PROPOSED values are NOT checked here; they are tunable data.

export const RARITIES = ["common", "rare", "epic", "mythic", "legendary"] as const;
type Rarity = (typeof RARITIES)[number];

const PHP = 100; // centavos per peso
const BE = 1_000_000; // micro-BE per BE

export const CA_TAMING_CENTAVOS: Record<Rarity, number> = {
  common: 300 * PHP, rare: 600 * PHP, epic: 1500 * PHP, mythic: 4500 * PHP, legendary: 15000 * PHP,
};

// GDD §6.4. Epic L30 is kept exactly as written (12 BE / PHP 3,750) until Q-E2 is answered.
export const CA_HARVEST_BE_MICRO: Record<"10" | "30", Record<Rarity, number>> = {
  "10": { common: 1 * BE, rare: 2 * BE, epic: 5 * BE, mythic: 15 * BE, legendary: 50 * BE },
  "30": { common: 2 * BE, rare: 4 * BE, epic: 12 * BE, mythic: 45 * BE, legendary: 150 * BE },
};
export const CA_HARVEST_PHP_REFERENCE_CENTAVOS: Record<"10" | "30", Record<Rarity, number>> = {
  "10": { common: 300 * PHP, rare: 600 * PHP, epic: 1500 * PHP, mythic: 4500 * PHP, legendary: 15000 * PHP },
  "30": { common: 600 * PHP, rare: 1200 * PHP, epic: 3750 * PHP, mythic: 13500 * PHP, legendary: 45000 * PHP },
};

export const CA_WITHDRAWAL = { fee_bps: 1000, min_gross_centavos: 1000 * PHP } as const; // GDD §10.5
export const CA_REFERRAL_RATES_BPS = [500, 100, 100, 100, 50, 50] as const; // GDD §12

// Fixed-price SKUs (GDD §4.6, §9, §11). Taming is priced from economy/taming.json, never separately.
export const CA_SKU_PRICES_CENTAVOS: Record<string, number> = {
  sku_starter_beast: 300 * PHP,
  sku_beast_candy: 350 * PHP,
};
export const CA_TAMING_SKU_ID = "sku_tame";

// BC shop prices stated by the client (GDD §9). The Essence Capsule price is DES-008, not CA.
export const CA_ITEM_PRICES_BC: Record<string, number> = { item_healing_potion: 500 };

export const CA_HARVEST_LEVELS = [10, 30] as const; // GDD §6.3

export interface Mismatch { path: string; message: string }

export function expectEqual(actual: unknown, expected: number, path: string, out: Mismatch[]): void {
  if (actual !== expected) {
    out.push({
      path,
      message: `is ${JSON.stringify(actual)} but the CLIENT-APPROVED value is ${expected}; changing it needs client approval (see ca_values.ts)`,
    });
  }
}

type Obj = Record<string, unknown>;
const obj = (v: unknown): Obj => (v !== null && typeof v === "object" ? (v as Obj) : {});

export function checkTaming(doc: unknown): Mismatch[] {
  const out: Mismatch[] = [];
  const prices = obj(obj(doc)["price_centavos"]);
  for (const r of RARITIES) expectEqual(prices[r], CA_TAMING_CENTAVOS[r], `/price_centavos/${r}`, out);
  return out;
}

export function checkHarvest(doc: unknown): Mismatch[] {
  const out: Mismatch[] = [];
  const tiers = obj(obj(doc)["tiers"]);
  for (const tier of ["10", "30"] as const) {
    const t = obj(tiers[tier]);
    for (const r of RARITIES) {
      const entry = obj(t[r]);
      expectEqual(entry["be_micro"], CA_HARVEST_BE_MICRO[tier][r], `/tiers/${tier}/${r}/be_micro`, out);
      if ("php_reference_centavos" in entry) {
        expectEqual(entry["php_reference_centavos"], CA_HARVEST_PHP_REFERENCE_CENTAVOS[tier][r],
          `/tiers/${tier}/${r}/php_reference_centavos`, out);
      }
    }
  }
  return out;
}

export function checkWithdrawal(doc: unknown): Mismatch[] {
  const out: Mismatch[] = [];
  const d = obj(doc);
  expectEqual(d["fee_bps"], CA_WITHDRAWAL.fee_bps, "/fee_bps", out);
  expectEqual(d["min_gross_centavos"], CA_WITHDRAWAL.min_gross_centavos, "/min_gross_centavos", out);
  return out;
}

export function checkReferral(doc: unknown): Mismatch[] {
  const out: Mismatch[] = [];
  const rates = obj(doc)["level_rates_bps"];
  const arr = Array.isArray(rates) ? (rates as unknown[]) : [];
  CA_REFERRAL_RATES_BPS.forEach((expected, i) => expectEqual(arr[i], expected, `/level_rates_bps/${i}`, out));
  return out;
}

export function checkSku(doc: unknown): Mismatch[] {
  const out: Mismatch[] = [];
  const d = obj(doc);
  const id = String(d["id"]);
  const pricing = obj(d["pricing"]);
  const expected = CA_SKU_PRICES_CENTAVOS[id];
  if (expected !== undefined) {
    if (pricing["mode"] !== "fixed") out.push({ path: "/pricing/mode", message: `${id} must use a fixed price (CLIENT-APPROVED)` });
    else expectEqual(pricing["centavos"], expected, "/pricing/centavos", out);
  }
  if (id === CA_TAMING_SKU_ID && pricing["mode"] !== "taming_by_rarity") {
    out.push({ path: "/pricing/mode", message: `${id} must use "taming_by_rarity" so the price comes from data/economy/taming.json (CLIENT-APPROVED)` });
  }
  return out;
}

export function checkItem(doc: unknown): Mismatch[] {
  const out: Mismatch[] = [];
  const d = obj(doc);
  const expected = CA_ITEM_PRICES_BC[String(d["id"])];
  if (expected !== undefined) expectEqual(d["shop_price_bc"], expected, "/shop_price_bc", out);
  return out;
}

export function checkCombatParams(doc: unknown): Mismatch[] {
  const out: Mismatch[] = [];
  const levels = obj(doc)["harvest_levels"];
  const arr = Array.isArray(levels) ? (levels as unknown[]) : [];
  CA_HARVEST_LEVELS.forEach((expected, i) => expectEqual(arr[i], expected, `/harvest_levels/${i}`, out));
  return out;
}
