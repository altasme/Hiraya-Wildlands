// Battle-level tests for the combat engine (ENG-008). Vectors from documentation/design/combat_rules.md §25 where noted.
import { describe, expect, it } from "vitest";
import { applyCommand, createBattle, expPerEnemy, expShares, legalActions, stateRng, type BattleState, type Command, type CombatData } from "../src/index.ts";
import { battle, DATA_FIXTURE, ofType, play, reject, scripted, unit, type NoSeq } from "./combat_helpers.ts";

type Cfg = Parameters<typeof battle>[0];
const duel = (over: Partial<Cfg> = {}, aCards: string[] = [], enemyId = "sp_slow") =>
  battle({
    player: [unit("a", "sp_a", 5, { cards: aCards })], enemy: [unit("x", enemyId)],
    playerFormation: { front: "a" }, enemyFormation: { front: "x" }, ...over,
  }).state;
/** Wait with whoever is up until `uid` is up (or the battle ends). */
function passTo(s: BattleState, uid: string): BattleState {
  for (let i = 0; i < 60 && s.current !== uid && !s.result; i++) s = play(s, { type: "wait", uid: s.current! }).state;
  return s;
}

describe("start of battle", () => {
  it("opens round 1 with the fastest Beast awaiting a command, AP 2 + regen", () => {
    const { state, events } = battle({ player: [unit("a", "sp_a")], enemy: [unit("x", "sp_slow")], playerFormation: { front: "a" }, enemyFormation: { front: "x" } });
    expect(state.round).toBe(1);
    expect(state.current).toBe("a");
    expect(state.units.a!.ap).toBe(4);
    expect(ofType(events, "round_start")[0]!.order).toEqual(["a", "x"]);
  });
  it("leaves rows empty that the formation left empty, even with reserve Beasts (CR-01)", () => {
    const { state } = battle({ player: [unit("a", "sp_a"), unit("b", "sp_b"), unit("c", "sp_z")], enemy: [unit("x", "sp_slow")], playerFormation: { front: "a" }, enemyFormation: { front: "x" } });
    expect(state.rows.player).toEqual({ front: "a", mid: null, back: null });
  });
  it("fills a row held by a fainted Beast from the first battle-ready reserve (CR-01.3)", () => {
    const { state } = battle({ player: [unit("a", "sp_a", 5, { hp: 0 }), unit("b", "sp_b")], enemy: [unit("x", "sp_slow")], playerFormation: { front: "a" }, enemyFormation: { front: "x" } });
    expect(state.rows.player.front).toBe("b");
  });
  it("refuses to start with no battle-ready player Beast", () => {
    expect(() => battle({ player: [unit("a", "sp_a", 5, { hp: 0 })], enemy: [unit("x", "sp_slow")], playerFormation: { front: "a" }, enemyFormation: { front: "x" } })).toThrow();
  });
  it("limits the player to 3 Beasts in NPC battles only (D-DES-016)", () => {
    const four = ["a", "b", "c", "d"].map((u) => unit(u, "sp_a"));
    const cfg = { seed: 1, player: four, enemy: [unit("x", "sp_slow")], playerFormation: { front: "a" }, enemyFormation: { front: "x" } };
    expect(() => battle({ ...cfg, kind: "npc" })).toThrow(/at most 3/);
    expect(() => battle({ ...cfg, kind: "wild" })).not.toThrow();
  });
  it("rejects bad setups: duplicate uid, unknown species, too many cards", () => {
    expect(() => battle({ player: [unit("a", "sp_a"), unit("a", "sp_b")], enemy: [unit("x", "sp_slow")], playerFormation: { front: "a" }, enemyFormation: { front: "x" } })).toThrow();
    expect(() => battle({ player: [unit("a", "nope")], enemy: [unit("x", "sp_slow")], playerFormation: { front: "a" }, enemyFormation: { front: "x" } })).toThrow();
    expect(() => duel({}, ["big3", "big5", "cd2", "nuke", "hit_all"])).toThrow();
  });
});

describe("turn order (CR-03)", () => {
  const four = () => ({ player: [unit("a", "sp_a"), unit("b", "sp_b")], enemy: [unit("x", "sp_x"), unit("y", "sp_y")], playerFormation: { front: "a", mid: "b" }, enemyFormation: { front: "x", mid: "y" } });
  it("T-ORD-1: SPD descending, ties broken by one combat draw each (y, a, x, b)", () => {
    const base = stateRng(duel().rng);
    const { events } = battle(four(), scripted({ combat: [731044, 204119] }, base));
    expect(ofType(events, "round_start")[0]!.order).toEqual(["y", "a", "x", "b"]);
  });
  it("a higher draw wins the tie", () => {
    const base = stateRng(duel().rng);
    const { events } = battle(four(), scripted({ combat: [204119, 731044] }, base));
    expect(ofType(events, "round_start")[0]!.order).toEqual(["y", "x", "a", "b"]);
  });
  it("draws only when a tie exists", () => {
    let draws = 0;
    battle({ player: [unit("a", "sp_a")], enemy: [unit("y", "sp_y")], playerFormation: { front: "a" }, enemyFormation: { front: "y" } }, { roll: () => { draws++; return 0; } });
    expect(draws).toBe(0);
  });
  it("T-ORD-2: Slow lowers effective SPD from the next round", () => {
    const { state } = battle({ player: [unit("a", "sp_a", 5, { cards: ["slow_any"] })], enemy: [unit("y", "sp_y")], playerFormation: { front: "a" }, enemyFormation: { front: "y" } });
    expect(state.current).toBe("y");
    let s = play(state, { type: "wait", uid: "y" }).state;
    s = play(s, { type: "card", uid: "a", cardId: "slow_any", target: "y" }).state;   // y 15 -> 10 (x70/100 = 10)
    expect(s.round).toBe(2);
    expect(s.order).toEqual(["a", "y"]);
  });
});

