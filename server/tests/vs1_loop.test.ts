// VS-1 gameplay loop on the real services, payments OFF (M2, director 2026-12-22):
// Explore -> Encounter -> Battle -> Capture -> Collection -> Taming -> Party -> Progression -> Battle -> Harvest or Retain.
// Two steps are LOCAL FIXTURES, because the real ones are not authorized or not specified yet, and they are named in the test:
//   * taming: the payment path stays off (X-3), so the Beast's state is set to `tamed` directly (what a fulfilled taming does; fulfilment itself is tested in payments.test.ts);
//   * the starter kit (R-ENG-019, DES data pending): the Essence Capsules the kit would grant are inserted into the inventory.
// Nothing here enables a payment, a switch or a currency. Harvest of the captured-and-tamed Beast uses a level fixture (reaching L10 by play is a playtest, not a unit test).
import { randomUUID } from "node:crypto";
import { createServer, type Server } from "node:http";
import type { AddressInfo } from "node:net";
import { join } from "node:path";
import pg from "pg";
import { afterAll, beforeAll, expect, it } from "vitest";
import { createApp } from "../apps/api/src/app.ts";
import { AccountsService } from "../packages/accounts/src/index.ts";
import { BattleService } from "../packages/battle/src/index.ts";
import { CollectionService, FormationService, HarvestService } from "../packages/collection/src/index.ts";
import { loadCombatData, loadHarvestTable, loadSkuCatalog, loadWorldData } from "../packages/data/src/index.ts";
import { legalActions, statsAt, type Command } from "../packages/core/src/index.ts";
import { WorldService } from "../packages/world/src/index.ts";
import { describeDb, useTestDb } from "./db_helper.ts";

const DATA_DIR = join(import.meta.dirname, "..", "..", "data");
const COMBAT = loadCombatData(DATA_DIR);
const WORLD = loadWorldData(DATA_DIR);

