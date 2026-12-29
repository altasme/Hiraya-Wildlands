// Opt-in TEST rules "combo_p1" (Director: "Test P1 combos"): AP_COMBO_v2 (several cards per turn) with the DES P1 values.
// PROPOSED, not approved. Nothing here touches the live card files: the values are applied as an overlay only inside a battle whose state says rules = "combo_p1".
// Source of the numbers: documentation/design/combat/ap_combo_repricing_proposal.md (DES), section 3.
import type { CombatData } from "./types.ts";

export const COMBO_P1_AP_CAP = 4;
/** card id -> [new cost (omit = unchanged), new power]. Cards with power 0, heal percentages, statuses and durations are unchanged. */
export const COMBO_P1_CARDS: Record<string, { cost?: number; power: number; was: number }> = {
  card_leaf_dart: { power: 7, was: 9 }, card_horn_ram: { power: 7, was: 9 }, card_petal_slap: { power: 7, was: 9 }, card_plate_bash: { power: 7, was: 9 },
  card_star_mote: { power: 7, was: 9 }, card_static_bite: { power: 7, was: 9 }, card_tail_lash: { power: 7, was: 9 },
  card_venom_spit: { power: 6, was: 8 },
  card_echo_plate: { power: 5, was: 6 }, card_mud_guard: { power: 5, was: 6 },
  card_fang_strike: { power: 7, was: 8 }, card_ground_stomp: { power: 9, was: 10 },
  card_splash_dash: { power: 12, was: 14 }, card_veil_pierce: { power: 10, was: 12 },
  card_murk_charge: { power: 8, was: 10 }, card_murk_spray: { power: 8, was: 10 },
  card_rile_up: { power: 8, was: 9 }, card_shock_coil: { power: 7, was: 8 },
  // the 8 signatures: cost 4 -> 3, power x0.85, cooldown 2 unchanged
  card_verdant_tempest: { cost: 3, power: 9, was: 11 }, card_seismic_ruin: { cost: 3, power: 10, was: 12 }, card_venomous_eclipse: { cost: 3, power: 17, was: 20 },
  card_breaker_crest: { cost: 3, power: 10, was: 12 }, card_stormcoil: { cost: 3, power: 12, was: 14 }, card_miasma_bloom: { cost: 3, power: 6, was: 7 },
  card_starfall_sigil: { cost: 3, power: 11, was: 13 }, card_bastion_protocol: { cost: 3, power: 0, was: 0 },
};

const cache = new WeakMap<CombatData, CombatData>();
/** A copy of the data with the P1 values. Pure; cached per input object. */
export function comboData(data: CombatData): CombatData {
  const hit = cache.get(data); if (hit) return hit;
  const cards = { ...data.cards };
  for (const [id, v] of Object.entries(COMBO_P1_CARDS)) { const c = cards[id]; if (c) cards[id] = { ...c, power: v.power, ...(v.cost !== undefined ? { cost: v.cost } : {}) }; }
  const species = Object.fromEntries(Object.entries(data.species).map(([k, s]) => [k, { ...s, max_ap: Math.min(s.max_ap, COMBO_P1_AP_CAP) }]));
  const out: CombatData = { ...data, cards, species, params: { ...data.params, max_ap: Math.min(data.params.max_ap, COMBO_P1_AP_CAP) } };
  cache.set(data, out); return out;
}
