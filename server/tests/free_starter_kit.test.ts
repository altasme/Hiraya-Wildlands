// D-ENG-068: the approved starter kit (D-DES-044: 3 Essence Capsules + 1 Healing Potion) also comes with the FREE starter, from data/economy/starter_kit.json,
// once per account, in the same transaction as the Beast. No prototype trigger exists in these databases: the kit is the only source of capsules.
import { randomUUID } from "node:crypto";
import { createServer, type Server } from "node:http";
import type { AddressInfo } from "node:net";
import { join } from "node:path";
import pg from "pg";
import { afterAll, beforeAll, expect, it } from "vitest";
import { createApp } from "../apps/api/src/app.ts";
import { AccountsService } from "../packages/accounts/src/index.ts";
import { CollectionService } from "../packages/collection/src/index.ts";
import { loadCombatData, loadSkuCatalog, loadStarterKit } from "../packages/data/src/index.ts";
import { describeDb, useTestDb } from "./db_helper.ts";

const DATA_DIR = join(import.meta.dirname, "..", "..", "data");

it("the demo-only kit (director, D1 priorities 2026-12-23) is five capsules + the potion under its own grant id; the shipped kit is untouched", () => {
  expect(loadStarterKit(DATA_DIR, "demo")).toEqual({ grantId: "starter_kit_demo_v1", items: [{ itemId: "item_essence_capsule", qty: 5 }, { itemId: "item_healing_potion", qty: 1 }] });
  expect(loadStarterKit(DATA_DIR)!.grantId).toBe("starter_kit_v1");
  expect(loadStarterKit(DATA_DIR, "demo")!.grantId).not.toBe(loadStarterKit(DATA_DIR)!.grantId);
});

it("the shipped data file is exactly the approved kit", () => {
  expect(loadStarterKit(DATA_DIR)).toEqual({ grantId: "starter_kit_v1", items: [{ itemId: "item_essence_capsule", qty: 3 }, { itemId: "item_healing_potion", qty: 1 }] });
});

describeDb("free starter kit (D-ENG-068)", () => {
  const db = useTestDb();
  let pool: pg.Pool, server: Server, base: string;
  beforeAll(async () => {
    pool = new pg.Pool({ connectionString: db().url, max: 6 });
    pool.on("error", () => undefined);
    pool.on("connect", (c) => void c.query("SET ROLE hiraya_app"));
    const collection = new CollectionService({ pool, combat: loadCombatData(DATA_DIR), skus: loadSkuCatalog(DATA_DIR), starterKit: loadStarterKit(DATA_DIR) });
    const accounts = new AccountsService(pool, { accessSecret: "t".repeat(40), nameRules: { blockedTerms: [] }, start: { regionId: "region_ph_01", x: 0, y: 0 } });
    server = createServer(createApp({ pool, accounts, collection }));
    await new Promise<void>((r) => server.listen(0, "127.0.0.1", r));
    base = `http://127.0.0.1:${(server.address() as AddressInfo).port}`;
  });
  afterAll(async () => { await new Promise((r) => server.close(r)); await pool.end(); });

  async function user() {
    const r = await fetch(`${base}/auth/register`, { method: "POST", headers: { "content-type": "application/json" }, body: JSON.stringify({ email: `k${randomUUID()}@example.com`, password: "password123" }) });
    return await r.json() as { accessToken: string; accountId: string };
  }
  const claim = async (token: string, speciesId = "beast_ph_01") => fetch(`${base}/starters/claim`, { method: "POST", headers: { authorization: `Bearer ${token}`, "content-type": "application/json" }, body: JSON.stringify({ speciesId }) });
  const items = async (id: string) => Object.fromEntries((await db().client.query("SELECT item_id, qty FROM inventory WHERE account_id = $1", [id])).rows.map((r) => [r.item_id, Number(r.qty)]));

  it("grants 3 capsules + 1 potion with the free starter, once, and a retry or second device adds nothing", async () => {
    const u = await user();
    expect(await items(u.accountId)).toEqual({});
    const first = await claim(u.accessToken);
    expect(first.status).toBe(201);
    expect((await first.json() as { kit: unknown }).kit).toEqual([{ itemId: "item_essence_capsule", qty: 3 }, { itemId: "item_healing_potion", qty: 1 }]);   // what the client tells the player (PT-05)
    expect(await items(u.accountId)).toEqual({ item_essence_capsule: 3, item_healing_potion: 1 });
    const again = await claim(u.accessToken);
    expect(again.status).toBe(200);          // same species again: idempotent
    expect((await again.json() as { kit: unknown }).kit).toEqual([]);   // nothing new granted, so no message
    expect((await claim(u.accessToken, "beast_ph_02")).status).toBe(409);   // another species refused
    expect(await items(u.accountId)).toEqual({ item_essence_capsule: 3, item_healing_potion: 1 });
    const g = (await db().client.query("SELECT grant_id, item_id, qty, source_purchase_id, source_beast_id FROM item_grants WHERE account_id = $1 ORDER BY item_id", [u.accountId])).rows;
    expect(g.map((r) => [r.grant_id, r.item_id, r.qty])).toEqual([["starter_kit_v1", "item_essence_capsule", 3], ["starter_kit_v1", "item_healing_potion", 1]]);
    expect(g.every((r) => r.source_purchase_id === null && r.source_beast_id !== null)).toBe(true);
  });

  it("concurrent claims grant once; an existing stack receives the items; accounts are independent", async () => {
    const u = await user();
    await db().client.query("INSERT INTO inventory (account_id, item_id, qty) VALUES ($1, 'item_essence_capsule', 2)", [u.accountId]);
    const rs = await Promise.all([1, 2, 3].map(() => claim(u.accessToken)));
    expect(rs.map((r) => r.status).sort()).toEqual([200, 200, 201]);
    expect(await items(u.accountId)).toEqual({ item_essence_capsule: 5, item_healing_potion: 1 });
    const other = await user();
    await claim(other.accessToken, "beast_ph_03");
    expect(await items(other.accountId)).toEqual({ item_essence_capsule: 3, item_healing_potion: 1 });
  });

  it("the grant record is append-only and cannot name two sources", async () => {
    const u = await user();
    await claim(u.accessToken);
    await expect(db().client.query("DELETE FROM item_grants WHERE account_id = $1", [u.accountId])).rejects.toThrow(/append-only/);
    await expect(db().client.query("UPDATE item_grants SET qty = 99 WHERE account_id = $1", [u.accountId])).rejects.toThrow(/append-only/);
    await expect(db().client.query("INSERT INTO item_grants (account_id, grant_id, item_id, qty) VALUES ($1, 'x_v1', 'item_beast_candy', 1)", [u.accountId])).rejects.toThrow(/one_source/);
  });
});
