// Overworld rules (ENG-013a): step validation, step-rate limit, the habitat check with pity and the rarity -> species -> level
// roll (GDD §5.1). Pure and integer-only. Randomness comes only from the `encounter` stream of the Rng passed in.
import type { Rng } from "../combat/types.ts";
import {
  RARITIES, type EncounterState, type HabitatDef, type Rect, type RegionDef, type StepBucket, type StepCheck, type WildRoll,
} from "./types.ts";

export const ENCOUNTER_STREAM = "encounter";

export const inRect = (r: Rect, x: number, y: number): boolean => x >= r[0] && y >= r[1] && x < r[0] + r[2] && y < r[1] + r[3];

export function habitatAt(region: RegionDef, x: number, y: number): string | null {
  for (const z of region.habitat_zones) if (z.rects.some((r) => inRect(r, x, y))) return z.habitat;
  return null;
}

/** Is the move from (fx, fy) to (tx, ty) one legal tile step? Tile steps are 4-directional (PROPOSED, D-ENG-027). */
export function checkStep(region: RegionDef, from: { x: number; y: number }, to: { x: number; y: number }, flags: ReadonlySet<string>, occupied: readonly { x: number; y: number }[] = []): StepCheck {
  if (!Number.isInteger(to.x) || !Number.isInteger(to.y) || to.x < 0 || to.y < 0 || to.x >= region.size[0] || to.y >= region.size[1]) return { ok: false, reason: "out_of_bounds" };
  if (Math.abs(to.x - from.x) + Math.abs(to.y - from.y) !== 1) return { ok: false, reason: "not_adjacent" };
  if (region.blocked.some((r) => inRect(r, to.x, to.y))) return { ok: false, reason: "blocked" };
  if (region.gates.some((g) => !flags.has(g.requires_flag) && inRect(g.rect, to.x, to.y))) return { ok: false, reason: "gated" };
  if (occupied.some((o) => o.x === to.x && o.y === to.y)) return { ok: false, reason: "occupied" };
  return { ok: true };
}

/** A full bucket at `nowMs` (burst_steps steps available). */
export function newStepBucket(region: RegionDef, nowMs: number): StepBucket {
  return { milli: region.movement.burst_steps * 1000, atMs: nowMs };
}

/** Takes one step from the bucket: refills max_steps_per_second steps per second up to burst_steps. A step that finds the bucket empty is refused. */
export function takeStep(bucket: StepBucket, nowMs: number, movement: RegionDef["movement"]): { bucket: StepBucket; allowed: boolean } {
  const cap = movement.burst_steps * 1000;
  const elapsed = Math.max(0, nowMs - bucket.atMs);
  const milli = Math.min(cap, bucket.milli + elapsed * movement.max_steps_per_second);
  if (milli < 1000) return { bucket: { milli, atMs: nowMs }, allowed: false };
  return { bucket: { milli: milli - 1000, atMs: nowMs }, allowed: true };
}

export const freshEncounterState = (): EncounterState => ({ pity: 0, stepsSinceBattle: 0 });
/** Call when a battle has ended: the 4-step quiet period starts again (GDD §5.1). */
export const afterBattle = (s: EncounterState): EncounterState => ({ pity: s.pity, stepsSinceBattle: 0 });

/** The chance of the next check in percent: base + pity per failed check, at most 100. */
export const checkChance = (hab: HabitatDef, s: EncounterState): number => Math.min(100, hab.base_chance_percent + hab.pity_percent * s.pity);

/** One step inside a habitat. Steps inside the quiet period run no check (and add no pity). */
export function encounterCheck(s: EncounterState, hab: HabitatDef, rng: Rng): { state: EncounterState; triggered: boolean; chance: number } {
  if (s.stepsSinceBattle < hab.min_steps_after_battle) return { state: { pity: s.pity, stepsSinceBattle: s.stepsSinceBattle + 1 }, triggered: false, chance: 0 };
  const chance = checkChance(hab, s);
  const triggered = rng.roll(ENCOUNTER_STREAM, 100) < chance;
  return { state: { pity: triggered ? 0 : s.pity + 1, stepsSinceBattle: s.stepsSinceBattle }, triggered, chance };
}

/** Rarity first (weights), then species within that rarity (weights), then level (uniform in level_range). A rarity with weight but no species is skipped. */
export function rollWild(hab: HabitatDef, speciesRarity: Readonly<Record<string, string>>, rng: Rng): WildRoll {
  const usable = RARITIES.map((r) => ({ r, w: hab.rarity_weights[r] ?? 0, sp: hab.species.filter((s) => speciesRarity[s.beast] === r) })).filter((x) => x.w > 0 && x.sp.length > 0);
  if (usable.length === 0) throw new Error(`habitat ${hab.id} has no encounterable species`);
  const pick = <T extends { w: number }>(items: T[]): T => {
    let n = rng.roll(ENCOUNTER_STREAM, items.reduce((a, i) => a + i.w, 0));
    for (const i of items) { if (n < i.w) return i; n -= i.w; }
    return items[items.length - 1]!;
  };
  const rarity = pick(usable);
  const sp = pick(rarity.sp.map((s) => ({ w: s.weight, beast: s.beast })));
  const [lo, hi] = hab.level_range;
  return { beast: sp.beast, level: lo + rng.roll(ENCOUNTER_STREAM, hi - lo + 1), rarity: rarity.r };
}