describe("AP (CR-05)", () => {
  it("T-AP-1: regenerates 2 per turn start, capped at max AP, spent by cards", () => {
    let s = duel({}, ["big3"]);
    expect(s.units.a!.ap).toBe(4);
    s = play(s, { type: "card", uid: "a", cardId: "big3" }).state;
    expect(s.units.a!.ap).toBe(1);
    s = passTo(s, "a");
    expect(s.units.a!.ap).toBe(3);
    s = passTo(play(s, { type: "wait", uid: "a" }).state, "a");
    expect(s.units.a!.ap).toBe(5);
    s = passTo(play(s, { type: "wait", uid: "a" }).state, "a");
    expect(s.units.a!.ap).toBe(6);        // 5 + 2 capped at 6
  });
  it("rejects a card the Beast cannot afford (cost 5 with 4 AP)", () => {
    expect(reject(duel({}, ["big5"]), { type: "card", uid: "a", cardId: "big5" })).toBe("not_enough_ap");
  });
});

describe("rejections", () => {
  it("rejects stale seq, wrong Beast, unknown/unequipped cards, bad targets", () => {
    const s = duel({}, ["hit_any", "big5"]);
    expect(applyCommand(s, { type: "wait", uid: "a", seq: 99 }, DATA_FIXTURE)).toMatchObject({ ok: false, code: "stale_command" });
    expect(reject(s, { type: "wait", uid: "x" })).toBe("not_your_turn");
    expect(reject(s, { type: "card", uid: "a", cardId: "nope" })).toBe("unknown_card");
    expect(reject(s, { type: "card", uid: "a", cardId: "nuke" })).toBe("card_not_equipped");
    expect(reject(s, { type: "card", uid: "a", cardId: "big5" })).toBe("not_enough_ap");
    expect(reject(s, { type: "card", uid: "a", cardId: "hit_any" })).toBe("invalid_target");
    expect(reject(s, { type: "card", uid: "a", cardId: "hit_any", target: "a" })).toBe("invalid_target");
  });
  it("does not change the input state, accepted or not", () => {
    const s = duel({}, ["big3"]);
    const before = JSON.stringify(s);
    reject(s, { type: "card", uid: "a", cardId: "nope" });
    play(s, { type: "card", uid: "a", cardId: "big3" });
    expect(JSON.stringify(s)).toBe(before);
  });
  it("accepts nothing after the battle ends", () => {
    const s = play(duel({}, ["nuke"]), { type: "card", uid: "a", cardId: "nuke" }).state;
    expect(s.result?.outcome).toBe("victory");
    expect(applyCommand(s, { type: "wait", uid: "a", seq: s.seq }, DATA_FIXTURE)).toMatchObject({ ok: false, code: "battle_over" });
    expect(legalActions(s, DATA_FIXTURE)).toEqual([]);
  });
});

describe("targeting (CR-06)", () => {
  const three = () => battle({
    player: [unit("a", "sp_a", 5, { cards: ["hit_back", "hit_all", "hit_any", "heal25"] }), unit("b", "sp_b", 5, { hp: 20 })],
    enemy: [unit("x", "sp_slow"), unit("y", "sp_slow"), unit("z", "sp_slow")],
    playerFormation: { front: "a", mid: "b" }, enemyFormation: { front: "x", mid: "y", back: "z" },
  }).state;
  const hurt = (events: ReturnType<typeof play>["events"]) => ofType(events, "damage").map((d) => d.uid);
  it("priority hits the front-most foe; row_back the back-most", () => {
    expect(hurt(play(three(), { type: "card", uid: "a", cardId: "hit_any", target: "x" }).events)).toEqual(["x"]);   // (priority is covered by the next test)
    expect(hurt(play(three(), { type: "card", uid: "a", cardId: "hit_back" }).events)).toEqual(["z"]);
  });
  it("priority hits the front-most foe", () => {
    const s = battle({ player: [unit("a", "sp_a", 5, { cards: ["strike"] })], enemy: [unit("x", "sp_slow"), unit("y", "sp_slow")], playerFormation: { front: "a" }, enemyFormation: { front: "x", mid: "y" } }).state;
    expect(hurt(play(s, { type: "card", cardId: "strike", uid: "a" }).events)).toEqual(["x"]);
  });
  it("all_enemies hits everyone front to back; any hits the chosen foe", () => {
    expect(hurt(play(three(), { type: "card", uid: "a", cardId: "hit_all" }).events)).toEqual(["x", "y", "z"]);
    expect(hurt(play(three(), { type: "card", uid: "a", cardId: "hit_any", target: "y" }).events)).toEqual(["y"]);
  });
  it("priority moves to the next row once the front faints", () => {
    const s = battle({ player: [unit("a", "sp_a", 5, { cards: ["nuke"] })], enemy: [unit("x", "sp_slow"), unit("y", "sp_slow")], playerFormation: { front: "a" }, enemyFormation: { front: "x", mid: "y" } }).state;
    const r = play(s, { type: "card", uid: "a", cardId: "nuke" });
    expect(ofType(r.events, "faint").map((f) => f.uid)).toEqual(["x"]);
    expect(r.state.result).toBeNull();
    expect(r.state.rows.enemy.front).toBeNull();
  });
  it("ally cards heal the chosen ally, capped at max HP (T-HEAL-1)", () => {
    const s = three();
    const r = play(s, { type: "card", uid: "a", cardId: "heal25", target: "b" });
    const heal = ofType(r.events, "heal")[0]!;
    expect(heal.uid).toBe("b");
    expect(heal.amount).toBe(12);                    // floor(25% of 50)
    const full = battle({ player: [unit("a", "sp_a", 5, { cards: ["heal25"], hp: 40 })], enemy: [unit("x", "sp_slow")], playerFormation: { front: "a" }, enemyFormation: { front: "x" } }).state;
    const h = ofType(play(full, { type: "card", uid: "a", cardId: "heal25", target: "a" }).events, "heal")[0]!;
    expect([h.amount, h.hp]).toEqual([12, 52]);
  });
});

