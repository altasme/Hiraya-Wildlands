// S-1 (director decision 2026-12-24): the named RNG streams never reach a client. Every battle view and every WebSocket payload carries an empty `rng`,
// while the stored server state keeps the real streams. Battles are served only over the WebSocket gateway (the REST API has no battle routes: tests/api_*.test.ts).
import { createServer, type Server } from "node:http";
import type { AddressInfo } from "node:net";
import { join } from "node:path";
import pg from "pg";
import WebSocket from "ws";
import { afterAll, beforeAll, expect, it } from "vitest";
import { AccountsService } from "../packages/accounts/src/index.ts";
import { BattleService } from "../packages/battle/src/index.ts";
import { legalActions, type BattleConfig, type Command } from "../packages/core/src/index.ts";
import { defaultLoadout, loadCombatData, loadWorldData } from "../packages/data/src/index.ts";
import { attachGateway, type Gateway } from "../apps/realtime/src/gateway.ts";
import { WorldService } from "../packages/world/src/index.ts";
import { describeDb, newAccount, useTestDb } from "./db_helper.ts";

const DATA_DIR = join(import.meta.dirname, "..", "..", "data");
const DATA = loadCombatData(DATA_DIR);
const party = (ids: string[], prefix: string, level: number) => ids.map((s, i) => ({ uid: `${prefix}${i}`, speciesId: `beast_ph_${s}`, level, cards: defaultLoadout(DATA, `beast_ph_${s}`, level) }));
const cfg = (): BattleConfig => ({ kind: "wild", seed: 7, player: party(["01", "02"], "p", 10), enemy: party(["04"], "e", 8), playerFormation: { front: "p0", mid: "p1" }, enemyFormation: { front: "e0" }, capsules: 2 });

/** Every `rng` key anywhere in a payload, with its value. */
function rngKeys(x: unknown, path = "$", out: Array<[string, unknown]> = []): Array<[string, unknown]> {
  if (Array.isArray(x)) x.forEach((v, i) => rngKeys(v, `${path}[${i}]`, out));
  else if (x && typeof x === "object") for (const [k, v] of Object.entries(x)) { if (k.toLowerCase().includes("rng") || k.toLowerCase().includes("seed")) out.push([`${path}.${k}`, v]); rngKeys(v, `${path}.${k}`, out); }
  return out;
}
const expectNoRng = (payload: unknown, what: string) => { for (const [p, v] of rngKeys(payload)) expect(v && typeof v === "object" ? Object.keys(v as object) : v, `${what}: ${p}`).toEqual([]); };

describeDb("S-1: RNG state is never sent to a client", () => {
  const db = useTestDb();
  let pool: pg.Pool, svc: BattleService, http: Server, gw: Gateway, url: string, accounts: AccountsService;
  const sockets: WebSocket[] = [];
  beforeAll(async () => {
    pool = new pg.Pool({ connectionString: db().url, max: 8 }); pool.on("error", () => undefined); pool.on("connect", (c) => void c.query("SET ROLE hiraya_app"));
    accounts = new AccountsService(pool, { accessSecret: "t".repeat(40), nameRules: { blockedTerms: [] }, start: { regionId: "region_ph_01", x: 12, y: 46 } });
    svc = new BattleService({ pool, data: DATA, now: () => new Date() });
    const world = new WorldService({ pool, world: loadWorldData(DATA_DIR), combat: DATA, battles: svc, formationSetup: true, now: () => new Date(), newSeed: () => 3 });
    http = createServer(); gw = attachGateway(http, { battles: svc, world, authenticate: (t) => accounts.authenticate(t), pingIntervalMs: 60_000, maxMessagesPerSecond: 1000 });
    await new Promise<void>((r) => http.listen(0, "127.0.0.1", r)); url = `ws://127.0.0.1:${(http.address() as AddressInfo).port}/ws`;
  });
  afterAll(async () => { for (const s of sockets) s.terminate(); await gw.close(); await new Promise<void>((r) => http.close(() => r())); await pool.end(); });

  it("service views (start, command, resume, active, ended) have an empty rng, while the stored state keeps the real streams", async () => {
    const acct = await newAccount(db().client);
    const { view } = await svc.start(acct, cfg());
    expectNoRng(view, "start");
    const stored = (await db().client.query("SELECT state->'rng' AS rng FROM battles WHERE id = $1", [view.id])).rows[0].rng;
    expect(Object.keys(stored).length, "the server must keep its real streams").toBeGreaterThan(0);
    expect(view.legal.length).toBeGreaterThan(0);                                   // legal actions are still computed from the real state
    expectNoRng(await svc.resume(acct, view.id), "resume"); expectNoRng(await svc.active(acct), "active");
    let v = view;
    for (let i = 0; i < 200 && !v.result; i++) {
      const l = legalActions(v.state, DATA).find((x) => x.type === "card")!;
      const cmd: Command = l.type === "card" && Array.isArray(l.targets) ? { type: "card", cardId: l.cardId, uid: v.state.current!, seq: v.seq, target: l.targets[0]! } : { type: "card", cardId: l.cardId, uid: v.state.current!, seq: v.seq };
      const r = await svc.command(acct, view.id, cmd); expectNoRng(r, `command ${i}`); v = r.view;
    }
    expect(v.result, "battle ended").toBeTruthy(); expectNoRng(v, "ended view"); expectNoRng(await svc.resume(acct, view.id), "resume after end");
  });

  it("every WebSocket payload of a live battle (resume, command, replay after reconnect) has an empty rng", async () => {
    const t = await accounts.register(`rng-${Date.now()}@example.test`, "correct horse battery");
    await db().client.query("INSERT INTO tamers (account_id, name, region_id, pos_x, pos_y) VALUES ($1, 'RngCheck', 'region_ph_01', 12, 46)", [t.accountId]);
    const { view } = await svc.start(t.accountId, cfg());
    const open = async () => {
      const ws = new WebSocket(url); sockets.push(ws); const inbox: any[] = [], waiters: ((m: any) => void)[] = [];
      ws.on("message", (d) => { const m = JSON.parse(d.toString()); const w = waiters.shift(); if (w) w(m); else inbox.push(m); });
      const next = () => new Promise<any>((r, j) => { const m = inbox.shift(); if (m) r(m); else { waiters.push(r); setTimeout(() => j(new Error("no message")), 3000).unref(); } });
      await new Promise<void>((r, j) => { ws.on("open", () => r()); ws.on("error", j); });
      ws.send(JSON.stringify({ type: "auth", token: t.accessToken })); expect((await next()).type).toBe("auth_ok");
      return { send: (m: object) => ws.send(JSON.stringify(m)), next, close: () => ws.close() };
    };
    let c = await open();
    c.send({ type: "battle_resume", ref: "r1" }); const m1 = await c.next(); expect(m1.type).toBe("battle_state"); expectNoRng(m1, "battle_resume");
    const cmd = { type: "wait", uid: m1.view.state.current, seq: m1.view.seq };
    c.send({ type: "battle_command", ref: "k1", battleId: view.id, command: cmd }); const m2 = await c.next(); expect(m2.type).toBe("battle_events"); expectNoRng(m2, "battle_command");
    c.send({ type: "battle_command", ref: "k2", battleId: view.id, command: cmd }); expectNoRng(await c.next(), "replayed command");
    c.close(); c = await open(); c.send({ type: "battle_resume", ref: "r2" }); expectNoRng(await c.next(), "resume after reconnect"); c.close();
  });
});
