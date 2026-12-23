// Starter kit (D-DES-044, documentation/design/starter_kit_spec.md C1-C9): the one-time item grant that comes with a fulfilled starter
// Beast purchase. DES supplies the values in data/economy/starter_kit.json; ENG owns the schema (economy.schema.json#/$defs/starter_kit).
// A missing file means NO kit is configured (the loader returns null and the purchase grants only the Beast); it is never invented here.
import { existsSync, readFileSync, readdirSync } from "node:fs";
import { join } from "node:path";

export interface StarterKitItem { itemId: string; qty: number }
export interface StarterKit { grantId: string; items: StarterKitItem[] }

/**
 * `variant "demo"` reads `starter_kit_demo.json` (director-approved five-capsule kit for the VS-1 staging/demo build only, own grant id). The API chooses it
 * only while the demo switch is on, which is itself refused in production; the shipped default stays `starter_kit.json` (3 capsules).
 */
export function loadStarterKit(dataDir: string, variant?: "demo"): StarterKit | null {
  const file = join(dataDir, "economy", variant === "demo" ? "starter_kit_demo.json" : "starter_kit.json");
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

/** The part of a pg client the grant needs (a transaction's client, so the grant commits with whatever caused it). */
export interface Queryable { query(text: string, values?: unknown[]): Promise<{ rowCount: number | null }> }

/**
 * D-DES-044 / starter_kit_spec C3-C6, shared by the two ways a starter arrives (fulfilled purchase, free claim). Call it INSIDE the caller's transaction.
 * Inventory is changed only for a row this statement newly inserted, and by adding the quantity, so a replay, a second device or a retry adds nothing and
 * never replaces an existing stack. No ledger entry: items are not money.
 */
export async function grantStarterKit(c: Queryable, accountId: string, kit: StarterKit | null | undefined, source: { purchaseId: string } | { beastId: string }): Promise<void> {
  if (!kit) return;
  const purchaseId = "purchaseId" in source ? source.purchaseId : null;
  const beastId = "beastId" in source ? source.beastId : null;
  for (const it of kit.items) {
    const ins = await c.query(
      `INSERT INTO item_grants (account_id, grant_id, item_id, qty, source_purchase_id, source_beast_id) VALUES ($1, $2, $3, $4, $5, $6)
       ON CONFLICT (account_id, grant_id, item_id) DO NOTHING`, [accountId, kit.grantId, it.itemId, it.qty, purchaseId, beastId]);
    if (ins.rowCount === 1) {
      await c.query(
        `INSERT INTO inventory (account_id, item_id, qty) VALUES ($1, $2, $3)
         ON CONFLICT (account_id, item_id) DO UPDATE SET qty = inventory.qty + EXCLUDED.qty`, [accountId, it.itemId, it.qty]);
    }
  }
}