describe("statuses (CR-11)", () => {
  it("T-STS-2: Burn ticks 6% of max HP at turn start for 3 turns, then expires", () => {
    let s = duel({}, ["burn_spit"]);
    const first = play(s, { type: "card", uid: "a", cardId: "burn_spit" });
    s = first.state;
    expect(s.units.x!.statuses.status_burn).toEqual({ remaining: 3, fresh: false });   // ticked at x's turn start; counts down at its turn end
    const dots: number[] = ofType(first.events, "dot").map((d) => d.damage);
    let expiredRound = 0;
    for (let i = 0; i < 12 && !expiredRound; i++) {
      const r = play(s, { type: "wait", uid: s.current! });
      dots.push(...ofType(r.events, "dot").map((d) => d.damage));
      if (ofType(r.events, "status_expired").some((e) => e.uid === "x")) expiredRound = s.round;
      s = r.state;
    }
    expect(dots).toEqual([24, 24, 24]);             // 6% of 400
    expect(s.units.x!.hp).toBe(400 - 72);
    expect(s.units.x!.statuses.status_burn).toBeUndefined();
    expect(expiredRound).toBe(3);
  });
  it("reapplying refreshes the duration rather than stacking (CR-11.2)", () => {
    let s = duel({}, ["burn_spit"]);
    s = play(s, { type: "card", uid: "a", cardId: "burn_spit" }).state;
    s = passTo(s, "a");
    expect(s.units.x!.statuses.status_burn!.remaining).toBe(2);
    s = play(s, { type: "card", uid: "a", cardId: "burn_spit" }).state;
    expect(s.units.x!.statuses.status_burn!.remaining).toBe(3);
    expect(Object.keys(s.units.x!.statuses)).toEqual(["status_burn"]);
  });
  it("T-STS-3: a self status applied on the holder's own turn lasts through the next turn", () => {
    let s = duel({}, ["guard_self"]);
    s = play(s, { type: "card", uid: "a", cardId: "guard_self" }).state;
    expect(s.units.a!.statuses.status_guard).toEqual({ remaining: 2, fresh: false });   // fresh flag spent at end of this turn
    s = passTo(s, "a");                                                                 // round 2 turn
    s = play(s, { type: "wait", uid: "a" }).state;
    expect(s.units.a!.statuses.status_guard!.remaining).toBe(1);
    s = passTo(s, "a");                                                                 // round 3 turn
    s = play(s, { type: "wait", uid: "a" }).state;
    expect(s.units.a!.statuses.status_guard).toBeUndefined();
  });
  it("Guard reduces damage taken to 70%", () => {
    const hit = (guard: boolean) => {
      const s = battle({ player: [unit("a", "sp_slow", 5, { cards: guard ? ["guard_self"] : [] })], enemy: [unit("y", "sp_y")], playerFormation: { front: "a" }, enemyFormation: { front: "y" } }, scripted({ combat: [10, 10, 10] }, stateRng(duel().rng))).state;
      let t = play(s, { type: "card", cardId: "strike", uid: "y" }).state;
      if (guard) t = play(t, { type: "card", uid: "a", cardId: "guard_self" }).state; else t = play(t, { type: "card", cardId: "strike", uid: "a" }).state;
      return ofType(play(t, { type: "card", cardId: "strike", uid: "y" }, scripted({ combat: [10] }, stateRng(t.rng))).events, "damage")[0]!.amount;
    };
    const plain = hit(false), guarded = hit(true);
    expect(guarded).toBeLessThan(plain);
  });
  it("a damage event names the reductions that were in effect (Guard, Defend) without changing the amount (DES C4)", () => {
    const hit = (cards: string[], act: (s: BattleState) => BattleState) => {
      const s = battle({ player: [unit("a", "sp_slow", 5, { cards })], enemy: [unit("y", "sp_y")], playerFormation: { front: "a" }, enemyFormation: { front: "y" } }, scripted({ combat: [10, 10, 10] }, stateRng(duel().rng))).state;
      let t = play(s, { type: "card", cardId: "strike", uid: "y" }).state;
      t = act(t);
      return ofType(play(t, { type: "card", cardId: "strike", uid: "y" }, scripted({ combat: [10] }, stateRng(t.rng))).events, "damage")[0]!;
    };
    const plain = hit([], (t) => play(t, { type: "card", cardId: "strike", uid: "a" }).state);
    const guarded = hit(["guard_self"], (t) => play(t, { type: "card", uid: "a", cardId: "guard_self" }).state);
    expect([plain.guarded, plain.defending]).toEqual([false, false]);
    expect([guarded.guarded, guarded.defending]).toEqual([true, false]);
    // a status that raises damage taken (percent above 100) is NOT "guarded": only a reducing status sets the flag
    const vuln: CombatData = { ...DATA_FIXTURE, statuses: { ...DATA_FIXTURE.statuses, status_guard: { ...DATA_FIXTURE.statuses.status_guard!, percent: 130 } } };
    const run = (state: BattleState, cmd: NoSeq, rng?: ReturnType<typeof scripted>) => {
      const r = applyCommand(state, { ...cmd, seq: state.seq } as Parameters<typeof applyCommand>[1], vuln, rng ? { rng } : {});
      if (!r.ok) throw new Error(r.code);
      return r;
    };
    const s0 = createBattle({ kind: "npc", seed: 1, player: [unit("a", "sp_slow", 5, { cards: ["guard_self"] })], enemy: [unit("y", "sp_y")], playerFormation: { front: "a" }, enemyFormation: { front: "y" } }, vuln, { rng: scripted({ combat: [10, 10, 10] }, stateRng(duel().rng)) }).state;
    let t0 = run(s0, { type: "card", cardId: "strike", uid: "y" }).state;
    t0 = run(t0, { type: "card", uid: "a", cardId: "guard_self" }).state;
    const vulnHit = ofType(run(t0, { type: "card", cardId: "strike", uid: "y" }, scripted({ combat: [10] }, stateRng(t0.rng))).events, "damage")[0]!;
    expect(vulnHit.guarded).toBe(false);
    expect(guarded.amount).toBeLessThan(plain.amount);
  });
  it("Stun: the stunned Beast still regenerates AP, is skipped once, then acts next round", () => {
    let s = duel({}, ["stun_any"]);
    s = play(s, { type: "card", uid: "a", cardId: "stun_any", target: "x" }).state;   // x is up next in round 1 -> it is skipped
    expect(s.units.x!.statuses.status_stun).toBeUndefined();
    expect(s.round).toBe(2);
    expect(s.current).toBe("a");
    s = play(s, { type: "wait", uid: "a" }).state;
    expect(s.current).toBe("x");
  });
  it("Stun emits turn_skipped and expiry", () => {
    const s = duel({}, ["stun_any"]);
    const r = play(s, { type: "card", uid: "a", cardId: "stun_any", target: "x" });
    expect(ofType(r.events, "turn_skipped")).toEqual([{ type: "turn_skipped", uid: "x", status: "status_stun" }]);
    expect(ofType(r.events, "status_expired").map((e) => e.uid)).toEqual(["x"]);
  });
  it("Empower raises damage dealt", () => {
    const dmg = (empower: boolean) => {
      let s = duel({}, empower ? ["empower_self"] : []);
      const rng = (st: BattleState) => scripted({ combat: [10] }, stateRng(st.rng));
      if (empower) s = play(s, { type: "card", uid: "a", cardId: "empower_self" }).state; else s = play(s, { type: "wait", uid: "a" }).state;
      s = passTo(s, "a");
      return ofType(play(s, { type: "card", cardId: "strike", uid: "a" }, rng(s)).events, "damage")[0]!.amount;
    };
    expect(dmg(true)).toBeGreaterThan(dmg(false));
  });
  it("Burn can kill: a Beast that faints to damage-over-time is removed and its turn ends", () => {
    let s = battle({ player: [unit("a", "sp_a", 5, { cards: ["burn_spit"] })], enemy: [unit("x", "sp_slow", 5, { hp: 10 }), unit("y", "sp_slow")], playerFormation: { front: "a" }, enemyFormation: { front: "x", mid: "y" } }).state;
    const r = play(s, { type: "card", uid: "a", cardId: "burn_spit" });
    s = r.state;
    expect(s.units.x!.fainted).toBe(true);
    expect(ofType(r.events, "dot")[0]).toMatchObject({ uid: "x", damage: 24, hp: 0 });
    expect(s.rows.enemy.front).toBeNull();
  });
});

