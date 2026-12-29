// "Test P1 combos": opt-in TEST rules (AP_COMBO_v2 with the DES P1 values). Default battles must be unchanged; combo battles follow the rules in the DES spec.
import { describe, expect, it } from "vitest";
import { applyCommand, chooseCommand, legalActions, stateRng, type BattleState, type Command } from "../src/index.ts";
import { battle, DATA_FIXTURE, ofType, play, reject, unit } from "./combat_helpers.ts";

const COMBO_CARDS = ["flora_hit", "guard_self", "cd2", "big3"];   // 2, 1, 0 (cd 2), 3 AP
const make = (rules?: "combo_p1", cards = COMBO_CARDS) =>
  battle({ ...(rules ? { rules } : {}), player: [unit("a", "sp_a", 5, { cards })], enemy: [unit("x", "sp_slow")], playerFormation: { front: "a" }, enemyFormation: { front: "x" } }).state;

describe("combo_p1 test rules: default battles are untouched", () => {
  it("a normal battle stores no rules flag and no card list, and End Turn does not exist", () => {
    const s = make();
    expect(s.rules).toBeUndefined();
    expect("usedList" in s.units.a!).toBe(false);
    expect(JSON.stringify(s)).not.toContain("usedList");
    expect(reject(s, { type: "end_turn", uid: "a" })).toBe("unknown_command");
    const s2 = play(s, { type: "card", uid: "a", cardId: "guard_self" }).state;
    expect(s2.current).toBe("x");   // one card ends the turn, exactly as today
    expect(legalActions(s, DATA_FIXTURE).some((a) => a.type === "end_turn")).toBe(false);
  });
});

