// SKU and taming-price catalog (ENG-007), read from DES files in data/skus and data/economy/taming.json.
// Prices are CLIENT-APPROVED values that live in those files; nothing is priced in code (D-30, centavos).
import { readdirSync, readFileSync } from "node:fs";
import { join } from "node:path";

export interface Sku {
  id: string;
  kind: string;              // tame | starter_beast | recovery | ... (data/_schema/sku.schema.json)
  fixedCentavos: number | null;
  tamingByRarity: boolean;
  grantsItem: string | null;
  qualifiesForReferral: boolean;
}
export interface SkuCatalog {
  sku(id: string): Sku | null;
  tamingPrice(rarity: string): number | null;
}

export function loadSkuCatalog(dataDir: string): SkuCatalog {
  const skus = new Map<string, Sku>();
  const dir = join(dataDir, "skus");
  for (const f of readdirSync(dir).filter((n) => n.endsWith(".json")).sort()) {
    const j = JSON.parse(readFileSync(join(dir, f), "utf8")) as {
      id: string; kind: string; pricing: { mode: string; centavos?: number }; grants_item?: string; qualifies_for_referral?: boolean;
    };
    skus.set(j.id, {
      id: j.id,
      kind: j.kind,
      fixedCentavos: j.pricing.mode === "fixed" && Number.isSafeInteger(j.pricing.centavos) ? j.pricing.centavos! : null,
      tamingByRarity: j.pricing.mode === "taming_by_rarity",
      grantsItem: j.grants_item ?? null,
      qualifiesForReferral: j.qualifies_for_referral === true,
    });
  }
  const taming = JSON.parse(readFileSync(join(dataDir, "economy", "taming.json"), "utf8")) as { price_centavos: Record<string, number> };
  return {
    sku: (id) => skus.get(id) ?? null,
    tamingPrice: (rarity) => (Object.hasOwn(taming.price_centavos, rarity) ? taming.price_centavos[rarity]! : null),
  };
}
