import { randomUUID } from "node:crypto";
import { createServer, type Server } from "node:http";
import type { AddressInfo } from "node:net";
import { join } from "node:path";
import pg from "pg";
import { afterAll, beforeAll, expect, it } from "vitest";
import { createApp } from "../apps/api/src/app.ts";
import { AccountsService } from "../packages/accounts/src/index.ts";
import { BattleService } from "../packages/battle/src/index.ts";
import { CollectionService, HarvestService } from "../packages/collection/src/index.ts";
import { expPerEnemy, legalActions, statsAt, type Command } from "../packages/core/src/index.ts";
import { defaultLoadout, loadCombatData, loadHarvestTable, loadSkuCatalog } from "../packages/data/src/index.ts";
import { reconcile } from "../packages/ledger/src/index.ts";
import { describeDb, useTestDb } from "./db_helper.ts";

const DATA_DIR = join(import.meta.dirname, "..", "..", "data");
const COMBAT = loadCombatData(DATA_DIR);

describeDb("progression and harvest (ENG-016)", () => {
  const db = useTestDb();
  let pool: pg.Pool, server: Server, base: string, battles: BattleService;

  beforeAll(async () => {
    pool = new pg.Pool({ connectionString: db().url, max: 8 });
    pool.on("error", () => undefined);
    pool.on("connect", (c) => void c.query("SET ROLE hiraya_app"));
    const collection = new CollectionService({ pool, combat: COMBAT, skus: loadSkuCatalog(DATA_DIR) });
    const harvest = new HarvestService({ pool, combat: COMBAT, table: loadHarvestTable(DATA_DIR) });
    battles = new BattleService({ pool, data: COMBAT, onEnd: (c, e) => collection.onBattleEnd(c, e) });
    const accounts = new AccountsService(pool, { accessSecret: "t".repeat(40), nameRules: { blockedTerms: [] }, start: { regionId: "region_ph_01", x: 48, y: 51 } });
    server = createServer(createApp({ pool, accounts, collection, harvest }));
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
  async function fight(acct: string, mine: string, species: string, level: number, enemy: { species: string; level: number; hp?: number }) {
    let v = (await battles.start(acct, {
      kind: "wild", seed: 5,
      player: [{ uid: mine, speciesId: species, level, hp: (await row(mine)).hp, cards: defaultLoadout(COMBAT, species, level) }], playerFormation: { front: mine },
      enemy: [{ uid: "wild_1", speciesId: enemy.species, level: enemy.level, ...(enemy.hp ? { hp: enemy.hp } : {}), cards: defaultLoadout(COMBAT, enemy.species, enemy.level) }], enemyFormation: { front: "wild_1" },
    })).view;
    for (let i = 0; i < 300 && !v.result; i++) {
      const l = legalActions(v.state, COMBAT).find((x) => x.type === "card")!;
      const cmd: Command = l.type === "card" && Array.isArray(l.targets) ? { type: "card", cardId: l.cardId, uid: v.state.current!, seq: v.seq, target: l.targets[0]! } : { type: "card", cardId: l.cardId, uid: v.state.current!, seq: v.seq };
      v = (await battles.command(acct, v.id, cmd)).view;
    }
    return v;
  }

  it("a won battle saves the Beast's HP and EXP, and levels it up when the EXP curve is crossed", async () => {
    const u = await user();
    const id = await beast(u.accountId, "beast_ph_01", 5);
    const v = await fight(u.accountId, id, "beast_ph_01", 5, { species: "beast_ph_04", level: 2, hp: 1 });
    expect(v.result?.outcome).toBe("victory");
    const gain = expPerEnemy(2, COMBAT.species["beast_ph_04"]!.exp_yield, COMBAT.params.exp_divisor);
    expect(v.result?.rewards?.expEach).toBe(gain);
    const after = await row(id);
    expect(after.exp).toBe(gain);
    expect(after.level).toBe(5);
    expect(after.hp).toBe(v.state.units[id]!.hp);

    // one more win from just below the threshold: level 5 -> 6, HP rises by the max-HP gain
    const need = COMBAT.params.exp_to_next.base + COMBAT.params.exp_to_next.per_level_squared * 25;
    await db().client.query("UPDATE beasts SET exp = $2 WHERE id = $1", [id, need - 1]);
    const hpBefore = (await row(id)).hp;
    const v2 = await fight(u.accountId, id, "beast_ph_01", 5, { species: "beast_ph_04", level: 2, hp: 1 });
    expect(v2.result?.outcome).toBe("victory");
    const up = await row(id);
    expect(up.level).toBe(6);
    expect(up.exp).toBe(need - 1 + gain - need);
    expect(up.hp).toBeGreaterThanOrEqual(Math.min(hpBefore, v2.state.units[id]!.hp));
    // the new card is unlocked, and equipping uses only unlocked cards
    const list = (await call("GET", "/beasts", { token: u.accessToken })).json.beasts[0];
    expect(list).toMatchObject({ level: 6, expToNext: COMBAT.params.exp_to_next.base + COMBAT.params.exp_to_next.per_level_squared * 36 });
    expect(list.unlockedCards).toHaveLength(2);
  });

  it("a lost battle leaves the Beast fainted at 0 HP and gives no EXP; a Beast that did not fight is untouched", async () => {
    const u = await user();
    const weak = await beast(u.accountId, "beast_ph_01", 1, { hp: 3 });
    const bench = await beast(u.accountId, "beast_ph_02", 7, { hp: 5 });
    const v = await fight(u.accountId, weak, "beast_ph_01", 1, { species: "beast_ph_06", level: 12 });
    expect(v.result?.outcome).toBe("defeat");
    expect(await row(weak)).toMatchObject({ hp: 0, exp: 0, level: 1 });
    expect(await row(bench)).toMatchObject({ hp: 5, level: 7 });
  });

  it("equips only unlocked, distinct cards within the slot limit, for your own tamed Beast", async () => {
    const u = await user(), other = await user();
    const id = await beast(u.accountId, "beast_ph_01", 12);
    const cards = (await call("GET", "/beasts", { token: u.accessToken })).json.beasts[0].unlockedCards as string[];
    expect(cards).toHaveLength(3);
    const put = (token: string, beastId: string, c: unknown) => call("PUT", `/beasts/${beastId}/cards`, { token, body: { cards: c } });
    const ok = await put(u.accessToken, id, [cards[2], cards[0]]);
    expect(ok.status).toBe(200);
    expect(ok.json.beast.equippedCards).toEqual([cards[2], cards[0]]);
    expect((await row(id)).equipped_cards).toEqual([cards[2], cards[0]]);
    expect((await put(u.accessToken, id, ["card_nope"])).json.error.code).toBe("card_locked");
    expect((await put(u.accessToken, id, [cards[0], cards[0]])).json.error.code).toBe("duplicate_card");
    expect((await put(other.accessToken, id, [])).status).toBe(404);
    const cap = await beast(u.accountId, "beast_ph_02", 3, { state: "captured" });
    expect((await put(u.accessToken, cap, [])).json.error.code).toBe("not_tamed");
    expect((await call("PUT", `/beasts/${id}/cards`, { token: u.accessToken, body: { cards: "x" } })).status).toBe(400);
  });

  it("shows the harvest confirmation facts: tier, BE reward, next tier, permanence", async () => {
    const u = await user();
    const low = await beast(u.accountId, "beast_ph_01", 9);
    const ten = await beast(u.accountId, "beast_ph_05", 10);          // Rare
    const top = await beast(u.accountId, "beast_ph_07", 30);          // Epic
    const p = async (id: string) => (await call("GET", `/beasts/${id}/harvest-preview`, { token: u.accessToken })).json.preview;
    expect(await p(low)).toMatchObject({ eligible: false, reason: "too_low", tier: null, beMicro: null, next: { tier: 10, levelsRemaining: 1 }, permanent: true });
    expect(await p(ten)).toMatchObject({ eligible: true, rarity: "rare", tier: 10, beMicro: 2_000_000, phpReferenceCentavos: 60000, next: { tier: 30, levelsRemaining: 20, beMicro: 4_000_000 } });
    expect(await p(top)).toMatchObject({ eligible: true, rarity: "epic", tier: 30, beMicro: 12_000_000, next: null });   // Q-E2: 12 BE as written
    expect((await call("GET", `/beasts/${ten}/harvest-preview`, { token: (await user()).accessToken })).status).toBe(404);
  });

  it("harvests once: Beast gone, record and BE credit written together, a retry pays nothing more", async () => {
    const u = await user();
    const id = await beast(u.accountId, "beast_ph_05", 10);
    const key = randomUUID();
    const go = (body: object, token = u.accessToken, beastId = id) => call("POST", `/beasts/${beastId}/harvest`, { token, body });
    expect((await go({ idemKey: key, expectedBeMicro: 2_000_000 })).json.error.code).toBe("confirmation_required");
    expect((await go({ idemKey: key, expectedBeMicro: 1_000_000, confirm: true })).json.error.code).toBe("reward_changed");
    expect((await go({ idemKey: "nope", expectedBeMicro: 2_000_000, confirm: true })).status).toBe(400);
    expect((await go({ idemKey: key, expectedBeMicro: 2_000_000, confirm: true }, (await user()).accessToken)).status).toBe(404);
    expect((await row(id)).state).toBe("tamed");

    const done = await go({ idemKey: key, expectedBeMicro: 2_000_000, confirm: true });
    expect(done.status).toBe(200);
    expect(done.json).toMatchObject({ replayed: false, harvest: { beastId: id, tier: 10, beMicro: 2_000_000, balanceBeAvailableMicro: 2_000_000 } });
    expect((await row(id)).state).toBe("harvested");
    const rec = (await db().client.query("SELECT * FROM harvests WHERE beast_id = $1", [id])).rows[0];
    expect(rec).toMatchObject({ account_id: u.accountId, species_id: "beast_ph_05", rarity: "rare", level: 10, tier: 10 });
    expect(Number(rec.be_micro)).toBe(2_000_000);
    const entry = (await db().client.query("SELECT amount_micro, kind, reason, source_type, source_id FROM ledger_be WHERE account_id = $1", [u.accountId])).rows;
    expect(entry).toEqual([{ amount_micro: "2000000", kind: "available", reason: "harvest", source_type: "harvest", source_id: rec.id }]);

    const again = await go({ idemKey: key, expectedBeMicro: 2_000_000, confirm: true });
    expect(again.json).toMatchObject({ replayed: true, harvest: { harvestId: rec.id } });
    expect((await go({ idemKey: randomUUID(), expectedBeMicro: 2_000_000, confirm: true })).status).toBe(404);   // gone for good
    expect((await db().client.query("SELECT count(*) AS n FROM ledger_be WHERE account_id = $1", [u.accountId])).rows[0].n).toBe("1");
    expect(((await call("GET", "/beasts", { token: u.accessToken })).json.beasts as unknown[])).toEqual([]);   // removed from the collection view
    expect((await reconcile(db().client)).mismatches).toEqual([]);
    expect(await db().client.query("UPDATE harvests SET be_micro = 1 WHERE id = $1", [rec.id]).then(() => "updated", (e: Error) => e.message)).toMatch(/append-only|not allowed|forbid/i);
  });

  it("refuses a Beast that is below level 10, not tamed, or in a battle", async () => {
    const u = await user();
    const low = await beast(u.accountId, "beast_ph_01", 9);
    const cap = await beast(u.accountId, "beast_ph_01", 12, { state: "captured" });
    const go = (id: string, expected: number) => call("POST", `/beasts/${id}/harvest`, { token: u.accessToken, body: { idemKey: randomUUID(), expectedBeMicro: expected, confirm: true } });
    expect((await go(low, 1_000_000)).json.error.code).toBe("not_eligible");
    expect((await go(cap, 1_000_000)).json.error.code).toBe("not_tamed");
    const fighter = await beast(u.accountId, "beast_ph_01", 12);
    await battles.start(u.accountId, {
      kind: "wild", seed: 1, player: [{ uid: fighter, speciesId: "beast_ph_01", level: 12, cards: defaultLoadout(COMBAT, "beast_ph_01", 12) }], playerFormation: { front: fighter },
      enemy: [{ uid: "wild_1", speciesId: "beast_ph_04", level: 3, cards: defaultLoadout(COMBAT, "beast_ph_04", 3) }], enemyFormation: { front: "wild_1" },
    });
    expect((await go(fighter, 1_000_000)).json.error.code).toBe("in_battle");
    expect((await row(fighter)).state).toBe("tamed");
  });

  it("two harvest requests at once (two keys, e.g. two devices) pay the Beast only once", async () => {
    const u = await user();
    const id = await beast(u.accountId, "beast_ph_05", 10);
    const go = () => call("POST", `/beasts/${id}/harvest`, { token: u.accessToken, body: { idemKey: randomUUID(), expectedBeMicro: 2_000_000, confirm: true } });
    const r = await Promise.all([go(), go(), go()]);
    expect(r.filter((x) => x.status === 200)).toHaveLength(1);
    expect(r.filter((x) => x.status !== 200).every((x) => x.status === 404 || x.status === 409)).toBe(true);
    expect((await db().client.query("SELECT count(*) AS n FROM ledger_be WHERE account_id = $1", [u.accountId])).rows[0].n).toBe("1");
    expect((await db().client.query("SELECT count(*) AS n FROM harvests WHERE beast_id = $1", [id])).rows[0].n).toBe("1");
  });
});
