// Taming demonstration, TESTS ONLY (director, 2026-12-22, option A). No payment is enabled and no provider is called: `payments_enabled` stays at its default
// (off) throughout, and a spy proves the provider is never reached. Fulfilment itself (provider confirmation -> tamed) is covered, in an isolated test database,
// by payments.test.ts and collection.test.ts; here the "tamed" result is a local fixture row, used to show what follows taming. Taming payment logic is not changed.
// Open design question (R-ENG-023): whether VS-1 taming is paid in PHP or BC. These tests describe the CURRENT implementation (PHP via the provider, rarity price
// from data/economy/taming.json) and do not assume it is the final design.
import { randomUUID } from "node:crypto";
import { readFileSync } from "node:fs";
import { createServer, type Server } from "node:http";
import type { AddressInfo } from "node:net";
import { join } from "node:path";
import pg from "pg";
import { afterAll, beforeAll, expect, it } from "vitest";
import { createApp } from "../apps/api/src/app.ts";
import { AccountsService } from "../packages/accounts/src/index.ts";
import { CollectionService, FormationService } from "../packages/collection/src/index.ts";
import { createGameCatalog, loadCombatData, loadSkuCatalog } from "../packages/data/src/index.ts";
import { PaymentsService, SandboxProvider } from "../packages/payments/src/index.ts";
import { describeDb, useTestDb } from "./db_helper.ts";

const DATA_DIR = join(import.meta.dirname, "..", "..", "data");
const COMBAT = loadCombatData(DATA_DIR);
const SKUS = loadSkuCatalog(DATA_DIR);
const TAMING = JSON.parse(readFileSync(join(DATA_DIR, "economy", "taming.json"), "utf8")) as { price_centavos: Record<string, number> };

