import { randomUUID } from "node:crypto";
import { join } from "node:path";
import { mkdtempSync, mkdirSync, writeFileSync, cpSync } from "node:fs";
import { tmpdir } from "node:os";
import pg from "pg";
import { afterAll, beforeAll, expect, it } from "vitest";
import { loadSkuCatalog, loadStarterKit, type StarterKit } from "../packages/data/src/index.ts";
import { PaymentsService, SandboxProvider, type GameCatalog } from "../packages/payments/src/index.ts";
import { describeDb, newAccount, useTestDb } from "./db_helper.ts";

// D-DES-044 starter kit grant, contract C1-C9 (documentation/design/starter_kit_spec.md) and acceptance tests §8. The kit under test is passed in
// directly (the values come from DES's data file at run time; here they are the approved 3 capsules + 1 potion).
const SKUS = loadSkuCatalog(join(import.meta.dirname, "..", "..", "data"));
const GAME: GameCatalog = {
  speciesInfo: (id) => (id.startsWith("beast_ph_") ? { rarity: "common", hp: 40, apMax: 6 } : null),
  starterSpecies: () => ["beast_ph_01", "beast_ph_02", "beast_ph_03"],
};
const KIT: StarterKit = { grantId: "starter_kit_v1", items: [{ itemId: "item_essence_capsule", qty: 3 }, { itemId: "item_healing_potion", qty: 1 }] };

