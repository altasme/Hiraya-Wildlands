// Battle AI tests (ENG-009, DES CR-22).
import { describe, expect, it } from "vitest";
import { AI_PROFILES, applyCommand, chooseCommand, createBattle, elementMod, stateRng, type AiProfile, type BattleState, type CombatData, type Rng } from "../src/index.ts";
import { battle, DATA_FIXTURE, unit } from "./combat_helpers.ts";

const withCards = (extra: CombatData["cards"]): CombatData => ({ ...DATA_FIXTURE, cards: { ...DATA_FIXTURE.cards, ...extra } });
const pick = (s: BattleState, profile: AiProfile, data: CombatData = DATA_FIXTURE) => chooseCommand(s, data, profile, stateRng(s.rng));

describe("AI choices", () => {
  it("aggressive takes the action with the most expected damage", () => {
    const { state } = battle({ player: [unit("a", "sp_a", 5, { cards: ["big3"] })], enemy: [unit("x", "sp_z")], playerFormation: { front: "a" }, enemyFormation: { front: "x" } });
    const c = pick(state, "aggressive");
    expect(c.type).toBe("card");
    expect(c.type === "card" && c.cardId).toBe("big3");     // power 10 beats the basic attack's 6
  });
  it("never picks flee, switch, reposition or capsule, even in a wild battle (CR-22)", () => {
    const { state } = battle({ kind: "wild", capsules: 3, player: [unit("a", "sp_a"), unit("b", "sp_b")], enemy: [unit("x", "sp_wild")], playerFormation: { front: "a" }, enemyFormation: { front: "x" } });
    for (const p of AI_PROFILES) expect(["card", "basic_attack", "defend"]).toContain(pick(state, p).type);
  });
  it("elemental aims an 'any' card at the foe with the best element multiplier", () => {
    const data = withCards({ aqua_any: { id: "aqua_any", cost: 0, power: 40, target: "any", element: "elem_aqua" } });
    const { state } = createBattle({ kind: "npc", seed: 1, player: [unit("a", "sp_a", 5, { cards: ["aqua_any"] })], enemy: [unit("x", "sp_wild"), unit("y", "sp_b"), unit("z", "sp_z")], playerFormation: { front: "a" }, enemyFormation: { front: "x", mid: "y", back: "z" } }, data);
    const mods = Object.fromEntries(["x", "y", "z"].map((u) => [u, elementMod(data.attackTable, "elem_aqua", state.units[u]!.element)]));
    expect(new Set(Object.values(mods)).size).toBeGreaterThan(1);
    const best = Object.entries(mods).sort((p, q) => q[1] - p[1])[0]![0];
    const c = pick(state, "elemental", data);
    expect(c.type === "card" && c.cardId).toBe("aqua_any");
    expect(c.type === "card" && c.target).toBe(best);
  });
  it("defensive defends when hurt and has nothing worth doing; aggressive attacks", () => {
    const { state } = battle({ player: [unit("a", "sp_a", 5, { hp: 10 })], enemy: [unit("x", "sp_dummy")], playerFormation: { front: "a" }, enemyFormation: { front: "x" } });
    expect(pick(state, "defensive").type).toBe("defend");
    expect(pick(state, "aggressive").type).toBe("basic_attack");
  });
  it("defensive heals a hurt ally", () => {
    const { state } = battle({ player: [unit("a", "sp_a", 5, { cards: ["heal25"], hp: 10 })], enemy: [unit("x", "sp_dummy")], playerFormation: { front: "a" }, enemyFormation: { front: "x" } });
    const c = pick(state, "defensive");
    expect(c.type === "card" && c.cardId).toBe("heal25");
  });
  it("draws only from the ai stream, and only when options tie", () => {
    const { state } = battle({ player: [unit("a", "sp_a", 5, { cards: ["hit_any"] })], enemy: [unit("x", "sp_slow"), unit("y", "sp_slow")], playerFormation: { front: "a" }, enemyFormation: { front: "x", mid: "y" } });
    const seen: string[] = [];
    const rng: Rng = { roll(stream, n) { seen.push(stream); return stateRng(state.rng).roll(stream, n); } };
    chooseCommand(state, DATA_FIXTURE, "aggressive", rng);
    expect(seen.every((s) => s === "ai")).toBe(true);
  });
  it("is a pure function of state, data, profile and RNG", () => {
    const { state } = battle({ player: [unit("a", "sp_a", 5, { cards: ["hit_any"] })], enemy: [unit("x", "sp_slow"), unit("y", "sp_slow")], playerFormation: { front: "a" }, enemyFormation: { front: "x", mid: "y" } });
    const before = JSON.stringify(state);
    expect(pick(state, "aggressive")).toEqual(pick(state, "aggressive"));
    expect(JSON.stringify(state)).toBe(before);
  });
  it("refuses to choose when nobody is up", () => {
    const { state } = battle({ player: [unit("a", "sp_a", 5, { cards: ["nuke"] })], enemy: [unit("x", "sp_slow")], playerFormation: { front: "a" }, enemyFormation: { front: "x" } });
    const done = applyCommand(state, { type: "card", uid: "a", cardId: "nuke", seq: state.seq }, DATA_FIXTURE);
    expect(done.ok && done.state.result).not.toBeNull();
    expect(() => pick(done.ok ? done.state : state, "aggressive")).toThrow();
  });
});

