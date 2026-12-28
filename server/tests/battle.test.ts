import { join } from "node:path";
import pg from "pg";
import { afterAll, beforeAll, expect, it } from "vitest";
import { BattleError, BattleService } from "../packages/battle/src/index.ts";
import { applyCommand, createBattle, legalActions, type BattleConfig, type BattleState, type Command, type LegalAction } from "../packages/core/src/index.ts";
import { defaultLoadout, loadCombatData } from "../packages/data/src/index.ts";
import { describeDb, failure, newAccount, useTestDb } from "./db_helper.ts";

const DATA = loadCombatData(join(import.meta.dirname, "..", "..", "data"));
const party = (ids: string[], prefix: string, level: number) => ids.map((s, i) => ({ uid: `${prefix}${i}`, speciesId: `beast_ph_${s}`, level, cards: defaultLoadout(DATA, `beast_ph_${s}`, level) }));
const cfg = (over: Partial<BattleConfig> = {}): BattleConfig => ({
  kind: "wild", seed: 7, player: party(["01", "02"], "p", 10), enemy: party(["04"], "e", 8),
  playerFormation: { front: "p0", mid: "p1" }, enemyFormation: { front: "e0" }, capsules: 2, ...over,
});

describeDb("battle service (ENG-010a)", () => {
  const db = useTestDb();
  let pool: pg.Pool;
  let clock = Date.parse("2026-12-21T00:00:00Z");
  let svc: BattleService;
  const q = async (sql: string, p: unknown[] = []) => (await db().client.query(sql, p)).rows;
  const code = async (p: Promise<unknown>) => { try { await p; } catch (e) { return (e as BattleError).code ?? String(e); } return "no_error"; };
  /** Plays the player side with the first basic attack until the battle ends. */
  async function finish(acct: string, id: string, max = 200) {
    for (let i = 0; i < max; i++) {
      const v = await svc.resume(acct, id);
      if (v.result) return v;
      const l = legalActions(v.state, DATA).filter((x): x is Extract<LegalAction, { type: "card" }> => x.type === "card").sort((p, q) => (DATA.cards[q.cardId]?.power ?? 0) - (DATA.cards[p.cardId]?.power ?? 0))[0];
      const cmd: Command = !l ? { type: "wait", uid: v.state.current!, seq: v.seq } : Array.isArray(l.targets)
        ? { type: "card", cardId: l.cardId, uid: v.state.current!, seq: v.seq, target: l.targets[0]! } : { type: "card", cardId: l.cardId, uid: v.state.current!, seq: v.seq };
      await svc.command(acct, id, cmd);
    }
    throw new Error("battle did not finish");
  }

  beforeAll(() => {
    pool = new pg.Pool({ connectionString: db().url, max: 8 });
    pool.on("error", () => undefined);
    pool.on("connect", (c) => void c.query("SET ROLE hiraya_app"));
    svc = new BattleService({ pool, data: DATA, now: () => new Date(clock) });
  });
  afterAll(async () => { await pool.end(); });

  it("starts a battle, plays the AI until the player is up, and stores a snapshot", async () => {
    const acct = await newAccount(db().client);
    const { view, events } = await svc.start(acct, cfg());
    expect(view.status).toBe("active");
    expect(view.state.units[view.state.current!]!.side).toBe("player");
    expect(view.legal.length).toBeGreaterThan(0);
    expect(events.some((e) => e.type === "round_start")).toBe(true);
    const row = (await q("SELECT seq, status FROM battles WHERE id = $1", [view.id]))[0];
    expect(row.seq).toBe(view.seq);
    expect(row.status).toBe("active");
  });

  it("applies a command, plays the AI turn, and the stored seq advances", async () => {
    const acct = await newAccount(db().client);
    const { view } = await svc.start(acct, cfg());
    const r = await svc.command(acct, view.id, { type: "wait", uid: view.state.current!, seq: view.seq });
    expect(r.view.seq).toBeGreaterThan(view.seq);
    expect(r.events.some((e) => e.type === "wait")).toBe(true);
    expect((await svc.resume(acct, view.id)).seq).toBe(r.view.seq);
  });

  it("rejects stale seq, wrong Beast and illegal commands without writing anything", async () => {
    const acct = await newAccount(db().client);
    const { view } = await svc.start(acct, cfg());
    const before = (await q("SELECT count(*)::int AS n FROM battle_log WHERE battle_id = $1", [view.id]))[0].n;
    const uid = view.state.current!;
    expect(await code(svc.command(acct, view.id, { type: "wait", uid, seq: view.seq + 5 }))).toBe("stale_command");
    expect(await code(svc.command(acct, view.id, { type: "wait", uid: "e0", seq: view.seq }))).toBe("not_your_turn");
    expect(await code(svc.command(acct, view.id, { type: "card", uid, cardId: "card_nope", seq: view.seq }))).toBe("unknown_card");
    expect((await q("SELECT count(*)::int AS n FROM battle_log WHERE battle_id = $1", [view.id]))[0].n).toBe(before);
    expect((await svc.resume(acct, view.id)).seq).toBe(view.seq);
  });

  it("only the owner can read or command a battle", async () => {
    const a = await newAccount(db().client), b = await newAccount(db().client);
    const { view } = await svc.start(a, cfg());
    expect(await code(svc.resume(b, view.id))).toBe("not_found");
    expect(await code(svc.command(b, view.id, { type: "wait", uid: view.state.current!, seq: view.seq }))).toBe("not_found");
    expect(await svc.active(b)).toBeNull();
    expect((await svc.active(a))!.id).toBe(view.id);
  });

  it("allows one live battle per account", async () => {
    const acct = await newAccount(db().client);
    await svc.start(acct, cfg());
    expect(await code(svc.start(acct, cfg({ seed: 8 })))).toBe("battle_in_progress");
  });

  it("two identical commands at once: applied once, the duplicate gets the stored result; a different command with that seq is stale", async () => {
    const acct = await newAccount(db().client);
    const { view } = await svc.start(acct, cfg());
    const cmd: Command = { type: "wait", uid: view.state.current!, seq: view.seq };
    const [x, y] = await Promise.all([svc.command(acct, view.id, cmd), svc.command(acct, view.id, cmd)]);
    expect(x.events).toEqual(y.events);
    expect(x.view.seq).toBe(y.view.seq);
    expect((await svc.resume(acct, view.id)).seq).toBe(x.view.seq);   // applied once
    expect(await code(svc.command(acct, view.id, { type: "flee", uid: view.state.current!, seq: view.seq }))).toBe("stale_command");
  });

  it("logs every action with contiguous seq, and the log replays to the stored state", async () => {
    const acct = await newAccount(db().client);
    const { view } = await svc.start(acct, cfg({ kind: "npc", seed: 21 }), "defensive");
    const done = await finish(acct, view.id);
    expect(done.status).toBe("ended");
    const log = await q("SELECT seq, command FROM battle_log WHERE battle_id = $1 ORDER BY seq", [view.id]);
    expect(log.map((l) => l.seq)).toEqual(log.map((_, i) => i));
    let s: BattleState = createBattle(cfg({ kind: "npc", seed: 21 }), DATA).state;
    for (const l of log) {
      const r = applyCommand(s, l.command as Command, DATA);
      if (!r.ok) throw new Error(`replay rejected ${r.code}`);
      s = r.state;
    }
    expect(s).toEqual((await q("SELECT state FROM battles WHERE id = $1", [view.id]))[0].state);   // the replayed log equals the STORED state, real RNG streams included
    expect(done.state).toEqual({ ...s, rng: {} });                                                    // S-1: the view a client gets is that state with the RNG streams blanked
    expect((await q("SELECT result FROM battles WHERE id = $1", [view.id]))[0].result).toEqual(done.result);
  });

  it("an ended battle frees the account and accepts no more commands", async () => {
    const acct = await newAccount(db().client);
    const { view } = await svc.start(acct, cfg({ kind: "npc" }));
    const done = await finish(acct, view.id);
    expect(await code(svc.command(acct, view.id, { type: "wait", uid: "p0", seq: done.seq }))).toBe("battle_over");
    expect(await svc.active(acct)).toBeNull();
    await svc.start(acct, cfg({ kind: "npc", seed: 9 }));
  });

  it("a wild battle idle for 10 minutes ends as fled; an NPC battle is kept (CR-20)", async () => {
    const w = await newAccount(db().client), n = await newAccount(db().client);
    const wild = (await svc.start(w, cfg())).view, npc = (await svc.start(n, cfg({ kind: "npc" }))).view;
    clock += 9 * 60_000;
    expect(await svc.expireIdle()).not.toContain(wild.id);
    clock += 2 * 60_000;
    const ended0 = await svc.expireIdle();
    expect(ended0).toContain(wild.id);
    expect(ended0).not.toContain(npc.id);
    const ended = await svc.resume(w, wild.id);
    expect(ended.result).toEqual({ outcome: "fled", rewards: null, captured: null });
    expect(await svc.active(w)).toBeNull();
    expect((await svc.resume(n, npc.id)).status).toBe("active");
    expect((await q("SELECT actor FROM battle_log WHERE battle_id = $1 ORDER BY seq DESC LIMIT 1", [wild.id]))[0].actor).toBe("system");
  });

  it("refuses PvP and bad setups", async () => {
    const acct = await newAccount(db().client);
    expect(await code(svc.start(acct, cfg({ kind: "pvp" })))).toBe("not_supported");
    expect(await code(svc.start(acct, cfg({ enemy: [{ uid: "e0", speciesId: "beast_ph_99", level: 8, cards: [] }] })))).toBe("invalid_battle");
  });

  it("the battle log cannot be changed or deleted, even by the app role", async () => {
    const acct = await newAccount(db().client);
    const { view } = await svc.start(acct, cfg());
    await svc.command(acct, view.id, { type: "wait", uid: view.state.current!, seq: view.seq });
    expect(await failure(db().client, "UPDATE battle_log SET actor = 'ai' WHERE battle_id = $1", [view.id])).toMatch(/append-only|forbid|not allowed/i);
    expect(await failure(db().client, "DELETE FROM battle_log WHERE battle_id = $1", [view.id])).not.toBeNull();
  });
});
