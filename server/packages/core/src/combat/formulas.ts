// Pure combat formulas (ENG-008). combat_rules.md CR-03, CR-09..CR-12, CR-16, CR-18, CR-23. Integer math only.
import type { CombatParams, SpeciesDef, StatusDef } from "./types.ts";

/** GDD §4.3: stat(L) = base + floor(growth_tenths × (L − 1) / 10). */
export function statAt(base: number, growthTenths: number, level: number): number {
  return base + Math.floor((growthTenths * (level - 1)) / 10);
}
export function statsAt(sp: SpeciesDef, level: number): { hp: number; atk: number; def: number; spd: number } {
  return {
    hp: statAt(sp.base.hp, sp.growth_tenths.hp, level), atk: statAt(sp.base.atk, sp.growth_tenths.atk, level),
    def: statAt(sp.base.def, sp.growth_tenths.def, level), spd: statAt(sp.base.spd, sp.growth_tenths.spd, level),
  };
}

/** CR-09. A card element of "none" is always neutral (GDD §7.5). */
export function elementMod(table: Record<string, Record<string, number>>, attacker: string, defender: string): number {
  if (attacker === "none") return 100;
  const m = table[attacker]?.[defender];
  if (m === undefined) throw new Error(`attack table has no entry ${attacker} -> ${defender}`);
  return m;
}

export interface DamageInput {
  power: number; atk: number; def: number; elementMod: number; variance: number;
  /** percents of the attacker's damage_dealt statuses (e.g. Empower 120), in order */
  dealt: number[];
  /** percents of the defender's damage_taken statuses (e.g. Guard 70), in order */
  taken: number[];
  /** defend_percent when the defender is Defending */
  defending: number | null;
}
/** CR-10: floor at every step, then one final max(1, ...). */
export function damage(i: DamageInput): number {
  let v = Math.floor((i.power * i.atk) / Math.max(1, i.def));
  v = Math.floor((v * i.elementMod) / 100);
  v = Math.floor((v * i.variance) / 100);
  for (const p of i.dealt) v = Math.floor((v * p) / 100);
  for (const p of i.taken) v = Math.floor((v * p) / 100);
  if (i.defending !== null) v = Math.floor((v * i.defending) / 100);
  return Math.max(1, v);
}

/** CR-11: damage over time per tick, at least 1. */
export function dotDamage(maxHp: number, percent: number): number {
  return Math.max(1, Math.floor((maxHp * percent) / 100));
}
export function effectiveSpeed(spd: number, speedPercents: number[]): number {
  let v = spd;
  for (const p of speedPercents) v = Math.floor((v * p) / 100);
  return v;
}
/** CR-23 */
export function healAmount(maxHp: number, hp: number, percent: number): number {
  return Math.min(maxHp - hp, Math.floor((maxHp * percent) / 100));
}

/** CR-16 */
export function captureChance(base: number, hp: number, maxHp: number, p: Pick<CombatParams, "capture_min" | "capture_max">): number {
  const hpPercent = Math.floor((100 * hp) / maxHp);
  const raw = Math.floor((base * (200 - hpPercent)) / 100);
  return Math.min(p.capture_max, Math.max(p.capture_min, raw));
}

/** CR-18 */
export function expPerEnemy(level: number, expYield: number, divisor: number): number {
  return Math.floor((level * expYield) / divisor);
}
export function expToNext(level: number, p: Pick<CombatParams, "exp_to_next">): number {
  return p.exp_to_next.base + p.exp_to_next.per_level_squared * level * level;
}

export interface Progress { level: number; exp: number; hp: number; maxHp: number }
/**
 * CR-18 levelling: loop while exp >= exp_to_next, stop at level_cap. [new P N12] current HP rises by the max-HP gain;
 * a fainted Beast (hp 0) stays at 0. At the cap, exp is set to 0 (no further progress; ENG assumption, KI-ENG-014).
 */
export function awardExp(sp: SpeciesDef, cur: Progress, gained: number, p: Pick<CombatParams, "exp_to_next" | "level_cap">): Progress {
  let { level, exp, hp, maxHp } = cur;
  exp += gained;
  while (level < p.level_cap && exp >= expToNext(level, p)) {
    exp -= expToNext(level, p);
    level += 1;
    const newMax = statsAt(sp, level).hp;
    if (hp > 0) hp += newMax - maxHp;
    maxHp = newMax;
  }
  if (level >= p.level_cap) exp = 0;
  return { level, exp, hp, maxHp };
}

export function statusPercent(def: StatusDef): number {
  return def.percent ?? 0;
}