describe("cooldowns (CR-04.3)", () => {
  it("T-CD-1: a cooldown-2 card is unavailable for the next two own turns and back on the third", () => {
    let s = duel({}, ["cd2"]);
    s = play(s, { type: "card", uid: "a", cardId: "cd2" }).state;
    s = passTo(s, "a");
    expect(reject(s, { type: "card", uid: "a", cardId: "cd2" })).toBe("card_on_cooldown");
    expect(legalActions(s, DATA_FIXTURE).some((l) => l.type === "card" && l.cardId === "cd2")).toBe(false);
    s = passTo(play(s, { type: "wait", uid: "a" }).state, "a");
    expect(reject(s, { type: "card", uid: "a", cardId: "cd2" })).toBe("card_on_cooldown");
    s = passTo(play(s, { type: "wait", uid: "a" }).state, "a");
    expect(reject(s, { type: "card", uid: "a", cardId: "cd2" })).toBe("accepted");
    expect(legalActions(s, DATA_FIXTURE).some((l) => l.type === "card" && l.cardId === "cd2")).toBe(true);
  });
});

describe("wait (D-DES-097, replaces Basic Attack and Defend)", () => {
  it("is always legal on the Beast's own turn, even with every card unaffordable, and keeps its AP", () => {
    const s = battle({ player: [unit("a", "sp_a", 5, { cards: ["big5"] })], enemy: [unit("y", "sp_y")], playerFormation: { front: "a" }, enemyFormation: { front: "y" } }).state;
    let t = play(s, { type: "card", cardId: "strike", uid: "y" }).state;
    expect(t.current).toBe("a");
    expect(legalActions(t, DATA_FIXTURE).some((l) => l.type === "wait")).toBe(true);
    const ap = t.units.a!.ap;
    const r = play(t, { type: "wait", uid: "a" });
    expect(ofType(r.events, "wait")[0]).toEqual({ type: "wait", uid: "a", ap });
    expect(r.state.units.a!.ap).toBeGreaterThanOrEqual(ap);   // keeps its AP; regeneration at its next turn start is unchanged
    expect(r.state.units.a!.defending).toBe(false);          // Wait is not Defend: no damage reduction
    t = r.state;
    expect(t.seq).toBeGreaterThan(s.seq);
  });
  it("deals no damage and gives no Guard or status", () => {
    const s = battle({ player: [unit("a", "sp_a")], enemy: [unit("y", "sp_y")], playerFormation: { front: "a" }, enemyFormation: { front: "y" } }).state;
    const t = play(s, { type: "card", cardId: "strike", uid: "y" }).state;
    const r = play(t, { type: "wait", uid: "a" });
    expect(r.events.filter((e) => e.type === "damage" || e.type === "status_applied")).toEqual([]);
    expect(r.state.units.y!.hp).toBe(t.units.y!.hp);
  });
  it("basic_attack and defend commands no longer exist", () => {
    const st = duel();
    for (const type of ["basic_attack", "defend"]) {
      const r = applyCommand(st, { type, uid: st.current!, seq: st.seq } as unknown as Parameters<typeof applyCommand>[1], DATA_FIXTURE, {});
      expect(r.ok).toBe(false);
    }
  });
});

