// Items (ENG-017), read from data/items/*.json: heal items and their BC shop price.
import { readdirSync, readFileSync } from "node:fs";
import { join } from "node:path";

export interface HealItem { id: string; name: string; healPercent: number; shopPriceBc: number | null }
export interface RecoveryTimes { damagedSeconds: number; faintedSeconds: number }
export interface RecoveryData { items: Record<string, HealItem>; times: RecoveryTimes }

export function loadRecoveryData(dataDir: string): RecoveryData {
  const items: Record<string, HealItem> = {};
  for (const f of readdirSync(join(dataDir, "items")).filter((x) => x.endsWith(".json"))) {
    const j = JSON.parse(readFileSync(join(dataDir, "items", f), "utf8")) as { id: string; name: string; kind: string; heal_percent?: number; shop_price_bc?: number };
    if (j.kind === "heal" && j.heal_percent) items[j.id] = { id: j.id, name: j.name, healPercent: j.heal_percent, shopPriceBc: j.shop_price_bc ?? null };
  }
  const t = JSON.parse(readFileSync(join(dataDir, "economy", "recovery.json"), "utf8")) as { damaged_seconds: number; fainted_seconds: number };
  return { items, times: { damagedSeconds: t.damaged_seconds, faintedSeconds: t.fainted_seconds } };
}
