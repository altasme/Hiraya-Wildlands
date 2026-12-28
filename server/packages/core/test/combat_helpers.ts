// Shared fixtures for combat tests. Real params, statuses and attack table come from /data (DES values);
// species and cards are small hand-made fixtures that reproduce the CR-0.2 example Beasts.
import { readFileSync } from "node:fs";
import { join } from "node:path";
import {
  applyCommand, createBattle, stateRng, type ApplyResult, type BattleConfig, type BattleEvent, type BattleState, type CardDef, type Command,
  type CombatData, type Rng, type SpeciesDef, type StatusDef,
} from "../src/index.ts";

const DATA = join(import.meta.dirname, "..", "..", "..", "..", "data");
const json = (rel: string) => JSON.parse(readFileSync(join(DATA, rel), "utf8"));

const statusIds = ["burn", "poison", "stun", "guard", "empower", "slow"];
const statuses: Record<string, StatusDef> = Object.fromEntries(statusIds.map((n) => { const s = json(`statuses/status_${n}.json`) as StatusDef; return [s.id, s]; }));

const sp = (id: string, element: string, hp: number, atk: number, def: number, spd: number, extra: Partial<SpeciesDef> = {}): SpeciesDef => ({
  id, element, rarity: "common", base: { hp, atk, def, spd }, growth_tenths: { hp: 30, atk: 8, def: 7, spd: 6 },
  max_ap: 6, exp_yield: 50, capture: { base_percent: 35 }, ...extra,
});
// CR-0.2 example Beasts at level 5/6 (growth zeroed so stats equal the table).
const flat = { hp: 0, atk: 0, def: 0, spd: 0 };
const species: Record<string, SpeciesDef> = Object.fromEntries([
  sp("sp_a", "elem_flora", 52, 13, 10, 12, { growth_tenths: flat }),
  sp("sp_b", "elem_aqua", 50, 12, 11, 9, { growth_tenths: flat }),
  sp("sp_x", "elem_aqua", 54, 12, 10, 12, { growth_tenths: flat }),
  sp("sp_y", "elem_pyro", 48, 14, 9, 15, { growth_tenths: flat }),
  sp("sp_z", "elem_terra", 40, 10, 10, 8, { growth_tenths: flat }),
  sp("sp_slow", "elem_terra", 400, 1, 1, 1, { growth_tenths: flat }),
  sp("sp_dummy", "elem_terra", 9999, 1, 1000, 1, { growth_tenths: flat }),
  sp("sp_wild", "elem_aqua", 52, 5, 5, 3, { growth_tenths: flat, exp_yield: 50, capture: { base_percent: 35 } }),
].map((s) => [s.id, s]));

const card = (id: string, c: Partial<CardDef> & Pick<CardDef, "cost" | "power">): CardDef => ({ id, element: "elem_flora", target: "priority", ...c });
const cards: Record<string, CardDef> = Object.fromEntries([
  card("strike", { cost: 1, power: 6, element: "none" }),   // stands in for the retired Basic Attack (D-DES-097) in fixtures
  card("flora_hit", { cost: 2, power: 12 }),
  card("big3", { cost: 3, power: 10, element: "none" }),
  card("big5", { cost: 5, power: 10, element: "none" }),
  card("guard_self", { cost: 1, power: 0, target: "self", effects: [{ type: "status", status: "status_guard", apply_to: "self" }] }),
  card("burn_spit", { cost: 0, power: 0, element: "elem_pyro", effects: [{ type: "status", status: "status_burn" }] }),
  card("stun_any", { cost: 0, power: 0, target: "any", element: "elem_volt", effects: [{ type: "status", status: "status_stun" }] }),
  card("slow_any", { cost: 0, power: 0, target: "any", element: "elem_aqua", effects: [{ type: "status", status: "status_slow" }] }),
  card("empower_self", { cost: 0, power: 0, target: "self", effects: [{ type: "status", status: "status_empower", apply_to: "self" }] }),
  card("heal25", { cost: 0, power: 0, target: "ally", effects: [{ type: "heal", heal_percent: 25 }] }),
  card("cd2", { cost: 0, power: 5, cooldown: 2, element: "none" }),
  card("hit_all", { cost: 0, power: 5, target: "all_enemies", element: "none" }),
  card("hit_back", { cost: 0, power: 5, target: "row_back", element: "none" }),
  card("hit_any", { cost: 0, power: 5, target: "any", element: "none" }),
  card("nuke", { cost: 0, power: 9999, element: "none" }),
].map((c) => [c.id, c]));

export const DATA_FIXTURE: CombatData = {
  params: json("combat/params.json"),
  cards, statuses, species,
  attackTable: json("elements/attack_table.json").matrix,
};

export const unit = (uid: string, speciesId: string, level = 5, over: { hp?: number; cards?: string[] } = {}) =>
  ({ uid, speciesId, level, cards: (over.cards ?? []).length >= 4 ? over.cards! : [...(over.cards ?? []), "strike"], ...(over.hp !== undefined ? { hp: over.hp } : {}) });

/** Replays scripted draws per stream, then falls back to the seeded stream. Asserts every scripted draw is in range. */
export function scripted(script: Record<string, number[]>, fallback: Rng): Rng {
  const q = Object.fromEntries(Object.entries(script).map(([k, v]) => [k, [...v]]));
  return {
    roll(stream, n) {
      const next = q[stream]?.shift();
      if (next === undefined) return fallback.roll(stream, n);
      if (next < 0 || next >= n) throw new Error(`scripted roll ${next} outside 0..${n - 1} on ${stream}`);
      return next;
    },
  };
}

export function battle(over: Partial<BattleConfig> & Pick<BattleConfig, "player" | "enemy" | "playerFormation" | "enemyFormation">, rng?: Rng) {
  const cfg: BattleConfig = { kind: "npc", seed: 1, ...over };
  return createBattle(cfg, DATA_FIXTURE, rng ? { rng } : {});
}

/** A command without its seq (distributes over the union so each variant keeps its own fields). */
export type NoSeq = Command extends infer C ? (C extends Command ? Omit<C, "seq"> : never) : never;
export function play(state: BattleState, cmd: NoSeq, rng?: Rng): { state: BattleState; events: BattleEvent[] } {
  const r: ApplyResult = applyCommand(state, { ...cmd, seq: state.seq } as Command, DATA_FIXTURE, rng ? { rng } : {});
  if (!r.ok) throw new Error(`command rejected: ${r.code} ${r.message}`);
  return { state: r.state, events: r.events };
}
export function reject(state: BattleState, cmd: NoSeq, rng?: Rng): string {
  const r = applyCommand(state, { ...cmd, seq: state.seq } as Command, DATA_FIXTURE, rng ? { rng } : {});
  return r.ok ? "accepted" : r.code;
}
export const ofType = <T extends BattleEvent["type"]>(events: BattleEvent[], t: T) => events.filter((e): e is Extract<BattleEvent, { type: T }> => e.type === t);
export { stateRng };
