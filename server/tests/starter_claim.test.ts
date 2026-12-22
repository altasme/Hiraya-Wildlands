// The free starter (director decisions 2026-12-22): exactly one per account, free, tamed and battle-ready, permanently unharvestable; payments untouched.
import { randomUUID } from "node:crypto";
import { createServer, type Server } from "node:http";
import type { AddressInfo } from "node:net";
import { join } from "node:path";
import pg from "pg";
import { afterAll, beforeAll, expect, it } from "vitest";
import { createApp } from "../apps/api/src/app.ts";
import { AccountsService } from "../packages/accounts/src/index.ts";
import { CollectionService, HarvestService } from "../packages/collection/src/index.ts";
import { createGameCatalog, loadCombatData, loadHarvestTable, loadSkuCatalog } from "../packages/data/src/index.ts";
import { PaymentsService, SandboxProvider } from "../packages/payments/src/index.ts";
import { describeDb, useTestDb } from "./db_helper.ts";

const DATA_DIR = join(import.meta.dirname, "..", "..", "data");
const COMBAT = loadCombatData(DATA_DIR);
const SKUS = loadSkuCatalog(DATA_DIR);

describeDb("free starter, never harvestable (director 2026-12-22)", () => {
  const db = useTestDb();
  let pool: pg.Pool, server: Server, base: string, collection: CollectionService;

  beforeAll(async () => {
    pool = new pg.Pool({ connectionString: db().url, max: 8 });
    pool.on("error", () => undefined);
    pool.on("connect", (c) => void c.query("SET ROLE hiraya_app"));
    collection = new CollectionService({ pool, combat: COMBAT, skus: SKUS });
    const sandbox = new SandboxProvider("w".repeat(32));
    const payments = new PaymentsService({ pool, providers: { sandbox }, activeProvider: "sandbox", skus: SKUS, game: createGameCatalog(COMBAT) });
    const accounts = new AccountsService(pool, { accessSecret: "t".repeat(40), nameRules: { blockedTerms: [] }, start: { regionId: "region_ph_01", x: 48, y: 51 } });
    const harvest = new HarvestService({ pool, combat: COMBAT, table: loadHarvestTable(DATA_DIR) });
    server = createServer(createApp({ pool, accounts, payments, collection, sandbox, harvest }));
    await new Promise<void>((r) => server.listen(0, "127.0.0.1", r));
    base = `http://127.0.0.1:${(server.address() as AddressInfo).port}`;
  });
  afterAll(async () => { await new Promise((r) => server.close(r)); await pool.end(); });

  async function call(method: string, path: string, token: string, body?: unknown) {
    const res = await fetch(base + path, { method, headers: { authorization: `Bearer ${token}`, "content-type": "application/json" }, ...(body === undefined ? {} : { body: JSON.stringify(body) }) });
    const t = await res.text();
    return { status: res.status, json: t ? JSON.parse(t) : null };
  }
  async function user() {
    const r = await fetch(`${base}/auth/register`, { method: "POST", headers: { "content-type": "application/json" }, body: JSON.stringify({ email: `s${randomUUID()}@example.com`, password: "password123" }) });
    return await r.json() as { accessToken: string; accountId: string };
  }

  it("exactly one starter, free, tamed L1 and ready, idempotent, no payments involved", async () => {
    const u = await user();
    expect((await call("POST", "/starters/claim", u.accessToken, { speciesId: "beast_ph_05" })).json.error.code).toBe("invalid_target");   // not a starter species
    expect((await call("POST", "/starters/claim", u.accessToken, {})).json.error.code).toBe("invalid_target");
    const first = await call("POST", "/starters/claim", u.accessToken, { speciesId: "beast_ph_02" });
    expect(first.status).toBe(201);
    expect(first.json).toMatchObject({ granted: true, beast: { speciesId: "beast_ph_02", state: "tamed", level: 1, obtainedVia: "starter" } });
    const again = await call("POST", "/starters/claim", u.accessToken, { speciesId: "beast_ph_02" });          // a retry or a second device
    expect(again.status).toBe(200);
    expect(again.json.granted).toBe(false);
    expect(again.json.kit).toEqual([]);                                        // nothing granted by the repeat: the client shows no kit message
    expect(again.json.beast.id).toBe(first.json.beast.id);
    const other = await call("POST", "/starters/claim", u.accessToken, { speciesId: "beast_ph_03" });
    expect(other.status).toBe(409);
    expect(other.json.error.code).toBe("starter_already_chosen");
    expect((await call("GET", "/beasts", u.accessToken)).json.beasts).toHaveLength(1);
    expect((await db().client.query("SELECT count(*)::int AS n FROM purchases WHERE account_id = $1", [u.accountId])).rows[0].n).toBe(0);
    expect((await db().client.query("SELECT count(*)::int AS n FROM item_grants WHERE account_id = $1", [u.accountId])).rows[0].n).toBe(0);      // the kit stays tied to the purchase
    expect((await db().client.query("SELECT count(*)::int AS n FROM ledger_txn WHERE account_id = $1", [u.accountId])).rows[0].n).toBe(0);     // X-2: no ledger entry, so no referral commission
    // payments still refused
    const pay = await call("POST", "/purchases", u.accessToken, { skuId: "sku_starter_beast", targetId: "beast_ph_01", idemKey: randomUUID() });
    expect(pay.json.error.code).toBe("payments_disabled");
  });

  it("concurrent claims create one Beast; a live starter purchase blocks the free one", async () => {
    const u = await user();
    const res = await Promise.all([1, 2, 3, 4].map(() => call("POST", "/starters/claim", u.accessToken, { speciesId: "beast_ph_03" })));
    expect(res.filter((r) => r.json.granted === true).length).toBe(1);
    expect((await db().client.query("SELECT count(*)::int AS n FROM beasts WHERE account_id = $1", [u.accountId])).rows[0].n).toBe(1);
    const v = await user();
    await db().client.query("UPDATE feature_flags SET enabled = true WHERE key = 'payments_enabled'");
    const made = await call("POST", "/purchases", v.accessToken, { skuId: "sku_starter_beast", targetId: "beast_ph_01", idemKey: randomUUID() });
    await db().client.query("UPDATE feature_flags SET enabled = false WHERE key = 'payments_enabled'");
    expect(made.status).toBe(201);
    const blocked = await call("POST", "/starters/claim", v.accessToken, { speciesId: "beast_ph_01" });
    expect(blocked.status).toBe(409);
    expect(blocked.json.error.code).toBe("starter_already_purchased");
  });

  it("the starter can never be harvested: refused by the server at any level, preview says so, the database refuses too, other Beasts are unchanged", async () => {
    const u = await user();
    const starter = (await call("POST", "/starters/claim", u.accessToken, { speciesId: "beast_ph_01" })).json.beast as { id: string; obtainedVia: string; ready: boolean };
    expect(starter.obtainedVia).toBe("starter");
    expect(starter.ready).toBe(true);
    await db().client.query("UPDATE beasts SET level = 30 WHERE id = $1", [starter.id]);                  // far past the first harvest tier
    const prev = await call("GET", `/beasts/${starter.id}/harvest-preview`, u.accessToken);
    expect(prev.json.preview).toMatchObject({ eligible: false, reason: "starter" });
    const key = randomUUID();
    const h = await call("POST", `/beasts/${starter.id}/harvest`, u.accessToken, { idemKey: key, expectedBeMicro: 1, confirm: true });
    expect(h.status).toBe(409);
    expect(h.json.error.code).toBe("starter_not_harvestable");
    expect((await db().client.query("SELECT state FROM beasts WHERE id = $1", [starter.id])).rows[0].state).toBe("tamed");
    expect((await db().client.query("SELECT count(*)::int AS n FROM harvests WHERE account_id = $1", [u.accountId])).rows[0].n).toBe(0);
    // database level: neither harvesting nor relabelling a starter is possible, even by direct SQL
    await expect(db().client.query("UPDATE beasts SET state = 'harvested' WHERE id = $1", [starter.id])).rejects.toThrow(/cannot be harvested/);
    await expect(db().client.query("UPDATE beasts SET obtained_via = 'capture' WHERE id = $1", [starter.id])).rejects.toThrow(/relabelled/);
    // a Beast of the same species that was captured and tamed later is a normal Beast: still harvestable at a harvest level
    const later = (await db().client.query("INSERT INTO beasts (account_id, species_id, state, level, hp, ap_max, obtained_via) VALUES ($1, 'beast_ph_01', 'tamed', 10, 50, 6, 'capture') RETURNING id", [u.accountId])).rows[0].id as string;
    const lp = await call("GET", `/beasts/${later}/harvest-preview`, u.accessToken);
    expect(lp.json.preview).toMatchObject({ eligible: true, reason: null });
  });
});
