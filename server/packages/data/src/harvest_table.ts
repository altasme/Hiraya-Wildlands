// Harvest rewards (ENG-016), read from data/economy/harvest.json (CLIENT-APPROVED values, GDD §6.4). Micro-BE integers (D-30).
import { readFileSync } from "node:fs";
import { join } from "node:path";

export interface HarvestReward { beMicro: number; phpReferenceCentavos: number }
export interface HarvestTable { tiers: readonly number[]; reward(tier: number, rarity: string): HarvestReward | null }

export function loadHarvestTable(dataDir: string): HarvestTable {
  const j = JSON.parse(readFileSync(join(dataDir, "economy", "harvest.json"), "utf8")) as { tiers: Record<string, Record<string, { be_micro: number; php_reference_centavos: number }>> };
  const tiers = Object.keys(j.tiers).map(Number).sort((a, b) => a - b);
  return {
    tiers,
    reward(tier, rarity) {
      const r = j.tiers[String(tier)]?.[rarity];
      return r ? { beMicro: r.be_micro, phpReferenceCentavos: r.php_reference_centavos } : null;
    },
  };
}
