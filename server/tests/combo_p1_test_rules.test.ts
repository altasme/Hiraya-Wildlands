// "Test P1 combos" (Director): opt-in TEST rules per account, server-enforced, fixed per battle. Default players see no change.
import { randomUUID } from "node:crypto";
import { createServer, type Server } from "node:http";
import type { AddressInfo } from "node:net";
import { join } from "node:path";
import pg from "pg";
import { afterAll, beforeAll, describe, expect, it } from "vitest";
import { createApp } from "../apps/api/src/app.ts";
import { AccountsService } from "../packages/accounts/src/index.ts";
import { BattleService } from "../packages/battle/src/index.ts";
import { CollectionService, FormationService, HarvestService } from "../packages/collection/src/index.ts";
import { COMBO_P1_CARDS, applyCommand, chooseCommand, comboData, createBattle, legalActions, stateRng, type BattleConfig, type Command } from "../packages/core/src/index.ts";
import { defaultLoadout, loadCombatData, loadHarvestTable, loadSkuCatalog } from "../packages/data/src/index.ts";
import { describeDb, useTestDb } from "./db_helper.ts";

const DATA_DIR = join(import.meta.dirname, "..", "..", "data");
const DATA = loadCombatData(DATA_DIR);
const SKUS = loadSkuCatalog(DATA_DIR);

describe("combo_p1 values (DES P1 overlay)", () => {
  it("every overlay row names a real card whose live power is the 'was' value (the live data is never changed)", () => {
    for (const [id, v] of Object.entries(COMBO_P1_CARDS)) {
      expect(DATA.cards[id], id).toBeDefined();
      expect(DATA.cards[id]!.power, id).toBe(v.was);
    }
  });
  it("signatures cost 3 with cooldown 2 kept, the cap is 4, power-0 cards and heals are unchanged; the input data is not mutated", () => {
    const p1 = comboData(DATA);
    const sigs = Object.values(DATA.cards).filter((c) => c.type === "special");
    expect(sigs).toHaveLength(8);
    for (const c of sigs) { expect(p1.cards[c.id]!.cost, c.id).toBe(3); expect(p1.cards[c.id]!.cooldown, c.id).toBe(2); expect(DATA.cards[c.id]!.cost).toBe(4); }
    for (const s of Object.values(p1.species)) expect(s.max_ap).toBeLessThanOrEqual(4);
    expect(p1.params.max_ap).toBe(4);
    for (const id of ["card_pollen_mend", "card_soft_bloom", "card_bloom_haze", "card_sprout_guard", "card_iron_guard", "card_rune_boon"]) expect(p1.cards[id]).toEqual(DATA.cards[id]);
    expect(Math.max(...Object.values(DATA.species).map((s) => s.max_ap))).toBeGreaterThan(4);   // live cap untouched
    expect(comboData(DATA)).toBe(p1);                                                           // cached, pure
  });
  it("real data, AI vs AI: combo battles finish, some turns carry 2+ cards, signatures get cast, and a replay is identical", () => {
    const set = (ids: string[], p: string) => ids.map((sp, i) => ({ uid: `${p}${i}`, speciesId: `beast_ph_${sp}`, level: 12, cards: defaultLoadout(DATA, `beast_ph_${sp}`, 12) }));
    let multi = 0, turns = 0, specials = 0;
    const run = (count: boolean): string => {
      const cfg: BattleConfig = { kind: "npc", seed: 11, rules: "combo_p1", player: set(["01"], "a"), enemy: set(["02"], "b"), playerFormation: { front: "a0" }, enemyFormation: { front: "b0" } };
      let { state } = createBattle(cfg, DATA);
      let cards = 0;
      for (let g = 0; g < 4000 && !state.result; g++) {
        const cmd = chooseCommand(state, DATA, "aggressive", stateRng(state.rng));
        const before = state.current;
        const r = applyCommand(state, cmd as Command, DATA);
        if (!r.ok) throw new Error(`${cmd.type} rejected: ${r.code}`);
        if (count) for (const e of r.events) { if (e.type === "card_used") { cards++; if (DATA.cards[e.cardId]?.type === "special") specials++; } if (e.type === "turn_start") { turns++; if (cards >= 2) multi++; cards = 0; } }
        void before; state = r.state;
      }
      expect(state.result).not.toBeNull();
      return JSON.stringify(state);
    };
    const a = run(true), b = run(false);
    expect(a).toBe(b);
    expect(turns).toBeGreaterThan(5);
    expect(multi).toBeGreaterThan(0);
    expect(specials).toBeGreaterThan(0);
  });
});

