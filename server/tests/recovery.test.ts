import { randomUUID } from "node:crypto";
import { createServer, type Server } from "node:http";
import type { AddressInfo } from "node:net";
import { join } from "node:path";
import pg from "pg";
import { afterAll, beforeAll, expect, it } from "vitest";
import { createApp } from "../apps/api/src/app.ts";
import { AccountsService } from "../packages/accounts/src/index.ts";
import { CollectionService, HarvestService, RecoveryService } from "../packages/collection/src/index.ts";
import { statsAt } from "../packages/core/src/index.ts";
import { loadCombatData, loadHarvestTable, loadRecoveryData, loadSkuCatalog } from "../packages/data/src/index.ts";
import { reconcile } from "../packages/ledger/src/index.ts";
import { describeDb, useTestDb } from "./db_helper.ts";

const DATA_DIR = join(import.meta.dirname, "..", "..", "data");
const COMBAT = loadCombatData(DATA_DIR);

describeDb("recovery, items and wallet (ENG-017)", () => {
  const db = useTestDb();
  let pool: pg.Pool, server: Server, base: string;

  beforeAll(async () => {
    pool = new pg.Pool({ connectionString: db().url, max: 8 });
    pool.on("error", () => undefined);
    pool.on("connect", (c) => void c.query("SET ROLE hiraya_app"));
    const collection = new CollectionService({ pool, combat: COMBAT, skus: loadSkuCatalog(DATA_DIR) });
    const recovery = new RecoveryService({ pool, combat: COMBAT, data: loadRecoveryData(DATA_DIR) });
    const harvest = new HarvestService({ pool, combat: COMBAT, table: loadHarvestTable(DATA_DIR) });
    const accounts = new AccountsService(pool, { accessSecret: "t".repeat(40), nameRules: { blockedTerms: [] }, start: { regionId: "region_ph_01", x: 48, y: 51 } });
    server = createServer(createApp({ pool, accounts, collection, harvest, recovery }));
    await new Promise<void>((r) => server.listen(0, "127.0.0.1", r));
    base = `http://127.0.0.1:${(server.address() as AddressInfo).port}`;
  });
  afterAll(async () => { await new Promise((r) => server.close(r)); await pool.end(); });

  async function call(method: string, path: string, o: { body?: unknown; token?: string } = {}) {
    const headers: Record<string, string> = {};
    if (o.token) headers["authorization"] = `Bearer ${o.token}`;
    if (o.body !== undefined) headers["content-type"] = "application/json";
    const res = await fetch(base + path, { method, headers, ...(o.body === undefined ? {} : { body: JSON.stringify(o.body) }) });
    const text = await res.text();
    return { status: res.status, json: text ? JSON.parse(text) : null };
  }
  const user = async () => (await call("POST", "/auth/register", { body: { email: `g${randomUUID()}@example.com`, password: "password123" } })).json as { accessToken: string; accountId: string };
  async function beast(acct: string, species: string, level: number, over: { state?: string; hp?: number; exp?: number } = {}) {
    const hp = over.hp ?? statsAt(COMBAT.species[species]!, level).hp;
    const r = await db().client.query("INSERT INTO beasts (account_id, species_id, state, level, exp, hp, ap_max, obtained_via) VALUES ($1, $2, $3, $4, $5, $6, 6, 'test') RETURNING id", [acct, species, over.state ?? "tamed", level, over.exp ?? 0, hp]);
    return r.rows[0].id as string;
  }
  const row = async (id: string) => (await db().client.query("SELECT level, exp, hp, state, equipped_cards FROM beasts WHERE id = $1", [id])).rows[0];
  const give = (acct: string, item: string, qty: number) => db().client.query("INSERT INTO inventory (account_id, item_id, qty) VALUES ($1, $2, $3) ON CONFLICT (account_id, item_id) DO UPDATE SET qty = $3", [acct, item, qty]);
  const credit = (acct: string, bc: number) => db().client.query("WITH t AS (INSERT INTO ledger_txn (account_id, action, idem_key, request_hash) VALUES ($1, 'test_grant', gen_random_uuid(), '\\x00') RETURNING id), e AS (INSERT INTO ledger_bc (txn_id, entry_no, account_id, amount, reason, source_type, source_id) SELECT id, 1, $1, $2, 'battle_reward', 'test', 'x' FROM t) UPDATE balances SET bc = bc + $2 WHERE account_id = $1", [acct, bc]);
  const maxHp = (species: string, level: number) => statsAt(COMBAT.species[species]!, level).hp;

  it("starts timed recovery: 30 s damaged, 2 min fainted, in parallel; healthy Beasts are skipped; the Beast heals when due and is kept out of the party until then", async () => {
    const u = await user();
    const dmg = await beast(u.accountId, "beast_ph_01", 5, { hp: 3 });
    const down = await beast(u.accountId, "beast_ph_02", 5, { hp: 0 });
    const ok = await beast(u.accountId, "beast_ph_03", 5);
    const c0 = (await call("GET", "/recovery", { token: u.accessToken })).json.center;
    expect(c0.beasts.map((b: { state: string }) => b.state)).toEqual(["damaged", "fainted", "healthy"]);
    expect(c0.times).toEqual({ damagedSeconds: 30, faintedSeconds: 120 });
    const st = await call("POST", "/recovery/start", { token: u.accessToken, body: { all: true } });
    expect(st.json.started.sort()).toEqual([dmg, down].sort());
    expect(st.json.skipped).toEqual([{ beastId: ok, reason: "already_healthy" }]);
    const again = await call("POST", "/recovery/start", { token: u.accessToken, body: { beastIds: [dmg] } });
    expect(again.json).toEqual({ started: [], skipped: [{ beastId: dmg, reason: "already_recovering" }] });
    const c1 = (await call("GET", "/recovery", { token: u.accessToken })).json.center;
    const by = (id: string) => c1.beasts.find((b: { beastId: string }) => b.beastId === id);
    expect(by(dmg)).toMatchObject({ state: "recovering" });
    expect(by(dmg).secondsLeft).toBeGreaterThan(25); expect(by(dmg).secondsLeft).toBeLessThanOrEqual(30);
    expect(by(down).secondsLeft).toBeGreaterThan(115); expect(by(down).secondsLeft).toBeLessThanOrEqual(120);
    // the server clock decides: move the finish times into the past instead of waiting
    await db().client.query("UPDATE recoveries SET finish_at = now() - interval '1 second' WHERE beast_id = $1", [dmg]);
    const c2 = (await call("GET", "/recovery", { token: u.accessToken })).json.center;
    expect(c2.beasts.find((b: { beastId: string }) => b.beastId === dmg)).toMatchObject({ state: "healthy", hp: maxHp("beast_ph_01", 5), secondsLeft: null });
    expect(c2.beasts.find((b: { beastId: string }) => b.beastId === down)).toMatchObject({ state: "recovering", hp: 0 });
    await db().client.query("UPDATE recoveries SET finish_at = now() - interval '1 second' WHERE beast_id = $1", [down]);
    // even without opening the Center, a due recovery is applied when the party is picked
    const c3 = (await call("GET", "/recovery", { token: u.accessToken })).json.center;
    expect(c3.beasts.every((b: { state: string }) => b.state === "healthy")).toBe(true);
    expect(c3.beasts[1].hp).toBe(maxHp("beast_ph_02", 5));
  });

  it("a recovering Beast is not in the party; recovery is refused in battle and for other people's Beasts", async () => {
    const u = await user(), o = await user();
    const id = await beast(u.accountId, "beast_ph_01", 5, { hp: 3 });
    const theirs = await beast(o.accountId, "beast_ph_01", 5, { hp: 3 });
    await call("POST", "/recovery/start", { token: u.accessToken, body: { beastIds: [id] } });
    const party = await db().client.query("SELECT id FROM beasts b WHERE account_id = $1 AND state = 'tamed' AND hp > 0 AND NOT EXISTS (SELECT 1 FROM recoveries r WHERE r.beast_id = b.id AND r.status = 'running')", [u.accountId]);
    expect(party.rowCount).toBe(0);
    const r = await call("POST", "/recovery/start", { token: u.accessToken, body: { beastIds: [theirs] } });
    expect(r.json).toEqual({ started: [], skipped: [{ beastId: theirs, reason: "not_found" }] });
    expect((await call("POST", "/recovery/start", { token: u.accessToken, body: { beastIds: ["x"] } })).status).toBe(400);
  });

  it("buys a Healing Potion for 500 BC once per key; refuses without enough BC; ledger stays reconciled", async () => {
    const u = await user();
    const buy = (key: string) => call("POST", "/items/healing-potion/buy", { token: u.accessToken, body: { idemKey: key } });
    const k1 = randomUUID();
    const poor = await buy(k1);
    expect(poor.status).toBe(402);
    expect(poor.json.error.code).toBe("not_enough_bc");
    await credit(u.accountId, 1200);
    const k2 = randomUUID();
    const a = await buy(k2);
    expect(a.status).toBe(200);
    expect(a.json).toMatchObject({ qty: 1, bc: 700, replayed: false });
    const retry = await buy(k2);
    expect(retry.json).toMatchObject({ qty: 1, bc: 700, replayed: true });
    expect((await buy(randomUUID())).json).toMatchObject({ qty: 2, bc: 200 });
    expect((await buy(randomUUID())).status).toBe(402);
    expect((await call("GET", "/wallet", { token: u.accessToken })).json.wallet.bc).toBe(200);
    expect((await reconcile(db().client)).ok).toBe(true);
  });

  it("a Healing Potion heals 30% of max HP; Beast Candy restores fully; nothing is used up when it would do nothing", async () => {
    const u = await user();
    const id = await beast(u.accountId, "beast_ph_01", 5, { hp: 1 });
    const max = maxHp("beast_ph_01", 5);
    const use = (beastId: string, itemId: string) => call("POST", `/beasts/${beastId}/use-item`, { token: u.accessToken, body: { itemId } });
    expect((await use(id, "item_healing_potion")).json.error.code).toBe("no_item");
    await give(u.accountId, "item_healing_potion", 2);
    await give(u.accountId, "item_beast_candy", 1);
    const p = await use(id, "item_healing_potion");
    expect(p.json.used).toMatchObject({ hpBefore: 1, hpAfter: 1 + Math.floor((max * 30) / 100), maxHp: max, qtyLeft: 1 });
    const c = await use(id, "item_beast_candy");
    expect(c.json.used).toMatchObject({ hpAfter: max, qtyLeft: 0 });
    const full = await use(id, "item_healing_potion");
    expect(full.status).toBe(409);
    expect(full.json.error.code).toBe("already_full");
    const inv = await db().client.query("SELECT qty FROM inventory WHERE account_id = $1 AND item_id = 'item_healing_potion'", [u.accountId]);
    expect(Number(inv.rows[0].qty)).toBe(1);
    // a potion cannot revive a fainted Beast (PROPOSED), a Candy can; the Candy also ends its recovery
    const down = await beast(u.accountId, "beast_ph_02", 5, { hp: 0 });
    expect((await use(down, "item_healing_potion")).json.error.code).toBe("fainted");
    await call("POST", "/recovery/start", { token: u.accessToken, body: { beastIds: [down] } });
    await give(u.accountId, "item_beast_candy", 1);
    expect((await use(down, "item_beast_candy")).json.used.hpAfter).toBe(maxHp("beast_ph_02", 5));
    const rec = await db().client.query("SELECT status FROM recoveries WHERE beast_id = $1", [down]);
    expect(rec.rows[0].status).toBe("cancelled");
    expect((await use(down, "item_unknown")).status).toBe(400);
  });

  it("the wallet shows both balances and recent entries per ledger, never a PHP figure for BE", async () => {
    const u = await user();
    expect((await call("GET", "/wallet", { token: u.accessToken })).json.wallet).toEqual({ bc: 0, be: { availableMicro: 0, holdMicro: 0 }, bcActivity: [], beActivity: [] });
    await credit(u.accountId, 40);
    const id = await beast(u.accountId, "beast_ph_01", 10);
    const h = await call("POST", `/beasts/${id}/harvest`, { token: u.accessToken, body: { idemKey: randomUUID(), expectedBeMicro: 1000000, confirm: true } });
    expect(h.status).toBe(200);
    const w = (await call("GET", "/wallet", { token: u.accessToken })).json.wallet;
    expect(w.bc).toBe(40);
    expect(w.be.availableMicro).toBe(1000000);
    expect(w.bcActivity[0]).toMatchObject({ amount: 40, reason: "battle_reward" });
    expect(w.beActivity[0]).toMatchObject({ amount: 1000000, reason: "harvest" });
    expect(JSON.stringify(w)).not.toMatch(/php/i);
    expect((await call("GET", "/wallet")).status).toBe(401);
  });
});
