// R-ENG-033: the wild round cap (director F4, D-DES-087; DES confirmations D-DES-091). T-CAP40-1, 2, 3, 5, 7, 8 and the flee/Warden-style no-cap cases live here (pure engine);
// T-CAP40-4, 6 and 9 need the database and live in server/tests/wild_round_cap.test.ts.
import { describe, expect, it } from "vitest";
import { applyCommand, stateRng, type BattleState, type CombatData, type Command } from "../src/index.ts";
import { battle, DATA_FIXTURE, ofType, play, scripted, unit } from "./combat_helpers.ts";

const CAP = DATA_FIXTURE.params.wild_round_cap;
const start = (kind: "wild" | "npc", enemy = "sp_slow", over: Record<string, unknown> = {}): BattleState => {
  const cfg = { kind, player: [unit("a", "sp_a", 5, { cards: ["nuke"] })], enemy: [unit("x", enemy)], playerFormation: { front: "a" }, enemyFormation: { front: "x" }, capsules: 3, ...over };
  return battle(cfg as never).state;
};
/** Defend with whoever is up until the battle ends or the round counter passes `maxRound` (the stalemate: nobody attacks). */
const stall = (s: BattleState, maxRound: number, data: CombatData = DATA_FIXTURE): BattleState => {
  for (let i = 0; i < 20_000 && !s.result && s.round <= maxRound; i++) {
    const r = applyCommand(s, { type: "defend", uid: s.current!, seq: s.seq } as Command, data);
    if (!r.ok) throw new Error(`${r.code}: ${r.message}`);
    s = r.state;
  }
  return s;
};
/** Defend until `uid` is up in round `round` (the battle must still be running). */
const toTurn = (s: BattleState, round: number, uid: string): BattleState => {
  for (let i = 0; i < 20_000 && !s.result && !(s.round === round && s.current === uid); i++) s = play(s, { type: "defend", uid: s.current! }).state;
  return s;
};

describe("wild round cap (R-ENG-033)", () => {
  it("the cap is 40 in the shipped params (T-CAP40-8: it is a configuration value)", () => {
    expect(CAP).toBe(40);
  });

  it("T-CAP40-1: a wild battle with no winner ends in a draw when round 40 has finished, and round 41 never starts", () => {
    const s = stall(start("wild"), CAP + 5);
    expect(s.result?.outcome).toBe("draw");
    expect(s.round).toBe(CAP);
    expect(s.result).toEqual({ outcome: "draw", rewards: null, captured: null });
  });

  it("the draw is recorded as a battle_end event and the battle accepts nothing afterwards", () => {
    let s = start("wild");
    let last: ReturnType<typeof applyCommand> | null = null;
    for (let i = 0; i < 20_000 && !s.result; i++) {
      last = applyCommand(s, { type: "defend", uid: s.current!, seq: s.seq } as Command, DATA_FIXTURE);
      if (!last.ok) throw new Error(last.message);
      s = last.state;
    }
    expect(last && last.ok ? ofType(last.events, "battle_end").map((e) => e.result.outcome) : []).toEqual(["draw"]);
    expect(applyCommand(s, { type: "defend", uid: "a", seq: s.seq } as Command, DATA_FIXTURE).ok).toBe(false);
  });

  it("T-CAP40-2: a kill during round 40 is a victory, not a draw", () => {
    const s = toTurn(start("wild"), CAP, "a");
    expect(s.result).toBeNull();
    const r = play(s, { type: "card", uid: "a", cardId: "nuke", target: "x" } as never);
    expect(r.state.result?.outcome).toBe("victory");
    expect(r.state.round).toBe(CAP);
  });

  it("T-CAP40-3: a successful capture during round 40 is captured, not a draw", () => {
    const s = toTurn(start("wild", "sp_wild"), CAP, "a");
    const r = play(s, { type: "capsule", uid: "a", target: "x" }, scripted({ capture: [0] }, stateRng(s.rng)));
    expect(r.state.result?.outcome).toBe("captured");
  });

  it("a failed capture in round 40 does not stop the cap: the round finishes and the battle is a draw", () => {
    let s = toTurn(start("wild", "sp_wild"), CAP, "a");
    s = play(s, { type: "capsule", uid: "a", target: "x" }, scripted({ capture: [99] }, stateRng(s.rng))).state;
    s = stall(s, CAP + 2);
    expect(s.result?.outcome).toBe("draw");
    expect(s.capsules).toBe(2);                                                  // a draw refunds nothing
  });

  it("a successful flee during round 40 is fled (the run still wins over the cap)", () => {
    const s = toTurn(start("wild"), CAP, "a");
    const r = play(s, { type: "flee", uid: "a" }, scripted({ combat: [0] }, stateRng(s.rng)));
    expect(r.state.result?.outcome).toBe("fled");
  });

  it("T-CAP40-5: an NPC (or Warden) battle never draws: it continues past round 40", () => {
    const s = stall(start("npc"), CAP + 20);
    expect(s.result).toBeNull();
    expect(s.round).toBeGreaterThan(CAP + 19);
  });

  it("T-CAP40-7: the same seed gives the same draw, round and state", () => {
    const a = stall(start("wild"), CAP + 2);
    const b = stall(start("wild"), CAP + 2);
    expect(JSON.stringify(a)).toBe(JSON.stringify(b));
    expect(a.round).toBe(CAP);
  });

  it("T-CAP40-8: the cap value comes from the params (a cap of 3 draws after round 3)", () => {
    const data: CombatData = { ...DATA_FIXTURE, params: { ...DATA_FIXTURE.params, wild_round_cap: 3 } };
    const s0 = battle({ kind: "wild", player: [unit("a", "sp_a", 5)], enemy: [unit("x", "sp_slow")], playerFormation: { front: "a" }, enemyFormation: { front: "x" }, capsules: 1 } as never).state;
    const s = stall(s0, 10, data);
    expect(s.result?.outcome).toBe("draw");
    expect(s.round).toBe(3);
  });
});
