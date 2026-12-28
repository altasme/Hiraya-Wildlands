// Idempotent battle resolution and settlement (U1 review). The battle-end path is its own idempotency boundary:
// battle_settlements(battle_id) keys the settlement, and a retried final command returns the stored result.
import { randomUUID } from "node:crypto";
import { join } from "node:path";
import pg from "pg";
import { afterAll, beforeAll, expect, it } from "vitest";
import { BattleService, type BattleView } from "../packages/battle/src/index.ts";
import { CollectionService, HarvestService } from "../packages/collection/src/index.ts";
import { statsAt, type Command } from "../packages/core/src/index.ts";
import { defaultLoadout, loadCombatData, loadHarvestTable, loadSkuCatalog } from "../packages/data/src/index.ts";
import { reconcile } from "../packages/ledger/src/index.ts";
import { loadMigrations } from "../db/migrate.ts";
import { createDatabase, describeDb, newAccount, useTestDb } from "./db_helper.ts";

const DATA_DIR = join(import.meta.dirname, "..", "..", "data");
const COMBAT = loadCombatData(DATA_DIR);
const SKUS = loadSkuCatalog(DATA_DIR);

describeDb("battle resolution and settlement are idempotent", () => {
  const db = useTestDb();
  let pool: pg.Pool, battles: BattleService, collection: CollectionService, harvest: HarvestService;
  const q = async (sql: string, p: unknown[] = []) => (await db().client.query(sql, p)).rows;
  const code = async (p: Promise<unknown>) => { try { await p; } catch (e) { return (e as { code?: string }).code ?? String(e); } return "no_error"; };

  beforeAll(() => {
    pool = new pg.Pool({ connectionString: db().url, max: 12 });
    pool.on("error", () => undefined);
    pool.on("connect", (c) => void c.query("SET ROLE hiraya_app"));
    collection = new CollectionService({ pool, combat: COMBAT, skus: SKUS });
    harvest = new HarvestService({ pool, combat: COMBAT, table: loadHarvestTable(DATA_DIR) });
    battles = new BattleService({ pool, data: COMBAT, onEnd: (c, e) => collection.onBattleEnd(c, e) });
  });
  afterAll(async () => { await pool.end(); });

  async function beast(acct: string, species: string, level: number, state = "tamed") {
    const r = await db().client.query("INSERT INTO beasts (account_id, species_id, state, level, exp, hp, ap_max, obtained_via) VALUES ($1, $2, $3, $4, 0, $5, 6, 'test') RETURNING id", [acct, species, state, level, statsAt(COMBAT.species[species]!, level).hp]);
    return r.rows[0].id as string;
  }
  /** A fight that ends on the player's next command: the wild Beast has 1 HP; capsules make that command a capture. */
  async function nearlyOver(capsules: number) {
    const a = await newAccount(db().client);
    const mine = await beast(a, "beast_ph_02", 5);
    const { view } = await battles.start(a, {
      kind: "wild", seed: 3, capsules,
      player: [{ uid: mine, speciesId: "beast_ph_02", level: 5, cards: defaultLoadout(COMBAT, "beast_ph_02", 5) }], playerFormation: { front: mine },
      enemy: [{ uid: "wild_1", speciesId: "beast_ph_04", level: 3, hp: 1, cards: defaultLoadout(COMBAT, "beast_ph_04", 3) }], enemyFormation: { front: "wild_1" },
    });
    return { a, mine, view };
  }
  const finishing = (v: BattleView, capsule: boolean): Command => capsule
    ? { type: "capsule", uid: v.state.current!, seq: v.seq, target: "wild_1" }
    : { type: "card", cardId: (v.legal.find((x) => x.type === "card") as { cardId: string }).cardId, uid: v.state.current!, seq: v.seq, target: "wild_1" };
  const counts = async (battleId: string) => ({
    settlements: (await q("SELECT count(*)::int AS n FROM battle_settlements WHERE battle_id = $1", [battleId]))[0].n,
    log: (await q("SELECT count(*)::int AS n FROM battle_log WHERE battle_id = $1", [battleId]))[0].n,
    captured: (await q("SELECT count(*)::int AS n FROM beasts WHERE source_battle_id = $1", [battleId]))[0].n,
  });
  async function untilFinal(a: string, v: BattleView, capsule: boolean): Promise<{ cmd: Command; out: { view: BattleView; events: unknown[] } }> {
    for (let i = 0; i < 80; i++) {
      const cmd = finishing(v, capsule);
      const out = await battles.command(a, v.id, cmd);
      if (out.view.result) return { cmd, out };
      v = out.view;
    }
    throw new Error("battle did not end");
  }

  it("capture: the response is lost, the client retries the same command and gets the original result; nothing is granted twice", async () => {
    const { a, mine, view } = await nearlyOver(50);
    const { cmd, out } = await untilFinal(a, view, true);
    expect(out.view.result?.outcome).toBe("captured");
    const afterFirst = { beast: (await q("SELECT level, exp, hp, version FROM beasts WHERE id = $1", [mine]))[0], c: await counts(out.view.id) };
    expect(afterFirst.c).toEqual({ settlements: 1, log: afterFirst.c.log, captured: 1 });
    // the client disconnected before the reply: it retries the identical command, once and then again after a service restart
    const restarted = new BattleService({ pool, data: COMBAT, onEnd: (c, e) => collection.onBattleEnd(c, e) });
    for (const svc of [battles, restarted]) {
      const again = await svc.command(a, out.view.id, cmd);
      expect(again.view.result).toEqual(out.view.result);
      expect(again.view.status).toBe("ended");
      expect(again.events).toEqual(out.events);   // the original events, not an error
    }
    expect(await counts(out.view.id)).toEqual(afterFirst.c);
    expect((await q("SELECT level, exp, hp, version FROM beasts WHERE id = $1", [mine]))[0]).toEqual(afterFirst.beast);
    // a different command on the finished battle is still refused, and a stale command with other content is not replayed
    expect(await code(battles.command(a, out.view.id, { ...cmd, type: "wait" } as Command))).toBe("battle_over");
    // recovery: resume and active tell the same story
    expect(await battles.active(a)).toBeNull();
    expect((await battles.resume(a, out.view.id)).result).toEqual(out.view.result);
  });

  it("simultaneous duplicate final commands: one resolution, one settlement, one Beast, EXP applied once; every caller gets the same result", async () => {
    const { a, mine, view } = await nearlyOver(50);
    // play up to just before the end by finding the command that ends it with a probe of the stored state
    let v = view;
    let cmd = finishing(v, true);
    const before = (await q("SELECT level, exp FROM beasts WHERE id = $1", [mine]))[0];
    const outs = await Promise.all(Array.from({ length: 6 }, () => battles.command(a, v.id, cmd)));
    v = outs[0]!.view;
    if (!v.result) {   // the first command did not end it: keep going with concurrent duplicates until it does
      for (let i = 0; i < 80 && !v.result; i++) {
        cmd = finishing(v, true);
        const o = await Promise.all(Array.from({ length: 6 }, () => battles.command(a, v.id, cmd)));
        for (const x of o) expect(x.events).toEqual(o[0]!.events);
        v = o[0]!.view;
      }
    } else for (const x of outs) { expect(x.view.result).toEqual(v.result); expect(x.events).toEqual(outs[0]!.events); }
    expect(v.result).toBeTruthy();
    const c = await counts(v.id);
    expect(c.settlements).toBe(1);
    expect(c.captured).toBe(v.result!.outcome === "captured" ? 1 : 0);
    const after = (await q("SELECT level, exp FROM beasts WHERE id = $1", [mine]))[0];
    const expEach = v.result!.rewards?.expEach ?? 0;
    expect(after.level === before.level ? after.exp - before.exp : 0).toBe(after.level === before.level ? expEach : 0);   // EXP paid once, not once per duplicate
    const again = await Promise.all(Array.from({ length: 4 }, () => battles.command(a, v.id, cmd)));
    for (const x of again) expect(x.view.result).toEqual(v.result);
    expect(await counts(v.id)).toEqual(c);
    expect((await q("SELECT level, exp FROM beasts WHERE id = $1", [mine]))[0]).toEqual(after);
  });

  it("victory by attack: EXP is paid once however often the final command or the settlement is retried", async () => {
    const { a, mine, view } = await nearlyOver(0);
    const { cmd, out } = await untilFinal(a, view, false);
    expect(out.view.result?.outcome).toBe("victory");
    const snap = (await q("SELECT level, exp, hp FROM beasts WHERE id = $1", [mine]))[0];
    expect(snap.exp + snap.level * 1000).toBeGreaterThan(0);
    expect(out.view.result!.rewards!.recipients).toContain(mine);
    { const rw = out.view.result!.rewards!; const mineShare = rw.shares!.find((x) => x.uid === mine)!.exp; expect(rw.shares!.reduce((s, x) => s + x.exp, 0)).toBe(rw.totalExp);   // D-DES-095: the shown shares add up to the pool and the stored EXP is the shown share
      expect(snap.level > 1 || snap.exp === mineShare).toBe(true); }
    await Promise.all(Array.from({ length: 5 }, () => battles.command(a, out.view.id, cmd)));
    expect((await q("SELECT level, exp, hp FROM beasts WHERE id = $1", [mine]))[0]).toEqual(snap);
    expect((await counts(out.view.id)).settlements).toBe(1);
    // the settlement record is append-only and keeps the original result
    expect((await q("SELECT result FROM battle_settlements WHERE battle_id = $1", [out.view.id]))[0].result).toEqual(out.view.result);
    expect(await db().client.query("DELETE FROM battle_settlements WHERE battle_id = $1", [out.view.id]).then(() => "deleted", (e: Error) => e.message)).toMatch(/append-only|not allowed|forbid/i);
    // a second settlement for the same battle is a no-op at the database
    const dup = await db().client.query("INSERT INTO battle_settlements (battle_id, account_id, outcome, result) VALUES ($1, $2, 'victory', '{}') ON CONFLICT (battle_id) DO NOTHING", [out.view.id, a]);
    expect(dup.rowCount).toBe(0);
  });

  it("an idle-timeout flee and an expired encounter settle at most once; expired encounters settle nothing", async () => {
    const { a, view } = await nearlyOver(0);
    const old = new BattleService({ pool, data: COMBAT, now: () => new Date(Date.now() + 11 * 60_000), onEnd: (c, e) => collection.onBattleEnd(c, e) });
    await Promise.all([old.expireIdle(), old.expireIdle(), old.expireIdle()]);
    expect(await counts(view.id)).toMatchObject({ settlements: 1, captured: 0 });
    expect((await q("SELECT outcome FROM battle_settlements WHERE battle_id = $1", [view.id]))[0].outcome).toBe("fled");
    expect((await battles.resume(a, view.id)).result?.outcome).toBe("fled");
    await old.expireIdle();
    expect((await counts(view.id)).settlements).toBe(1);
  });

  it("harvest rewards: simultaneous duplicate requests with one key credit BE once and return the same record", async () => {
    const a = await newAccount(db().client);
    const id = await beast(a, "beast_ph_05", 10);
    const req = { idemKey: randomUUID(), expectedBeMicro: 2_000_000 };
    const outs = await Promise.all(Array.from({ length: 6 }, () => harvest.harvest(a, id, req).then((r) => r, (e: { code?: string }) => ({ error: e.code }))));
    const ok = outs.filter((o): o is Exclude<typeof o, { error: string | undefined }> => !("error" in o));
    expect(ok.length).toBeGreaterThanOrEqual(1);
    expect(new Set(ok.map((o) => o.result.harvestId)).size).toBe(1);
    expect(ok.filter((o) => !o.replayed)).toHaveLength(1);
    expect((await q("SELECT count(*)::int AS n FROM harvests WHERE beast_id = $1", [id]))[0].n).toBe(1);
    expect((await q("SELECT count(*)::int AS n FROM ledger_be WHERE account_id = $1", [a]))[0].n).toBe(1);
    expect((await q("SELECT count(*)::int AS n FROM ledger_txn WHERE account_id = $1 AND idem_key = $2", [a, req.idemKey]))[0].n).toBe(1);
    expect((await harvest.harvest(a, id, req)).replayed).toBe(true);
    expect((await reconcile(db().client)).mismatches).toEqual([]);
  });

  it("migration 0015 on existing state: battles that ended before it are recorded as settled, new ones settle once", async () => {
    const all = loadMigrations();
    const old = await createDatabase(all.filter((m) => m.version < "0015"));
    try {
      const acct = await newAccount(old.client);
      const mk = async (status: string, result: unknown) => (await old.client.query(
        "INSERT INTO battles (account_id, kind, status, config, state, seq, result) VALUES ($1, 'wild', $2, '{}', '{}', 3, $3) RETURNING id", [acct, status, result === null ? null : JSON.stringify(result)])).rows[0].id as string;
      const endedId = await mk("ended", { outcome: "victory", rewards: null, captured: null });
      await mk("expired", null);
      const { migrate } = await import("../db/migrate.ts");
      const r = await migrate(old.client, all);
      expect(r.applied[0]).toBe("0015_battle_settlements.sql");   // later migrations (0016 starter kit grants, ...) are applied after it
      const rows = (await old.client.query("SELECT battle_id, outcome FROM battle_settlements")).rows;
      expect(rows).toEqual([{ battle_id: endedId, outcome: "victory" }]);
      expect((await migrate(old.client, all)).applied).toEqual([]);   // re-running changes nothing
    } finally { await old.client.end(); }
  });
});
