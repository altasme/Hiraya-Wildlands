import { describe, expect, it } from "vitest";
import { join } from "node:path";
import { loadWorldData } from "../../data/src/index.ts";
import {
  afterBattle, checkChance, checkStep, encounterCheck, freshEncounterState, habitatAt, newStepBucket, relocate, rollWild, seedStreams, standable, stateRng, takeStep,
  type EncounterState, type HabitatDef, type Rng,
} from "../src/index.ts";

const world = loadWorldData(join(import.meta.dirname, "..", "..", "..", "..", "data"));
const region = world.regions["region_ph_01"]!;
const forest = world.habitats["hab_dense_forest"]!;
const scripted = (...rolls: number[]): Rng => { let i = 0; return { roll: (_s, n) => { const v = rolls[i++]; if (v === undefined) throw new Error("out of scripted rolls"); expect(v).toBeLessThan(n); return v; } }; };
const flags = (...f: string[]) => new Set(f);

describe("step validation", () => {
  const at = (x: number, y: number) => ({ x, y });
  it("allows one tile in four directions only", () => {
    expect(checkStep(region, at(48, 51), at(49, 51), flags())).toEqual({ ok: true });
    expect(checkStep(region, at(48, 51), at(49, 52), flags())).toEqual({ ok: false, reason: "not_adjacent" });
    expect(checkStep(region, at(48, 51), at(48, 51), flags())).toEqual({ ok: false, reason: "not_adjacent" });
    expect(checkStep(region, at(48, 51), at(48, 49), flags())).toEqual({ ok: false, reason: "not_adjacent" });
  });
  it("rejects tiles outside the map and non-integers", () => {
    expect(checkStep(region, at(0, 0), at(-1, 0), flags())).toEqual({ ok: false, reason: "out_of_bounds" });
    expect(checkStep(region, at(95, 63), at(96, 63), flags())).toEqual({ ok: false, reason: "out_of_bounds" });
    expect(checkStep(region, at(1, 1), { x: 1.5, y: 1 }, flags())).toEqual({ ok: false, reason: "out_of_bounds" });
  });
  it("blocks walls and the Cave Gate until the flag is held", () => {
    expect(checkStep(region, at(36, 25), at(36, 24), flags())).toEqual({ ok: false, reason: "blocked" });
    expect(checkStep(region, at(48, 25), at(48, 24), flags())).toEqual({ ok: false, reason: "gated" });
    expect(checkStep(region, at(48, 25), at(48, 24), flags("flag_ph_warden_defeated"))).toEqual({ ok: true });
  });
  it("finds the habitat of a tile", () => {
    expect(habitatAt(region, 12, 40)).toBe("hab_dense_forest");
    expect(habitatAt(region, 80, 40)).toBe("hab_river_lake");
    expect(habitatAt(region, 48, 10)).toBe("hab_cave");
    expect(habitatAt(region, region.spawn[0], region.spawn[1])).toBeNull();
  });
});

describe("step rate", () => {
  const m = { max_steps_per_second: 4, burst_steps: 4 };
  it("allows the burst, then one step per 250 ms", () => {
    let b = newStepBucket(region, 0);
    const r: boolean[] = [];
    for (let i = 0; i < 6; i++) { const t = takeStep(b, 0, m); b = t.bucket; r.push(t.allowed); }
    expect(r).toEqual([true, true, true, true, false, false]);
    expect(takeStep(b, 249, m).allowed).toBe(false);
    expect(takeStep(takeStep(b, 0, m).bucket, 250, m).allowed).toBe(true);
  });
  it("never banks more than the burst, and a speed hack at 10 steps/s is cut to about 4/s", () => {
    let b = newStepBucket(region, 0), ok = 0;
    for (let t = 0; t < 10_000; t += 100) { const r = takeStep(b, t, m); b = r.bucket; if (r.allowed) ok++; }
    expect(ok).toBeGreaterThanOrEqual(40);
    expect(ok).toBeLessThanOrEqual(44);
    expect(takeStep(newStepBucket(region, 0), 3_600_000, m).bucket.milli).toBeLessThanOrEqual(4000);
  });
});