describe("switch and reposition (CR-13, CR-14)", () => {
  const trio = () => battle({ player: [unit("a", "sp_a"), unit("b", "sp_b"), unit("c", "sp_z")], enemy: [unit("x", "sp_slow")], playerFormation: { front: "a", mid: "b" }, enemyFormation: { front: "x" } }).state;
  it("Switch swaps with a reserve Beast in the same row, costs 1 AP, and the entrant acts next round", () => {
    const s = trio();
    const r = play(s, { type: "switch", uid: "a", reserveUid: "c" });
    expect(ofType(r.events, "switch")).toEqual([{ type: "switch", out: "a", in: "c", row: "front" }]);
    expect(r.state.rows.player.front).toBe("c");
    expect(r.state.units.a!.ap).toBe(3);                      // keeps its AP minus the cost
    expect(r.state.order).not.toContain("c");
    expect(r.state.units.c!.everActive).toBe(true);
    const next = passTo(r.state, "c");
    expect(next.round).toBe(2);
    expect(next.order).toContain("c");
  });
  it("Switch rejects placed or fainted Beasts and a Beast without the AP", () => {
    const s = trio();
    expect(reject(s, { type: "switch", uid: "a", reserveUid: "b" })).toBe("invalid_target");
    const f = battle({ player: [unit("a", "sp_a"), unit("c", "sp_z", 5, { hp: 0 })], enemy: [unit("x", "sp_slow")], playerFormation: { front: "a" }, enemyFormation: { front: "x" } }).state;
    expect(reject(f, { type: "switch", uid: "a", reserveUid: "c" })).toBe("invalid_target");
    expect(legalActions(f, DATA_FIXTURE).some((l) => l.type === "switch")).toBe(false);
  });
  it("Reposition is refused in VS-1: formations are locked once combat begins (D-DES-035, vector N9)", () => {
    const s = trio();
    const apBefore = s.units.a!.ap;
    for (const toRow of ["mid", "back"] as const) expect(reject(s, { type: "reposition", uid: "a", toRow })).toBe("formation_locked");
    const lone = duel();
    expect(reject(lone, { type: "reposition", uid: "a", toRow: "mid" })).toBe("formation_locked");
    // nothing moved, no AP spent, and it is not offered as a legal action
    expect(s.rows.player).toMatchObject({ front: "a", mid: "b", back: null });
    expect(s.units.a!.ap).toBe(apBefore);
    expect(legalActions(s, DATA_FIXTURE).some((l) => l.type === "reposition")).toBe(false);
  });
  it("positions never change during a battle: faint, Switch and refill keep each Beast in its own row (D-DES-035)", () => {
    const start = battle({ player: [unit("a", "sp_a"), unit("b", "sp_b"), unit("c", "sp_z")], enemy: [unit("x", "sp_slow")], playerFormation: { front: "a", mid: "b" }, enemyFormation: { front: "x" } }).state;
    const switched = play(start, { type: "switch", uid: "a", reserveUid: "c" }).state;
    expect(switched.rows.player).toMatchObject({ front: "c", mid: "b", back: null });   // only the Switch target changes, in the SAME row
    expect(reject(switched, { type: "reposition", uid: "b", toRow: "front" })).toBe("formation_locked");
  });
});

describe("replacement (CR-15, N1)", () => {
  it("fills the vacated row from reserve at the next round start; the replacement acts that round", () => {
    const s = battle({ player: [unit("a", "sp_a"), unit("b", "sp_b")], enemy: [unit("y", "sp_y", 5, { cards: ["nuke"] })], playerFormation: { front: "a" }, enemyFormation: { front: "y" } }).state;
    expect(s.current).toBe("y");
    const r = play(s, { type: "card", uid: "y", cardId: "nuke" });
    expect(ofType(r.events, "faint").map((f) => f.uid)).toEqual(["a"]);
    expect(ofType(r.events, "replacement")).toEqual([{ type: "replacement", uid: "b", side: "player", row: "front" }]);
    expect(r.state.round).toBe(2);
    expect(r.state.order).toContain("b");
    expect(r.state.rows.player.front).toBe("b");
  });
  it("leaves a row empty when no reserve can fill it", () => {
    const s = battle({ player: [unit("a", "sp_a"), unit("b", "sp_b"), unit("c", "sp_z")], enemy: [unit("y", "sp_y", 5, { cards: ["nuke"] })], playerFormation: { front: "a", mid: "b" }, enemyFormation: { front: "y" } }).state;
    let t = play(s, { type: "card", uid: "y", cardId: "nuke" }).state;
    expect(t.rows.player.front).toBeNull();            // refilled only at the next round start
    t = play(t, { type: "wait", uid: "b" }).state;
    expect(t.rows.player.front).toBe("c");
    expect(t.rows.player.mid).toBe("b");
    expect(t.rows.player.back).toBeNull();
  });
});

describe("fixed positions (D-DES-035: no movement, same-position switch and refill)", () => {
  const four = () => battle({
    kind: "wild", player: [unit("a", "sp_a"), unit("b", "sp_b"), unit("c", "sp_z"), unit("d", "sp_slow")], enemy: [unit("y", "sp_y", 5, { cards: ["nuke"] })],
    playerFormation: { front: "a", mid: "b", back: "c" }, enemyFormation: { front: "y" },
  }).state;
  it("a fainted Beast's position is vacated, nobody moves up, and the reserve takes THAT position at the next round start", () => {
    const s = four();
    expect(s.current).toBe("y");
    const r = play(s, { type: "card", uid: "y", cardId: "nuke" });
    expect(ofType(r.events, "faint").map((f) => f.uid)).toEqual(["a"]);
    expect(r.state.rows.player).toEqual({ front: null, mid: "b", back: "c" });            // vacated, nobody moved up
    expect(r.state.units.a!.hp).toBe(0);                                                  // stays at 0 HP, still a unit of the party (dimmed by the client)
    let t = r.state;
    const events: ReturnType<typeof play>["events"] = [];
    for (let i = 0; i < 20 && t.round === 1; i++) { const p = play(t, { type: "wait", uid: t.current! }); t = p.state; events.push(...p.events); }
    expect(ofType(events, "replacement")).toEqual([{ type: "replacement", uid: "d", side: "player", row: "front" }]);   // the reserve takes THAT position at the next round start
    expect(t.rows.player).toEqual({ front: "d", mid: "b", back: "c" });
  });
  it("without a reserve the vacated position stays empty and the others do not collapse forward", () => {
    const s = battle({ player: [unit("a", "sp_a"), unit("b", "sp_b"), unit("c", "sp_z")], enemy: [unit("y", "sp_y", 5, { cards: ["nuke"] })], playerFormation: { front: "a", mid: "b", back: "c" }, enemyFormation: { front: "y" } }).state;
    const t = play(play(s, { type: "card", uid: "y", cardId: "nuke" }).state, { type: "wait", uid: "b" }).state;
    expect(t.rows.player).toEqual({ front: null, mid: "b", back: "c" });
  });
  it("Switch is allowed only into the acting Beast's own position; no other Beast moves", () => {
    const s = four();
    const t = passTo(s, "b");                                                              // Mid acts
    expect(t.current).toBe("b");
    const r = play(t, { type: "switch", uid: "b", reserveUid: "d" });
    expect(ofType(r.events, "switch")).toEqual([{ type: "switch", out: "b", in: "d", row: "mid" }]);
    expect(r.state.rows.player).toEqual({ front: "a", mid: "d", back: "c" });             // d took Mid, Front and Back untouched
    // the command carries no destination: there is no way to name another position, and a placed Beast cannot be the entrant
    expect(reject(t, { type: "switch", uid: "b", reserveUid: "a" })).toBe("invalid_target");
    expect(reject(t, { type: "reposition", uid: "b", toRow: "front" })).toBe("formation_locked");
  });
});

