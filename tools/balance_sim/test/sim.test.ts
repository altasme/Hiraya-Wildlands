import { join } from "node:path";
import { describe, expect, it } from "vitest";
import { loadCombatData } from "../../../server/packages/data/src/index.ts";
import { playOne, roster, simulate } from "../sim.ts";

const data = loadCombatData(join(import.meta.dirname, "..", "..", "..", "data"));
const team = (species: string[], level = 10) => ({ species, level });

describe("balance_sim", () => {
  it("is deterministic: same options, same numbers", () => {
    const a = simulate(data, team(["beast_ph_01"]), team(["beast_ph_02"]), { runs: 20, seed: 3 });
    const b = simulate(data, team(["beast_ph_01"]), team(["beast_ph_02"]), { runs: 20, seed: 3 });
    expect(a).toEqual(b);
    expect(a.winsA + a.winsB + a.draws).toBe(20);
  });
  it("a different seed gives a different run set", () => {
    const a = simulate(data, team(["beast_ph_01", "beast_ph_02", "beast_ph_03"]), team(["beast_ph_01", "beast_ph_02", "beast_ph_03"]), { runs: 30, seed: 1 });
    const b = simulate(data, team(["beast_ph_01", "beast_ph_02", "beast_ph_03"]), team(["beast_ph_01", "beast_ph_02", "beast_ph_03"]), { runs: 30, seed: 2 });
    expect(a).not.toEqual(b);
  });
  it("a mirror match is roughly fair", () => {
    const t = team(["beast_ph_01", "beast_ph_02", "beast_ph_03"]);
    const r = simulate(data, t, t, { runs: 200, seed: 1 });
    expect(r.rateA).toBeGreaterThan(0.35);
    expect(r.rateA).toBeLessThan(0.65);
  });
  it("a much higher level wins", () => {
    const r = simulate(data, team(["beast_ph_01"], 20), team(["beast_ph_01"], 5), { runs: 20, seed: 1 });
    expect(r.winsA).toBeGreaterThanOrEqual(19);
  });
  it("the round cap turns a long fight into a draw", () => {
    expect(playOne(data, team(["beast_ph_01"]), team(["beast_ph_02"]), 1, { roundCap: 1 }).winner).toBeNull();
  });
  it("the roster matrix is complete and every cell is a rate", () => {
    const { ids, rate } = roster(data, 8, { runs: 4, seed: 1 });
    expect(ids).toHaveLength(8);
    for (const x of ids) for (const y of ids) if (x !== y) expect(rate[x]![y]!).toBeGreaterThanOrEqual(0), expect(rate[x]![y]!).toBeLessThanOrEqual(1);
  });
});