describe("encounter check", () => {
  it("runs no check in the first 4 steps after a battle, then checks at the base chance", () => {
    let s: EncounterState = freshEncounterState();
    for (let i = 0; i < 4; i++) { const r = encounterCheck(s, forest, scripted()); expect(r.chance).toBe(0); s = r.state; }
    expect(s).toEqual({ pity: 0, stepsSinceBattle: 4 });
    expect(checkChance(forest, s)).toBe(10);
    expect(encounterCheck(s, forest, scripted(9)).triggered).toBe(true);
    expect(encounterCheck(s, forest, scripted(10)).triggered).toBe(false);
  });
  it("adds 3 percent of pity per failed check and resets on an encounter", () => {
    let s: EncounterState = { pity: 0, stepsSinceBattle: 4 };
    const chances: number[] = [];
    for (let i = 0; i < 3; i++) { const r = encounterCheck(s, forest, scripted(99)); chances.push(r.chance); s = r.state; }
    expect(chances).toEqual([10, 13, 16]);
    expect(s.pity).toBe(3);
    const hit = encounterCheck(s, forest, scripted(0));
    expect(hit.triggered).toBe(true);
    expect(hit.state.pity).toBe(0);
  });
  it("caps the chance at 100 and a battle restarts the quiet period but keeps pity", () => {
    expect(checkChance(forest, { pity: 100, stepsSinceBattle: 9 })).toBe(100);
    expect(afterBattle({ pity: 5, stepsSinceBattle: 12 })).toEqual({ pity: 5, stepsSinceBattle: 0 });
  });
  it("honours a habitat with other numbers", () => {
    const hab: HabitatDef = { ...forest, base_chance_percent: 50, pity_percent: 25, min_steps_after_battle: 0 };
    expect(encounterCheck({ pity: 1, stepsSinceBattle: 0 }, hab, scripted(74)).triggered).toBe(true);
    expect(encounterCheck({ pity: 1, stepsSinceBattle: 0 }, hab, scripted(75)).triggered).toBe(false);
  });
  it("spaces encounters about 9.2 steps apart, the DES figure for 10 % + 3 % pity + 4 free steps", () => {
    const rng = stateRng(seedStreams(12345));
    let s: EncounterState = freshEncounterState(), steps = 0, encounters = 0;
    for (let i = 0; i < 200_000; i++) {
      const r = encounterCheck(s, forest, rng); steps++; s = r.state;
      if (r.triggered) { encounters++; s = afterBattle(s); }
    }
    const spacing = steps / encounters;
    expect(spacing).toBeGreaterThan(9.0);
    expect(spacing).toBeLessThan(9.4);
  });
  it("is deterministic for a seed", () => {
    const run = () => { const rng = stateRng(seedStreams(7)); let s = { pity: 0, stepsSinceBattle: 4 }; const out: boolean[] = []; for (let i = 0; i < 50; i++) { const r = encounterCheck(s, forest, rng); s = r.state; out.push(r.triggered); } return out; };
    expect(run()).toEqual(run());
  });
});

describe("wild roll", () => {
  const sample = (hab: HabitatDef, n: number) => {
    const rng = stateRng(seedStreams(99));
    const count: Record<string, number> = {}, levels: number[] = [];
    for (let i = 0; i < n; i++) { const w = rollWild(hab, world.speciesRarity, rng); count[w.beast] = (count[w.beast] ?? 0) + 1; levels.push(w.level); }
    return { count, min: Math.min(...levels), max: Math.max(...levels) };
  };
  it("rolls rarity first: the forest is 80 % Common (equal weights) and 20 % the one Rare", () => {
    const r = sample(forest, 30_000);
    const share = (id: string) => (r.count[id] ?? 0) / 30_000;
    expect(share("beast_ph_08")).toBeGreaterThan(0.19);
    expect(share("beast_ph_08")).toBeLessThan(0.21);
    for (const id of ["beast_ph_01", "beast_ph_02", "beast_ph_03"]) { expect(share(id)).toBeGreaterThan(0.25); expect(share(id)).toBeLessThan(0.28); }
    expect(r.min).toBe(2);
    expect(r.max).toBe(7);
  });
  it("gives the cave its three rarities at 55 / 37 / 8", () => {
    const cave = world.habitats["hab_cave"]!;
    const r = sample(cave, 30_000);
    expect(Object.keys(r.count).sort()).toEqual(["beast_ph_02", "beast_ph_06", "beast_ph_07"]);
    expect((r.count["beast_ph_07"] ?? 0) / 30_000).toBeGreaterThan(0.07);
    expect((r.count["beast_ph_07"] ?? 0) / 30_000).toBeLessThan(0.09);
    expect(r.min).toBe(5);
    expect(r.max).toBe(12);
  });
  it("skips a rarity that has weight but no species, and throws when nothing can appear", () => {
    const hab: HabitatDef = { ...forest, rarity_weights: { common: 0, rare: 10, epic: 90, mythic: 0, legendary: 0 } };
    expect(rollWild(hab, world.speciesRarity, stateRng(seedStreams(1))).beast).toBe("beast_ph_08");
    expect(() => rollWild({ ...forest, species: [] }, world.speciesRarity, stateRng(seedStreams(1)))).toThrow("no encounterable species");
  });
});

describe("relocate: a saved position the layout now blocks (KI-ENG-072)", () => {
  const none = new Set<string>();
  it("leaves a standable position alone", () => {
    expect(relocate(region, { x: 48, y: 51 }, none)).toEqual({ x: 48, y: 51 });
  });
  it("moves a Tamer saved inside a building to the nearest standable tile reachable from the spawn", () => {
    const to = relocate(region, { x: 46, y: 46 }, none);          // inside the Tamer Center body of layout v2
    expect(standable(region, to.x, to.y, none)).toBe(true);
    expect(Math.abs(to.x - 46) + Math.abs(to.y - 46)).toBeLessThanOrEqual(5);
    expect(relocate(region, { x: 46, y: 46 }, none)).toEqual(to);   // deterministic
  });
  it("never puts a Tamer behind the closed Cave Gate or in a walled pocket, and handles a tile outside the map", () => {
    const behind = relocate(region, { x: 47, y: 24 }, none);         // on the gate itself
    expect(standable(region, behind.x, behind.y, none)).toBe(true);
    expect(behind.y).toBeGreaterThan(24);
    const outside = relocate(region, { x: 200, y: -5 }, none);
    expect(standable(region, outside.x, outside.y, none)).toBe(true);
  });
  it("stays on the cave side when the Warden flag is held and the position is gated", () => {
    expect(relocate(region, { x: 47, y: 24 }, new Set(["flag_ph_warden_defeated"]))).toEqual({ x: 47, y: 24 });
  });
});
