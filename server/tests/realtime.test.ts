import { createServer, type Server } from "node:http";
import type { AddressInfo } from "node:net";
import { join } from "node:path";
import pg from "pg";
import WebSocket from "ws";
import { afterAll, beforeAll, describe, expect, it } from "vitest";
import { AccountsService } from "../packages/accounts/src/index.ts";
import { BattleService } from "../packages/battle/src/index.ts";
import type { BattleConfig } from "../packages/core/src/index.ts";
import { defaultLoadout, loadCombatData } from "../packages/data/src/index.ts";
import { attachGateway, CLOSE_REPLACED, CLOSE_UNAUTHORIZED, type Gateway } from "../apps/realtime/src/gateway.ts";
import { parseCommand, parseMessage } from "../apps/realtime/src/protocol.ts";
import { describeDb, useTestDb } from "./db_helper.ts";

const DATA = loadCombatData(join(import.meta.dirname, "..", "..", "data"));
const party = (ids: string[], p: string) => ids.map((s, i) => ({ uid: `${p}${i}`, speciesId: `beast_ph_${s}`, level: 10, cards: defaultLoadout(DATA, `beast_ph_${s}`, 10) }));
const CFG: BattleConfig = { kind: "wild", seed: 5, player: party(["01", "02"], "p"), enemy: party(["04"], "e"), playerFormation: { front: "p0", mid: "p1" }, enemyFormation: { front: "e0" }, capsules: 1 };

describe("protocol parsing", () => {
  it("accepts well-formed commands and drops unknown fields", () => {
    expect(parseCommand({ type: "card", seq: 3, uid: "p0", cardId: "card_x", target: "e0", evil: 1 })).toEqual({ type: "card", seq: 3, uid: "p0", cardId: "card_x", target: "e0" });
    expect(parseCommand({ type: "wait", seq: 0, uid: "p0" })).toEqual({ type: "wait", seq: 0, uid: "p0" });
    expect(parseCommand({ type: "reposition", seq: 1, uid: "p0", toRow: "mid" })).toEqual({ type: "reposition", seq: 1, uid: "p0", toRow: "mid" });
  });
  it("rejects malformed commands", () => {
    for (const bad of [null, [], {}, { type: "wait" }, { type: "wait", seq: -1, uid: "a" }, { type: "wait", seq: 1.5, uid: "a" }, { type: "card", seq: 1, uid: "a" },
      { type: "reposition", seq: 1, uid: "a", toRow: "top" }, { type: "capsule", seq: 1, uid: "a" }, { type: "nuke", seq: 1, uid: "a" }, { type: "wait", seq: 1, uid: "x".repeat(65) }]) {
      expect(parseCommand(bad)).toBeNull();
    }
  });
  it("parses messages and reports errors", () => {
    expect(parseMessage("{")).toEqual({ error: "invalid_json" });
    expect(parseMessage("[]")).toEqual({ error: "invalid_message" });
    expect(parseMessage('{"type":"nope"}')).toEqual({ error: "unknown_type" });
    expect(parseMessage('{"type":"battle_command","battleId":"b","command":{"type":"x"}}')).toEqual({ error: "invalid_command" });
    expect(parseMessage('{"type":"battle_resume","ref":"r1"}')).toEqual({ type: "battle_resume", ref: "r1" });
    expect(parseMessage('{"type":"battle_resume","ref":5}')).toEqual({ error: "invalid_message" });
  });
});

