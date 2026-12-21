// Overworld and encounter types (ENG-013a). Plain JSON data; the files in /data are loaded into these by packages/data.
export type Rect = [x: number, y: number, width: number, height: number];
export const RARITIES = ["common", "rare", "epic", "mythic", "legendary"] as const;

export interface HabitatDef {
  id: string;
  base_chance_percent: number;
  pity_percent: number;
  /** no encounter check in this many steps after any battle (GDD §5.1, P: 4) */
  min_steps_after_battle: number;
  level_range: [number, number];
  rarity_weights: Record<string, number>;
  species: { beast: string; weight: number }[];
}

export interface RegionDef {
  id: string;
  name: string;
  size: [width: number, height: number];
  spawn: [x: number, y: number];
  habitat_zones: { habitat: string; rects: Rect[] }[];
  blocked: Rect[];
  /** a gate blocks its tiles until the Tamer has the world flag (e.g. the Cave Gate opens when the Warden is beaten) */
  gates: { id: string; rect: Rect; requires_flag: string }[];
  movement: { max_steps_per_second: number; burst_steps: number };
}

export interface WorldData {
  regions: Record<string, RegionDef>;
  habitats: Record<string, HabitatDef>;
  /** species id -> rarity (from the Beast files) */
  speciesRarity: Record<string, string>;
}

/** Persisted per Tamer (table tamer_world, ENG-013b). */
export interface EncounterState {
  /** failed checks since the last encounter (GDD §5.1 pity) */
  pity: number;
  /** steps taken since the last battle ended, saturating at the habitat's minimum */
  stepsSinceBattle: number;
}

/** Anti speed-hack allowance: a token bucket in thousandths of a step. */
export interface StepBucket { milli: number; atMs: number }

export type StepRejection = "out_of_bounds" | "not_adjacent" | "blocked" | "gated";
export type StepCheck = { ok: true } | { ok: false; reason: StepRejection };
export interface WildRoll { beast: string; level: number; rarity: string }
