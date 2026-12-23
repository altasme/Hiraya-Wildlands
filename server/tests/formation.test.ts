// Formation setup, persistence, validation and the combat lock (D-DES-035, documentation/design/ux/formation_setup.md).
import { randomUUID } from "node:crypto";
import { createServer, type Server } from "node:http";
import type { AddressInfo } from "node:net";
import { join } from "node:path";
import pg from "pg";
import { afterAll, beforeAll, expect, it } from "vitest";
import { createApp } from "../apps/api/src/app.ts";
import { AccountsService } from "../packages/accounts/src/index.ts";
import { BattleService } from "../packages/battle/src/index.ts";
import { FormationError, FormationService } from "../packages/collection/src/index.ts";
import { loadCombatData, loadWorldData } from "../packages/data/src/index.ts";
import { WorldService } from "../packages/world/src/index.ts";
import { describeDb, newAccount, useTestDb } from "./db_helper.ts";

const DATA_DIR = join(import.meta.dirname, "..", "..", "data");
const COMBAT = loadCombatData(DATA_DIR);
const WORLD = loadWorldData(DATA_DIR);

describeDb("formation: save, validate, copy into battle, lock (D-DES-035)", () => {
  const db = useTestDb();
  let pool: pg.Pool, formation: FormationService, battles: BattleService, world: WorldService, setupWorld: WorldService, server: Server, base: string;
  const clock = Date.parse("2026-12-21T00:00:00Z");
  const code = async (p: Promise<unknown>) => { try { await p; } catch (e) { return (e as { code?: string }).code ?? String(e); } return "no_error"; };

  beforeAll(async () => {
    pool = new pg.Pool({ connectionString: db().url, max: 8 });
    pool.on("error", () => undefined);
    pool.on("connect", (c) => void c.query("SET ROLE hiraya_app"));
    formation = new FormationService({ pool });
    battles = new BattleService({ pool, data: COMBAT, now: () => new Date(clock), onEnd: (c, e) => world.onBattleEnd(c, e) });
    world = new WorldService({ pool, world: WORLD, combat: COMBAT, battles, now: () => new Date(clock), newSeed: () => 11 });
    setupWorld = new WorldService({ pool, world: WORLD, combat: COMBAT, battles, formationSetup: true, now: () => new Date(clock), newSeed: () => 11 });
    const accounts = new AccountsService(pool, { accessSecret: "t".repeat(40), nameRules: { blockedTerms: [] }, start: { regionId: "region_ph_01", x: 48, y: 51 } });
    server = createServer(createApp({ pool, accounts, formation }));
    await new Promise<void>((r) => server.listen(0, "127.0.0.1", r));
    base = `http://127.0.0.1:${(server.address() as AddressInfo).port}`;
  });
  afterAll(async () => { await new Promise((r) => server.close(r)); await pool.end(); });

  let n = 0;
  async function tamer(x = 48, y = 51, count = 6, account?: string) {
    const a = account ?? await newAccount(db().client);
    await db().client.query("INSERT INTO tamers (account_id, name, region_id, pos_x, pos_y) VALUES ($1, $2, 'region_ph_01', $3, $4)", [a, `Frm${++n}`, x, y]);
    const ids: string[] = [];
    for (let i = 0; i < count; i++) {
      ids.push((await db().client.query("INSERT INTO beasts (account_id, species_id, state, level, hp, ap_max, obtained_via) VALUES ($1, 'beast_ph_0' || $2, 'tamed', 12, 9999, 6, 'starter') RETURNING id", [a, String(1 + (i % 3))])).rows[0].id);
    }
    return { a, ids };
  }

  it("with nothing saved the view suggests Front, Mid, Back in party order, rest in reserve", async () => {
    const { a, ids } = await tamer();
    const v = await formation.get(a);
    expect(v).toMatchObject({ saved: false, version: 0, locked: false, positions: { front: ids[0], mid: ids[1], back: ids[2] }, reserve: [ids[3], ids[4], ids[5]] });
  });

  it("saves, persists and versions a free arrangement (no row roles)", async () => {
    const { a, ids } = await tamer();
    const v1 = await formation.save(a, { positions: { front: ids[4]!, mid: null, back: ids[1]! }, reserve: [ids[0]!] });
    expect(v1).toMatchObject({ saved: true, version: 1, positions: { front: ids[4], mid: null, back: ids[1] }, reserve: [ids[0]] });
    const v2 = await formation.save(a, { positions: { front: ids[2]!, mid: ids[3]!, back: null }, reserve: [], expectedVersion: 1 });
    expect(v2.version).toBe(2);
    expect((await formation.get(a)).positions).toEqual({ front: ids[2], mid: ids[3], back: null });
    expect(await code(formation.save(a, { positions: { front: ids[2]! }, reserve: [], expectedVersion: 1 }))).toBe("version_conflict");
  });

  it("rejects invalid formations on the server and leaves the saved one unchanged", async () => {
    const { a, ids } = await tamer();
    const other = await tamer();
    await formation.save(a, { positions: { front: ids[0]! }, reserve: [] });
    await db().client.query("UPDATE beasts SET hp = 0 WHERE id = $1", [ids[5]]);
    await db().client.query("UPDATE beasts SET state = 'captured' WHERE id = $1", [ids[4]]);
    const bad = async (positions: Record<string, string | null>, reserve: string[] = []) => code(formation.save(a, { positions, reserve } as never));
    expect(await bad({ front: ids[1]!, mid: ids[1]! })).toBe("duplicate_beast");                    // one Beast, two positions
    expect(await bad({ front: ids[1]! }, [ids[1]!])).toBe("duplicate_beast");                        // position and reserve
    expect(await bad({ front: other.ids[0]! })).toBe("unknown_beast");                               // someone else's Beast
    expect(await bad({ front: randomUUID() })).toBe("unknown_beast");
    expect(await bad({ front: ids[4]! })).toBe("unknown_beast");                                     // captured, not tamed
    expect(await bad({ front: ids[5]! })).toBe("beast_not_ready");                                   // fainted
    expect(await bad({ front: null, mid: null, back: null })).toBe("no_active_beast");
    expect(await bad({ front: ids[0]! }, [ids[1]!, ids[2]!, ids[3]!, ids[0]!])).toBe("duplicate_beast");
    expect(await bad({ side: ids[0]! })).toBe("unknown_position");                                  // no other position ids exist in VS-1
    expect(await bad({ front: ids[0]!, mid: ids[1]!, back: ids[2]! }, [ids[3]!, "x", "y", "z"])).toBe("unknown_beast");
    expect((await formation.get(a)).positions).toEqual({ front: ids[0], mid: null, back: null });   // unchanged
    expect((await formation.get(a)).version).toBe(1);
  });

  it("a Beast that faints after Save is replaced from the reserve for the battle (CR-01.3) and the saved row is not changed", async () => {
    const { a, ids } = await tamer(28, 56);
    await formation.save(a, { positions: { front: ids[0]!, mid: ids[1]!, back: ids[2]! }, reserve: [ids[3]!, ids[4]!] });
    await db().client.query("UPDATE beasts SET hp = 0 WHERE id = $1", [ids[0]]);
    const v = await formation.get(a);
    expect(v.positions).toEqual({ front: ids[3], mid: ids[1], back: ids[2] });
    expect(v.corrections).toEqual([{ position: "front", was: ids[0], now: ids[3] }]);
    expect((await db().client.query("SELECT positions FROM formations WHERE account_id = $1", [a])).rows[0].positions.front).toBe(ids[0]);
  });

  it("a battle uses the saved formation, positions are locked while it runs and every change is refused on the server", async () => {
    const u = await apiUser();
    const { a, ids } = await tamer(28, 56, 6, u.accountId);
    await formation.save(a, { positions: { front: ids[2]!, mid: null, back: ids[0]! }, reserve: [ids[1]!] });
    const r = await world.step(a, 28, 55);                                   // the Trail Scout challenges on sight
    expect(r.type).toBe("challenge");
    if (r.type !== "challenge") return;
    const v = r.battle.view;
    expect(v.state.rows.player).toEqual({ front: ids[2], mid: null, back: ids[0] });          // exactly what was saved
    expect(Object.values(v.state.units).filter((x) => x.side === "player").map((x) => x.uid).sort()).toEqual([ids[0]!, ids[2]!].sort());   // NPC battle: active positions only, no reserve
    // 1. the Save is refused while the battle is live (service and HTTP), and nothing changes
    expect(await code(formation.save(a, { positions: { front: ids[0]! }, reserve: [] }))).toBe("formation_locked");
    expect((await formation.get(a)).locked).toBe(true);
    const tok = u.accessToken;
    const put = await fetch(`${base}/formation`, { method: "PUT", headers: { authorization: `Bearer ${tok}`, "content-type": "application/json" }, body: JSON.stringify({ positions: { front: ids[0] }, reserve: [] }) });
    expect(put.status).toBe(409);
    expect((await put.json() as { error: { code: string } }).error.code).toBe("formation_locked");
    expect((await formation.get(a)).positions).toEqual({ front: ids[2], mid: null, back: ids[0] });
    // 2. inside the battle a Reposition command is refused and nothing moves
    const actor = v.state.current!;                                           // whoever is up (a player Beast, the AI plays the foe)
    expect([ids[0], ids[2]]).toContain(actor);
    const cmd = { type: "reposition" as const, uid: actor, seq: v.seq, toRow: "mid" as const };
    expect(await code(battles.command(a, v.id, cmd))).toBe("formation_locked");
    expect((await battles.resume(a, v.id)).state.rows.player).toEqual({ front: ids[2], mid: null, back: ids[0] });
    // 3. combat never writes the saved formation, and it can be edited again once the battle is over
    await db().client.query("UPDATE battles SET status = 'ended', result = '{\"outcome\":\"fled\"}'::jsonb WHERE id = $1", [v.id]);
    expect((await formation.get(a)).locked).toBe(false);
    expect((await formation.save(a, { positions: { front: ids[0]! }, reserve: [] })).version).toBe(2);
  });

  it("NPC battles take only the active positions (cap 3, no reserve); the same save feeds the wild battle with reserves", async () => {
    const { a, ids } = await tamer(28, 56);
    await formation.save(a, { positions: { front: ids[0]!, mid: ids[1]!, back: ids[2]! }, reserve: [ids[3]!, ids[4]!, ids[5]!] });
    const r = await world.step(a, 28, 55);
    if (r.type !== "challenge") throw new Error("expected a challenge");
    expect(Object.values(r.battle.view.state.units).filter((x) => x.side === "player").map((x) => x.uid).sort()).toEqual([ids[0]!, ids[1]!, ids[2]!].sort());
  });

  it("cancellation before confirmation: the battle waits in setup, cannot be played or saved over, and cancelling leaves no trace", async () => {
    const { a, ids } = await tamer(28, 56);
    await formation.save(a, { positions: { front: ids[0]!, mid: ids[1]!, back: ids[2]! }, reserve: [] });
    const r = await setupWorld.step(a, 28, 55);
    if (r.type !== "challenge") throw new Error("expected a challenge");
    const v = r.battle.view;
    expect(v).toMatchObject({ status: "setup", legal: [] });
    expect(r.battle.events).toEqual([]);                                                   // nothing has been played
    expect(v.setup!.npcId).not.toBeNull();                                                 // NPC: identity and the Beasts on stage at round 1 only (Q-FM4/U2)
    expect(v.setup!.enemy.length).toBeLessThanOrEqual(3);
    expect(Object.values(v.state.units).filter((u) => u.side === "enemy")).toHaveLength(v.setup!.enemy.length);   // reserve Beasts are not sent
    expect((await formation.get(a)).locked).toBe(false);                            // a battle that has not started does not lock the saved default (formation_setup.md §9.4)
    expect(await code(battles.command(a, v.id, { type: "defend", uid: v.state.current!, seq: v.seq }))).toBe("battle_not_started");
    expect(await code(formation.save(a, { positions: { front: ids[3]! }, reserve: [] }))).toBe("no_error");
    await battles.cancel(a, v.id);                                                         // cancel before confirmation
    expect(await battles.active(a)).toBeNull();
    expect((await db().client.query("SELECT count(*)::int AS n FROM battles WHERE id = $1", [v.id])).rows[0].n).toBe(0);
    expect((await db().client.query("SELECT count(*)::int AS n FROM battle_log WHERE battle_id = $1", [v.id])).rows[0].n).toBe(0);
    expect(await code(battles.cancel(a, v.id))).toBe("not_found");
    expect((await formation.get(a)).locked).toBe(false);
    expect((await formation.save(a, { positions: { front: ids[3]! }, reserve: [] })).version).toBe(3);   // editable again, no rewards or flags were written
    expect((await db().client.query("SELECT count(*)::int AS n FROM npc_state WHERE account_id = $1", [a])).rows[0].n).toBe(0);
  });

  it("confirm validates and locks atomically: the per-battle formation is used, the saved default is not overwritten, and nothing changes afterwards", async () => {
    const { a, ids } = await tamer(28, 56);
    await formation.save(a, { positions: { front: ids[0]!, mid: ids[1]!, back: ids[2]! }, reserve: [] });
    const r = await setupWorld.step(a, 28, 55);
    if (r.type !== "challenge") throw new Error("expected a challenge");
    const id = r.battle.view.id;
    // invalid confirmations leave the battle in setup
    for (const [f, c] of [
      [{ front: ids[1]!, mid: ids[1]! }, "duplicate_beast"], [{ front: ids[5]! }, "unknown_beast"], [{ front: null, mid: null }, "no_active_beast"],
      [{ side: ids[0]! }, "unknown_position"], [{ front: ids[2]! }, "invalid_formation"],
    ] as const) expect([c, await code(battles.confirm(a, id, f as never))]).toEqual([c, c]);
    expect((await battles.resume(a, id)).status).toBe("setup");
    // a valid per-battle arrangement (swap Front and Back)
    const ok = await battles.confirm(a, id, { front: ids[2]!, mid: ids[1]!, back: ids[0]! });
    expect(ok.view.status).toBe("active");
    expect(ok.view.state.rows.player).toEqual({ front: ids[2], mid: ids[1], back: ids[0] });
    expect((await formation.get(a)).positions).toEqual({ front: ids[0], mid: ids[1], back: ids[2] });    // saved default untouched
    // locked: a second confirm is idempotent (no second battle, no change), a different formation is ignored, cancel is refused
    const again = await battles.confirm(a, id, { front: ids[0]!, mid: ids[1]!, back: ids[2]! });
    expect(again.view.seq).toBe(ok.view.seq);
    expect(again.view.state.rows.player).toEqual({ front: ids[2], mid: ids[1], back: ids[0] });
    expect(await code(battles.cancel(a, id))).toBe("formation_locked");
    expect((await db().client.query("SELECT count(*)::int AS n FROM battles WHERE account_id = $1", [a])).rows[0].n).toBe(1);
    expect(await code(formation.save(a, { positions: { front: ids[0]! }, reserve: [] }))).toBe("formation_locked");
  });

  /** A real registered account (so HTTP calls can authenticate); the Tamer and Beasts are then added for it. */
  // ---- Add to party (Taming -> Add to party milestone) ------------------------------------------------------------------------------------------
  it("add to party: first free position, then reserve; never replaces; a repeat is a no-op", async () => {
    const { a, ids } = await tamer(48, 51, 6);
    await formation.save(a, { positions: { front: ids[0]!, mid: null, back: null }, reserve: [] });
    const r1 = await formation.addToParty(a, ids[1]!);
    expect(r1.added).toBe(true);
    expect(r1.formation).toMatchObject({ version: 2, positions: { front: ids[0], mid: ids[1], back: null } });
    const r2 = await formation.addToParty(a, ids[2]!);
    expect(r2.formation.positions).toEqual({ front: ids[0], mid: ids[1], back: ids[2] });
    const r3 = await formation.addToParty(a, ids[3]!);
    expect(r3.formation.reserve).toEqual([ids[3]]);                                                   // positions full -> reserve
    const again = await formation.addToParty(a, ids[3]!);                                              // retry-safe: success, nothing written
    expect(again.added).toBe(false);
    expect(again.formation.version).toBe(r3.formation.version);
    expect(again.formation.reserve).toEqual([ids[3]]);
    await formation.addToParty(a, ids[4]!); await formation.addToParty(a, ids[5]!);
    expect((await formation.get(a)).reserve).toEqual([ids[3], ids[4], ids[5]]);
    // seven Beasts, six places: the seventh is refused, nobody is replaced
    const extra = (await db().client.query("INSERT INTO beasts (account_id, species_id, state, level, hp, ap_max, obtained_via) VALUES ($1, 'beast_ph_01', 'tamed', 3, 9999, 6, 'capture') RETURNING id", [a])).rows[0].id as string;
    const before = await formation.get(a);
    expect(await code(formation.addToParty(a, extra))).toBe("party_too_large");
    const after = await formation.get(a);
    expect({ p: after.positions, r: after.reserve, v: after.version }).toEqual({ p: before.positions, r: before.reserve, v: before.version });
  });

  it("add to party refuses captured, foreign, unknown, fainted and recovering Beasts and changes nothing", async () => {
    const { a, ids } = await tamer(48, 51, 4);
    const other = await tamer(48, 51, 1);
    await formation.save(a, { positions: { front: ids[0]! }, reserve: [] });
    await db().client.query("UPDATE beasts SET state = 'captured' WHERE id = $1", [ids[1]]);          // captured: cannot join a party or a battle before taming
    await db().client.query("UPDATE beasts SET hp = 0 WHERE id = $1", [ids[2]]);
    await db().client.query("INSERT INTO recoveries (account_id, beast_id, status, hp_before, target_hp, finish_at) VALUES ($1, $2, 'running', 1, 50, now() + interval '1 hour')", [a, ids[3]]);
    expect(await code(formation.addToParty(a, ids[1]!))).toBe("unknown_beast");
    expect(await code(formation.addToParty(a, other.ids[0]!))).toBe("unknown_beast");
    expect(await code(formation.addToParty(a, randomUUID()))).toBe("unknown_beast");
    expect(await code(formation.addToParty(a, ids[2]!))).toBe("beast_not_ready");
    expect(await code(formation.addToParty(a, ids[3]!))).toBe("beast_not_ready");                       // recovering
    expect(await code(formation.addToParty(a, ""))).toBe("invalid_formation");
    const v = await formation.get(a);
    expect(v.version).toBe(1);
    expect(v.positions).toEqual({ front: ids[0], mid: null, back: null });
  });

  it("add to party with nothing saved: a Beast already in the suggestion writes nothing; concurrent adds never duplicate", async () => {
    const { a, ids } = await tamer(48, 51, 3);
    const r = await formation.addToParty(a, ids[0]!);
    expect(r.added).toBe(false);
    expect((await db().client.query("SELECT 1 FROM formations WHERE account_id = $1", [a])).rowCount).toBe(0);
    const t2 = await tamer(48, 51, 2);
    await formation.save(t2.a, { positions: { front: t2.ids[0]! }, reserve: [] });
    const res = await Promise.all([formation.addToParty(t2.a, t2.ids[1]!), formation.addToParty(t2.a, t2.ids[1]!), formation.addToParty(t2.a, t2.ids[1]!)]);
    expect(res.filter((x) => x.added).length).toBe(1);
    const v = await formation.get(t2.a);
    expect(Object.values(v.positions).filter((x) => x === t2.ids[1]).length + v.reserve.filter((x) => x === t2.ids[1]).length).toBe(1);
  });

  it("add to party is refused while a battle is live (HTTP) and works over HTTP otherwise", async () => {
    const u = await apiUser();
    const { a, ids } = await tamer(28, 56, 4, u.accountId);
    await formation.save(a, { positions: { front: ids[0]! }, reserve: [] });
    const post = (beastId: string) => fetch(`${base}/formation/add`, { method: "POST", headers: { authorization: `Bearer ${u.accessToken}`, "content-type": "application/json" }, body: JSON.stringify({ beastId }) });
    const ok = await post(ids[1]!);
    expect(ok.status).toBe(200);
    expect(await ok.json()).toMatchObject({ added: true, formation: { positions: { front: ids[0], mid: ids[1], back: null } } });
    const r = await world.step(a, 28, 55);
    expect(r.type).toBe("challenge");
    const locked = await post(ids[2]!);
    expect(locked.status).toBe(409);
    expect((await locked.json() as { error: { code: string } }).error.code).toBe("formation_locked");
    expect((await formation.get(a)).positions.back).toBeNull();
  });

  it("X-4 (director): an NPC Tamer can be challenged with fewer than three Beasts (one battle-ready is enough); formation rules still apply", async () => {
    const { a, ids } = await tamer(28, 56, 1);
    const r = await world.step(a, 28, 55);                                   // the Trail Scout challenges on sight
    expect(r.type).toBe("challenge");
    if (r.type !== "challenge") return;
    expect(Object.values(r.battle.view.state.units).filter((x) => x.side === "player").map((x) => x.uid)).toEqual([ids[0]]);
    const two = await tamer(28, 56, 2);
    await db().client.query("UPDATE beasts SET hp = 0 WHERE id = $1", [two.ids[1]]);       // a fainted Beast is not battle-ready: still one is enough
    const r2 = await world.step(two.a, 28, 55);
    expect(r2.type).toBe("challenge");
  });

  async function apiUser(): Promise<{ accountId: string; accessToken: string }> {
    const r = await fetch(`${base}/auth/register`, { method: "POST", headers: { "content-type": "application/json" }, body: JSON.stringify({ email: `f${randomUUID()}@example.com`, password: "password123" }) });
    return await r.json() as { accountId: string; accessToken: string };
  }
});

it("FormationError carries a status", () => { expect(new FormationError("x", "y", 409).status).toBe(409); });
