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

/** Can a Tamer stand on this tile? In bounds, not blocked, not behind a closed gate, not on an NPC tile. */
export function standable(region: RegionDef, x: number, y: number, flags: ReadonlySet<string>, occupied: readonly { x: number; y: number }[] = []): boolean {
  if (!Number.isInteger(x) || !Number.isInteger(y) || x < 0 || y < 0 || x >= region.size[0] || y >= region.size[1]) return false;
  return !region.blocked.some((r) => inRect(r, x, y)) && !region.gates.some((g) => !flags.has(g.requires_flag) && inRect(g.rect, x, y)) && !occupied.some((o) => o.x === x && o.y === y);
}

/**
 * Where a Tamer whose saved position is no longer standable (the region layout changed, KI-ENG-072) is put: the nearest standable tile that can be walked to from the spawn tile
 * with the gate state the Tamer has (4-directional steps; nearest = fewest tiles from the saved tile, ignoring walls; ties go to the smaller y, then the smaller x). A standable saved
 * position is returned unchanged. A saved tile outside the map starts the search from the nearest map edge tile. Deterministic and pure. PROPOSED rule (D-ENG-080), approved to build by the director 2026-12-23.
 */
export function relocate(region: RegionDef, at: { x: number; y: number }, flags: ReadonlySet<string>, occupied: readonly { x: number; y: number }[] = []): { x: number; y: number } {
  if (standable(region, at.x, at.y, flags, occupied)) return at;
  const [w, h] = region.size;
  const spawn = { x: region.spawn[0], y: region.spawn[1] };
  const seen = new Uint8Array(w * h);
  const queue: number[] = [spawn.y * w + spawn.x];
  seen[queue[0]!] = 1;
  const reach: { x: number; y: number }[] = [];
  for (let i = 0; i < queue.length; i++) {
    const cx = queue[i]! % w, cy = Math.floor(queue[i]! / w);
    reach.push({ x: cx, y: cy });
    for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]] as const) {
      const nx = cx + dx, ny = cy + dy;
      if (nx < 0 || ny < 0 || nx >= w || ny >= h || seen[ny * w + nx] || !standable(region, nx, ny, flags, occupied)) continue;
      seen[ny * w + nx] = 1;
      queue.push(ny * w + nx);
    }
  }
  const from = { x: Math.min(w - 1, Math.max(0, at.x)), y: Math.min(h - 1, Math.max(0, at.y)) };
  let best = spawn, bestD = Infinity;
  for (const p of reach) {
    const d = Math.abs(p.x - from.x) + Math.abs(p.y - from.y);
    if (d < bestD || (d === bestD && (p.y < best.y || (p.y === best.y && p.x < best.x)))) { best = p; bestD = d; }
  }
  return best;
}
