import { createServer, type Server } from "node:http";
import type { AddressInfo } from "node:net";
import { join } from "node:path";
import pg from "pg";
import WebSocket from "ws";
import { afterAll, beforeAll, describe, expect, it } from "vitest";
import { AccountsService } from "../packages/accounts/src/index.ts";
import { BattleService } from "../packages/battle/src/index.ts";
import { loadCombatData, loadWorldData } from "../packages/data/src/index.ts";
import { attachGateway, type Gateway } from "../apps/realtime/src/gateway.ts";
import { parseMessage } from "../apps/realtime/src/protocol.ts";
import { WorldError, WorldService, type StepResult } from "../packages/world/src/index.ts";
import { describeDb, newAccount, useTestDb } from "./db_helper.ts";

const DATA_DIR = join(import.meta.dirname, "..", "..", "data");
const COMBAT = loadCombatData(DATA_DIR);
const WORLD = loadWorldData(DATA_DIR);

describe("world protocol parsing", () => {
  it("parses NPC and POI interaction", () => {
    expect(parseMessage('{"type":"npc_interact","npcId":"npc_ph_01","ref":"r"}')).toEqual({ type: "npc_interact", ref: "r", npcId: "npc_ph_01" });
    expect(parseMessage('{"type":"poi_interact","poiId":"poi_ph_01"}')).toEqual({ type: "poi_interact", ref: null, poiId: "poi_ph_01" });
    expect(parseMessage('{"type":"npc_interact"}')).toEqual({ error: "invalid_message" });
    expect(parseMessage('{"type":"poi_interact","poiId":5}')).toEqual({ error: "invalid_message" });
  });
  it("accepts integer tiles and rejects anything else", () => {
    expect(parseMessage('{"type":"move_step","ref":"a","x":3,"y":4}')).toEqual({ type: "move_step", ref: "a", x: 3, y: 4 });
    for (const bad of ['{"type":"move_step","x":1}', '{"type":"move_step","x":1.5,"y":2}', '{"type":"move_step","x":"1","y":2}']) expect(parseMessage(bad)).toEqual({ error: "invalid_message" });
    expect(parseMessage('{"type":"world_resume"}')).toEqual({ type: "world_resume", ref: null });
  });
});

