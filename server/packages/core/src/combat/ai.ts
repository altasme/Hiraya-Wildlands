// Battle AI (ENG-009, DES CR-22). Pure: picks one command from `legalActions`, uses only the `ai` RNG stream (for ties).
// Profiles: aggressive (wild Beasts), defensive, elemental. All values are PROPOSED heuristics; the real balance work is
// done with tools/balance_sim. The AI never flees, switches or repositions in VS-1 (CR-22).
import { elementMod, damage, healAmount } from "./formulas.ts";
import { autoTargets, dataFor, legalActions, percents } from "./engine.ts";
import type { BattleState, CardDef, Command, CombatData, LegalAction, Rng, Unit } from "./types.ts";

export type AiProfile = "aggressive" | "defensive" | "elemental";
export const AI_PROFILES: readonly AiProfile[] = ["aggressive", "defensive", "elemental"];

// Rough worth of landing a status, in "HP-equivalents" (same scale as damage).
const STATUS_VALUE: Record<string, number> = {
  status_burn: 10, status_poison: 8, status_stun: 12, status_slow: 4, status_guard: 6, status_empower: 6,
};

interface Option { command: Command; value: number }

/** Expected damage of a card against a target (mean variance), without side effects. */
function expectedDamage(a: Unit, cardId: string, t: Unit, data: CombatData): number {
  const c = data.cards[cardId]!;
  if (c.power <= 0) return 0;
  const mean = Math.floor((data.params.variance_min + data.params.variance_max) / 2);
  return damage({
    power: c.power, atk: a.atk, def: t.def, elementMod: elementMod(data.attackTable, c.element, t.element), variance: mean,
    dealt: percents(a, "damage_dealt", data), taken: percents(t, "damage_taken", data), defending: t.defending ? data.params.defend_percent : null,
  });
}

function effectValue(ef: NonNullable<CardDef["effects"]>[number], holder: Unit, data: CombatData, profile: AiProfile): number {
  if (ef.type === "heal") { const h = healAmount(holder.maxHp, holder.hp, ef.heal_percent); return profile === "defensive" ? h * 2 : h; }
  if (holder.statuses[ef.status]) return 0;                                  // already there: only a refresh
  const def = data.statuses[ef.status];
  let w = STATUS_VALUE[ef.status] ?? 0;
  if (def?.kind === "damage_taken" && profile === "defensive") w *= 2;
  return w;
}

function valueOf(s: BattleState, a: Unit, cardId: string, targets: string[], data: CombatData, profile: AiProfile): number {
  const c = data.cards[cardId]!;
  let v = 0;
  for (const tid of targets) {
    const t = s.units[tid]!;
    if (c.power > 0) {
      const e = expectedDamage(a, cardId, t, data);
      let part = Math.min(e, t.hp) + (e >= t.hp ? 6 : 0);                       // finishing blow bonus
      if (profile === "elemental") part = Math.floor((part * elementMod(data.attackTable, c.element, t.element) ** 2) / 10_000);
      v += part;
    }
    for (const ef of c.effects ?? []) if ((ef.apply_to ?? "target") === "target") v += effectValue(ef, t, data, profile);
  }
  // self / allies effects (D-DES-097) count once, on the Beasts they will reach
  for (const ef of c.effects ?? []) {
    const side = ef.apply_to ?? "target";
    if (side === "target") continue;
    const who = side === "self" ? [a] : (["front", "mid", "back"] as const).flatMap((r) => { const uid = s.rows[a.side][r]; const u = uid ? s.units[uid] : undefined; return u && !u.fainted ? [u] : []; });
    for (const u of who) v += effectValue(ef, u, data, profile);
  }
  return v - 0.15 * c.cost;                                                      // slight preference to save AP
}

/** Possible (card, target) options of the acting Beast, valued by the profile. */
function options(s: BattleState, a: Unit, data: CombatData, profile: AiProfile, legal: LegalAction[]): Option[] {
  const out: Option[] = [];
  for (const act of legal) {
    if (act.type !== "card") continue;
    const cardId = act.cardId;
    const c = data.cards[cardId]!;
    const make = (target?: string): Command => {
      const base = { type: "card" as const, uid: a.uid, cardId, seq: s.seq };
      return target === undefined ? base : { ...base, target };
    };
    if (act.targets === "auto") {
      const t = autoTargets(s, a, c);
      if (t) out.push({ command: make(), value: valueOf(s, a, cardId, t, data, profile) });
    } else {
      for (const tid of act.targets) out.push({ command: make(tid), value: valueOf(s, a, cardId, [tid], data, profile) });
    }
  }
  return out;
}