describeDb("starter kit grant (D-DES-044)", () => {
  const db = useTestDb();
  let pool: pg.Pool;
  let sandbox: SandboxProvider;
  let withKit: PaymentsService;
  let noKit: PaymentsService;
  const clock = Date.now();

  const q = async (sql: string, p: unknown[] = []) => (await db().client.query(sql, p)).rows;
  const make = (kit: StarterKit | null) => new PaymentsService({ pool, providers: { sandbox }, activeProvider: "sandbox", skus: SKUS, game: GAME, starterKit: kit, now: () => new Date(clock) });
  beforeAll(async () => {
    pool = new pg.Pool({ connectionString: db().url, max: 8 });
    pool.on("error", () => undefined);
    pool.on("connect", (c) => void c.query("SET ROLE hiraya_app"));
    sandbox = new SandboxProvider("s".repeat(32), () => new Date(clock));
    withKit = make(KIT);
    noKit = make(null);
    await q("UPDATE feature_flags SET enabled = true WHERE key = 'payments_enabled'");      // the throwaway test database only
  });
  afterAll(async () => { await pool.end(); });

  const hook = (svc: PaymentsService, ref: string) => { const e = sandbox.simulate(ref, "paid"); return svc.handleWebhook("sandbox", e.headers, e.rawBody); };
  const refOf = async (id: string) => (await q("SELECT provider_ref FROM purchases WHERE id = $1", [id]))[0].provider_ref as string;
  const stock = async (a: string, item: string) => Number((await q("SELECT qty FROM inventory WHERE account_id = $1 AND item_id = $2", [a, item]))[0]?.qty ?? 0);
  const grants = async (a: string) => await q("SELECT grant_id, item_id, qty FROM item_grants WHERE account_id = $1 ORDER BY item_id", [a]);
  async function buyStarter(svc: PaymentsService, a: string, pay = true) {
    const p = await svc.createPurchase(a, { skuId: "sku_starter_beast", targetId: "beast_ph_01", idemKey: randomUUID() });
    if (pay) await hook(svc, await refOf(p.id));
    return p;
  }

  it("first fulfilment grants exactly 3 capsules and 1 potion, one record per item, and touches no ledger (acceptance 1, 7)", async () => {
    const a = await newAccount(db().client);
    const bcBefore = await q("SELECT count(*)::int AS n FROM ledger_bc WHERE account_id = $1", [a]);
    const p = await buyStarter(withKit, a);
    expect((await q("SELECT status FROM purchases WHERE id = $1", [p.id]))[0].status).toBe("fulfilled");
    expect(await stock(a, "item_essence_capsule")).toBe(3);
    expect(await stock(a, "item_healing_potion")).toBe(1);
    expect(await grants(a)).toEqual([{ grant_id: "starter_kit_v1", item_id: "item_essence_capsule", qty: 3 }, { grant_id: "starter_kit_v1", item_id: "item_healing_potion", qty: 1 }]);
    expect((await q("SELECT source_purchase_id FROM item_grants WHERE account_id = $1 LIMIT 1", [a]))[0].source_purchase_id).toBe(p.id);
    expect(await q("SELECT count(*)::int AS n FROM ledger_bc WHERE account_id = $1", [a])).toEqual(bcBefore);
    expect(Number((await q("SELECT count(*) AS n FROM beasts WHERE account_id = $1 AND obtained_via = 'starter'", [a]))[0].n)).toBe(1);
  });

  it("a repeated payment callback and reconciliation do not grant again (acceptance 3)", async () => {
    const a = await newAccount(db().client);
    const p = await buyStarter(withKit, a);
    await hook(withKit, await refOf(p.id));
    await hook(withKit, await refOf(p.id));
    await withKit.reconcilePending();
    expect(await withKit.fulfill(p.id)).toBe(false);
    expect(await stock(a, "item_essence_capsule")).toBe(3);
    expect(await stock(a, "item_healing_potion")).toBe(1);
    expect((await grants(a)).length).toBe(2);
  });

  it("repeating the purchase request, with the same key or a new one, never gives a second kit (acceptance 2)", async () => {
    const a = await newAccount(db().client);
    const key = randomUUID();
    const p1 = await withKit.createPurchase(a, { skuId: "sku_starter_beast", targetId: "beast_ph_01", idemKey: key });
    const p2 = await withKit.createPurchase(a, { skuId: "sku_starter_beast", targetId: "beast_ph_01", idemKey: key });
    expect(p2.id).toBe(p1.id);
    await hook(withKit, await refOf(p1.id));
    await expect(withKit.createPurchase(a, { skuId: "sku_starter_beast", targetId: "beast_ph_02", idemKey: randomUUID() })).rejects.toMatchObject({ code: "starter_already_purchased" });
    expect(await stock(a, "item_essence_capsule")).toBe(3);
    expect(await stock(a, "item_healing_potion")).toBe(1);
  });

  it("existing stacks receive the items: 2 capsules + 3 = 5, never replaced or reset (acceptance 5)", async () => {
    const a = await newAccount(db().client);
    await q("INSERT INTO inventory (account_id, item_id, qty) VALUES ($1, 'item_essence_capsule', 2), ($1, 'item_healing_potion', 4)", [a]);
    await buyStarter(withKit, a);
    expect(await stock(a, "item_essence_capsule")).toBe(5);
    expect(await stock(a, "item_healing_potion")).toBe(5);
  });

  it("if the grant fails half-way nothing is kept, and the retry produces the Beast and the kit once (acceptance 4)", async () => {
    const a = await newAccount(db().client);
    const p = await buyStarter(withKit, a, false);
    const broken = make({ grantId: "starter_kit_v1", items: [{ itemId: "item_essence_capsule", qty: 3 }, { itemId: "item_x".repeat(60), qty: 1 }] });   // 2nd item cannot be stored
    await db().client.query("ALTER TABLE inventory ADD CONSTRAINT tmp_len CHECK (length(item_id) < 60) NOT VALID");
    try {
      await hook(broken, await refOf(p.id));
      expect((await q("SELECT status FROM purchases WHERE id = $1", [p.id]))[0].status).toBe("paid");        // fulfilment rolled back as a whole
      expect(Number((await q("SELECT count(*) AS n FROM beasts WHERE account_id = $1", [a]))[0].n)).toBe(0);
      expect((await grants(a)).length).toBe(0);
      expect(await stock(a, "item_essence_capsule")).toBe(0);
    } finally {
      await db().client.query("ALTER TABLE inventory DROP CONSTRAINT tmp_len");
    }
    expect(await withKit.fulfill(p.id)).toBe(true);
    expect(Number((await q("SELECT count(*) AS n FROM beasts WHERE account_id = $1", [a]))[0].n)).toBe(1);
    expect(await stock(a, "item_essence_capsule")).toBe(3);
    expect((await grants(a)).length).toBe(2);
  });

  it("NO BACKFILL: a starter fulfilled before the kit existed never receives one later (director ruling)", async () => {
    const a = await newAccount(db().client);
    const p = await buyStarter(noKit, a);                          // fulfilled while no kit was configured
    expect((await q("SELECT status FROM purchases WHERE id = $1", [p.id]))[0].status).toBe("fulfilled");
    expect(await stock(a, "item_essence_capsule")).toBe(0);
    await hook(withKit, await refOf(p.id));                        // a later callback, reconciliation and fulfil with the kit now configured
    await withKit.reconcilePending();
    expect(await withKit.fulfill(p.id)).toBe(false);
    expect(await stock(a, "item_essence_capsule")).toBe(0);
    expect(await stock(a, "item_healing_potion")).toBe(0);
    expect(await grants(a)).toEqual([]);
  });

  it("the grant record is append-only and the app role cannot rewrite it (C4)", async () => {
    const a = await newAccount(db().client);
    await buyStarter(withKit, a);
    const app = await pool.connect();
    try {
      await expect(app.query("UPDATE item_grants SET qty = 99 WHERE account_id = $1", [a])).rejects.toThrow(/permission denied/);   // the app role only has SELECT and INSERT
      await expect(app.query("DELETE FROM item_grants WHERE account_id = $1", [a])).rejects.toThrow(/permission denied/);
    } finally { app.release(); }
    // and even the table owner is stopped by the trigger
    await expect(db().client.query("UPDATE item_grants SET qty = 99 WHERE account_id = $1", [a])).rejects.toThrow(/append-only/);
    await expect(db().client.query("DELETE FROM item_grants WHERE account_id = $1", [a])).rejects.toThrow(/append-only/);
  });

  it("the kit comes from data: the loader reads the DES file, rejects unknown items, and returns null when the file is absent (C1)", () => {
    const real = join(import.meta.dirname, "..", "..", "data");
    const dir = mkdtempSync(join(tmpdir(), "kit-"));
    mkdirSync(join(dir, "economy"));
    cpSync(join(real, "items"), join(dir, "items"), { recursive: true });
    expect(loadStarterKit(dir)).toBeNull();
    writeFileSync(join(dir, "economy", "starter_kit.json"), JSON.stringify({ grant_id: "starter_kit_v1", items: [{ item_id: "item_essence_capsule", qty: 3 }, { item_id: "item_healing_potion", qty: 1 }] }));
    expect(loadStarterKit(dir)).toEqual(KIT);
    writeFileSync(join(dir, "economy", "starter_kit.json"), JSON.stringify({ grant_id: "starter_kit_v1", items: [{ item_id: "item_nope", qty: 1 }] }));
    expect(() => loadStarterKit(dir)).toThrow(/not in data\/items/);
  });
});
