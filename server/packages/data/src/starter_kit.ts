// Starter kit (D-DES-044, documentation/design/starter_kit_spec.md C1-C9): the one-time item grant that comes with a fulfilled starter
// Beast purchase. DES supplies the values in data/economy/starter_kit.json; ENG owns the schema (economy.schema.json#/$defs/starter_kit).
// A missing file means NO kit is configured (the loader returns null and the purchase grants only the Beast); it is never invented here.
import { existsSync, readFileSync, readdirSync } from "node:fs";
import { join } from "node:path";

export interface StarterKitItem { itemId: string; qty: number }
export interface StarterKit { grantId: string; items: StarterKitItem[] }

export function loadStarterKit(dataDir: string): StarterKit | null {
  const file = join(dataDir, "economy", "starter_kit.json");
  if (!existsSync(file)) return null;
  const j = JSON.parse(readFileSync(file, "utf8")) as { grant_id: string; items: { item_id: string; qty: number }[] };
  const known = new Set(readdirSync(join(dataDir, "items")).filter((f) => f.endsWith(".json")).map((f) => (JSON.parse(readFileSync(join(dataDir, "items", f), "utf8")) as { id: string }).id));
  const seen = new Set<string>();
  for (const it of j.items) {
    if (!known.has(it.item_id)) throw new Error(`starter_kit.json names an item that is not in data/items: ${it.item_id}`);
    if (seen.has(it.item_id)) throw new Error(`starter_kit.json lists ${it.item_id} twice`);
    if (!Number.isSafeInteger(it.qty) || it.qty < 1) throw new Error(`starter_kit.json: quantity of ${it.item_id} must be a positive integer`);
    seen.add(it.item_id);
  }
  return { grantId: j.grant_id, items: j.items.map((i) => ({ itemId: i.item_id, qty: i.qty })) };
}
