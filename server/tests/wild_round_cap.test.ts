// R-ENG-033, the database-backed part of the wild round cap (T-CAP40-4, -6, -9 and the POI rule D-DES-091 a). The pure engine tests (T-CAP40-1, -2, -3, -5, -7, -8) are in
// server/packages/core/test/wild_round_cap.test.ts. These tests use a cap of 2 so a stalemate takes a few commands; the shipped value 40 is asserted there.
import { join } from "node:path";
import pg from "pg";
import { afterAll, beforeAll, expect, it } from "vitest";
import type { Command } from "../packages/core/src/index.ts";
import { BattleService, type BattleView } from "../packages/battle/src/index.ts";
import { CollectionService } from "../packages/collection/src/index.ts";
import { defaultLoadout, loadCombatData, loadSkuCatalog, loadWorldData } from "../packages/data/src/index.ts";
import { WorldService, type StepResult } from "../packages/world/src/index.ts";
import { describeDb, newAccount, useTestDb } from "./db_helper.ts";

const DATA_DIR = join(import.meta.dirname, "..", "..", "data");
const BASE = loadCombatData(DATA_DIR);
const CAP = 2;
const COMBAT = { ...BASE, params: { ...BASE.params, wild_round_cap: CAP } };
const WORLD = loadWorldData(DATA_DIR);
const SKUS = loadSkuCatalog(DATA_DIR);
type Enc = Extract<StepResult, { type: "encounter" }>;

