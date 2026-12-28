// Test-build-only set-level tool (D-DES-097 step 3). Off by default, server-enforced, never in production; marks the Beast test_leveled for good (never harvestable).
import { randomUUID } from "node:crypto";
import { createServer, type Server } from "node:http";
import type { AddressInfo } from "node:net";
import { join } from "node:path";
import pg from "pg";
import { afterAll, beforeAll, describe, expect, it } from "vitest";
import { createApp } from "../apps/api/src/app.ts";
import { AccountsService } from "../packages/accounts/src/index.ts";
import { CollectionService, FormationService, HarvestService, TestToolsConfigError, resolveTestTools } from "../packages/collection/src/index.ts";
import { loadCombatData, loadHarvestTable, loadSkuCatalog } from "../packages/data/src/index.ts";
import { describeDb, useTestDb } from "./db_helper.ts";

const DATA_DIR = join(import.meta.dirname, "..", "..", "data");
const COMBAT = loadCombatData(DATA_DIR);
const SKUS = loadSkuCatalog(DATA_DIR);

describe("test tools switch configuration", () => {
  it("is off by default and when asked off", () => {
    for (const env of [{}, { TEST_TOOLS: "0" }, { TEST_TOOLS: "" }, { HIRAYA_ENV: "production" }]) expect(resolveTestTools(env).enabled).toBe(false);
  });
  it("turns on only with TEST_TOOLS=1 in a named non-production environment", () => {
    for (const e of ["local", "demo", "test"]) expect(resolveTestTools({ TEST_TOOLS: "1", HIRAYA_ENV: e }).enabled).toBe(true);
  });
  it("cannot be turned on in production or an unnamed/unknown environment (the server refuses to start: the release gate)", () => {
    for (const env of [{ TEST_TOOLS: "1", HIRAYA_ENV: "production" }, { TEST_TOOLS: "1" }, { TEST_TOOLS: "1", HIRAYA_ENV: "staging" }, { TEST_TOOLS: "1", HIRAYA_ENV: "demo", NODE_ENV: "production" }, { TEST_TOOLS: "true", HIRAYA_ENV: "demo" }])
      expect(() => resolveTestTools(env), JSON.stringify(env)).toThrow(TestToolsConfigError);
  });
});

describeDb("test tools: set level", () => {
  const db = useTestDb();
  let pool: pg.Pool, on: Server, off: Server, baseOn: string, baseOff: string, harvest: HarvestService;
  async function serve(testTools: boolean) {
    const collection = new CollectionService({ pool, combat: COMBAT, skus: SKUS, testTools });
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
  const tamed = async (account: string, species = "beast_ph_02", level = 9) =>
    (await db().client.query("INSERT INTO beasts (account_id, species_id, state, level, hp, ap_max, obtained_via) VALUES ($1, $2, 'tamed', $3, 30, 6, 'capture') RETURNING id", [account, species, level])).rows[0].id as string;

  it("switch OFF: refused with 403 test_tools_disabled and nothing changes; /beasts says testTools false", async () => {
    const u = await user(); const b = await tamed(u.accountId);
    const r = await call(baseOff, "POST", `/beasts/${b}/test-level`, u.accessToken, { level: 10 });
    expect([r.status, r.json.error.code]).toEqual([403, "test_tools_disabled"]);
    expect((await db().client.query("SELECT level, test_leveled FROM beasts WHERE id = $1", [b])).rows[0]).toEqual({ level: 9, test_leveled: false });
    expect((await call(baseOff, "GET", "/beasts", u.accessToken)).json.testTools).toBe(false);
  });

  it("switch ON: sets the level, full HP at that level, marks the Beast for good; bad levels, other accounts and bad ids are refused", async () => {
    const u = await user(), other = await user(); const b = await tamed(u.accountId);
    expect((await call(baseOn, "GET", "/beasts", u.accessToken)).json.testTools).toBe(true);
    const r = await call(baseOn, "POST", `/beasts/${b}/test-level`, u.accessToken, { level: 10, accountId: randomUUID() });
    expect(r.status).toBe(200);
    expect(r.json.beast.level).toBe(10);
    const row = (await db().client.query("SELECT level, exp, hp, test_leveled FROM beasts WHERE id = $1", [b])).rows[0];
    expect(row.level).toBe(10); expect(row.exp).toBe(0); expect(row.test_leveled).toBe(true); expect(row.hp).toBeGreaterThan(30);
    for (const level of [0, 31, 1.5, "10", null, undefined]) expect((await call(baseOn, "POST", `/beasts/${b}/test-level`, u.accessToken, { level })).json.error.code, String(level)).toBe("invalid_level");
    expect((await call(baseOn, "POST", `/beasts/${b}/test-level`, other.accessToken, { level: 12 })).status).toBe(404);
    expect((await call(baseOn, "POST", "/beasts/not-an-id/test-level", u.accessToken, { level: 12 })).status).toBe(400);
    expect((await db().client.query("SELECT level FROM beasts WHERE id = $1", [b])).rows[0].level).toBe(10);
  });

  it("economy guard: a test-leveled Beast is refused by harvest (service and database), even at a harvest tier, and the mark cannot be cleared", async () => {
    const u = await user(); const b = await tamed(u.accountId, "beast_ph_02", 9);
    await call(baseOn, "POST", `/beasts/${b}/test-level`, u.accessToken, { level: 10 });
    const pre = await call(baseOn, "GET", `/beasts/${b}/harvest-preview`, u.accessToken);
    expect(pre.json.preview.eligible).toBe(false); expect(pre.json.preview.reason).toBe("test_leveled");
    const h = await call(baseOn, "POST", `/beasts/${b}/harvest`, u.accessToken, { idemKey: randomUUID(), expectedBeMicro: 1, confirm: true });
    expect(h.status).toBe(409); expect(h.json.error.code).toBe("test_leveled_not_harvestable");
    await expect(db().client.query("UPDATE beasts SET state = 'harvested' WHERE id = $1", [b])).rejects.toThrow(/test-leveled/);
    await expect(db().client.query("UPDATE beasts SET test_leveled = false WHERE id = $1", [b])).rejects.toThrow(/cannot be cleared/);
    expect((await db().client.query("SELECT state, test_leveled FROM beasts WHERE id = $1", [b])).rows[0]).toEqual({ state: "tamed", test_leveled: true });
  });
});