/**
 * Picks the AI's command for the Beast whose turn it is. Ties are broken with one draw from the `ai` stream per tie, so
 * the choice is a pure function of (state, data, profile, rng). Returns a command carrying the state's `seq`.
 */
/** combo_p1 only (DES saving planner, ported from des_sim.ts): plans this turn and the next two with static card values, may bank AP for a Special, respects cooldowns
 *  and the AP cap, plays a buff before the attacks. Returns the next card of the best plan, or End Turn / Wait when the best plan is to play nothing more. */
function comboCommand(s: BattleState, data: CombatData, profile: AiProfile, legal: LegalAction[]): Command {
  const a = s.units[s.current!]!;
  const used = a.usedList ?? [];
  const opts = options(s, a, data, profile, legal);
  const best = new Map<string, Option>();
  for (const o of opts) { const id = (o.command as { cardId: string }).cardId; const prev = best.get(id); if (!prev || o.value > prev.value) best.set(id, o); }
  const val = (id: string) => best.get(id)?.value ?? Math.max(1, data.cards[id]!.power * 1.2 * 0.8);
  const subsets = (arr: string[]) => arr.reduce((acc: string[][], x) => acc.concat(acc.map((y) => [...y, x])), [[]]);
  const gamma = 0.9, depth0 = 3;
  const rec = (ap: number, cds: Record<string, number>, depth: number): number => {
    if (depth === 0) return 0;
    const avail = a.cards.filter((id) => (cds[id] ?? 0) === 0);
    let bestV = 0;
    for (const sub of subsets(avail)) {
      const c = sub.reduce((x, id) => x + data.cards[id]!.cost, 0); if (c > ap) continue;
      const nc: Record<string, number> = {};
      for (const id of a.cards) nc[id] = sub.includes(id) ? (data.cards[id]!.cooldown ?? 0) : Math.max(0, (cds[id] ?? 0) - 1);
      const v = sub.reduce((x, id) => x + val(id), 0) + gamma * rec(Math.min(a.maxAp, ap - c + data.params.ap_regen), nc, depth - 1);
      if (v > bestV) bestV = v;
    }
    return bestV;
  };
  let bestPlan: string[] = [], bestV = -1e9;
  for (const sub of subsets([...best.keys()])) {
    const c = sub.reduce((x, id) => x + data.cards[id]!.cost, 0); if (c > a.ap) continue;
    const nc: Record<string, number> = {};
    for (const id of a.cards) nc[id] = sub.includes(id) || used.includes(id) ? (data.cards[id]!.cooldown ?? 0) : Math.max(0, (a.cooldowns[id] ?? 0) - 1);
    const tot = sub.reduce((x, id) => x + best.get(id)!.value, 0) + gamma * rec(Math.min(a.maxAp, a.ap - c + data.params.ap_regen), nc, depth0 - 1);
    if (tot > bestV + 1e-9) { bestV = tot; bestPlan = sub; }
  }
  const buff = (id: string) => (data.cards[id]!.effects?.some((e) => e.type === "status" && e.status === "status_empower") ? 1 : 0);
  const order = bestPlan.slice().sort((x, y) => buff(y) - buff(x) || x.localeCompare(y));
  if (order.length) return best.get(order[0]!)!.command;
  return used.length ? { type: "end_turn", uid: a.uid, seq: s.seq } : { type: "wait", uid: a.uid, seq: s.seq };
}

export function chooseCommand(s: BattleState, data0: CombatData, profile: AiProfile, rng: Rng): Command {
  if (s.result || !s.current) throw new Error("no AI turn: the battle is over or nobody is up");
  const data = dataFor(s, data0);
  const a = s.units[s.current]!;
  const legal = legalActions(s, data0);
  if (s.rules === "combo_p1") return comboCommand(s, data, profile, legal);
  const opts = options(s, a, data, profile, legal);
  if (!opts.length) return { type: "wait", uid: a.uid, seq: s.seq };                 // Wait is always legal (D-DES-097)
  const best = Math.max(...opts.map((o) => o.value));
  const top = opts.filter((o) => o.value >= best - 1e-9);
  const pick = top.length === 1 ? top[0]! : top[rng.roll("ai", top.length)]!;
  return pick.command;
}