describe("combo_p1 test rules: several cards per turn", () => {
  it("keeps the turn after a card, pays AP per card, regenerates once, and ends with End Turn", () => {
    let s = make("combo_p1");
    expect(s.rules).toBe("combo_p1");
    expect(s.units.a!.maxAp).toBe(4);                // AP cap 4 (DES P1)
    expect(s.units.a!.ap).toBe(4);                   // start 2 + regen 2
    s = play(s, { type: "card", uid: "a", cardId: "guard_self" }).state;   // 1 AP
    expect(s.current).toBe("a");
    expect(s.units.a!.ap).toBe(3);
    const r = play(s, { type: "card", uid: "a", cardId: "flora_hit" });    // 2 AP
    s = r.state;
    expect(s.current).toBe("a");
    expect(s.units.a!.ap).toBe(1);
    expect(ofType(r.events, "ap_regen")).toHaveLength(0);                   // no regeneration inside the turn
    const e = play(s, { type: "end_turn", uid: "a" });
    expect(ofType(e.events, "end_turn")).toHaveLength(1);
    expect(e.state.current).toBe("x");
  });

  it("each card once per turn", () => {
    let s = make("combo_p1");
    s = play(s, { type: "card", uid: "a", cardId: "guard_self" }).state;
    expect(reject(s, { type: "card", uid: "a", cardId: "guard_self" })).toBe("card_used_this_turn");
    expect(legalActions(s, DATA_FIXTURE).filter((a) => a.type === "card").map((a) => (a as { cardId: string }).cardId)).not.toContain("guard_self");
  });

  it("after a card only cards and End Turn are legal; Wait, Switch, Capsule, Flee are first-action only", () => {
    const two = battle({ rules: "combo_p1", kind: "wild", capsules: 3, player: [unit("a", "sp_a", 5, { cards: COMBO_CARDS }), unit("b", "sp_b")], enemy: [unit("x", "sp_slow")], playerFormation: { front: "a" }, enemyFormation: { front: "x" } }).state;
    const first = legalActions(two, DATA_FIXTURE).map((a) => a.type);
    expect(first).toEqual(expect.arrayContaining(["wait", "switch", "capsule", "flee"]));
    expect(first).not.toContain("end_turn");           // End Turn only after a card
    expect(reject(two, { type: "end_turn", uid: "a" })).toBe("no_card_played");
    const s = play(two, { type: "card", uid: "a", cardId: "guard_self" }).state;
    const after = legalActions(s, DATA_FIXTURE).map((a) => a.type);
    expect(after).toContain("end_turn");
    for (const t of ["wait", "switch", "capsule", "flee"]) expect(after).not.toContain(t);
    expect(reject(s, { type: "wait", uid: "a" })).toBe("first_action_only");
    expect(reject(s, { type: "capsule", uid: "a", target: "x" })).toBe("first_action_only");
    expect(reject(s, { type: "switch", uid: "a", reserveUid: "b" })).toBe("first_action_only");
    expect(reject(s, { type: "flee", uid: "a" })).toBe("first_action_only");
  });

  it("the turn ends by itself when no card is eligible", () => {
    // 4 AP: big3 (3) then guard_self (1) leaves 0 AP; cd2 costs 0 but is the only card left: play it, then nothing is left
    let s = make("combo_p1");
    s = play(s, { type: "card", uid: "a", cardId: "big3" }).state;
    s = play(s, { type: "card", uid: "a", cardId: "guard_self" }).state;
    expect(s.current).toBe("a");                       // cd2 (0 AP) and flora_hit? flora_hit costs 2: not affordable; cd2 still eligible
    s = play(s, { type: "card", uid: "a", cardId: "cd2" }).state;
    expect(s.current).toBe("x");                       // nothing eligible left: the turn ended by itself
  });

  it("cooldowns of cards used this turn do not count down at its end; other cooldowns do", () => {
    let s = make("combo_p1");
    s = play(s, { type: "card", uid: "a", cardId: "cd2" }).state;          // cooldown 2 starts
    s = play(s, { type: "card", uid: "a", cardId: "guard_self" }).state;
    s = play(s, { type: "end_turn", uid: "a" }).state;
    expect(s.units.a!.cooldowns["cd2"]).toBe(2);       // not reduced at the end of the turn it was played
    s = play(s, { type: "wait", uid: s.current! }).state;                 // x acts
    expect(s.current).toBe("a");
    s = play(s, { type: "wait", uid: "a" }).state;
    s = play(s, { type: "wait", uid: s.current! }).state;
    expect(s.units.a!.cooldowns["cd2"]).toBe(1);       // one turn later it counts down once
  });

  it("battle end mid-turn: killing the last foe with the first card ends the battle", () => {
    let s = battle({ rules: "combo_p1", player: [unit("a", "sp_a", 5, { cards: ["nuke", "guard_self"] })], enemy: [unit("x", "sp_z", 5, { hp: 1 })], playerFormation: { front: "a" }, enemyFormation: { front: "x" } }).state;
    const r = play(s, { type: "card", uid: "a", cardId: "nuke" });
    expect(r.state.result?.outcome).toBe("victory");
    expect(r.state.current).toBeNull();
  });

  it("replays exactly from seed + commands (determinism), also with the AI", () => {
    const run = (): BattleState => {
      let s = battle({ rules: "combo_p1", kind: "wild", player: [unit("a", "sp_a", 5, { cards: COMBO_CARDS })], enemy: [unit("x", "sp_y", 5, { cards: COMBO_CARDS })], playerFormation: { front: "a" }, enemyFormation: { front: "x" } }).state;
      for (let i = 0; i < 400 && !s.result; i++) {
        const cmd = chooseCommand(s, DATA_FIXTURE, "aggressive", stateRng(s.rng));
        const r = applyCommand(s, cmd as Command, DATA_FIXTURE);
        if (!r.ok) throw new Error(`${cmd.type}: ${r.code}`);
        s = r.state;
      }
      return s;
    };
    const one = run(), two = run();
    expect(one.result).not.toBeNull();
    expect(JSON.stringify(one)).toBe(JSON.stringify(two));
  });
});