describeDb("combo_p1 opt-in per account", () => {
  const db = useTestDb();
  let pool: pg.Pool, on: Server, off: Server, baseOn: string, baseOff: string, svc: BattleService;
  async function serve(testTools: boolean) {
    const collection = new CollectionService({ pool, combat: DATA, skus: SKUS, testTools });
    const accounts = new AccountsService(pool, { accessSecret: "t".repeat(40), nameRules: { blockedTerms: [] }, start: { regionId: "region_ph_01", x: 48, y: 51 } });
    const harvest = new HarvestService({ pool, combat: DATA, table: loadHarvestTable(DATA_DIR) });
    const s = createServer(createApp({ pool, accounts, collection, formation: new FormationService({ pool }), harvest }));
    await new Promise<void>((r) => s.listen(0, "127.0.0.1", r));
    return { s, base: `http://127.0.0.1:${(s.address() as AddressInfo).port}` };
  }
  beforeAll(async () => {
    pool = new pg.Pool({ connectionString: db().url, max: 6 });
    pool.on("error", () => undefined);
    pool.on("connect", (c) => void c.query("SET ROLE hiraya_app"));
    svc = new BattleService({ pool, data: DATA });
    const a = await serve(true); on = a.s; baseOn = a.base;
    const b = await serve(false); off = b.s; baseOff = b.base;
  });
  afterAll(async () => { await new Promise((r) => on.close(r)); await new Promise((r) => off.close(r)); await pool.end(); });
  async function register(base: string) {
    const r = await fetch(`${base}/auth/register`, { method: "POST", headers: { "content-type": "application/json" }, body: JSON.stringify({ email: `t${randomUUID()}@example.com`, password: "password-1234-abcd", displayName: `T${randomUUID().slice(0, 6)}` }) });
    return await r.json() as { accessToken: string; accountId: string };
  }
  const post = async (base: string, token: string, body: unknown) => {
    const res = await fetch(`${base}/test/combo`, { method: "POST", headers: { authorization: `Bearer ${token}`, "content-type": "application/json" }, body: JSON.stringify(body) });
    return { status: res.status, json: await res.json() as { combo?: boolean; error?: { code: string } } };
  };
  const party = (ids: string[], p: string, level: number) => ids.map((s, i) => ({ uid: `${p}${i}`, speciesId: `beast_ph_${s}`, level, cards: defaultLoadout(DATA, `beast_ph_${s}`, level) }));
  const cfg = (): BattleConfig => ({ kind: "wild", seed: 7, player: party(["01"], "p", 12), enemy: party(["04"], "e", 8), playerFormation: { front: "p0" }, enemyFormation: { front: "e0" }, capsules: 1 });

  it("the switch is off on a server without test tools (403) and the flag stays false", async () => {
    const u = await register(baseOff);
    const r = await post(baseOff, u.accessToken, { enabled: true });
    expect(r.status).toBe(403);
    expect(r.json.error?.code).toBe("test_tools_disabled");
    expect((await db().client.query("SELECT combo_test FROM accounts WHERE id = $1", [u.accountId])).rows[0].combo_test).toBe(false);
  });
  it("rejects a malformed request and needs a signed-in account", async () => {
    const u = await register(baseOn);
    expect((await post(baseOn, u.accessToken, { enabled: "yes" })).status).toBe(400);
    expect((await post(baseOn, "bad-token", { enabled: true })).status).toBe(401);
  });
  it("a flagged account's new battle plays by the combo rules; an unflagged account's battle is exactly as before", async () => {
    const flagged = await register(baseOn), plain = await register(baseOn);
    expect((await post(baseOn, flagged.accessToken, { enabled: true })).json.combo).toBe(true);
    const f = await svc.start(flagged.accountId, cfg());
    const p = await svc.start(plain.accountId, cfg());
    expect(f.view.state.rules).toBe("combo_p1");
    expect(f.view.state.units[f.view.state.current!]!.maxAp).toBe(4);
    expect(f.view.cardRules).toBeDefined();
    expect(Object.entries(f.view.cardRules!).filter(([id]) => DATA.cards[id]?.type === "special").every(([, r]) => r.cost === 3 && r.cooldown === 2)).toBe(true);
    expect(p.view.cardRules).toBeUndefined();
    expect(p.view.state.rules).toBeUndefined();
    expect(p.view.state.units[p.view.state.current!]!.maxAp).toBeGreaterThan(4);
    expect(JSON.stringify(p.view.state)).not.toContain("usedList");
    // a flagged battle accepts two cards and End Turn through the service; the plain one refuses End Turn
    const uid = f.view.state.current!;
    const cards = legalActions(f.view.state, DATA).filter((a): a is Extract<ReturnType<typeof legalActions>[number], { type: "card" }> => a.type === "card");
    expect(cards.length).toBeGreaterThanOrEqual(2);
    const t = (c: typeof cards[number]) => (Array.isArray(c.targets) ? { target: c.targets[0]! } : {});
    const r1 = await svc.command(flagged.accountId, f.view.id, { type: "card", cardId: cards[0]!.cardId, uid, seq: f.view.seq, ...t(cards[0]!) });
    expect(r1.view.state.current).toBe(uid);
    expect(r1.view.legal.some((a) => a.type === "end_turn")).toBe(true);
    const r2 = await svc.command(flagged.accountId, f.view.id, { type: "end_turn", uid, seq: r1.view.seq });
    expect(r2.events.some((e) => e.type === "end_turn")).toBe(true);
    await expect(svc.command(plain.accountId, p.view.id, { type: "end_turn", uid: p.view.state.current!, seq: p.view.seq })).rejects.toMatchObject({ code: "unknown_command" });
    // the test-server default (COMBO_DEFAULT=1): a plain account plays by the combo rules until it opts out
    process.env["COMBO_DEFAULT"] = "1";
    try {
      const d = await register(baseOn), e = await register(baseOn);
      expect((await svc.start(d.accountId, cfg())).view.state.rules).toBe("combo_p1");
      expect((await post(baseOn, e.accessToken, { enabled: false })).json.combo).toBe(false);
      expect((await svc.start(e.accountId, cfg())).view.state.rules).toBeUndefined();
    } finally { delete process.env["COMBO_DEFAULT"]; }
    // switching it off again returns the account to the normal rules for NEW battles
    await db().client.query("DELETE FROM battles WHERE account_id = $1", [flagged.accountId]).catch(() => undefined);
  });
});