describeDb("realtime gateway (ENG-010b)", () => {
  const db = useTestDb();
  let pool: pg.Pool, http: Server, gw: Gateway, url: string;
  let battles: BattleService, accounts: AccountsService;
  const sockets: WebSocket[] = [];
  let n = 0;

  beforeAll(async () => {
    pool = new pg.Pool({ connectionString: db().url, max: 8 });
    pool.on("error", () => undefined);
    pool.on("connect", (c) => void c.query("SET ROLE hiraya_app"));
    accounts = new AccountsService(pool, { accessSecret: "t".repeat(40), nameRules: { blockedTerms: [] }, start: { regionId: "r", x: 0, y: 0 } });
    battles = new BattleService({ pool, data: DATA });
    http = createServer();
    gw = attachGateway(http, { battles, authenticate: (t) => accounts.authenticate(t), authTimeoutMs: 400, maxMessagesPerSecond: 20, pingIntervalMs: 60_000 });
    await new Promise<void>((r) => http.listen(0, "127.0.0.1", r));
    url = `ws://127.0.0.1:${(http.address() as AddressInfo).port}/ws`;
  });
  afterAll(async () => {
    for (const s of sockets) s.terminate();
    await gw.close();
    await new Promise<void>((r) => http.close(() => r()));
    await pool.end();
  });

  async function account() {
    const t = await accounts.register(`ws${++n}-${Date.now()}@example.test`, "correct horse battery");
    return { id: t.accountId, token: t.accessToken };
  }
  type Msg = Record<string, any>;
  function open() {
    const ws = new WebSocket(url);
    sockets.push(ws);
    const inbox: Msg[] = [];
    const waiters: ((m: Msg) => void)[] = [];
    ws.on("message", (d) => { const m = JSON.parse(d.toString()) as Msg; const w = waiters.shift(); if (w) w(m); else inbox.push(m); });
    const closed = new Promise<{ code: number }>((r) => ws.on("close", (code) => r({ code })));
    return {
      ws, closed,
      ready: new Promise<void>((r, j) => { ws.on("open", () => r()); ws.on("error", j); }),
      send: (m: object) => ws.send(JSON.stringify(m)),
      next: () => new Promise<Msg>((r, j) => { const m = inbox.shift(); if (m) r(m); else { waiters.push(r); setTimeout(() => j(new Error("no message")), 3000).unref(); } }),
    };
  }
  async function signedIn(token: string) {
    const c = open();
    await c.ready;
    c.send({ type: "auth", token });
    expect((await c.next()).type).toBe("auth_ok");
    return c;
  }

  it("closes a connection that never authenticates", async () => {
    const c = open();
    await c.ready;
    expect((await c.closed).code).toBe(CLOSE_UNAUTHORIZED);
  });
  it("closes on a bad token", async () => {
    const c = open();
    await c.ready;
    c.send({ type: "auth", token: "v1.nope.nope" });
    expect((await c.closed).code).toBe(CLOSE_UNAUTHORIZED);
  });
  it("refuses battle messages before auth", async () => {
    const c = open();
    await c.ready;
    c.send({ type: "battle_resume", ref: "r" });
    expect(await c.next()).toMatchObject({ type: "error", code: "unauthorized", ref: "r" });
  });
  it("a revoked session cannot connect (logout takes effect at once)", async () => {
    const a = await account();
    await accounts.logout({ accountId: a.id, sessionId: (await pool.query("SELECT id FROM sessions WHERE account_id = $1", [a.id])).rows[0].id });
    const c = open();
    await c.ready;
    c.send({ type: "auth", token: a.token });
    expect((await c.closed).code).toBe(CLOSE_UNAUTHORIZED);
  });

  it("resume answers none, then the stored snapshot; commands return events and the new view", async () => {
    const a = await account();
    const c = await signedIn(a.token);
    c.send({ type: "battle_resume", ref: "1" });
    expect(await c.next()).toEqual({ type: "battle_none", ref: "1" });
    const { view } = await battles.start(a.id, CFG);
    c.send({ type: "battle_resume", ref: "2" });
    const st = await c.next();
    expect(st).toMatchObject({ type: "battle_state", ref: "2" });
    expect(st["view"].id).toBe(view.id);
    expect(st["view"].legal.length).toBeGreaterThan(0);
    c.send({ type: "battle_command", ref: "3", battleId: view.id, command: { type: "wait", uid: view.state.current, seq: view.seq } });
    const r = await c.next();
    expect(r).toMatchObject({ type: "battle_events", ref: "3", battleId: view.id });
    expect(r["view"].seq).toBeGreaterThan(view.seq);
    expect(r["events"].some((e: Msg) => e["type"] === "wait")).toBe(true);
  });

  it("returns engine rejections as errors and keeps the connection", async () => {
    const a = await account();
    const c = await signedIn(a.token);
    const { view } = await battles.start(a.id, CFG);
    c.send({ type: "battle_command", ref: "s", battleId: view.id, command: { type: "wait", uid: view.state.current, seq: view.seq + 9 } });
    expect(await c.next()).toMatchObject({ type: "error", ref: "s", code: "stale_command" });
    c.send({ type: "battle_command", ref: "m", battleId: view.id, command: { type: "bogus", seq: 0, uid: "p0" } });
    expect(await c.next()).toMatchObject({ type: "error", code: "invalid_command" });
    c.ws.send("not json");
    expect(await c.next()).toMatchObject({ type: "error", code: "invalid_json" });
    c.send({ type: "battle_resume", ref: "ok" });
    expect((await c.next()).type).toBe("battle_state");
  });

  it("a player cannot command someone else's battle", async () => {
    const a = await account(), b = await account();
    const { view } = await battles.start(a.id, CFG);
    const c = await signedIn(b.token);
    c.send({ type: "battle_command", ref: "x", battleId: view.id, command: { type: "wait", uid: view.state.current, seq: view.seq } });
    expect(await c.next()).toMatchObject({ type: "error", code: "not_found" });
  });

  it("reconnecting resumes the same battle; a newer connection replaces the older one", async () => {
    const a = await account();
    const first = await signedIn(a.token);
    const { view } = await battles.start(a.id, CFG);
    const second = await signedIn(a.token);
    expect((await first.closed).code).toBe(CLOSE_REPLACED);
    second.send({ type: "battle_resume", ref: "r" });
    const st = await second.next();
    expect(st["view"].id).toBe(view.id);
    expect(st["view"].seq).toBe(view.seq);
  });

  it("closes a connection that floods messages", async () => {
    const a = await account();
    const c = await signedIn(a.token);
    for (let i = 0; i < 60; i++) c.send({ type: "battle_resume" });
    expect((await c.closed).code).toBe(1008);
  });

  it("a whole battle can be played over the socket", async () => {
    const a = await account();
    const c = await signedIn(a.token);
    let { view } = await battles.start(a.id, { ...CFG, kind: "npc", seed: 12 });
    for (let i = 0; i < 200 && view.status === "active"; i++) {
      const l = (view.legal as Array<{ type: string; cardId: string; targets: string[] | "auto" }>).filter((x) => x.type === "card").sort((p, q) => (DATA.cards[q.cardId]?.power ?? 0) - (DATA.cards[p.cardId]?.power ?? 0))[0];
      const command = !l ? { type: "wait", uid: view.state.current, seq: view.seq } : { type: "card", cardId: l.cardId, uid: view.state.current, seq: view.seq, ...(Array.isArray(l.targets) ? { target: l.targets[0] } : {}) };
      c.send({ type: "battle_command", battleId: view.id, command });
      const r = await c.next();
      expect(r["type"]).toBe("battle_events");
      view = r["view"];
    }
    expect(view.status).toBe("ended");
    expect(view.result!.outcome).toMatch(/victory|defeat/);
  });
});
