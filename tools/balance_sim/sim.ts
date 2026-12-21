// Balance simulator (ENG-009c): plays many battles between AI-controlled teams on the real engine and the real /data.
// Results are PROPOSED-value evidence for DES, not decisions. Deterministic: same data + options = same numbers.
import { applyCommand, chooseCommand, createBattle, stateRng, type AiProfile, type CombatData, type RowName, type UnitSetup } from "../../server/packages/core/src/index.ts";
import { defaultLoadout } from "../../server/packages/data/src/index.ts";

export interface TeamSpec { species: string[]; level: number }
export interface SimOptions { runs: number; seed: number; roundCap?: number; profileA?: AiProfile; profileB?: AiProfile }
export interface SimResult { runs: number; winsA: number; winsB: number; draws: number; avgRounds: number; /** A's win rate, a draw counts 0.5 */ rateA: number }

const FRONT_TO_BACK: RowName[] = ["front", "mid", "back"];
const setups = (data: CombatData, t: TeamSpec, prefix: string): UnitSetup[] =>
  t.species.map((s, i) => ({ uid: `${prefix}${i}`, speciesId: s, level: t.level, cards: defaultLoadout(data, s, t.level) }));
const formation = (n: number, prefix: string) => Object.fromEntries(FRONT_TO_BACK.slice(0, Math.min(3, n)).map((r, i) => [r, `${prefix}${i}`]));

/** One battle. Returns the winner side, or null for a draw (the round cap was reached). */
export function playOne(data: CombatData, a: TeamSpec, b: TeamSpec, seed: number, opts: Pick<SimOptions, "roundCap" | "profileA" | "profileB"> = {}): { winner: "player" | "enemy" | null; rounds: number } {
  const cap = opts.roundCap ?? 60;
  let { state } = createBattle({
    kind: "npc", seed, player: setups(data, a, "a"), enemy: setups(data, b, "b"),
    playerFormation: formation(a.species.length, "a"), enemyFormation: formation(b.species.length, "b"),
  }, data);
  const rng = stateRng(state.rng);
  while (!state.result) {
    if (state.round > cap) return { winner: null, rounds: cap };
    const side = state.units[state.current!]!.side;
    const r = applyCommand(state, chooseCommand(state, data, side === "player" ? (opts.profileA ?? "aggressive") : (opts.profileB ?? "aggressive"), rng), data);
    if (!r.ok) throw new Error(`AI command rejected: ${r.code} ${r.message}`);
    state = r.state;
  }
  const out = state.result.outcome;
  if (out !== "victory" && out !== "defeat") throw new Error(`unexpected outcome ${out}`);
  return { winner: out === "victory" ? "player" : "enemy", rounds: state.round };
}

export function simulate(data: CombatData, a: TeamSpec, b: TeamSpec, o: SimOptions): SimResult {
  let winsA = 0, winsB = 0, draws = 0, rounds = 0;
  for (let i = 0; i < o.runs; i++) {
    const r = playOne(data, a, b, (Math.imul(o.seed, 1_000_003) + i) >>> 0, o);
    rounds += r.rounds;
    if (r.winner === "player") winsA++; else if (r.winner === "enemy") winsB++; else draws++;
  }
  return { runs: o.runs, winsA, winsB, draws, avgRounds: rounds / o.runs, rateA: (winsA + draws / 2) / o.runs };
}

/** 1v1 win-rate matrix: row Beast vs column Beast at one level. */
export function roster(data: CombatData, level: number, o: SimOptions): { ids: string[]; rate: Record<string, Record<string, number>> } {
  const ids = Object.keys(data.species).sort();
  const rate: Record<string, Record<string, number>> = {};
  for (const x of ids) {
    rate[x] = {};
    for (const y of ids) if (x !== y) rate[x]![y] = simulate(data, { species: [x], level }, { species: [y], level }, o).rateA;
  }
  return { ids, rate };
}
