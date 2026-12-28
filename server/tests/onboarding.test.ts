// Guided first fight and early encounter band (guided_first_battle_spec.md G1-G9 and section 2 tests 1-7; D-ENG-062).
import { join } from "node:path";
import pg from "pg";
import { afterAll, beforeAll, expect, it } from "vitest";
import { legalActions, type Command } from "../packages/core/src/index.ts";
import { BattleService, type BattleView } from "../packages/battle/src/index.ts";
import { loadCombatData, loadWorldData } from "../packages/data/src/index.ts";
import { WorldService, type StepResult } from "../packages/world/src/index.ts";
import { describeDb, newAccount, useTestDb } from "./db_helper.ts";

const DATA_DIR = join(import.meta.dirname, "..", "..", "data");
const COMBAT = loadCombatData(DATA_DIR);
const WORLD = loadWorldData(DATA_DIR);
type Enc = Extract<StepResult, { type: "encounter" }>;

describeDb("onboarding: guided first fight and early band", () => {
  const db = useTestDb();
  let pool: pg.Pool, battles: BattleService, svc: WorldService, setupSvc: WorldService;
  let clock = Date.parse("2026-12-21T00:00:00Z");
  let seed = 11;
  const q = async (sql: string, p: unknown[] = []) => (await db().client.query(sql, p)).rows;

  beforeAll(() => {
    pool = new pg.Pool({ connectionString: db().url, max: 8 });
    pool.on("error", () => undefined);
    pool.on("connect", (c) => void c.query("SET ROLE hiraya_app"));
    battles = new BattleService({ pool, data: COMBAT, now: () => new Date(clock), onEnd: (c, e) => svc.onBattleEnd(c, e) });
    svc = new WorldService({ pool, world: WORLD, combat: COMBAT, battles, now: () => new Date(clock), newSeed: () => seed++ });
    setupSvc = new WorldService({ pool, world: WORLD, combat: COMBAT, battles, formationSetup: true, now: () => new Date(clock), newSeed: () => seed++ });
  });
  afterAll(async () => { await pool.end(); });

  let n = 0;
  async function tamer(species: string, via = "starter", level = 10) {
    const a = await newAccount(db().client);
    await db().client.query("INSERT INTO tamers (account_id, name, region_id, pos_x, pos_y) VALUES ($1, $2, 'region_ph_01', 12, 46)", [a, `Ob${++n}`]);
    await db().client.query("INSERT INTO beasts (account_id, species_id, state, level, hp, ap_max, obtained_via) VALUES ($1, $2, 'tamed', $3, 9999, 6, $4)", [a, species, level, via]);
    return a;
  }
  async function walkUntilEncounter(a: string, service: WorldService = svc, max = 600): Promise<Enc> {
    let x = (await service.position(a)).x, dir = 1;
    for (let i = 0; i < max; i++) {
      clock += 300;
      if (x + dir > 16 || x + dir < 11) dir = -dir;
      const r = await service.step(a, x + dir, 46);
      if (r.type === "encounter") return r;
      if (r.type !== "moved") throw new Error(`unexpected ${JSON.stringify(r)}`);
      x += dir;
    }
    throw new Error("no encounter");
  }
  const enemy = (r: Enc) => Object.values(r.battle.view.state.units).filter((u) => u.side === "enemy")[0]!;
  const state = async (a: string) => (await q("SELECT wild_resolved, guided_state, guided_attempts FROM tamer_world WHERE account_id = $1", [a]))[0] as { wild_resolved: number; guided_state: string; guided_attempts: number };
  const attack = (v: BattleView): Command => {
    const l = legalActions(v.state, COMBAT).find((x) => x.type === "card")!;
    return l.type === "card" && Array.isArray(l.targets) ? { type: "card", cardId: l.cardId, uid: v.state.current!, seq: v.seq, target: l.targets[0]! } : { type: "card", cardId: l.cardId, uid: v.state.current!, seq: v.seq };
  };
  const heal = (a: string) => db().client.query("UPDATE beasts SET hp = 9999 WHERE account_id = $1", [a]);
  async function win(a: string, r: Enc, anyEnd = false) {
    for (let i = 0; i < (anyEnd ? 60 : 300); i++) {
      const v = await battles.resume(a, r.battle.view.id);
      if (v.result) { if (!anyEnd) expect(v.result.outcome).toBe("victory"); return; }
      await battles.command(a, r.battle.view.id, attack(v));
    }
    if (anyEnd) { await abandon(a, r); return; }                                  // a stalemate of basic attacks: the idle rule ends it, which still resolves the encounter
    throw new Error("battle did not finish");
  }
  /** an unsuccessful end: the Tamer walks away from an active wild battle and the idle rule ends it as fled (CR-20) */
  async function abandon(a: string, r: Enc) {
    clock += 11 * 60 * 1000;
    await battles.expireIdle();
    expect((await battles.resume(a, r.battle.view.id)).result?.outcome).toBe("fled");
  }

  it("test 1: the first forest encounter is fixed by the starter (Sprigdeer -> Mudhorn, Mudhorn -> Hoodfang, Hoodfang -> Sprigdeer), level 2, single Beast, capture allowed, no marker in the payload", async () => {
    for (const [starter, wild] of [["beast_ph_01", "beast_ph_02"], ["beast_ph_02", "beast_ph_03"], ["beast_ph_03", "beast_ph_01"]] as const) {
      const a = await tamer(starter);
      const r = await walkUntilEncounter(a);
      const e = enemy(r);
      expect(r.wild).toMatchObject({ beast: wild, level: 2 });
      expect(e).toMatchObject({ speciesId: wild, level: 2 });
      expect(Object.values(r.battle.view.state.units).filter((u) => u.side === "enemy")).toHaveLength(1);
      expect(JSON.stringify(r)).not.toMatch(/guided/);                          // G8/G9: the client payload carries no guided marker
      expect((await q("SELECT config FROM battles WHERE id = $1", [r.battle.view.id]))[0].config.capsules).toBeGreaterThanOrEqual(0);
      expect(await state(a)).toMatchObject({ guided_state: "pending", guided_attempts: 0, wild_resolved: 0 });   // shown, not resolved: nothing counts yet
    }
  });

  it("test 2: lose twice then win the third time -> done; lose three times -> skipped and the 4th encounter rolls normally inside the band", async () => {
    const a = await tamer("beast_ph_01");
    for (let i = 1; i <= 2; i++) {
      const r = await walkUntilEncounter(a);
      expect(r.wild).toMatchObject({ beast: "beast_ph_02", level: 2 });          // the same fixed encounter is offered again
      await abandon(a, r);
      expect(await state(a)).toMatchObject({ guided_state: "pending", guided_attempts: i, wild_resolved: i });
    }
    const third = await walkUntilEncounter(a);
    expect(third.wild).toMatchObject({ beast: "beast_ph_02", level: 2 });
    await win(a, third);
    expect(await state(a)).toMatchObject({ guided_state: "done", guided_attempts: 2, wild_resolved: 3 });

    const b = await tamer("beast_ph_01");
    for (let i = 1; i <= 3; i++) { const r = await walkUntilEncounter(b); expect(r.wild).toMatchObject({ beast: "beast_ph_02", level: 2 }); await abandon(b, r); }
    expect(await state(b)).toMatchObject({ guided_state: "skipped", guided_attempts: 3, wild_resolved: 3 });
    const fourth = await walkUntilEncounter(b);
    expect([2, 3]).toContain(fourth.wild.level);                                 // rolled normally, inside the band
    expect((await q("SELECT context FROM battles WHERE id = $1", [fourth.battle.view.id]))[0].context).toBeNull();
  });

  it("test 3: encounters 1-6 take levels from {2,3}; the 7th uses the habitat's own range (up to 7), over many encounters", async () => {
    const a = await tamer("beast_ph_01", "starter", 20);                         // strong enough that basic attacks win every fight here

    const levels: number[] = [];
    for (let i = 0; i < 6; i++) {
      const r = await walkUntilEncounter(a);
      levels.push(r.wild.level);
      await db().client.query("UPDATE tamer_world SET guided_state = 'done' WHERE account_id = $1", [a]);
      await win(a, r);
      await heal(a);
      expect((await state(a)).wild_resolved).toBe(i + 1);
    }
    expect(levels.every((l) => l === 2 || l === 3)).toBe(true);
    const later = new Set<number>();
    for (let i = 0; i < 30; i++) { const r = await walkUntilEncounter(a); later.add(r.wild.level); await win(a, r, true); await heal(a); }
    expect(Math.max(...later)).toBeGreaterThan(3);                               // the habitat's own range applies from the 7th
    expect(Math.min(...later)).toBeGreaterThanOrEqual(2);
    expect(Math.max(...later)).toBeLessThanOrEqual(7);
  }, 120_000);

  it("test 4: cancelling the confirmation keeps the encounter pending, keeps the counter and the fixed species, and consumes no attempt", async () => {
    const a = await tamer("beast_ph_02");
    const r = await walkUntilEncounter(a, setupSvc);
    const id = r.battle.view.id;
    for (let i = 0; i < 3; i++) { await battles.open(a, id); expect(await battles.cancel(a, id)).toEqual({ persisted: true }); }
    expect(await state(a)).toMatchObject({ guided_state: "pending", guided_attempts: 0, wild_resolved: 0 });
    const again = await battles.open(a, id);
    expect(Object.values(again.state.units).find((u) => u.side === "enemy")).toMatchObject({ speciesId: "beast_ph_03", level: 2 });
  });

  it("test 5: a battle settles once: a repeated read or a repeated end never moves the counter twice", async () => {
    const a = await tamer("beast_ph_03");
    const r = await walkUntilEncounter(a);
    await win(a, r);
    expect((await state(a)).wild_resolved).toBe(1);
    await battles.expireIdle(); await battles.resume(a, r.battle.view.id); await battles.resume(a, r.battle.view.id);
    expect(await state(a)).toMatchObject({ wild_resolved: 1, guided_state: "done" });
  });

  it("test 6: an account without a tamed starter gets a normal rolled encounter, and the counter still runs", async () => {
    const a = await tamer("beast_ph_01", "capture");
    const r = await walkUntilEncounter(a);
    expect([2, 3]).toContain(r.wild.level);                                      // still inside the early band
    expect((await q("SELECT context FROM battles WHERE id = $1", [r.battle.view.id]))[0].context).toBeNull();
    await win(a, r);
    expect(await state(a)).toMatchObject({ guided_state: "pending", wild_resolved: 1 });
  });

  it("test 7: capture is allowed in the guided fight (the account's capsules are offered like any wild fight)", async () => {
    const a = await tamer("beast_ph_01");
    await db().client.query("INSERT INTO inventory (account_id, item_id, qty) VALUES ($1, 'item_essence_capsule', 3)", [a]);
    const r = await walkUntilEncounter(a);
    expect((await q("SELECT config FROM battles WHERE id = $1", [r.battle.view.id]))[0].config).toMatchObject({ kind: "wild", capsules: 3 });
    expect(r.wild).toMatchObject({ beast: "beast_ph_02", level: 2 });
  });
});