describeDb("taming demonstration without payments (director option A)", () => {
  const db = useTestDb();
  let pool: pg.Pool, server: Server, base: string, formation: FormationService;
  const providerCalls = { n: 0 };

  beforeAll(async () => {
    pool = new pg.Pool({ connectionString: db().url, max: 6 });
    pool.on("error", () => undefined);
    pool.on("connect", (c) => void c.query("SET ROLE hiraya_app"));
    const sandbox = new SandboxProvider("w".repeat(32));
    const spy = Object.create(sandbox) as SandboxProvider;
    spy.createCheckout = (...a: Parameters<SandboxProvider["createCheckout"]>) => { providerCalls.n++; return sandbox.createCheckout(...a); };
    const collection = new CollectionService({ pool, combat: COMBAT, skus: SKUS });
    formation = new FormationService({ pool });
    const payments = new PaymentsService({ pool, providers: { sandbox: spy }, activeProvider: "sandbox", skus: SKUS, game: createGameCatalog(COMBAT) });
    const accounts = new AccountsService(pool, { accessSecret: "t".repeat(40), nameRules: { blockedTerms: [] }, start: { regionId: "region_ph_01", x: 48, y: 51 } });
    server = createServer(createApp({ pool, accounts, payments, collection, formation, sandbox }));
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
    const r = await fetch(`${base}/auth/register`, { method: "POST", headers: { "content-type": "application/json" }, body: JSON.stringify({ email: `t${randomUUID()}@example.com`, password: "password123" }) });
    return await r.json() as { accessToken: string; accountId: string };
  }
  const captured = async (account: string, species: string, level = 4) =>
    (await db().client.query("INSERT INTO beasts (account_id, species_id, state, level, hp, ap_max, obtained_via) VALUES ($1, $2, 'captured', $3, 30, 6, 'capture') RETURNING id", [account, species, level])).rows[0].id as string;

  it("pricing data: every species' taming price shown to the client is exactly its rarity's price in data/economy/taming.json, only for captured Beasts", async () => {
    const u = await user();
    const ids: Record<string, string> = {};
    for (const sp of Object.values(COMBAT.species)) ids[sp.id] = await captured(u.accountId, sp.id);
    const list = (await call("GET", "/beasts", u.accessToken)).json.beasts as { id: string; speciesId: string; rarity: string; tamingPriceCentavos: number | null; state: string }[];
    expect(list.length).toBe(Object.keys(COMBAT.species).length);
    for (const b of list) {
      expect(b.state).toBe("captured");
      expect(TAMING.price_centavos[b.rarity], `no price for rarity ${b.rarity}`).toBeGreaterThan(0);
      expect(b.tamingPriceCentavos).toBe(TAMING.price_centavos[b.rarity]);                 // server value, by rarity, nothing computed elsewhere
      expect(Number.isInteger(b.tamingPriceCentavos)).toBe(true);                           // integer money units (D-30)
    }
    await db().client.query("UPDATE beasts SET state = 'tamed' WHERE id = $1", [ids["beast_ph_01"]]);       // local fixture: the result of a fulfilled taming
    const after = (await call("GET", "/beasts", u.accessToken)).json.beasts as { id: string; tamingPriceCentavos: number | null }[];
    expect(after.find((b) => b.id === ids["beast_ph_01"])!.tamingPriceCentavos).toBeNull();     // a tamed Beast has no taming price
  });

  it("with payments off (the default) taming is refused, no provider is called, nothing is written, and the Beast stays captured", async () => {
    const flag = (await db().client.query("SELECT enabled FROM feature_flags WHERE key = 'payments_enabled'")).rows[0].enabled;
    expect(flag).toBe(false);
    const u = await user();
    const b = await captured(u.accountId, "beast_ph_04");
    const r = await call("POST", "/purchases", u.accessToken, { skuId: "sku_tame", targetId: b, idemKey: randomUUID() });
    expect(r.status).toBe(403);
    expect(r.json.error.code).toBe("payments_disabled");
    expect(providerCalls.n).toBe(0);
    expect((await db().client.query("SELECT count(*)::int AS n FROM purchases WHERE account_id = $1", [u.accountId])).rows[0].n).toBe(0);
    expect((await db().client.query("SELECT count(*)::int AS n FROM ledger_txn WHERE account_id = $1", [u.accountId])).rows[0].n).toBe(0);
    expect((await db().client.query("SELECT state FROM beasts WHERE id = $1", [b])).rows[0].state).toBe("captured");
  });

  it("eligibility: the purchase endpoint's target checks hold, and a captured Beast cannot enter a party or a formation before taming", async () => {
    const u = await user();
    const other = await user();
    const mine = await captured(u.accountId, "beast_ph_05");
    const theirs = await captured(other.accountId, "beast_ph_05");
    await db().client.query("INSERT INTO tamers (account_id, name, region_id, pos_x, pos_y) VALUES ($1, $2, 'region_ph_01', 48, 51)", [u.accountId, `Tm${Math.floor(Math.random() * 1e6)}`]);
    const starter = (await call("POST", "/starters/claim", u.accessToken, { speciesId: "beast_ph_01" })).json.beast as { id: string };
    // a captured Beast is not in any party, cannot be added, cannot be placed (service and HTTP)
    expect((await call("POST", "/formation/add", u.accessToken, { beastId: mine })).json.error.code).toBe("unknown_beast");
    await expect(formation.save(u.accountId, { positions: { front: mine }, reserve: [] })).rejects.toMatchObject({ code: "unknown_beast" });
    const view = await formation.get(u.accountId);
    expect(view.beasts.map((x) => x.id)).toEqual([starter.id]);                        // only tamed Beasts exist for battle
    expect(Object.values(view.positions).includes(mine)).toBe(false);
    // (another Tamer's Beast, a tamed Beast and malformed ids are refused as purchase targets in payments.test.ts and collection.test.ts, in an isolated test database)
    expect((await call("POST", "/formation/add", u.accessToken, { beastId: theirs })).json.error.code).toBe("unknown_beast");     // someone else's Beast never joins your party
    expect(providerCalls.n).toBe(0);
  });

  it("after taming (fixture row) the Beast is an ordinary tamed Beast: can join the party once, is battle-ready, and the normal harvest rules apply", async () => {
    const u = await user();
    await db().client.query("INSERT INTO tamers (account_id, name, region_id, pos_x, pos_y) VALUES ($1, $2, 'region_ph_01', 48, 51)", [u.accountId, `Tn${Math.floor(Math.random() * 1e6)}`]);
    const starter = (await call("POST", "/starters/claim", u.accessToken, { speciesId: "beast_ph_01" })).json.beast as { id: string };
    const wild = await captured(u.accountId, "beast_ph_01", 10);                        // same species as the starter, captured later
    expect((await call("POST", "/formation/add", u.accessToken, { beastId: wild })).json.error.code).toBe("unknown_beast");      // still captured
    await db().client.query("UPDATE beasts SET state = 'tamed', hp = 50, version = version + 1 WHERE id = $1", [wild]);          // fixture: fulfilled taming
    // nothing saved yet: the suggested party already holds both tamed Beasts, so the add is an idempotent no-op that writes nothing
    const noop = await call("POST", "/formation/add", u.accessToken, { beastId: wild });
    expect(noop.status).toBe(200);
    expect(noop.json.added).toBe(false);
    expect(noop.json.formation.saved).toBe(false);
    // with a saved party the tamed Beast is added exactly once, never replacing a member
    await formation.save(u.accountId, { positions: { front: starter.id }, reserve: [] });
    const add = await call("POST", "/formation/add", u.accessToken, { beastId: wild });
    expect(add.json.added).toBe(true);
    const f = add.json.formation as { positions: Record<string, string | null>; reserve: string[]; beasts: { id: string; ready: boolean }[] };
    expect(f.positions["front"]).toBe(starter.id);
    expect([...Object.values(f.positions), ...f.reserve].filter((x) => x === wild).length).toBe(1);
    expect(f.beasts.find((b) => b.id === wild)!.ready).toBe(true);
    expect((await call("POST", "/formation/add", u.accessToken, { beastId: wild })).json.added).toBe(false);
    // the two Beasts differ in how they were obtained, which is what the harvest rule keys on (starter never, captured+tamed normal; see starter_claim.test.ts)
    expect((await db().client.query("SELECT obtained_via FROM beasts WHERE id = $1", [wild])).rows[0].obtained_via).toBe("capture");
    expect((await db().client.query("SELECT obtained_via FROM beasts WHERE id = $1", [starter.id])).rows[0].obtained_via).toBe("starter");
  });
});
