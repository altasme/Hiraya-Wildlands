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

export type Facing = "up" | "down" | "left" | "right";
export type RematchRule = { mode: "once" } | { mode: "cooldown"; cooldown_seconds: number };
export interface NpcDef {
  id: string; name: string; region: string; pos: [number, number]; facing: Facing;
  challenges_on_sight: boolean; sight_range?: number;
  patrol?: { route: [number, number][]; step_ms: number };
  roster: { beast: string; level: number; slot: "front" | "mid" | "back"; cards: string[] }[];
  player_party_cap: number; ai_profile: "aggressive" | "defensive" | "elemental";
  requires_flag?: string; rematch: RematchRule; on_defeat?: { set_flag?: string };
}
export interface PoiDef {
  id: string; name: string; region: string; pos: [number, number]; requires_flag?: string;
  outcome: { kind: "wild_encounter"; beast: string; level: number; capture_allowed: boolean };
  repeat: RematchRule;
}
/** What the server remembers per Tamer about one NPC or POI: how many times, and when last. */
export interface Used { count: number; lastAtMs: number | null }

export interface WorldData {
  regions: Record<string, RegionDef>;
  npcs: Record<string, NpcDef>;
  pois: Record<string, PoiDef>;
  habitats: Record<string, HabitatDef>;
  /** species id -> rarity (from the Beast files) */
  speciesRarity: Record<string, string>;
  /** guided first fight and early level band (data/onboarding/onboarding_vs1.json); absent: every encounter rolls normally */
  onboarding?: OnboardingDef;
}

export interface OnboardingDef {
  id: string;
  guided_fight: { habitat: string; level: number; max_attempts: number; by_starter: Record<string, string> };
  early_band: { encounters: number; level_min: number; level_max: number };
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

export type StepRejection = "out_of_bounds" | "not_adjacent" | "blocked" | "gated" | "occupied";
export type StepCheck = { ok: true } | { ok: false; reason: StepRejection };
export interface WildRoll { beast: string; level: number; rarity: string }
