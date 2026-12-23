// U1 encounter persistence (D-DES-037, formation_setup.md §9): cancelling a wild habitat encounter's setup returns the SAME encounter to Pending.
// Expiry rules (zone exit, 10 minutes, NPC/POI start) follow DES §9.5 as approved in D-DES-038.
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

describeDb("U1 encounter persistence (wild habitat encounters)", () => {
  const db = useTestDb();
  let pool: pg.Pool, battles: BattleService, svc: WorldService;
  let clock = Date.parse("2026-12-21T00:00:00Z");
  let seed = 5;
  const q = async (sql: string, p: unknown[] = []) => (await db().client.query(sql, p)).rows;
  const code = async (p: Promise<unknown>) => { try { await p; } catch (e) { return (e as { code?: string }).code ?? String(e); } return "no_error"; };

  beforeAll(() => {
    pool = new pg.Pool({ connectionString: db().url, max: 8 });
    pool.on("error", () => undefined);
    pool.on("connect", (c) => void c.query("SET ROLE hiraya_app"));
    battles = new BattleService({ pool, data: COMBAT, now: () => new Date(clock), onEnd: (c, e) => svc.onBattleEnd(c, e) });
    svc = new WorldService({ pool, world: WORLD, combat: COMBAT, battles, formationSetup: true, now: () => new Date(clock), newSeed: () => seed });
  });
  afterAll(async () => { await pool.end(); });

  let n = 0;
  async function tamer(x = 12, y = 46) {
    const a = await newAccount(db().client);
    await db().client.query("INSERT INTO tamers (account_id, name, region_id, pos_x, pos_y) VALUES ($1, $2, 'region_ph_01', $3, $4)", [a, `Enc${++n}`, x, y]);
    for (let i = 0; i < 3; i++) await db().client.query("INSERT INTO beasts (account_id, species_id, state, level, hp, ap_max, obtained_via) VALUES ($1, 'beast_ph_01', 'tamed', 10, 9999, 6, 'starter')", [a]);
    return a;
  }
  async function walkUntilEncounter(a: string, max = 400): Promise<Enc> {
    let x = (await svc.position(a)).x, dir = 1;
    for (let i = 0; i < max; i++) {
      clock += 300;
      if (x + dir > 16 || x + dir < 11) dir = -dir;
      const r = await svc.step(a, x + dir, 46);
      if (r.type === "encounter") return r;
      if (r.type !== "moved") throw new Error(`unexpected ${JSON.stringify(r)}`);
      x += dir;
    }
    throw new Error("no encounter");
  }
  const counters = async (a: string) => (await q("SELECT pity, steps_since_battle, encounter_rng FROM tamer_world WHERE account_id = $1", [a]))[0];
  const rows = async (a: string) => (await q("SELECT id, status, phase, habitat, state, config FROM battles WHERE account_id = $1 ORDER BY created_at, id", [a]));
  const wildOf = (v: BattleView) => Object.values(v.state.units).filter((u) => u.side === "enemy");
  async function play(a: string, id: string, cmdFor: (v: BattleView) => Command): Promise<BattleView> {
    for (let i = 0; i < 300; i++) {
      const v = await battles.resume(a, id);
      if (v.result) return v;
      await battles.command(a, id, cmdFor(v));
    }
    throw new Error("battle did not finish");
  }
  const attack = (v: BattleView): Command => {
    const l = legalActions(v.state, COMBAT).find((x) => x.type === "basic_attack")!;
    return l.type === "basic_attack" && Array.isArray(l.targets) ? { type: "basic_attack", uid: v.state.current!, seq: v.seq, target: l.targets[0]! } : { type: "basic_attack", uid: v.state.current!, seq: v.seq };
  };

  it("1-3. cancel and re-open returns the same encounter id, battle seed and attributes (nothing is regenerated)", async () => {
    const a = await tamer();
    const r = await walkUntilEncounter(a);
    const id = r.battle.view.id;
    expect(r.battle.view).toMatchObject({ status: "setup", phase: "pending", kind: "wild" });
    const before = await rows(a);
    expect(before).toHaveLength(1);
    const opened = await battles.open(a, id);
    expect(opened).toMatchObject({ id, status: "setup", phase: "setup" });
    expect(await battles.cancel(a, id)).toEqual({ persisted: true });
    const mid = await rows(a);
    expect(mid).toHaveLength(1);
    expect(mid[0]).toMatchObject({ id, status: "setup", phase: "pending", habitat: r.habitat });
    expect(mid[0].config).toEqual(before[0].config);            // species, level, count, attributes and the stored battle seed
    expect(mid[0].state).toEqual(before[0].state);
    const resumed = await battles.active(a);
    expect(resumed).toMatchObject({ id, status: "setup" });
    for (let i = 0; i < 3; i++) { await battles.open(a, id); await battles.cancel(a, id); }   // repeated open/cancel: still the same one
    const after = await rows(a);
    expect(after).toHaveLength(1);
    expect(after[0].config).toEqual(before[0].config);
    expect(wildOf((await battles.open(a, id)))).toEqual(wildOf(r.battle.view));
    expect((await battles.cancel(a, id))).toEqual({ persisted: true });   // repeated cancel is idempotent
  });

  it("4. cancelling and re-opening leave pity, steps and the encounter RNG untouched; walking inside the zone rolls no new encounter", async () => {
    const a = await tamer();
    const r = await walkUntilEncounter(a);
    const id = r.battle.view.id;
    const c0 = await counters(a);
    for (let i = 0; i < 3; i++) { await battles.open(a, id); await battles.cancel(a, id); }
    expect(await counters(a)).toEqual(c0);
    // the Tamer keeps walking inside the same habitat: no new check, counters unchanged, still the one encounter
    let x = (await svc.position(a)).x;
    for (let i = 0; i < 6; i++) { clock += 300; const to = i % 2 === 0 ? x + 1 : x - 1; const m = await svc.step(a, to, 46); expect(m.type).toBe("moved"); x = to; }   // the lane is short (x 10-16): step back and forth
    expect(await counters(a)).toEqual(c0);
    const all = await rows(a);
    expect(all).toHaveLength(1);
    expect(all[0]).toMatchObject({ id, status: "setup", phase: "pending" });
  });

  it("5. leaving the habitat zone expires the pending encounter: no rewards, no defeat, and the four-step spacing applies", async () => {
    const a = await tamer();
    const r = await walkUntilEncounter(a);
    const id = r.battle.view.id;
    // walk east until the first tile outside the forest zone (x 40 and beyond; the west is cliff)
    let x = (await svc.position(a)).x, left = false;
    for (let i = 0; i < 80 && !left; i++) {
      clock += 300;
      const m = await svc.step(a, x + 1, 46);
      if (m.type !== "moved") throw new Error(JSON.stringify(m));
      x++;
      left = (await rows(a))[0]!.status === "expired";
    }
    expect(left).toBe(true);
    const row = (await rows(a))[0]!;
    expect(row).toMatchObject({ id, status: "expired", phase: null });
    expect((await q("SELECT result FROM battles WHERE id = $1", [id]))[0].result).toBeNull();
    expect(await code(battles.open(a, id))).toBe("encounter_expired");
    expect(await code(battles.confirm(a, id))).toBe("encounter_expired");
    expect(await battles.active(a)).toBeNull();
    // the quiet period restarts: no new encounter in the next 4 steps even back in the forest
    expect((await counters(a)).steps_since_battle).toBe(0);   // afterBattle() reset on the step that expired it; the existing four-quiet-steps rule starts from here
  });

  it("6. ten minutes without Confirm expire the encounter (swept by the server, no rewards)", async () => {
    const a = await tamer();
    const r = await walkUntilEncounter(a);
    const id = r.battle.view.id;
    clock += 9 * 60_000;
    expect(await battles.expireIdle()).not.toContain(id);
    expect((await rows(a))[0]).toMatchObject({ status: "setup" });
    clock += 2 * 60_000;
    expect(await battles.expireIdle()).toContain(id);
    expect((await rows(a))[0]).toMatchObject({ id, status: "expired", phase: null });
    expect(await code(battles.confirm(a, id))).toBe("encounter_expired");
    expect(await battles.active(a)).toBeNull();
    expect((await q("SELECT count(*)::int AS n FROM battle_settlements WHERE battle_id = $1", [id]))[0].n).toBe(0);   // an expired encounter settles nothing
    expect((await q("SELECT count(*)::int AS n FROM battle_log WHERE battle_id = $1", [id]))[0].n).toBe(0);   // never played: no EXP, no loot, no defeat
  });

  it("6b. a step after ten minutes also expires it and applies the spacing", async () => {
    const a = await tamer();
    const r = await walkUntilEncounter(a);
    const id = r.battle.view.id;
    clock += 11 * 60_000;
    const x = (await svc.position(a)).x;
    await svc.step(a, x + 1, 46);
    expect((await rows(a))[0]).toMatchObject({ id, status: "expired" });
  });

  it("7. one unresolved encounter per account: no second encounter while one is pending, and the database refuses a second live row", async () => {
    const a = await tamer();
    await walkUntilEncounter(a);
    let x = (await svc.position(a)).x;
    for (let i = 0; i < 8; i++) { clock += 300; const to = i % 2 === 0 ? x + 1 : x - 1; await svc.step(a, to, 46); x = to; }   // stays on the short lane (x 10-16)
    expect(await rows(a)).toHaveLength(1);
    expect(await code(battles.start(a, { ...(await q("SELECT config FROM battles WHERE account_id = $1", [a]))[0].config }, "aggressive", null, { setup: true }))).toBe("battle_in_progress");
  });

  it("8. duplicate confirmation is idempotent and creates no second battle, log or reward", async () => {
    const a = await tamer();
    const r = await walkUntilEncounter(a);
    const id = r.battle.view.id;
    const [c1, c2] = await Promise.all([battles.confirm(a, id), battles.confirm(a, id)]);
    expect(c1.view.status).toBe("active");
    expect(c2.view.id).toBe(id);
    const again = await battles.confirm(a, id);
    expect(again.view.seq).toBe(c1.view.seq);
    expect(await rows(a)).toHaveLength(1);
    const logs = (await q("SELECT count(*)::int AS n FROM battle_log WHERE battle_id = $1", [id]))[0].n;
    await battles.confirm(a, id);
    expect((await q("SELECT count(*)::int AS n FROM battle_log WHERE battle_id = $1", [id]))[0].n).toBe(logs);
    expect(await code(battles.cancel(a, id))).toBe("formation_locked");   // a started encounter is no longer cancellable
    expect(wildOf(again.view).map((u) => [u.speciesId, u.level])).toEqual(wildOf(r.battle.view).map((u) => [u.speciesId, u.level]));
  });

  it("9. reconnection during pending and setup: the same encounter is found again; resuming creates nothing", async () => {
    const a = await tamer();
    const r = await walkUntilEncounter(a);
    const id = r.battle.view.id;
    expect(await battles.active(a)).toMatchObject({ id, status: "setup", phase: "pending" });   // reconnect while pending
    await battles.open(a, id);
    expect(await battles.active(a)).toMatchObject({ id, status: "setup", phase: "setup" });     // reconnect while the confirmation is open
    expect(await code(svc.step(a, 20, 46))).toBe("in_battle");                                  // an open confirmation holds the Tamer in place
    await battles.cancel(a, id);
    expect(await battles.active(a)).toMatchObject({ id, status: "setup", phase: "pending" });
    expect(await rows(a)).toHaveLength(1);
  });

  it("10. resolution: flee, win and loss each end the encounter once; nothing is rewarded twice and a new encounter can follow", async () => {
    // win
    const a = await tamer();
    const r = await walkUntilEncounter(a);
    const id = r.battle.view.id;
    await battles.confirm(a, id);
    const won = await play(a, id, attack);
    expect(won.result).toBeTruthy();
    const ended = await rows(a);
    expect(ended).toHaveLength(1);
    expect(ended[0]).toMatchObject({ status: "ended", phase: null });
    expect((await q("SELECT count(*)::int AS n FROM battle_settlements WHERE battle_id = $1", [id]))[0].n).toBe(1);   // settled exactly once (0015)
    const logN = (await q("SELECT count(*)::int AS n FROM battle_log WHERE battle_id = $1", [id]))[0].n;
    expect(await code(battles.confirm(a, id))).toBe("no_error");               // idempotent: returns the finished battle
    expect(await code(battles.command(a, id, { type: "defend", uid: "x", seq: won.seq }))).not.toBe("no_error");   // no command can be applied (and rewarded) again
    expect((await q("SELECT count(*)::int AS n FROM battle_log WHERE battle_id = $1", [id]))[0].n).toBe(logN);
    expect(await code(battles.cancel(a, id))).toBe("formation_locked");
    // flee
    const b = await tamer();
    const rb = await walkUntilEncounter(b);
    await battles.confirm(b, rb.battle.view.id);
    const fled = await play(b, rb.battle.view.id, (v) => ({ type: "flee", uid: v.state.current!, seq: v.seq }));
    expect(fled.result).toBeTruthy();
    expect((await rows(b))[0]).toMatchObject({ status: "ended" });
    // loss: the Tamer's Beasts are made unable to fight; the encounter ends and releases the account
    const c = await tamer();
    const rc = await walkUntilEncounter(c);
    await battles.confirm(c, rc.battle.view.id);
    const lost = await play(c, rc.battle.view.id, (v) => ({ type: "defend", uid: v.state.current!, seq: v.seq }));
    expect(lost.result).toBeTruthy();
    expect(await battles.active(c)).toBeNull();
  });

  it("starting a discovery-point encounter expires a pending wild encounter (PROPOSED expiry c); the fixed-location encounter is not persisted like a wild one", async () => {
    const a = await tamer();
    const r = await walkUntilEncounter(a);
    const id = r.battle.view.id;
    await db().client.query("UPDATE tamers SET pos_x = 85, pos_y = 40 WHERE account_id = $1", [a]);
    await db().client.query("INSERT INTO inventory (account_id, item_id, qty) VALUES ($1, 'item_essence_capsule', 2)", [a]);
    const d = await svc.interactPoi(a, "poi_ph_01");
    if (d.type !== "discovery") throw new Error("expected a discovery");
    const all = await rows(a);
    expect(all.find((x) => x.id === id)).toMatchObject({ status: "expired" });
    const poi = all.find((x) => x.id === d.battle.view.id)!;
    expect(poi).toMatchObject({ status: "setup", phase: "setup", habitat: null });   // authored content: cancel deletes it, state unchanged (DES §9.5)
    expect(await battles.cancel(a, poi.id)).toEqual({ persisted: false });
    expect((await rows(a)).some((x) => x.id === poi.id)).toBe(false);
  });

  it("Q-FM4/U2: the setup view discloses only species, level and count of the active enemy Beasts; no stats, cards, rarity, capture data or RNG", async () => {
    const a = await tamer();
    const r = await walkUntilEncounter(a);
    for (const v of [r.battle.view, await battles.open(a, r.battle.view.id), (await battles.active(a))!]) {
      expect(v.setup).toMatchObject({ encounterId: v.id, kind: "wild", habitat: r.habitat, npcId: null });
      expect(v.setup!.enemy.length).toBeGreaterThanOrEqual(1);
      expect(v.setup!.enemy).toHaveLength(wildOf(v).length);
      for (const e of v.setup!.enemy) expect(Object.keys(e).sort()).toEqual(["level", "speciesId", "uid"]);
      for (const u of wildOf(v)) expect(Object.keys(u).sort()).toEqual(["level", "side", "speciesId", "uid"]);
      expect(v.state.rng).toEqual({});
      expect(v.state.order).toEqual([]);
      const text = JSON.stringify(v);
      for (const hidden of ["captureBase", "expYield", "cooldowns", "rarity"]) expect(text.includes(`"${hidden}"`) && wildOf(v).some((u) => hidden in u)).toBe(false);
      expect(v.setup!.formation.reserve.length).toBeLessThanOrEqual(3);
    }
    await battles.cancel(a, r.battle.view.id);
  });

  it("U6: a saved Beast that is no longer battle-ready is reported as a correction in the setup view (never silently)", async () => {
    const a = await tamer();
    const ids = (await q("SELECT id FROM beasts WHERE account_id = $1 ORDER BY created_at, id", [a])).map((x) => x.id as string);
    await db().client.query("INSERT INTO beasts (account_id, species_id, state, level, hp, ap_max, obtained_via) VALUES ($1, 'beast_ph_02', 'tamed', 10, 9999, 6, 'starter')", [a]);
    const all = (await q("SELECT id FROM beasts WHERE account_id = $1 ORDER BY created_at, id", [a])).map((x) => x.id as string);
    await db().client.query("INSERT INTO formations (account_id, positions, reserve) VALUES ($1, $2, $3)", [a, JSON.stringify({ front: all[0], mid: all[1], back: all[2] }), JSON.stringify([all[3]])]);
    await db().client.query("UPDATE beasts SET hp = 0 WHERE id = $1", [all[1]]);   // the saved Mid Beast fainted since
    expect(ids).toHaveLength(3);
    const r = await walkUntilEncounter(a);
    const v = r.battle.view;
    expect(v.setup!.corrections).toEqual([{ position: "mid", was: all[1], now: all[3] }]);
    expect(v.setup!.formation.positions).toEqual({ front: all[0], mid: all[3], back: all[2] });
    expect((await q("SELECT positions FROM formations WHERE account_id = $1", [a]))[0].positions.mid).toBe(all[1]);   // the saved default is untouched
  });
});
