// Demo-only taming switch (director D-DES-080, Option B). Off by default; server-enforced; impossible in production; no purchase, ledger entry, inventory or reward.
import { randomUUID } from "node:crypto";
import { createServer, type Server } from "node:http";
import type { AddressInfo } from "node:net";
import { join } from "node:path";
import pg from "pg";
import { afterAll, beforeAll, describe, expect, it } from "vitest";
import { createApp } from "../apps/api/src/app.ts";
import { AccountsService } from "../packages/accounts/src/index.ts";
import { CollectionService, FormationService, HarvestService, DemoTamingConfigError, resolveDemoTaming } from "../packages/collection/src/index.ts";
import { loadCombatData, loadHarvestTable, loadSkuCatalog } from "../packages/data/src/index.ts";
import { describeDb, useTestDb } from "./db_helper.ts";

const DATA_DIR = join(import.meta.dirname, "..", "..", "data");
const COMBAT = loadCombatData(DATA_DIR);
const SKUS = loadSkuCatalog(DATA_DIR);

describe("demo taming switch configuration (D-DES-080)", () => {
  it("is off by default and when asked off", () => {
    expect(resolveDemoTaming({}).enabled).toBe(false);
    expect(resolveDemoTaming({ DEMO_TAMING: "0" }).enabled).toBe(false);
    expect(resolveDemoTaming({ DEMO_TAMING: "" }).enabled).toBe(false);
    expect(resolveDemoTaming({ HIRAYA_ENV: "production" }).enabled).toBe(false);
  });
  it("turns on only with DEMO_TAMING=1 in a named demo environment", () => {
    for (const e of ["local", "demo", "test"]) expect(resolveDemoTaming({ DEMO_TAMING: "1", HIRAYA_ENV: e }).enabled).toBe(true);
  });
  it("cannot be turned on in production, in an unnamed or unknown environment, or with NODE_ENV=production (fail closed: the server refuses to start)", () => {
    for (const env of [
      { DEMO_TAMING: "1", HIRAYA_ENV: "production" }, { DEMO_TAMING: "1" }, { DEMO_TAMING: "1", HIRAYA_ENV: "staging" }, { DEMO_TAMING: "1", HIRAYA_ENV: "Production" },
      { DEMO_TAMING: "1", HIRAYA_ENV: "demo", NODE_ENV: "production" }, { DEMO_TAMING: "true", HIRAYA_ENV: "demo" }, { DEMO_TAMING: "yes", HIRAYA_ENV: "local" },
    ]) expect(() => resolveDemoTaming(env), JSON.stringify(env)).toThrow(DemoTamingConfigError);
  });
});