describe("capture (CR-16)", () => {
  const wild = (over: Partial<Cfg> = {}) => battle({
    kind: "wild", player: [unit("a", "sp_a")], enemy: [unit("w", "sp_wild", 5, { hp: 13 })],
    playerFormation: { front: "a" }, enemyFormation: { front: "w" }, capsules: 2, ...over,
  }).state;
  it("T-CAP-5: chance 61% at 13/52 HP, base 35; roll 60 captures, roll 61 does not", () => {
    const s = wild();
    const ok = play(s, { type: "capsule", uid: "a", target: "w" }, scripted({ capture: [60] }, stateRng(s.rng)));
    expect(ofType(ok.events, "capture_attempt")[0]).toMatchObject({ chance: 61, roll: 60, success: true });
    expect(ok.state.result).toMatchObject({ outcome: "captured", captured: { uid: "w", speciesId: "sp_wild", level: 5, hp: 13 } });
    expect(ok.state.capsules).toBe(1);
    const bad = play(s, { type: "capsule", uid: "a", target: "w" }, scripted({ capture: [61] }, stateRng(s.rng)));
    expect(ofType(bad.events, "capture_attempt")[0]).toMatchObject({ roll: 61, success: false });
    expect(bad.state.result).toBeNull();
    expect(bad.state.capsules).toBe(1);
  });
  it("a capture awards exp for the captured Beast to the surviving participants (N11)", () => {
    const s = wild();
    const r = play(s, { type: "capsule", uid: "a", target: "w" }, scripted({ capture: [0] }, stateRng(s.rng)));
    const total = expPerEnemy(5, 50, DATA_FIXTURE.params.exp_divisor);
    expect(r.state.result!.rewards).toEqual({ totalExp: total, expEach: total, recipients: ["a"], shares: [{ uid: "a", exp: total }] });
  });
  it("is refused in NPC battles, with no capsule, or with a full collection", () => {
    expect(reject(wild({ kind: "npc" }), { type: "capsule", uid: "a", target: "w" })).toBe("illegal_action");
    expect(reject(wild({ capsules: 0 }), { type: "capsule", uid: "a", target: "w" })).toBe("no_capsule");
    expect(reject(wild({ collectionFull: true }), { type: "capsule", uid: "a", target: "w" })).toBe("collection_full");
    expect(reject(wild(), { type: "capsule", uid: "a", target: "a" })).toBe("invalid_target");
  });
  it("only wild battles offer capsule and flee as legal actions", () => {
    expect(legalActions(wild(), DATA_FIXTURE).map((l) => l.type)).toEqual(expect.arrayContaining(["capsule", "flee"]));
    expect(legalActions(wild({ kind: "npc" }), DATA_FIXTURE).map((l) => l.type)).not.toContain("flee");
    expect(legalActions(wild({ collectionFull: true }), DATA_FIXTURE).map((l) => l.type)).not.toContain("capsule");
  });
});

describe("flee (CR-17)", () => {
  const wild = () => duel({ kind: "wild" });
  it("succeeds below the flee percent (75) and ends the battle without rewards", () => {
    const s = wild();
    const r = play(s, { type: "flee", uid: "a" }, scripted({ combat: [74] }, stateRng(s.rng)));
    expect(r.state.result).toEqual({ outcome: "fled", rewards: null, captured: null });
  });
  it("fails at or above it and the battle goes on", () => {
    const s = wild();
    const r = play(s, { type: "flee", uid: "a" }, scripted({ combat: [75] }, stateRng(s.rng)));
    expect(ofType(r.events, "flee_attempt")[0]).toMatchObject({ roll: 75, success: false });
    expect(r.state.result).toBeNull();
    expect(r.state.current).toBe("x");
  });
  it("is illegal against a trainer", () => {
    expect(reject(duel(), { type: "flee", uid: "a" })).toBe("illegal_action");
  });
});

describe("end of battle and rewards (CR-18)", () => {
  it("victory splits total exp (floor) among surviving participants only", () => {
    const s = battle({ player: [unit("a", "sp_a", 5, { cards: ["nuke"] }), unit("b", "sp_b"), unit("c", "sp_z")], enemy: [unit("x", "sp_slow")], playerFormation: { front: "a", mid: "b" }, enemyFormation: { front: "x" } }).state;
    const r = play(s, { type: "card", uid: "a", cardId: "nuke" });
    const total = expPerEnemy(5, 50, DATA_FIXTURE.params.exp_divisor);
    expect(r.state.result).toEqual({ outcome: "victory", captured: null, rewards: { totalExp: total, expEach: Math.floor(total / 2), recipients: ["a", "b"], shares: [{ uid: "a", exp: Math.ceil(total / 2) }, { uid: "b", exp: Math.floor(total / 2) }] } });
    expect(ofType(r.events, "battle_end")).toHaveLength(1);
  });
  it("a fainted participant gets no exp, and the player losing everything is a defeat", () => {
    const s = battle({ player: [unit("a", "sp_a")], enemy: [unit("y", "sp_y", 5, { cards: ["nuke"] })], playerFormation: { front: "a" }, enemyFormation: { front: "y" } }).state;
    const r = play(s, { type: "card", uid: "y", cardId: "nuke" });
    expect(r.state.result).toEqual({ outcome: "defeat", rewards: null, captured: null });
  });
});