describe("AI plays whole battles legally", () => {
  const teams = [["sp_a", "sp_b"], ["sp_x", "sp_y"], ["sp_z", "sp_wild"]];
  it("every profile pair finishes or runs on without a single rejected command", () => {
    let finished = 0, games = 0;
    for (const pa of AI_PROFILES) for (const pb of AI_PROFILES) for (const [i, ta] of teams.entries()) for (const tb of teams) {
      const mk = (ids: string[], p: string) => ids.map((sp, k) => unit(`${p}${k}`, sp, 8, { cards: ["flora_hit", "guard_self", "heal25", "burn_spit", "slow_any"].slice(0, 4) }));
      let s = createBattle({ kind: "npc", seed: 100 + i * 7 + games, player: mk(ta, "p"), enemy: mk(tb, "e"), playerFormation: { front: "p0", mid: "p1" }, enemyFormation: { front: "e0", mid: "e1" } }, DATA_FIXTURE).state;
      const rng = stateRng(s.rng);
      for (let step = 0; step < 400 && !s.result; step++) {
        const profile = s.units[s.current!]!.side === "player" ? pa : pb;
        const r = applyCommand(s, chooseCommand(s, DATA_FIXTURE, profile, rng), DATA_FIXTURE);
        if (!r.ok) throw new Error(`AI command rejected: ${r.code} ${r.message}`);
        s = r.state;
      }
      games++;
      if (s.result) finished++;
    }
    expect(games).toBe(81);
    expect(finished).toBeGreaterThan(40);
  });
  it("the same seed gives the same AI battle", () => {
    const play = () => {
      let s = battle({ seed: 9, player: [unit("a", "sp_a", 5, { cards: ["flora_hit"] }), unit("b", "sp_b")], enemy: [unit("x", "sp_x"), unit("y", "sp_y")], playerFormation: { front: "a", mid: "b" }, enemyFormation: { front: "x", mid: "y" } }).state;
      const log: unknown[] = [];
      for (let i = 0; i < 300 && !s.result; i++) {
        const c = chooseCommand(s, DATA_FIXTURE, "aggressive", stateRng(s.rng));
        const r = applyCommand(s, c, DATA_FIXTURE);
        if (!r.ok) throw new Error(r.code);
        log.push(c); s = r.state;
      }
      return { s, log };
    };
    const a = play(), b = play();
    expect(a.s.result).not.toBeNull();
    expect(a).toEqual(b);
  });
});