describeDb("demo taming switch: behaviour (D-DES-080)", () => {
  const db = useTestDb();
  let pool: pg.Pool, on: Server, off: Server, baseOn: string, baseOff: string, harvest: HarvestService;

  async function serve(demoTaming: boolean) {
    const collection = new CollectionService({ pool, combat: COMBAT, skus: SKUS, demoTaming });
    const accounts = new AccountsService(pool, { accessSecret: "t".repeat(40), nameRules: { blockedTerms: [] }, start: { regionId: "region_ph_01", x: 48, y: 51 } });
    const s = createServer(createApp({ pool, accounts, collection, formation: new FormationService({ pool }), harvest }));
    await new Promise<void>((r) => s.listen(0, "127.0.0.1", r));
    return { s, base: `http://127.0.0.1:${(s.address() as AddressInfo).port}` };
  }
  beforeAll(async () => {
    pool = new pg.Pool({ connectionString: db().url, max: 6 });
    pool.on("error", () => undefined);
    pool.on("connect", (c) => void c.query("SET ROLE hiraya_app"));
    harvest = new HarvestService({ pool, combat: COMBAT, table: loadHarvestTable(DATA_DIR) });
    const a = await serve(true); on = a.s; baseOn = a.base;
    const b = await serve(false); off = b.s; baseOff = b.base;
  });
  afterAll(async () => { await new Promise((r) => on.close(r)); await new Promise((r) => off.close(r)); await pool.end(); });

  async function call(base: string, method: string, path: string, token: string, body?: unknown) {
    const res = await fetch(base + path, { method, headers: { authorization: `Bearer ${token}`, "content-type": "application/json" }, ...(body === undefined ? {} : { body: JSON.stringify(body) }) });
    const t = await res.text();
    return { status: res.status, json: t ? JSON.parse(t) : null };
  }
  async function user() {
    const r = await fetch(`${baseOn}/auth/register`, { method: "POST", headers: { "content-type": "application/json" }, body: JSON.stringify({ email: `t${randomUUID()}@example.com`, password: "password1234" }) });
    return await r.json() as { accessToken: string; accountId: string };
  }
  const captured = async (account: string, species: string, level = 4) =>
    (await db().client.query("INSERT INTO beasts (account_id, species_id, state, level, hp, ap_max, obtained_via) VALUES ($1, $2, 'captured', $3, 30, 6, 'capture') RETURNING id", [account, species, level])).rows[0].id as string;
  const counts = async (account: string) => ({
    purchases: (await db().client.query("SELECT count(*)::int AS n FROM purchases WHERE account_id = $1", [account])).rows[0].n,
    txn: (await db().client.query("SELECT count(*)::int AS n FROM ledger_txn WHERE account_id = $1", [account])).rows[0].n,
    bc: (await db().client.query("SELECT count(*)::int AS n FROM ledger_bc WHERE account_id = $1", [account])).rows[0].n,
    be: (await db().client.query("SELECT count(*)::int AS n FROM ledger_be WHERE account_id = $1", [account])).rows[0].n,
    items: (await db().client.query("SELECT coalesce(sum(qty), 0)::int AS n FROM inventory WHERE account_id = $1", [account])).rows[0].n,
    grants: (await db().client.query("SELECT count(*)::int AS n FROM item_grants WHERE account_id = $1", [account])).rows[0].n,
  });

  it("switch OFF: taming is refused (403 demo_taming_disabled) and nothing changes", async () => {
    const u = await user();
    const b = await captured(u.accountId, "beast_ph_02");
    const before = await counts(u.accountId);
    const row0 = (await db().client.query("SELECT state, obtained_via, version FROM beasts WHERE id = $1", [b])).rows[0];
    const r = await call(baseOff, "POST", `/beasts/${b}/demo-tame`, u.accessToken);
    expect(r.status).toBe(403);
    expect(r.json.error.code).toBe("demo_taming_disabled");
    expect((await db().client.query("SELECT state, obtained_via, version FROM beasts WHERE id = $1", [b])).rows[0]).toEqual(row0);
    expect(await counts(u.accountId)).toEqual(before);
    expect((await call(baseOff, "GET", "/beasts", u.accessToken)).json.demoTaming).toBe(false);
  });

  it("switch ON: an eligible captured Beast becomes tamed without a purchase, ledger entry, item, commission or reward; the client cannot widen it", async () => {
    const u = await user();
    const b = await captured(u.accountId, "beast_ph_02", 4);
    const before = await counts(u.accountId);
    expect((await call(baseOn, "GET", "/beasts", u.accessToken)).json.demoTaming).toBe(true);
    const r = await call(baseOn, "POST", `/beasts/${b}/demo-tame`, u.accessToken, { price: 0, state: "harvested", obtainedVia: "starter", accountId: randomUUID() });   // extra fields are ignored
    expect(r.status).toBe(200);
    expect(r.json.beast.state).toBe("tamed");
    expect(r.json.beast.level).toBe(4);                                       // nothing but the state changes
    expect(r.json.beast.tamingPriceCentavos).toBeNull();
    const row = (await db().client.query("SELECT state, level, hp, obtained_via FROM beasts WHERE id = $1", [b])).rows[0];
    expect(row).toEqual({ state: "tamed", level: 4, hp: 30, obtained_via: "capture_demo" });
    expect(await counts(u.accountId)).toEqual(before);                        // no purchase, no ledger row, no inventory, no grant
    // a second call changes nothing and is refused
    const again = await call(baseOn, "POST", `/beasts/${b}/demo-tame`, u.accessToken);
    expect(again.status).toBe(409);
    expect(again.json.error.code).toBe("not_captured");
  });

  it("eligibility: someone else's Beast, a missing Beast, a bad id, the starter and an already tamed Beast are refused", async () => {
    const u = await user(), other = await user();
    await db().client.query("INSERT INTO tamers (account_id, name, region_id, pos_x, pos_y) VALUES ($1, $2, 'region_ph_01', 48, 51)", [u.accountId, `Dm${Math.floor(Math.random() * 1e6)}`]);
    const theirs = await captured(other.accountId, "beast_ph_03");
    expect((await call(baseOn, "POST", `/beasts/${theirs}/demo-tame`, u.accessToken)).status).toBe(404);
    expect((await db().client.query("SELECT state FROM beasts WHERE id = $1", [theirs])).rows[0].state).toBe("captured");
    expect((await call(baseOn, "POST", `/beasts/${randomUUID()}/demo-tame`, u.accessToken)).status).toBe(404);
    expect((await call(baseOn, "POST", "/beasts/not-an-id/demo-tame", u.accessToken)).status).toBe(400);
    const starter = (await call(baseOn, "POST", "/starters/claim", u.accessToken, { speciesId: "beast_ph_01" })).json.beast as { id: string };
    expect((await call(baseOn, "POST", `/beasts/${starter.id}/demo-tame`, u.accessToken)).json.error.code).toBe("not_captured");
    expect((await db().client.query("SELECT obtained_via FROM beasts WHERE id = $1", [starter.id])).rows[0].obtained_via).toBe("starter");
    const res = await fetch(`${baseOn}/beasts/${theirs}/demo-tame`, { method: "POST" });
    expect(res.status).toBe(401);                                             // no token, no taming
  });

  it("defence in depth: refused while payments are live in the database, even with the switch on", async () => {
    const u = await user();
    const b = await captured(u.accountId, "beast_ph_04");
    await db().client.query("UPDATE feature_flags SET enabled = true WHERE key = 'payments_enabled'");
    try {
      const r = await call(baseOn, "POST", `/beasts/${b}/demo-tame`, u.accessToken);
      expect(r.status).toBe(403);
      expect(r.json.error.code).toBe("demo_taming_disabled");
      expect((await db().client.query("SELECT state FROM beasts WHERE id = $1", [b])).rows[0].state).toBe("captured");
    } finally { await db().client.query("UPDATE feature_flags SET enabled = false WHERE key = 'payments_enabled'"); }
  });

  it("a demo-tamed Beast can join the party, but can never be harvested (service and database), so the free taming creates no Beast Energy", async () => {
    const u = await user();
    await db().client.query("INSERT INTO tamers (account_id, name, region_id, pos_x, pos_y) VALUES ($1, $2, 'region_ph_01', 48, 51)", [u.accountId, `Dn${Math.floor(Math.random() * 1e6)}`]);
    const starter = (await call(baseOn, "POST", "/starters/claim", u.accessToken, { speciesId: "beast_ph_01" })).json.beast as { id: string };
    const b = await captured(u.accountId, "beast_ph_02", 12);
    await db().client.query("UPDATE beasts SET hp = 90 WHERE id = $1", [b]);
    expect((await call(baseOn, "POST", `/beasts/${b}/demo-tame`, u.accessToken)).status).toBe(200);
    expect((await call(baseOn, "POST", "/formation/add", u.accessToken, { beastId: b })).status).toBe(200);
    const preview = await harvest.preview(u.accountId, b);
    expect(preview.eligible).toBe(false);
    expect(preview.reason).toBe("demo_tamed");
    await expect(harvest.harvest(u.accountId, b, { idemKey: randomUUID(), expectedBeMicro: 1 })).rejects.toMatchObject({ code: "demo_tamed_not_harvestable" });
    await expect(db().client.query("UPDATE beasts SET state = 'harvested' WHERE id = $1", [b])).rejects.toThrow(/cannot be harvested/);
    await expect(db().client.query("UPDATE beasts SET obtained_via = 'capture' WHERE id = $1", [b])).rejects.toThrow(/cannot be relabelled/);
    expect((await db().client.query("SELECT state FROM beasts WHERE id = $1", [starter.id])).rows[0].state).toBe("tamed");
    expect((await counts(u.accountId)).be).toBe(0);
  });
});