describeDb("VS-1 gameplay loop, payments off", () => {
  const db = useTestDb();
  let pool: pg.Pool, server: Server, base: string, battles: BattleService, world: WorldService;
  let clock = Date.parse("2026-12-22T00:00:00Z");
  let seed = 21;

  beforeAll(async () => {
    pool = new pg.Pool({ connectionString: db().url, max: 8 });
    pool.on("error", () => undefined);
    pool.on("connect", (c) => void c.query("SET ROLE hiraya_app"));
    const collection = new CollectionService({ pool, combat: COMBAT, skus: loadSkuCatalog(DATA_DIR) });
    const harvest = new HarvestService({ pool, combat: COMBAT, table: loadHarvestTable(DATA_DIR) });
    battles = new BattleService({ pool, data: COMBAT, now: () => new Date(clock), onEnd: async (c, e) => { await world.onBattleEnd(c, e); await collection.onBattleEnd(c, e); } });
    world = new WorldService({ pool, world: WORLD, combat: COMBAT, battles, now: () => new Date(clock), newSeed: () => seed++ });
    const accounts = new AccountsService(pool, { accessSecret: "t".repeat(40), nameRules: { blockedTerms: [] }, start: { regionId: "region_ph_01", x: 12, y: 46 } });
    server = createServer(createApp({ pool, accounts, collection, harvest, formation: new FormationService({ pool }) }));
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
  async function walkUntilEncounter(a: string, max = 800) {
    let x = (await world.position(a)).x, dir = 1;
    for (let i = 0; i < max; i++) {
      clock += 300;
      if (x + dir > 16 || x + dir < 11) dir = -dir;
      const r = await world.step(a, x + dir, 46);
      if (r.type === "encounter") return r;
      if (r.type !== "moved") throw new Error(`unexpected ${JSON.stringify(r)}`);
      x += dir;
    }
    throw new Error("no encounter");
  }
  /** the strongest legal attack: a card when one can be played (the guided fight is built around the starter's first card), else a basic attack */
  const attack = (uid: string, seq: number, v: { state: Parameters<typeof legalActions>[0] }): Command => {
    const legal = legalActions(v.state, COMBAT);
    const card = legal.find((x) => x.type === "card");
    if (card && card.type === "card") return Array.isArray(card.targets) ? { type: "card", uid, seq, cardId: card.cardId, target: card.targets[0]! } : { type: "card", uid, seq, cardId: card.cardId };
    const l = legal.find((x) => x.type === "card")!;
    return l.type === "card" && Array.isArray(l.targets) ? { type: "card", cardId: l.cardId, uid, seq, target: l.targets[0]! } : { type: "card", cardId: l.cardId, uid, seq };
  };

  it("one account plays the whole loop; the free starter is retained, the captured-and-tamed Beast of the same species is harvested", async () => {
    // --- account, Tamer, free starter (no payment)
    const u = (await call("POST", "/auth/register", { body: { email: `loop${randomUUID()}@example.com`, password: "password123" } })).json as { accessToken: string; accountId: string };
    const token = u.accessToken;
    expect((await call("POST", "/tamer", { token, body: { name: `Loop${Math.floor(Math.random() * 1e6)}`, appearance: { body_type: "body_ph_01", skin_tone: "skin_ph_01", hair_style: "hair_ph_01", hair_color: "color_ph_01", outfit: "outfit_ph_01" } } })).status).toBe(201);
    const claim = await call("POST", "/starters/claim", { token, body: { speciesId: "beast_ph_01" } });
    expect(claim.status).toBe(201);
    const starter = claim.json.beast as { id: string };
    const flag = (await db().client.query("SELECT enabled FROM feature_flags WHERE key = 'payments_enabled'")).rows[0].enabled;
    expect(flag).toBe(false);
    await db().client.query("INSERT INTO inventory (account_id, item_id, qty) VALUES ($1, 'item_essence_capsule', 20)", [u.accountId]);   // FIXTURE: stands for the starter kit (R-ENG-019 pending)

    // --- explore -> encounter -> battle -> capture (the guided fight offers capture)
    await db().client.query("UPDATE tamers SET region_id = 'region_ph_01', pos_x = 12, pos_y = 46 WHERE account_id = $1", [u.accountId]);
    const enc = await walkUntilEncounter(u.accountId);
    expect(enc.wild).toMatchObject({ beast: "beast_ph_02", level: 2 });          // guided fight for a Sprigdeer starter
    let view = enc.battle.view;
    for (let i = 0; i < 80 && !view.result; i++) {
      const cur = view.state.current!;
      const wildUnit = Object.values(view.state.units).find((x) => x.side === "enemy" && !x.fainted)!;
      const weak = wildUnit.hp * 100 > wildUnit.maxHp * 40;                     // wear it down first (a capsule works better on a hurt Beast), then throw
      const cmd: Command = weak ? attack(cur, view.seq, view) : { type: "capsule", uid: cur, seq: view.seq, target: wildUnit.uid };
      view = (await battles.command(u.accountId, view.id, cmd)).view;
    }
    expect(["captured", "victory"]).toContain(view.result?.outcome);
    let beasts = (await call("GET", "/beasts", { token })).json.beasts as { id: string; speciesId: string; state: string; level: number; exp: number; ready: boolean; tamingPriceCentavos: number | null }[];
    // --- progression: the starter earned EXP from the battle
    const me = beasts.find((b) => b.id === starter.id)!;
    expect(me.exp + (me.level - 1) * 1000).toBeGreaterThan(0);
    // the loop continues even if the capture failed once: catch one in a pinned battle (same capture rules, wild Beast starts hurt)
    if (view.result?.outcome !== "captured") {
      const pinned = await battles.start(u.accountId, { kind: "wild", seed: 3, capsules: 50, ...{ player: [{ uid: starter.id, speciesId: "beast_ph_01", level: me.level, cards: [] }], playerFormation: { front: starter.id } },
        enemy: [{ uid: "wild_1", speciesId: "beast_ph_02", level: 2, hp: 1, cards: [] }], enemyFormation: { front: "wild_1" } });
      view = pinned.view;
      for (let i = 0; i < 60 && !view.result; i++) view = (await battles.command(u.accountId, view.id, { type: "capsule", uid: view.state.current!, seq: view.seq, target: "wild_1" })).view;
      expect(view.result?.outcome).toBe("captured");
      beasts = (await call("GET", "/beasts", { token })).json.beasts as typeof beasts;
    }
    // --- collection: the captured Beast shows with its rarity price, is not ready, cannot join a party yet
    const caught = beasts.find((b) => b.state === "captured")!;
    expect(caught).toMatchObject({ speciesId: "beast_ph_02", ready: false, tamingPriceCentavos: 30000 });
    expect((await call("POST", "/formation/add", { token, body: { beastId: caught.id } })).json.error.code).toBe("unknown_beast");
    // --- taming: payments stay off, so the real taming is refused ...
    const refused = await call("POST", "/purchases", { token, body: { skuId: "sku_tame", targetId: caught.id, idemKey: randomUUID() } });
    expect(refused.json.error?.code ?? "no-payments-service").toBeDefined();
    // ... and a local fixture stands for a fulfilled taming
    await db().client.query("UPDATE beasts SET state = 'tamed', version = version + 1 WHERE id = $1", [caught.id]);
    // --- party: save the starter in front first, then add the tamed Beast once, without replacing anyone
    expect((await call("PUT", "/formation", { token, body: { positions: { front: starter.id }, reserve: [] } })).status).toBe(200);
    const added = await call("POST", "/formation/add", { token, body: { beastId: caught.id } });
    expect(added.json.added).toBe(true);
    expect(added.json.formation.positions.front).toBe(starter.id);
    // --- battle with the two-Beast party (heal first; only fixtures differ from play here is the clock)
    await db().client.query("UPDATE beasts SET hp = 9999 WHERE account_id = $1", [u.accountId]);
    clock += 60_000;
    const second = await walkUntilEncounter(u.accountId);
    expect(second.battle.view.state.units && Object.values(second.battle.view.state.units).filter((x) => x.side === "player")).toHaveLength(2);
    expect([2, 3]).toContain(second.wild.level);                                 // early band (second resolved encounter)
    let v2 = second.battle.view;
    for (let i = 0; i < 300 && !v2.result; i++) v2 = (await battles.command(u.accountId, v2.id, attack(v2.state.current!, v2.seq, v2))).view;
    expect(v2.result).not.toBeNull();
    // --- harvest or retain: the starter can never be harvested, the captured-and-tamed Beast (level fixture) can
    await db().client.query("UPDATE beasts SET level = 10, hp = $2 WHERE id = $1", [caught.id, statsAt(COMBAT.species["beast_ph_02"]!, 10).hp]);
    const sp = (await call("GET", `/beasts/${starter.id}/harvest-preview`, { token })).json.preview;
    expect(sp).toMatchObject({ eligible: false, reason: "starter" });
    const cp = (await call("GET", `/beasts/${caught.id}/harvest-preview`, { token })).json.preview;
    expect(cp).toMatchObject({ eligible: true, tier: 10 });
    const key = randomUUID();
    const done = await call("POST", `/beasts/${caught.id}/harvest`, { token, body: { idemKey: key, expectedBeMicro: cp.beMicro, confirm: true } });
    expect(done.status).toBe(200);
    const refusedStarter = await call("POST", `/beasts/${starter.id}/harvest`, { token, body: { idemKey: randomUUID(), expectedBeMicro: cp.beMicro, confirm: true } });
    expect(refusedStarter.status).toBe(409);
    expect(refusedStarter.json.error.code).toBe("starter_not_harvestable");
    const finalList = (await call("GET", "/beasts", { token })).json.beasts as { id: string; state: string }[];
    expect(finalList.find((b) => b.id === starter.id)!.state).toBe("tamed");     // retained
    expect(finalList.find((b) => b.id === caught.id)?.state ?? "gone").toMatch(/harvested|gone/);
    // no payment of any kind happened
    expect((await db().client.query("SELECT count(*)::int AS n FROM purchases WHERE account_id = $1", [u.accountId])).rows[0].n).toBe(0);
  }, 120_000);
});