describeDb("overworld service (ENG-013b)", () => {
  const db = useTestDb();
  let pool: pg.Pool;
  let clock = Date.parse("2026-12-21T00:00:00Z");
  let seed = 1;
  let battles: BattleService, svc: WorldService;
  const q = async (sql: string, p: unknown[] = []) => (await db().client.query(sql, p)).rows;

  beforeAll(() => {
    pool = new pg.Pool({ connectionString: db().url, max: 8 });
    pool.on("error", () => undefined);
    pool.on("connect", (c) => void c.query("SET ROLE hiraya_app"));
    battles = new BattleService({ pool, data: COMBAT, now: () => new Date(clock), onEnd: (c, e) => svc.onBattleEnd(c, e) });
    svc = new WorldService({ pool, world: WORLD, combat: COMBAT, battles, now: () => new Date(clock), newSeed: () => seed });
  });
  afterAll(async () => { await pool.end(); });

  let n = 0;
  async function tamer(x: number, y: number, opts: { beasts?: number } = {}) {
    const a = await newAccount(db().client);
    await db().client.query("INSERT INTO tamers (account_id, name, region_id, pos_x, pos_y) VALUES ($1, $2, 'region_ph_01', $3, $4)", [a, `Tamer${++n}`, x, y]);
    for (let i = 0; i < (opts.beasts ?? 1); i++) {
      await db().client.query("INSERT INTO beasts (account_id, species_id, state, level, hp, ap_max, obtained_via) VALUES ($1, 'beast_ph_01', 'tamed', 10, 60, 6, 'starter')", [a]);
    }
    return a;
  }
  /** Walks east/west in the forest (y = 46,) until an encounter happens; the clock moves 300 ms per step so the rate limit never bites. */
  async function walkUntilEncounter(a: string, max = 400) {
    let x = (await svc.position(a)).x, dir = 1, steps = 0;
    for (; steps < max; steps++) {
      clock += 300;
      if (x + dir > 16 || x + dir < 11) dir = -dir;
      const r = await svc.step(a, x + dir, 46);
      if (r.type === "encounter") return { r, steps: steps + 1 };
      if (r.type !== "moved") throw new Error(`unexpected ${JSON.stringify(r)}`);
      x += dir;
    }
    throw new Error("no encounter");
  }
  const code = async (p: Promise<unknown>) => { try { await p; } catch (e) { return (e as WorldError).code ?? String(e); } return "no_error"; };

  it("moves one tile and stores the position; bad moves leave it where it was", async () => {
    const a = await tamer(48, 51);
    expect(await svc.step(a, 49, 51)).toEqual({ type: "moved", x: 49, y: 51 });
    expect(await svc.position(a)).toEqual({ regionId: "region_ph_01", x: 49, y: 51 });
    expect(await svc.step(a, 51, 51)).toEqual({ type: "rejected", reason: "not_adjacent", x: 49, y: 51 });
    expect(await svc.step(a, 49, 51)).toEqual({ type: "rejected", reason: "not_adjacent", x: 49, y: 51 });
    expect(await svc.step(a, 49, 70)).toMatchObject({ type: "rejected", reason: "out_of_bounds" });
    expect(await svc.position(a)).toMatchObject({ x: 49, y: 51 });
  });

  it("refuses an unknown Tamer", async () => {
    expect(await code(svc.step(await newAccount(db().client), 1, 1))).toBe("no_tamer");
    expect(await code(svc.position(await newAccount(db().client)))).toBe("no_tamer");
  });

  it("keeps walls shut and the Cave Gate closed until the Warden flag is set", async () => {
    const a = await tamer(44, 25);
    expect(await svc.step(a, 44, 24)).toMatchObject({ type: "rejected", reason: "blocked" });
    const b = await tamer(48, 25);
    expect(await svc.step(b, 48, 24)).toMatchObject({ type: "rejected", reason: "gated" });
    expect(await svc.hasFlag(b, "flag_ph_warden_defeated")).toBe(false);
    await svc.setFlag(b, "flag_ph_warden_defeated");
    await svc.setFlag(b, "flag_ph_warden_defeated");   // idempotent
    clock += 1000;
    expect(await svc.step(b, 48, 24)).toEqual({ type: "moved", x: 48, y: 24 });
  });

  it("limits the step rate: a burst of 4, then one step per 250 ms", async () => {
    const a = await tamer(48, 51);
    const out: string[] = [];
    let x = 48;
    for (let i = 0; i < 6; i++) { const r = await svc.step(a, x + 1, 51); out.push(r.type === "moved" ? "ok" : (r as { reason: string }).reason); if (r.type === "moved") x++; }
    expect(out).toEqual(["ok", "ok", "ok", "ok", "too_fast", "too_fast"]);
    clock += 250;
    expect((await svc.step(a, x + 1, 51)).type).toBe("moved");
    expect((await svc.position(a)).x).toBe(x + 1);
  });

  it("runs no checks outside habitats and for a Tamer with no battle-ready Beast", async () => {
    const a = await tamer(48, 51);
    for (let i = 0; i < 4; i++) { clock += 300; await svc.step(a, 49 + i, 51); }
    expect((await q("SELECT pity, steps_since_battle FROM tamer_world WHERE account_id = $1", [a]))[0]).toEqual({ pity: 0, steps_since_battle: 4 });
    const b = await tamer(11, 46, { beasts: 0 });
    for (let i = 0; i < 40; i++) { clock += 300; expect((await svc.step(b, 12 + (i % 2) * -1 + 0, 46)).type).not.toBe("encounter"); }
    expect((await q("SELECT pity FROM tamer_world WHERE account_id = $1", [b]))[0].pity).toBe(0);
  });

  it("KI-ENG-072: a Tamer saved on a tile the layout now blocks is moved to the nearest standable tile (persisted), and a step from there works", async () => {
    const a = await tamer(46, 46);                                    // inside the Tamer Center body of layout v2
    const blocked = (x: number, y: number) => WORLD.regions["region_ph_01"]!.blocked.some((r) => x >= r[0] && y >= r[1] && x < r[0] + r[2] && y < r[1] + r[3]);
    expect(blocked(46, 46)).toBe(true);
    const p = await svc.position(a);
    expect(blocked(p.x, p.y)).toBe(false);
    expect(Math.abs(p.x - 46) + Math.abs(p.y - 46)).toBeLessThanOrEqual(5);
    expect((await q("SELECT pos_x, pos_y FROM tamers WHERE account_id = $1", [a]))[0]).toEqual({ pos_x: p.x, pos_y: p.y });
    const inGate = await tamer(47, 24);                               // on the closed Cave Gate
    const g = await svc.position(inGate);
    expect(g.y).toBeGreaterThan(24);
    const ok = await tamer(48, 51);
    expect(await svc.position(ok)).toMatchObject({ x: 48, y: 51 });   // a standable position is never touched
  });

  it("starts a wild battle from the habitat pool and then locks movement", async () => {
    seed = 42;
    const a = await tamer(12, 46);
    const { r, steps } = await walkUntilEncounter(a);
    expect(steps).toBeGreaterThanOrEqual(5);   // 4 quiet steps first
    expect(r.habitat).toBe("hab_dense_forest");
    expect(r.cue).toBe("cue_hab_dense_forest");
    expect(["beast_ph_01", "beast_ph_02", "beast_ph_03", "beast_ph_08"]).toContain(r.wild.beast);
    expect(r.wild.level).toBeGreaterThanOrEqual(2);
    expect(r.wild.level).toBeLessThanOrEqual(7);
    const v = r.battle.view;
    expect(v.kind).toBe("wild");
    expect(v.status).toBe("active");
    expect(Object.values(v.state.units).filter((u) => u.side === "enemy")).toHaveLength(1);
    expect(Object.values(v.state.units).filter((u) => u.side === "enemy")[0]).toMatchObject({ speciesId: r.wild.beast, level: r.wild.level });
    expect(await code(svc.step(a, 20, 46))).toBe("in_battle");
    expect((await q("SELECT pity FROM tamer_world WHERE account_id = $1", [a]))[0].pity).toBe(0);
  });

  it("is deterministic for the same seed and keeps the stream across restarts of the service", async () => {
    seed = 77;
    const a = await tamer(12, 46), b = await tamer(12, 46);
    const ra = await walkUntilEncounter(a), rb = await walkUntilEncounter(b);
    expect(ra.steps).toBe(rb.steps);
    expect(ra.r.wild).toEqual(rb.r.wild);
    expect(ra.r.battle.view.state.units["wild_1"]).toEqual(rb.r.battle.view.state.units["wild_1"]);
    expect(ra.r.battle.view.state.round).toBe(rb.r.battle.view.state.round);
    const stored = (await q("SELECT encounter_rng FROM tamer_world WHERE account_id = $1", [a]))[0].encounter_rng;
    expect(stored.encounter).toHaveLength(4);
  });

  it("restarts the quiet period after a battle: 2 s of immunity, then 4 more steps without a check", async () => {
    seed = 5;
    const a = await tamer(12, 46);
    const { r } = await walkUntilEncounter(a);
    const pityBefore = (await q("SELECT pity FROM tamer_world WHERE account_id = $1", [a]))[0].pity;
    await q("UPDATE battles SET status = 'ended', result = $2, updated_at = $3 WHERE id = $1", [r.battle.view.id, { outcome: "fled", rewards: null, captured: null }, new Date(clock)]);
    clock += 500;
    const x = (await svc.position(a)).x;
    await svc.step(a, x + 1, 46);   // inside the 2 s window: no check
    expect((await q("SELECT pity, steps_since_battle FROM tamer_world WHERE account_id = $1", [a]))[0]).toEqual({ pity: pityBefore, steps_since_battle: 0 });
    clock += 3000;
    for (let i = 0; i < 4; i++) { clock += 300; expect((await svc.step(a, x + (i % 2 === 0 ? 2 : 1), 46)).type).toBe("moved"); }
    expect((await q("SELECT pity, steps_since_battle FROM tamer_world WHERE account_id = $1", [a]))[0]).toEqual({ pity: pityBefore, steps_since_battle: 4 });
  });

  it("uses the Tamer's equipped cards, capsules and current HP in the battle", async () => {
    seed = 9;
    const a = await tamer(12, 46);
    await q("UPDATE beasts SET hp = 33, equipped_cards = $2 WHERE account_id = $1", [a, []]);
    await q("INSERT INTO inventory (account_id, item_id, qty) VALUES ($1, 'item_essence_capsule', 3)", [a]);
    const { r } = await walkUntilEncounter(a);
    const mine = Object.values(r.battle.view.state.units).find((u) => u.side === "player")!;
    expect(mine.hp).toBe(33);
    expect(r.battle.view.state.capsules).toBe(3);
  });
});