describeDb("wild round cap: draw settlement (R-ENG-033)", () => {
  const db = useTestDb();
  let pool: pg.Pool, battles: BattleService, svc: WorldService, collection: CollectionService;
  let clock = Date.parse("2026-12-21T00:00:00Z");
  let seed = 11;
  const q = async (sql: string, p: unknown[] = []) => (await db().client.query(sql, p)).rows;

  beforeAll(() => {
    pool = new pg.Pool({ connectionString: db().url, max: 8 });
    pool.on("error", () => undefined);
    pool.on("connect", (c) => void c.query("SET ROLE hiraya_app"));
    collection = new CollectionService({ pool, combat: COMBAT, skus: SKUS });
    battles = new BattleService({ pool, data: COMBAT, now: () => new Date(clock), onEnd: async (c, e) => { await collection.onBattleEnd(c, e); await svc.onBattleEnd(c, e); } });   // the same chain the API wires
    svc = new WorldService({ pool, world: WORLD, combat: COMBAT, battles, now: () => new Date(clock), newSeed: () => seed++ });
  });
  afterAll(async () => { await pool.end(); });

  let n = 0;
  async function tamer(species: string, at: [number, number] = [12, 46], level = 10) {
    const a = await newAccount(db().client);
    await db().client.query("INSERT INTO tamers (account_id, name, region_id, pos_x, pos_y) VALUES ($1, $2, 'region_ph_01', $3, $4)", [a, `Cap${++n}`, at[0], at[1]]);
    await db().client.query("INSERT INTO beasts (account_id, species_id, state, level, hp, ap_max, obtained_via) VALUES ($1, $2, 'tamed', $3, 9999, 6, 'starter')", [a, species, level]);
    return a;
  }
  async function walkUntilEncounter(a: string): Promise<Enc> {
    let x = (await svc.position(a)).x, dir = 1;
    for (let i = 0; i < 600; i++) {
      clock += 300;
      if (x + dir > 16 || x + dir < 11) dir = -dir;
      const r = await svc.step(a, x + dir, 46);
      if (r.type === "encounter") return r;
      if (r.type !== "moved") throw new Error(`unexpected ${JSON.stringify(r)}`);
      x += dir;
    }
    throw new Error("no encounter");
  }
  /** The player only defends, so nobody wins: the fight ends when the cap is reached. */
  async function stall(a: string, v: BattleView): Promise<BattleView> {
    for (let i = 0; i < 200 && !v.result; i++) {
      v = (await battles.command(a, v.id, { type: "wait", uid: v.state.current!, seq: v.seq } as Command)).view;
    }
    return v;
  }

  it("T-CAP40-4 and T-CAP40-6: a draw in the guided first fight gives no EXP, keeps the HP, writes a draw settlement and counts as a resolved encounter and a guided attempt", async () => {
    const a = await tamer("beast_ph_01");
    const r = await walkUntilEncounter(a);
    const before = (await q("SELECT level, exp FROM beasts WHERE account_id = $1", [a]))[0];
    const done = await stall(a, r.battle.view);
    expect(done.result).toEqual({ outcome: "draw", rewards: null, captured: null });
    expect(done.state.round).toBe(CAP);
    const mine = Object.values(done.state.units).find((u) => u.side === "player")!;
    const after = (await q("SELECT level, exp, hp FROM beasts WHERE account_id = $1", [a]))[0];
    expect(after).toMatchObject({ level: before.level, exp: before.exp });                          // no EXP
    expect(after.hp).toBe(mine.hp);                                                                  // HP persists as it was at the end of the fight
    expect((await q("SELECT outcome FROM battle_settlements WHERE battle_id = $1", [done.id]))[0].outcome).toBe("draw");
    expect(await q("SELECT 1 FROM beasts WHERE account_id = $1 AND state = 'captured'", [a])).toHaveLength(0);   // no Beast gained
    expect((await q("SELECT wild_resolved, guided_state, guided_attempts FROM tamer_world WHERE account_id = $1", [a]))[0]).toMatchObject({ wild_resolved: 1, guided_state: "pending", guided_attempts: 1 });
    expect((await battles.resume(a, done.id)).result?.outcome).toBe("draw");                         // a retry gets the stored result
    expect((await q("SELECT count(*)::int AS n FROM battle_settlements WHERE battle_id = $1", [done.id]))[0].n).toBe(1);
  });

  it("a draw on a discovery-point wild fight counts like a flee: the point is not used up and can be tried again (D-DES-091 a)", async () => {
    const poi = WORLD.pois["poi_ph_01"]!;
    const a = await tamer("beast_ph_02", [poi.pos[0], poi.pos[1] + 1], 12);
    const first = await svc.interactPoi(a, "poi_ph_01");
    expect(first.type).toBe("discovery");
    const done = await stall(a, (first as { battle: { view: BattleView } }).battle.view);
    expect(done.result?.outcome).toBe("draw");
    expect(await q("SELECT 1 FROM poi_state WHERE account_id = $1 AND poi_id = 'poi_ph_01'", [a])).toHaveLength(0);
    const again = await svc.interactPoi(a, "poi_ph_01");                                              // still available
    expect(again.type).toBe("discovery");
  });

  it("T-CAP40-9: starter-02 style fights against the Pollen Mend Beast end in victory, defeat, flee or draw and never run past the cap (several seeds)", async () => {
    const outcomes = new Set<string>();
    for (const sd of [1, 2, 3, 4, 5, 6]) {
      const a = await newAccount(db().client);
      const bid = (await q("INSERT INTO beasts (account_id, species_id, state, level, exp, hp, ap_max, obtained_via) VALUES ($1, 'beast_ph_02', 'tamed', 5, 0, 9999, 6, 'starter') RETURNING id", [a]))[0].id as string;
      const { view } = await battles.start(a, {
        kind: "wild", seed: sd, capsules: 0,
        player: [{ uid: bid, speciesId: "beast_ph_02", level: 5, hp: 9999, cards: defaultLoadout(BASE, "beast_ph_02", 5) }], playerFormation: { front: bid },
        enemy: [{ uid: "wild_1", speciesId: "beast_ph_08", level: 5, cards: [] }], enemyFormation: { front: "wild_1" },
      });
      let v = view;
      for (let i = 0; i < 400 && !v.result; i++) {
        const target = v.state.current === bid ? "wild_1" : null;
        const cmd: Command = target && i % 3 !== 0 ? { type: "card", cardId: (v.legal.find((x) => x.type === "card") as { cardId: string } | undefined)?.cardId ?? "none", uid: v.state.current!, seq: v.seq, target } as Command : { type: "wait", uid: v.state.current!, seq: v.seq } as Command;
        v = (await battles.command(a, v.id, cmd)).view;
      }
      expect(v.result, `seed ${sd} did not end`).not.toBeNull();
      expect(["victory", "defeat", "fled", "draw"]).toContain(v.result!.outcome);
      expect(v.state.round).toBeLessThanOrEqual(CAP);
      outcomes.add(v.result!.outcome);
    }
    expect(outcomes.size).toBeGreaterThan(0);
  });
});