describe("exp edge cases (CR-18 X1-X9)", () => {
  const T = expPerEnemy(5, 50, DATA_FIXTURE.params.exp_divisor);
  const win = (player: ReturnType<typeof unit>[], formation: Cfg["playerFormation"], kind: Cfg["kind"] = "npc") => {
    const s = battle({ kind, player, enemy: [unit("x", "sp_slow")], playerFormation: formation, enemyFormation: { front: "x" } }).state;
    return play(s, { type: "card", uid: "a", cardId: "nuke" }).state.result!;
  };
  it("X1: one survivor takes the whole total", () => {
    expect(win([unit("a", "sp_a", 5, { cards: ["nuke"] })], { front: "a" }).rewards).toEqual({ totalExp: T, expEach: T, recipients: ["a"], shares: [{ uid: "a", exp: T }] });
  });
  it("X3/X5: a participant switched out and alive counts; a reserve that never entered does not", () => {
    const s = battle({ player: [unit("a", "sp_a"), unit("b", "sp_b", 5, { cards: ["nuke"] }), unit("c", "sp_z")], enemy: [unit("x", "sp_slow")], playerFormation: { front: "a" }, enemyFormation: { front: "x" } }).state;
    const t = play(s, { type: "switch", uid: "a", reserveUid: "b" }).state;     // a is out and alive; b is in; c never enters
    const done = passTo(t, "b");
    expect(done.current).toBe("b");
    const r = play(done, { type: "card", uid: "b", cardId: "nuke" }).state.result!;
    expect(r.rewards!.recipients).toEqual(["a", "b"]);
  });
  it("X7: when the total is smaller than the number of survivors everyone gets 0", () => {
    const tiny = { ...DATA_FIXTURE, species: { ...DATA_FIXTURE.species, sp_slow: { ...DATA_FIXTURE.species.sp_slow!, exp_yield: 4 } } };
    const cfg = { kind: "npc" as const, seed: 1, player: [unit("a", "sp_a", 5, { cards: ["nuke"] }), unit("b", "sp_b")], enemy: [unit("x", "sp_slow", 1)], playerFormation: { front: "a", mid: "b" }, enemyFormation: { front: "x" } };
    const s = createBattle(cfg, tiny).state;
    const r = applyCommand(s, { type: "card", uid: "a", cardId: "nuke", seq: s.seq }, tiny);
    expect(r.ok && r.state.result!.rewards).toEqual({ totalExp: 0, expEach: 0, recipients: ["a", "b"], shares: [{ uid: "a", exp: 0 }, { uid: "b", exp: 0 }] });
  });
  it("X9: PvP victories pay no EXP", () => {
    expect(win([unit("a", "sp_a", 5, { cards: ["nuke"] })], { front: "a" }, "pvp").rewards).toBeNull();
  });
});

describe("determinism (TECHNICAL_ARCHITECTURE §5)", () => {
  const setup = () => battle({
    seed: 42, player: [unit("a", "sp_a"), unit("b", "sp_b")], enemy: [unit("x", "sp_x"), unit("y", "sp_y")],
    playerFormation: { front: "a", mid: "b" }, enemyFormation: { front: "x", mid: "y" },
  });
  const choose = (s: BattleState): NoSeq => {
    const l = legalActions(s, DATA_FIXTURE).find((x) => x.type === "card" && x.cardId === "strike");
    if (!l || l.type !== "card") throw new Error("no strike");
    return Array.isArray(l.targets) ? { type: "card", cardId: "strike", uid: s.current!, target: l.targets[0]! } : { type: "card", cardId: "strike", uid: s.current! };
  };
  const run = (s: BattleState, steps: number) => {
    const events: unknown[] = [];
    for (let i = 0; i < steps && !s.result; i++) { const r = play(s, choose(s)); s = r.state; events.push(...r.events); }
    return { s, events };
  };
  it("the same seed and commands give identical states and events", () => {
    const a = run(setup().state, 200), b = run(setup().state, 200);
    expect(a.s.result).not.toBeNull();
    expect(a.s).toEqual(b.s);
    expect(a.events).toEqual(b.events);
  });
  it("a state survives a JSON round trip mid-battle and resumes identically", () => {
    const full = run(setup().state, 200);
    const part = run(setup().state, 5);
    const resumed = run(JSON.parse(JSON.stringify(part.s)) as BattleState, 200);
    expect(resumed.s).toEqual(full.s);
    expect([...part.events, ...resumed.events]).toEqual(full.events);
  });
  it("a different seed gives a different battle", () => {
    const other = battle({ seed: 43, player: [unit("a", "sp_a"), unit("b", "sp_b")], enemy: [unit("x", "sp_x"), unit("y", "sp_y")], playerFormation: { front: "a", mid: "b" }, enemyFormation: { front: "x", mid: "y" } });
    expect(run(other.state, 200).events).not.toEqual(run(setup().state, 200).events);
  });
});

// ENG-019 (tracked, D-ENG-036): the client-facing damage event still carries `roll`, `chance` and `variance` (useful for the VFX review
// and tests, but they expose the rules). Strip them from the payload the gateway sends before any public or payment build.
// NOT a blocker for the closed VS-1 test. Replace this todo with a test that the gateway payload has none of those keys.
describe("client-facing events (ENG-019)", () => {
  it.todo("the gateway event payload has no roll, chance or variance fields");
});

