// Beast progression rules (ENG-016): what a battle changes on a Beast, which cards it can equip, and when it may be harvested.
// Pure and integer-only. The EXP/level loop itself is `awardExp` (combat formulas, CR-18).
import { awardExp, statsAt } from "../combat/formulas.ts";
import type { CombatParams, SpeciesDef } from "../combat/types.ts";

export interface BeastProgress { level: number; exp: number; hp: number }

/** After a battle: current HP is the HP the unit ended with; EXP (if the Beast shared in the rewards) can raise its level (GDD §6.2). */
export function beastAfterBattle(sp: SpeciesDef, b: BeastProgress, finalHp: number, expGained: number, p: Pick<CombatParams, "exp_to_next" | "level_cap">): BeastProgress {
  const maxHp = statsAt(sp, b.level).hp;
  const r = awardExp(sp, { level: b.level, exp: b.exp, hp: Math.max(0, Math.min(finalHp, maxHp)), maxHp }, expGained, p);
  return { level: r.level, exp: r.exp, hp: r.hp };
}

/** Cards the Beast has unlocked at its level, in unlock order (GDD §6.2: species-defined levels). */
export function unlockedCards(sp: SpeciesDef, level: number): string[] {
  return (sp.cards ?? []).filter((c) => c.unlock_level <= level).sort((a, b) => a.unlock_level - b.unlock_level).map((c) => c.id);
}

export type EquipError = "too_many_cards" | "duplicate_card" | "card_locked";
/** Is this a legal equipped set? At most `card_slots` cards, each unlocked, none twice. */
export function checkEquip(sp: SpeciesDef, level: number, cards: readonly string[], cardSlots: number): EquipError | null {
  if (cards.length > cardSlots) return "too_many_cards";
  if (new Set(cards).size !== cards.length) return "duplicate_card";
  const open = new Set(unlockedCards(sp, level));
  return cards.every((c) => open.has(c)) ? null : "card_locked";
}

/**
 * Harvest tier of a Beast (GDD §6.3, CLIENT-APPROVED tiers 10 and 30, P interpretation D-11): level 10 to 29 takes the Level 10 reward,
 * level 30 takes the Level 30 reward (always the highest tier reached); below 10 the Beast cannot be harvested.
 */
export function harvestTier(level: number, tiers: readonly number[]): number | null {
  const reached = tiers.filter((t) => level >= t);
  return reached.length > 0 ? Math.max(...reached) : null;
}
/** The next tier above the Beast and how many levels remain, for the confirmation screen (GDD §6.5). */
export function nextHarvestTier(level: number, tiers: readonly number[]): { tier: number; levelsRemaining: number } | null {
  const above = tiers.filter((t) => t > level);
  if (above.length === 0) return null;
  const tier = Math.min(...above);
  return { tier, levelsRemaining: tier - level };
}
