import { join } from "node:path";
import pg from "pg";
import { afterAll, beforeAll, expect, it } from "vitest";
import { BattleService, type BattleView } from "../packages/battle/src/index.ts";
import { legalActions, type Command } from "../packages/core/src/index.ts";
import { loadCombatData, loadWorldData } from "../packages/data/src/index.ts";
import { WorldError, WorldService } from "../packages/world/src/index.ts";
import { describeDb, newAccount, useTestDb } from "./db_helper.ts";

const DATA_DIR = join(import.meta.dirname, "..", "..", "data");
const COMBAT = loadCombatData(DATA_DIR);
const WORLD = loadWorldData(DATA_DIR);
const DAY = 86_400_000;

describeDb("NPC Tamers and discovery points (ENG-014b)", () => {
  const db = useTestDb();
  let pool: pg.Pool;
  let clock = Date.parse("2026-12-21T00:00:00Z");
  let battles: BattleService;
  let svc: WorldService;
  const q = async (sql: string, p: unknown[] = []) => (await db().client.query(sql, p)).rows;
  const code = async (p: Promise<unknown>) => { try { await p; } catch (e) { return (e as WorldError).code ?? String(e); } return "no_error"; };

  beforeAll(() => {
    pool = new pg.Pool({ connectionString: db().url, max: 8 });
    pool.on("error", () => undefined);
    pool.on("connect", (c) => void c.query("SET ROLE hiraya_app"));
    battles = new BattleService({ pool, data: COMBAT, now: () => new Date(clock), onEnd: (c, e) => svc.onBattleEnd(c, e) });
    svc = new WorldService({ pool, world: WORLD, combat: COMBAT, battles, now: () => new Date(clock), newSeed: () => 11 });
  });
  afterAll(async () => { await pool.end(); });

  let n = 0;
  /** A Tamer at (x, y) with strong tamed Beasts (level 30, so the tests can win quickly). */
  async function tamer(x: number, y: number, opts: { beasts?: number; level?: number } = {}) {
    const a = await newAccount(db().client);
    await db().client.query("INSERT INTO tamers (account_id, name, region_id, pos_x, pos_y) VALUES ($1, $2, 'region_ph_01', $3, $4)", [a, `Npc${++n}`, x, y]);
    for (let i = 0; i < (opts.beasts ?? 3); i++) {
      await db().client.query("INSERT INTO beasts (account_id, species_id, state, level, hp, ap_max, obtained_via) VALUES ($1, 'beast_ph_0' || $2, 'tamed', $3, 9999, 6, 'starter')", [a, String(1 + (i % 3)), opts.level ?? 30]);
    }
    return a;
  }
  /** Plays the player side with basic attacks until the battle has a result. */
  async function win(acct: string, id: string): Promise<BattleView> {
    for (let i = 0; i < 300; i++) {
      const v = await battles.resume(acct, id);
      if (v.result) return v;
      const l = legalActions(v.state, COMBAT).find((x) => x.type === "card")!;
      const cmd: Command = l.type === "card" && Array.isArray(l.targets)
        ? { type: "card", cardId: l.cardId, uid: v.state.current!, seq: v.seq, target: l.targets[0]! } : { type: "card", cardId: l.cardId, uid: v.state.current!, seq: v.seq };
      await battles.command(acct, id, cmd);
    }
    throw new Error("battle did not finish");
  }
  const walk = async (a: string, x: number, y: number) => { clock += 300; return svc.step(a, x, y); };

  it("lists the NPCs and discovery points of the region with what this Tamer may do", async () => {
    const a = await tamer(48, 51);
    const s = await svc.snapshot(a);
    expect(s.serverTimeMs).toBe(clock);
    expect(s.npcs.map((x) => x.id)).toEqual(["npc_ph_01", "npc_ph_02", "npc_ph_03", "npc_ph_04"]);
    expect(s.npcs.every((x) => x.available)).toBe(true);
    expect(s.npcs[0]).toMatchObject({ x: 28, y: 51, facing: "down" });
    expect(s.pois.find((x) => x.id === "poi_ph_01")).toMatchObject({ available: true });
    expect(s.pois.find((x) => x.id === "poi_ph_02")).toMatchObject({ available: false, reason: "locked" });
  });

  it("the Trail Scout challenges a Tamer who walks into its sight; the battle is an NPC battle with the Scout's team", async () => {
    const a = await tamer(28, 56);             // the Scout (28, 51) faces down (v2 layout, D-DES-078): the lane south of it is its sight
    const r = await walk(a, 28, 55);
    expect(r.type).toBe("challenge");
    if (r.type !== "challenge") return;
    expect(r.npcId).toBe("npc_ph_01");
    const v = r.battle.view;
    expect(v.kind).toBe("npc");
    const units = Object.values(v.state.units);
    expect(units.filter((u) => u.side === "enemy").map((u) => [u.speciesId, u.level]).sort()).toEqual([["beast_ph_02", 4], ["beast_ph_08", 4]]);
    expect(units.filter((u) => u.side === "player")).toHaveLength(3);
    expect(v.legal.some((l) => l.type === "flee")).toBe(false);          // no flee
    expect(v.legal.some((l) => l.type === "capsule")).toBe(false);       // no capture
    expect(await code(walk(a, 28, 54))).toBe("in_battle");
    expect((await q("SELECT context FROM battles WHERE id = $1", [v.id]))[0].context).toEqual({ npc: "npc_ph_01" });
  });

  it("sees only ahead, within 5 tiles, past no wall, and only a Tamer with a healthy Beast", async () => {
    const far = await tamer(30, 53);
    expect((await walk(far, 30, 52)).type).toBe("moved");              // two columns off the line of sight, outside the cone
    const behind = await tamer(27, 50);
    expect((await walk(behind, 27, 51)).type).toBe("moved");           // beside the Scout, not ahead of it
    const none = await tamer(28, 56, { beasts: 0 });
    expect((await walk(none, 28, 55)).type).toBe("moved");
    const noOne = await tamer(28, 56);
    await q("UPDATE beasts SET hp = 0 WHERE account_id = $1", [noOne]);
    expect((await walk(noOne, 28, 55)).type).toBe("moved");
  });

  it("an NPC's tile cannot be walked onto", async () => {
    const a = await tamer(28, 52);
    expect(await walk(a, 28, 51)).toMatchObject({ type: "rejected", reason: "occupied" });
  });

  it("winning sets the rematch time: no sight, no interaction for 24 hours, then again", async () => {
    const a = await tamer(28, 56);
    const r = await walk(a, 28, 55);
    if (r.type !== "challenge") throw new Error("expected a challenge");
    const done = await win(a, r.battle.view.id);
    expect(done.result?.outcome).toBe("victory");
    expect((await q("SELECT defeats FROM npc_state WHERE account_id = $1 AND npc_id = 'npc_ph_01'", [a]))[0].defeats).toBe(1);
    clock += 3000;                                                     // past the 2 s immunity
    expect((await walk(a, 28, 54)).type).toBe("moved");                // in sight, but defeated
    expect((await svc.snapshot(a)).npcs[0]).toMatchObject({ available: false, reason: "cooldown" });
    await walk(a, 29, 51).catch(() => undefined);
    await q("UPDATE tamers SET pos_x = 29, pos_y = 51 WHERE account_id = $1", [a]);
    expect(await code(svc.interactNpc(a, "npc_ph_01"))).toBe("npc_unavailable");
    clock += DAY;
    const again = await svc.interactNpc(a, "npc_ph_01");
    expect(again.type).toBe("challenge");
  });

  it("a lost NPC fight changes nothing and can be retried at once", async () => {
    const a = await tamer(29, 51, { level: 1 });
    await q("UPDATE beasts SET hp = 1 WHERE account_id = $1", [a]);
    const r = await svc.interactNpc(a, "npc_ph_01");
    const done = await win(a, r.battle.view.id);
    expect(done.result?.outcome).toBe("defeat");
    expect(await q("SELECT 1 FROM npc_state WHERE account_id = $1", [a])).toHaveLength(0);
    await q("UPDATE beasts SET hp = 50, level = 30 WHERE account_id = $1", [a]);
    clock += 3000;
    expect((await svc.interactNpc(a, "npc_ph_01")).type).toBe("challenge");
  });

  it("interaction needs reach, a known NPC, a healthy Beast and no battle in progress", async () => {
    const far = await tamer(40, 51);
    expect(await code(svc.interactNpc(far, "npc_ph_01"))).toBe("too_far");
    expect(await code(svc.interactNpc(far, "npc_nobody"))).toBe("unknown_npc");
    const empty = await tamer(29, 51, { beasts: 0 });
    expect(await code(svc.interactNpc(empty, "npc_ph_01"))).toBe("no_beasts");
    const a = await tamer(29, 52);   // diagonal neighbour of (28, 51)
    await svc.interactNpc(a, "npc_ph_01");
    expect(await code(svc.interactNpc(a, "npc_ph_01"))).toBe("in_battle");
  });

  it("the Gate Warden can be fought once; winning sets the flag that opens the Cave Gate and the Glimmer Hollow", async () => {
    const a = await tamer(48, 27);
    expect(await walk(a, 48, 26)).toMatchObject({ type: "moved" });    // next to the Warden at (47, 26)
    expect(await walk(a, 48, 25)).toMatchObject({ type: "moved" });
    expect(await walk(a, 48, 24)).toMatchObject({ type: "rejected", reason: "gated" });
    expect(await code(svc.interactPoi(a, "poi_ph_02"))).toBe("too_far");
    const r = await svc.interactNpc(a, "npc_ph_04");
    expect(r.battle.view.state.rows.enemy.front).toBeTruthy();
    const done = await win(a, r.battle.view.id);
    expect(done.result?.outcome).toBe("victory");
    expect(await svc.hasFlag(a, "flag_ph_warden_defeated")).toBe(true);
    clock += 3000;
    expect(await walk(a, 48, 24)).toMatchObject({ type: "moved" });    // the gate is open
    clock += DAY * 30;
    await q("UPDATE tamers SET pos_x = 48, pos_y = 26 WHERE account_id = $1", [a]);
    expect(await code(svc.interactNpc(a, "npc_ph_04"))).toBe("npc_unavailable");   // once per account
    expect((await svc.snapshot(a)).pois.find((p) => p.id === "poi_ph_02")).toMatchObject({ available: true });
  });

  it("the Eel Pool is a fixed Sparkeel L7 that can be captured; it is used up unless the Tamer runs away", async () => {
    const a = await tamer(85, 40);
    await q("INSERT INTO inventory (account_id, item_id, qty) VALUES ($1, 'item_essence_capsule', 2)", [a]);
    const r = await svc.interactPoi(a, "poi_ph_01");
    if (r.type !== "discovery") throw new Error("expected a discovery");
    expect(r.wild).toMatchObject({ beast: "beast_ph_05", level: 7 });
    const enemy = Object.values(r.battle.view.state.units).filter((u) => u.side === "enemy");
    expect(enemy).toHaveLength(1);
    expect(enemy[0]).toMatchObject({ speciesId: "beast_ph_05", level: 7 });
    expect(r.battle.view.state.capsules).toBe(2);
    // run away: not used up
    const v = r.battle.view;
    let id = v.id;
    for (let i = 0; i < 40; i++) {
      const cur = await battles.resume(a, id);
      if (cur.result) break;
      await battles.command(a, id, { type: "flee", uid: cur.state.current!, seq: cur.seq }).catch(() => undefined);
    }
    const fled = await battles.resume(a, id);
    if (fled.result?.outcome === "fled") {
      expect(await q("SELECT 1 FROM poi_state WHERE account_id = $1", [a])).toHaveLength(0);
      id = (await svc.interactPoi(a, "poi_ph_01")).battle.view.id;
    }
    const done = await win(a, id);
    expect(["victory", "captured"]).toContain(done.result?.outcome);
    expect((await q("SELECT uses FROM poi_state WHERE account_id = $1 AND poi_id = 'poi_ph_01'", [a]))[0].uses).toBe(1);
    expect(await code(svc.interactPoi(a, "poi_ph_01"))).toBe("poi_unavailable");
    expect(await code(svc.interactPoi(a, "poi_nowhere"))).toBe("unknown_poi");
  });

  it("an idle wild battle that expires leaves no NPC or POI record", async () => {
    const a = await tamer(85, 40);
    const r = await svc.interactPoi(a, "poi_ph_01");
    clock += 11 * 60_000;
    expect(await battles.expireIdle()).toContain(r.battle.view.id);
    expect(await q("SELECT 1 FROM poi_state WHERE account_id = $1", [a])).toHaveLength(0);   // POI battles are wild: fled
  });
});