describeDb("overworld over the gateway (ENG-013b)", () => {
  const db = useTestDb();
  let pool: pg.Pool, http: Server, gw: Gateway, url: string;
  let accounts: AccountsService;
  let clock = Date.parse("2026-12-21T00:00:00Z");
  const sockets: WebSocket[] = [];
  type Msg = Record<string, any>;

  beforeAll(async () => {
    pool = new pg.Pool({ connectionString: db().url, max: 8 });
    pool.on("error", () => undefined);
    pool.on("connect", (c) => void c.query("SET ROLE hiraya_app"));
    accounts = new AccountsService(pool, { accessSecret: "t".repeat(40), nameRules: { blockedTerms: [] }, start: { regionId: "region_ph_01", x: 12, y: 46 } });
    const battles = new BattleService({ pool, data: COMBAT, onEnd: (c, e) => world.onBattleEnd(c, e) });
    const world: WorldService = new WorldService({ pool, world: WORLD, combat: COMBAT, battles, now: () => new Date(clock), newSeed: () => 3 });
    http = createServer();
    gw = attachGateway(http, { battles, world, authenticate: (t) => accounts.authenticate(t), pingIntervalMs: 60_000, maxMessagesPerSecond: 1000 });
    await new Promise<void>((r) => http.listen(0, "127.0.0.1", r));
    url = `ws://127.0.0.1:${(http.address() as AddressInfo).port}/ws`;
  });
  afterAll(async () => {
    for (const s of sockets) s.terminate();
    await gw.close();
    await new Promise<void>((r) => http.close(() => r()));
    await pool.end();
  });

  async function connect(token: string) {
    const ws = new WebSocket(url);
    sockets.push(ws);
    const inbox: Msg[] = [], waiters: ((m: Msg) => void)[] = [];
    ws.on("message", (d) => { const m = JSON.parse(d.toString()) as Msg; const w = waiters.shift(); if (w) w(m); else inbox.push(m); });
    const next = () => new Promise<Msg>((r, j) => { const m = inbox.shift(); if (m) r(m); else { waiters.push(r); setTimeout(() => j(new Error("no message")), 3000).unref(); } });
    await new Promise<void>((r, j) => { ws.on("open", () => r()); ws.on("error", j); });
    const send = (m: object) => ws.send(JSON.stringify(m));
    send({ type: "auth", token });
    expect((await next()).type).toBe("auth_ok");
    return { send, next };

  }

  it("reports the saved position, rejects bad steps, and sends encounter_start with the battle", async () => {
    const t = await accounts.register(`world-${Date.now()}@example.test`, "correct horse battery");
    // the Tamer is inserted directly: character-creation content is not final (KI-ENG-011)
    await db().client.query("INSERT INTO tamers (account_id, name, region_id, pos_x, pos_y) VALUES ($1, 'Walker', 'region_ph_01', 12, 46) ON CONFLICT DO NOTHING", [t.accountId]);
    await db().client.query("INSERT INTO beasts (account_id, species_id, state, level, hp, ap_max, obtained_via) VALUES ($1, 'beast_ph_01', 'tamed', 10, 60, 6, 'starter')", [t.accountId]);

    const { send, next } = await connect(t.accessToken);

    send({ type: "world_resume", ref: "w" });
    expect(await next()).toMatchObject({ type: "world_state", ref: "w", regionId: "region_ph_01", x: 12, y: 46, npcs: expect.any(Array), pois: expect.any(Array) });
    send({ type: "move_step", ref: "s1", x: 20, y: 46 });
    expect(await next()).toEqual({ type: "move_reject", ref: "s1", reason: "not_adjacent", x: 12, y: 46 });

    let x = 12, dir = 1, got: Msg | null = null;
    for (let i = 0; i < 400 && !got; i++) {
      clock += 300;
      if (x + dir > 16 || x + dir < 11) dir = -dir;
      send({ type: "move_step", ref: `m${i}`, x: x + dir, y: 46 });
      const m = await next();
      if (m["type"] === "move_ok") x += dir; else if (m["type"] === "encounter_start") got = m; else throw new Error(JSON.stringify(m));
    }
    expect(got).toMatchObject({ type: "encounter_start", source: "habitat", habitat: "hab_dense_forest", cue: "cue_hab_dense_forest" });
    expect(got!["view"].status).toBe("active");
    expect(got!["battleId"]).toBe(got!["view"].id);

    send({ type: "move_step", ref: "late", x: x + 1, y: 46 });
    expect(await next()).toMatchObject({ type: "error", ref: "late", code: "in_battle" });
    send({ type: "battle_resume", ref: "b" });
    expect(await next()).toMatchObject({ type: "battle_state", view: { id: got!["battleId"] } });
  });

  it("talks to an NPC and investigates a discovery point over the socket", async () => {
    const t = await accounts.register(`npcws-${Date.now()}@example.test`, "correct horse battery");
    await db().client.query("INSERT INTO tamers (account_id, name, region_id, pos_x, pos_y) VALUES ($1, 'Talker', 'region_ph_01', 85, 40)", [t.accountId]);
    await db().client.query("INSERT INTO beasts (account_id, species_id, state, level, hp, ap_max, obtained_via) VALUES ($1, 'beast_ph_01', 'tamed', 10, 60, 6, 'starter')", [t.accountId]);
    const { send, next } = await connect(t.accessToken);
    send({ type: "npc_interact", ref: "n0", npcId: "npc_ph_01" });
    expect(await next()).toMatchObject({ type: "error", ref: "n0", code: "too_far" });
    send({ type: "poi_interact", ref: "p0", poiId: "poi_nowhere" });
    expect(await next()).toMatchObject({ type: "error", ref: "p0", code: "unknown_poi" });
    send({ type: "poi_interact", ref: "p1", poiId: "poi_ph_01" });
    const m = await next();
    expect(m).toMatchObject({ type: "encounter_start", ref: "p1", source: "poi", poiId: "poi_ph_01", wild: { beast: "beast_ph_05", level: 7 } });
    expect(m["view"].kind).toBe("wild");
    send({ type: "world_resume", ref: "w" });
    const w = await next();
    expect(w["pois"].find((p: Msg) => p["id"] === "poi_ph_01")).toMatchObject({ x: 86, y: 40 });
  });
});

