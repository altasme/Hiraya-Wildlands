// The integrated encounter flow over the real gateway with the formation setup ON (what the Godot world scene speaks, KI-ENG-040):
// wild: encounter_start(pending) -> battle_open -> cancel (persisted) -> reconnect -> same encounter -> open -> confirm;
// NPC and discovery point: setup -> cancel (not persisted) -> available again.
import { createServer, type Server } from "node:http";
import type { AddressInfo } from "node:net";
import { join } from "node:path";
import pg from "pg";
import WebSocket from "ws";
import { afterAll, beforeAll, expect, it } from "vitest";
import { AccountsService } from "../packages/accounts/src/index.ts";
import { BattleService } from "../packages/battle/src/index.ts";
import { loadCombatData, loadWorldData } from "../packages/data/src/index.ts";
import { attachGateway, type Gateway } from "../apps/realtime/src/gateway.ts";
import { WorldService } from "../packages/world/src/index.ts";
import { describeDb, useTestDb } from "./db_helper.ts";

const DATA_DIR = join(import.meta.dirname, "..", "..", "data");
const COMBAT = loadCombatData(DATA_DIR);
const WORLD = loadWorldData(DATA_DIR);
type Msg = Record<string, any>;

describeDb("encounter flow over the gateway with formation setup", () => {
  const db = useTestDb();
  let pool: pg.Pool, http: Server, gw: Gateway, url: string, accounts: AccountsService;
  let clock = Date.parse("2026-12-21T00:00:00Z");
  const sockets: WebSocket[] = [];

  beforeAll(async () => {
    pool = new pg.Pool({ connectionString: db().url, max: 8 });
    pool.on("error", () => undefined);
    pool.on("connect", (c) => void c.query("SET ROLE hiraya_app"));
    accounts = new AccountsService(pool, { accessSecret: "t".repeat(40), nameRules: { blockedTerms: [] }, start: { regionId: "region_ph_01", x: 12, y: 30 } });
    const battles = new BattleService({ pool, data: COMBAT, now: () => new Date(clock), onEnd: (c, e) => world.onBattleEnd(c, e) });
    const world: WorldService = new WorldService({ pool, world: WORLD, combat: COMBAT, battles, formationSetup: true, now: () => new Date(clock), newSeed: () => 3 });
    http = createServer();
    gw = attachGateway(http, { battles, world, authenticate: (t) => accounts.authenticate(t), pingIntervalMs: 60_000, maxMessagesPerSecond: 1000 });
    await new Promise<void>((r) => http.listen(0, "127.0.0.1", r));
    url = `ws://127.0.0.1:${(http.address() as AddressInfo).port}/ws`;
  });
  afterAll(async () => { for (const s of sockets) s.terminate(); await gw.close(); await new Promise<void>((r) => http.close(() => r())); await pool.end(); });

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
    return { send, next, close: () => ws.close() };
  }
  async function player(x: number, y: number, name: string) {
    const t = await accounts.register(`${name}-${Date.now()}@example.test`, "correct horse battery");
    await db().client.query("INSERT INTO tamers (account_id, name, region_id, pos_x, pos_y) VALUES ($1, $2, 'region_ph_01', $3, $4)", [t.accountId, name, x, y]);
    for (let i = 0; i < 3; i++) await db().client.query("INSERT INTO beasts (account_id, species_id, state, level, hp, ap_max, obtained_via) VALUES ($1, 'beast_ph_0' || $2, 'tamed', 10, 9999, 6, 'starter')", [t.accountId, 1 + i]);
    return t;
  }

  it("wild: pending encounter, open, cancel (persisted), reconnect finds the same one, open again, confirm; the client retry contract holds", async () => {
    const t = await player(12, 30, "WildWalker");
    let c = await connect(t.accessToken);
    let x = 12, dir = 1, start: Msg | null = null;
    for (let i = 0; i < 400 && !start; i++) {
      clock += 300;
      if (x + dir > 38 || x + dir < 11) dir = -dir;
      c.send({ type: "move_step", ref: `m${i}`, x: x + dir, y: 30 });
      const m = await c.next();
      if (m["type"] === "move_ok") x += dir; else if (m["type"] === "encounter_start") start = m; else throw new Error(JSON.stringify(m));
    }
    expect(start).toMatchObject({ source: "habitat", view: { status: "setup", phase: "pending", setup: { kind: "wild", habitat: "hab_dense_forest" } } });
    const id = start!["battleId"] as string;
    const first = JSON.stringify(start!["view"].setup.enemy);
    // enemy disclosure: nothing but species and level reaches the client in setup
    expect(Object.keys(start!["view"].setup.enemy[0]).sort()).toEqual(["level", "speciesId", "uid"]);
    c.send({ type: "battle_open", ref: "o1", battleId: id });
    expect(await c.next()).toMatchObject({ type: "battle_opened", ref: "o1", view: { id, phase: "setup" } });
    c.send({ type: "move_step", ref: "blocked", x: x + 1, y: 30 });
    expect(await c.next()).toMatchObject({ type: "error", ref: "blocked", code: "in_battle" });   // an open confirmation holds the Tamer
    c.send({ type: "battle_cancel", ref: "c1", battleId: id });
    expect(await c.next()).toEqual({ type: "battle_cancelled", ref: "c1", battleId: id, persisted: true });
    c.send({ type: "battle_cancel", ref: "c2", battleId: id });                                    // repeated cancel: same answer
    expect(await c.next()).toEqual({ type: "battle_cancelled", ref: "c2", battleId: id, persisted: true });
    // reconnect: the same encounter comes back as pending
    c.close();
    c = await connect(t.accessToken);
    c.send({ type: "battle_resume", ref: "r" });
    const again = await c.next();
    expect(again).toMatchObject({ type: "battle_state", view: { id, status: "setup", phase: "pending" } });
    expect(JSON.stringify(again["view"].setup.enemy)).toBe(first);                                   // same Beast, same level, same count
    c.send({ type: "move_step", ref: "walk", x: x + dir, y: 30 });
    expect(["move_ok", "move_reject"]).toContain((await c.next())["type"]);                          // pending does not hold the Tamer
    c.send({ type: "battle_open", ref: "o2", battleId: id });
    expect(await c.next()).toMatchObject({ type: "battle_opened", view: { id, phase: "setup" } });
    c.send({ type: "battle_confirm", ref: "f1", battleId: id });
    const started = await c.next();
    expect(started).toMatchObject({ type: "battle_events", battleId: id, view: { status: "active" } });
    // retry contract: the same confirm again returns the started battle; a lost command reply is replayed, not re-applied
    c.send({ type: "battle_confirm", ref: "f2", battleId: id });
    expect(await c.next()).toMatchObject({ type: "battle_events", battleId: id, view: { status: "active", seq: started["view"].seq } });
    const v = started["view"];
    const cmd = { type: "defend", uid: v.state.current, seq: v.seq };
    c.send({ type: "battle_command", ref: "k1", battleId: id, command: cmd });
    const r1 = await c.next();
    expect(r1["type"]).toBe("battle_events");
    c.send({ type: "battle_command", ref: "k1", battleId: id, command: cmd });                       // identical payload after a lost reply
    const r2 = await c.next();
    expect(r2["events"]).toEqual(r1["events"]);
    expect(r2["view"].seq).toBe(r1["view"].seq);
  });

  it("NPC: setup, cancel is not persisted, the NPC is available again; POI: same", async () => {
    const t = await player(34, 51, "NpcWalker");
    const c = await connect(t.accessToken);
    clock += 300;
    c.send({ type: "move_step", ref: "n1", x: 33, y: 51 });                                          // the Trail Scout challenges on sight
    const s = await c.next();
    expect(s).toMatchObject({ type: "encounter_start", source: "npc_sight", view: { status: "setup", phase: "setup", setup: { kind: "npc", npcId: "npc_ph_01" } } });
    expect(s["view"].setup.enemy.length).toBeLessThanOrEqual(3);
    c.send({ type: "battle_cancel", ref: "c", battleId: s["battleId"] });
    expect(await c.next()).toEqual({ type: "battle_cancelled", ref: "c", battleId: s["battleId"], persisted: false });
    c.send({ type: "battle_resume", ref: "r" });
    expect((await c.next())["type"]).toBe("battle_none");
    clock += 300;
    c.send({ type: "move_step", ref: "n2", x: 32, y: 51 });                                          // still in sight, the NPC is available again: nothing was consumed
    expect(await c.next()).toMatchObject({ type: "encounter_start", source: "npc_sight", view: { status: "setup", setup: { npcId: "npc_ph_01" } } });

    const u = await player(85, 40, "PoiWalker");
    await db().client.query("INSERT INTO inventory (account_id, item_id, qty) VALUES ($1, 'item_essence_capsule', 2)", [u.accountId]);
    const d = await connect(u.accessToken);
    d.send({ type: "poi_interact", ref: "p1", poiId: "poi_ph_01" });
    const p = await d.next();
    expect(p).toMatchObject({ type: "encounter_start", source: "poi", view: { status: "setup", phase: "setup", setup: { kind: "wild", npcId: null } } });
    d.send({ type: "battle_cancel", ref: "c", battleId: p["battleId"] });
    expect(await d.next()).toMatchObject({ type: "battle_cancelled", persisted: false });
    d.send({ type: "world_resume", ref: "w" });
    const w = await d.next();
    expect(w["pois"].find((x: Msg) => x["id"] === "poi_ph_01")).toMatchObject({ available: true });  // not used up by a cancelled setup
  });
});
