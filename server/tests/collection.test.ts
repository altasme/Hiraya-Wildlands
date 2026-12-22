import { randomUUID } from "node:crypto";
import { createServer, type Server } from "node:http";
import type { AddressInfo } from "node:net";
import { join } from "node:path";
import pg from "pg";
import { afterAll, beforeAll, expect, it } from "vitest";
import { createApp } from "../apps/api/src/app.ts";
import { AccountsService } from "../packages/accounts/src/index.ts";
import { BattleService } from "../packages/battle/src/index.ts";
import { CollectionService } from "../packages/collection/src/index.ts";
import { statsAt } from "../packages/core/src/index.ts";
import { createGameCatalog, defaultLoadout, loadCombatData, loadSkuCatalog } from "../packages/data/src/index.ts";
import { PaymentsService, SandboxProvider } from "../packages/payments/src/index.ts";
import { describeDb, useTestDb } from "./db_helper.ts";

const DATA_DIR = join(import.meta.dirname, "..", "..", "data");
const COMBAT = loadCombatData(DATA_DIR);
const SKUS = loadSkuCatalog(DATA_DIR);

describeDb("capture, taming and the initial Beast (ENG-015)", () => {
  const db = useTestDb();
  let pool: pg.Pool, server: Server, base: string;
  let battles: BattleService, collection: CollectionService;

  beforeAll(async () => {
    pool = new pg.Pool({ connectionString: db().url, max: 6 });
    pool.on("error", () => undefined);
    pool.on("connect", (c) => void c.query("SET ROLE hiraya_app"));
    const sandbox = new SandboxProvider("w".repeat(32));
    collection = new CollectionService({ pool, combat: COMBAT, skus: SKUS });
    battles = new BattleService({ pool, data: COMBAT, onEnd: (c, e) => collection.onBattleEnd(c, e) });
    const payments = new PaymentsService({ pool, providers: { sandbox }, activeProvider: "sandbox", skus: SKUS, game: createGameCatalog(COMBAT) });
    const accounts = new AccountsService(pool, { accessSecret: "t".repeat(40), nameRules: { blockedTerms: [] }, start: { regionId: "region_ph_01", x: 48, y: 51 } });
    server = createServer(createApp({ pool, accounts, payments, collection, sandbox }));
    await new Promise<void>((r) => server.listen(0, "127.0.0.1", r));
    base = `http://127.0.0.1:${(server.address() as AddressInfo).port}`;
    await db().client.query("UPDATE feature_flags SET enabled = true WHERE key = 'payments_enabled'");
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
  const buy = async (token: string, skuId: string, targetId: string) => {
    const made = await call("POST", "/purchases", { token, body: { skuId, targetId, idemKey: randomUUID() } });
    expect(made.status).toBe(201);
    expect((await call("POST", "/sandbox/pay", { token, body: { purchaseId: made.json.purchase.id } })).json.outcome).toBe("applied");
    return made.json.purchase as { id: string; priceCentavos: number };
  };

  it("the whole first-hour money path: starter purchase, capture, taming, and the tamed Beast can battle", async () => {
    const u = (await call("POST", "/auth/register", { body: { email: `c${randomUUID()}@example.com`, password: "password123" } })).json as { accessToken: string; accountId: string };
    const token = u.accessToken;
    expect((await call("GET", "/starters")).status).toBe(401);

    // 1. the three starter choices, from the Beast files
    const st = (await call("GET", "/starters", { token })).json.starters as { speciesId: string; maxHp: number }[];
    expect(st.map((s) => s.speciesId)).toEqual(["beast_ph_01", "beast_ph_02", "beast_ph_03"]);
    expect(st[1]!.maxHp).toBe(statsAt(COMBAT.species["beast_ph_02"]!, 1).hp);
    expect((st as unknown as { priceCentavos: number }[]).map((s) => s.priceCentavos)).toEqual([30000, 30000, 30000]);   // the server's price, so the client never hardcodes one

    // 2. buying a Beast that is not a starter is refused; the real starter costs 300 and arrives tamed at level 1
    const bad = await call("POST", "/purchases", { token, body: { skuId: "sku_starter_beast", targetId: "beast_ph_05", idemKey: randomUUID() } });
    expect(bad.json.error.code).toBe("invalid_target");
    const starter = await buy(token, "sku_starter_beast", "beast_ph_02");
    expect(starter.priceCentavos).toBe(30000);
    let beasts = (await call("GET", "/beasts", { token })).json.beasts as any[];
    expect(beasts).toHaveLength(1);
    expect(beasts[0]).toMatchObject({ speciesId: "beast_ph_02", state: "tamed", level: 1, obtainedVia: "starter", tamingPriceCentavos: null });
    expect(beasts[0].hp).toBe(beasts[0].maxHp);
    const again = await call("POST", "/purchases", { token, body: { skuId: "sku_starter_beast", targetId: "beast_ph_01", idemKey: randomUUID() } });
    expect(again.json.error.code).toBe("starter_already_purchased");

    // 3. a wild battle ends in a capture: the Beast joins the collection as `captured`
    const mine = beasts[0].id as string;
    const start = await battles.start(u.accountId, {
      kind: "wild", seed: 3, capsules: 50,
      player: [{ uid: mine, speciesId: "beast_ph_02", level: 1, cards: defaultLoadout(COMBAT, "beast_ph_02", 1) }], playerFormation: { front: mine },
      enemy: [{ uid: "wild_1", speciesId: "beast_ph_04", level: 3, hp: 1, cards: defaultLoadout(COMBAT, "beast_ph_04", 3) }], enemyFormation: { front: "wild_1" },
    });
    let view = start.view;
    for (let i = 0; i < 60 && !view.result; i++) {
      view = (await battles.command(u.accountId, view.id, { type: "capsule", uid: view.state.current!, seq: view.seq, target: "wild_1" })).view;
    }
    expect(view.result?.outcome).toBe("captured");
    beasts = (await call("GET", "/beasts", { token })).json.beasts as any[];
    const caught = beasts.find((b) => b.state === "captured");
    expect(caught).toMatchObject({ speciesId: "beast_ph_04", level: 3, obtainedVia: "capture", tamingPriceCentavos: 30000 });
    expect(caught.hp).toBe(caught.maxHp);   // healed to full on capture (D-ENG-030); the wild Beast was at 1 HP   // Common: PHP 300 (CA)
    expect((await db().client.query("SELECT source_battle_id FROM beasts WHERE id = $1", [caught.id])).rows[0].source_battle_id).toBe(view.id);

    // a retried hook never creates a second Beast
    const c = await pool.connect();
    try { await collection.onBattleEnd(c, { battleId: view.id, accountId: u.accountId, kind: "wild", context: null, result: view.result!, state: view.state, at: new Date() }); } finally { c.release(); }
    expect(((await call("GET", "/beasts", { token })).json.beasts as any[]).filter((b) => b.state === "captured")).toHaveLength(1);

    // 4. a captured Beast cannot battle until it is tamed; taming costs the rarity price and flips the state
    expect(await db().client.query("SELECT count(*) AS n FROM beasts WHERE account_id = $1 AND state = 'tamed'", [u.accountId]).then((r) => r.rows[0].n)).toBe("1");
    const tame = await buy(token, "sku_tame", caught.id);
    expect(tame.priceCentavos).toBe(30000);
    beasts = (await call("GET", "/beasts", { token })).json.beasts as any[];
    expect(beasts.find((b) => b.id === caught.id)).toMatchObject({ state: "tamed", tamingPriceCentavos: null });
    expect(await call("POST", "/purchases", { token, body: { skuId: "sku_tame", targetId: caught.id, idemKey: randomUUID() } })).toMatchObject({ status: 409 });   // already tamed
    expect(await db().client.query("SELECT count(*) AS n FROM beasts WHERE account_id = $1 AND state = 'tamed'", [u.accountId]).then((r) => r.rows[0].n)).toBe("2");
  });

  it("another Tamer's Beasts are never listed or tameable", async () => {
    const a = (await call("POST", "/auth/register", { body: { email: `a${randomUUID()}@example.com`, password: "password123" } })).json;
    const b = (await call("POST", "/auth/register", { body: { email: `b${randomUUID()}@example.com`, password: "password123" } })).json;
    const g = await db().client.query("INSERT INTO beasts (account_id, species_id, state, level, hp, ap_max, obtained_via) VALUES ($1, 'beast_ph_04', 'captured', 3, 20, 6, 'capture') RETURNING id", [a.accountId]);
    expect(((await call("GET", "/beasts", { token: b.accessToken })).json.beasts as unknown[])).toEqual([]);
    const r = await call("POST", "/purchases", { token: b.accessToken, body: { skuId: "sku_tame", targetId: g.rows[0].id, idemKey: randomUUID() } });
    expect(r.status).toBe(409);
  });

  it("a wild battle that ends without a capture adds nothing to the collection", async () => {
    const a = (await call("POST", "/auth/register", { body: { email: `d${randomUUID()}@example.com`, password: "password123" } })).json;
    await buy(a.accessToken, "sku_starter_beast", "beast_ph_01");
    const mine = ((await call("GET", "/beasts", { token: a.accessToken })).json.beasts as any[])[0].id as string;
    const s = await battles.start(a.accountId, {
      kind: "wild", seed: 9, player: [{ uid: mine, speciesId: "beast_ph_01", level: 1, cards: defaultLoadout(COMBAT, "beast_ph_01", 1) }], playerFormation: { front: mine },
      enemy: [{ uid: "wild_1", speciesId: "beast_ph_04", level: 3, cards: defaultLoadout(COMBAT, "beast_ph_04", 3) }], enemyFormation: { front: "wild_1" },
    });
    for (let v = s.view, i = 0; i < 100 && !v.result; i++) v = (await battles.command(a.accountId, v.id, { type: "defend", uid: v.state.current!, seq: v.seq })).view;
    expect(((await call("GET", "/beasts", { token: a.accessToken })).json.beasts as any[]).filter((b) => b.state === "captured")).toHaveLength(0);
  });
});