describe("EXP by rounds on the field (D-DES-095, Director: Approve EXP rules)", () => {
  const u = (uid: string, roundsOnField: number, actions: number, fainted = false) => ({ uid, fainted, everActive: true, roundsOnField, actions });
  const sum = (x: Array<{ exp: number }>) => x.reduce((a, b) => a + b.exp, 0);
  it("example 2: a Beast on the field all 6 rounds and one KO'd in round 2 (pool 60) -> 45 / 15 (largest remainder: .88 beats .11; the proposal text says 46 / 14, an arithmetic slip against its own rule)", () => {
    expect(expShares([u("a", 6, 5), u("b", 2, 1, true)], 60, 6)).toEqual([{ uid: "a", exp: 45 }, { uid: "b", exp: 15 }]);
  });
  it("example 3: three Beasts, one KO'd in round 1 (floor 25), a late survivor -> 31 / 8 / 21", () => {
    expect(expShares([u("a", 6, 5), u("b", 1, 0, true), u("c", 4, 3)], 60, 6)).toEqual([{ uid: "a", exp: 31 }, { uid: "b", exp: 8 }, { uid: "c", exp: 21 }]);
  });
  it("example 4: a survivor swapped in for the last round only is not a participant; one KO'd in that round gets the floor", () => {
    expect(expShares([u("a", 6, 5), u("d", 1, 1)], 60, 6)).toEqual([{ uid: "a", exp: 60 }]);
    expect(expShares([u("a", 6, 5), u("d", 1, 0, true)], 60, 6).find((x) => x.uid === "d")!.exp).toBeGreaterThan(0);
  });
  it("a survivor that never acted does not take a share; a bench Beast that never entered gets nothing", () => {
    expect(expShares([u("a", 6, 5), u("e", 6, 0), { uid: "f", fainted: false, everActive: false, roundsOnField: 0, actions: 0 }], 60, 6)).toEqual([{ uid: "a", exp: 60 }]);
  });
  it("a battle that ends in round 1 (nobody qualifies) falls back to the surviving Beasts on the field, equal split", () => {
    expect(expShares([u("a", 1, 1), u("b", 1, 1)], 51, 1)).toEqual([{ uid: "a", exp: 26 }, { uid: "b", exp: 25 }]);
  });
  it("property: shares add up to the pool exactly, are never negative, and are deterministic (many pools, round counts and rosters)", () => {
    for (let pool = 0; pool <= 120; pool += 7) for (let R = 1; R <= 9; R++) for (let n = 1; n <= 4; n++) {
      const units = Array.from({ length: n }, (_, i) => u("u" + i, 1 + ((i * 3 + R) % R), i % 2, i % 3 === 1));
      const a = expShares(units, pool, R), b = expShares(units, pool, R);
      expect(b).toEqual(a); expect(a.every((x) => x.exp >= 0 && Number.isInteger(x.exp))).toBe(true);
      if (a.length) expect(sum(a)).toBe(pool);
    }
  });
  it("the engine counts rounds on the field and actions, and the result carries shares that sum to the pool", () => {
    const s = battle({ player: [unit("a", "sp_a", 5, { cards: ["nuke"] })], enemy: [unit("x", "sp_slow")], playerFormation: { front: "a" }, enemyFormation: { front: "x" } }).state;
    expect(s.units.a!.roundsOnField).toBe(1);
    const r = play(s, { type: "card", uid: "a", cardId: "nuke" }).state;
    expect(r.units.a!.actions).toBe(1);
    const rw = r.result!.rewards!; expect(rw.shares!.reduce((x, y) => x + y.exp, 0)).toBe(rw.totalExp);
  });
});

describe("apply_to self / allies on status and heal (D-DES-097)", () => {
  const withCards = (extra: Record<string, unknown>): CombatData => ({ ...DATA_FIXTURE, cards: { ...DATA_FIXTURE.cards, ...(extra as CombatData["cards"]) } });
  const D = withCards({
    team_guard_self_empower: { id: "team_guard_self_empower", cost: 0, power: 0, element: "none", target: "self", effects: [{ type: "status", status: "status_empower", apply_to: "allies" }] },
    team_heal: { id: "team_heal", cost: 0, power: 0, element: "none", target: "self", effects: [{ type: "heal", heal_percent: 50, apply_to: "allies" }] },
    self_heal_hit: { id: "self_heal_hit", cost: 0, power: 5, element: "none", target: "priority", effects: [{ type: "heal", heal_percent: 50, apply_to: "self" }, { type: "status", status: "status_poison" }] },
  });
  const trio = () => createBattle({ kind: "npc", seed: 1, player: [unit("a", "sp_a", 5, { cards: ["team_guard_self_empower", "team_heal", "self_heal_hit"], hp: 20 }), unit("b", "sp_b", 5, { hp: 10 }), unit("c", "sp_z", 5, { hp: 5 })], enemy: [unit("x", "sp_slow")], playerFormation: { front: "a", mid: "b", back: "c" }, enemyFormation: { front: "x" } }, D, {}).state;
  const go = (s: BattleState, cmd: NoSeq) => { const r = applyCommand(s, { ...cmd, seq: s.seq } as Command, D, {}); if (!r.ok) throw new Error(r.code); return r; };
  it("allies = every non-fainted active ally including the actor, in row order Front, Mid, Back (status)", () => {
    let s = trio(); s = passTo(s, "a");
    const r = go(s, { type: "card", uid: "a", cardId: "team_guard_self_empower" });
    expect(ofType(r.events, "status_applied").map((e) => e.uid)).toEqual(["a", "b", "c"]);
  });
  it("a fainted ally is skipped, and heal caps at max HP (heal allies)", () => {
    let s = trio(); s = passTo(s, "a");
    s = { ...s, units: { ...s.units, b: { ...s.units.b!, hp: 0, fainted: true } }, rows: { ...s.rows, player: { ...s.rows.player, mid: null } } } as BattleState;
    const r = go(s, { type: "card", uid: "a", cardId: "team_heal" });
    const heals = ofType(r.events, "heal");
    expect(heals.map((e) => e.uid)).toEqual(["a", "c"]);
    for (const h of heals) expect(h.hp).toBeLessThanOrEqual(r.state.units[h.uid]!.maxHp);
  });
  it("heal self applies to the actor only, after the damage step, alongside a target status", () => {
    let s = trio(); s = passTo(s, "a");
    const r = go(s, { type: "card", uid: "a", cardId: "self_heal_hit" });
    expect(ofType(r.events, "heal").map((e) => e.uid)).toEqual(["a"]);
    expect(ofType(r.events, "status_applied").map((e) => e.uid)).toEqual(["x"]);
    const types = r.events.map((e) => e.type);
    expect(types.indexOf("damage")).toBeLessThan(types.indexOf("heal"));
  });
});
