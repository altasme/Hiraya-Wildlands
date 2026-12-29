// Combat types (ENG-008). Specification: documentation/design/combat_rules.md (DES CR-01..CR-23), PROPOSED (D-09).
// Everything here is plain JSON so a battle can be stored and replayed from seed + commands (TECHNICAL_ARCHITECTURE §5).

// ---- content (loaded from /data by the caller; core does no IO) --------------------------------------------------
export type Target = "priority" | "any" | "row_back" | "all_enemies" | "self" | "ally" | "all_allies";
/** `apply_to` (D-DES-097): `target` (default, each target of the card), `self` (the acting Beast) or `allies` (every non-fainted active ally of the actor, the actor included, in row order Front, Mid, Back). */
export type EffectSide = "target" | "self" | "allies";
export type CardEffect = { type: "status"; status: string; apply_to?: EffectSide } | { type: "heal"; heal_percent: number; apply_to?: EffectSide };
export interface CardDef {
  id: string; cost: number; element: string; target: Target; power: number; cooldown?: number; effects?: CardEffect[];
  /** display / data fields (D-DES-097): the engine ignores them */
  type?: string; effect_words?: string[]; species_id?: string; unlock_level?: number;
}
export type StatusKind = "dot" | "skip_turn" | "damage_taken" | "damage_dealt" | "speed";
export interface StatusDef { id: string; kind: StatusKind; percent?: number; duration_turns: number; tick_order?: number }
export interface SpeciesDef {
  id: string; name?: string; element: string; rarity: string;
  base: { hp: number; atk: number; def: number; spd: number };
  growth_tenths: { hp: number; atk: number; def: number; spd: number };
  max_ap: number; exp_yield: number; capture: { base_percent: number };
  /** card list with unlock levels (GDD §6.2); when present, equipped cards are validated against it */
  cards?: { id: string; unlock_level: number }[];
  /** may be offered as the purchased initial Beast (D-23, PROPOSED) */
  starter?: boolean;
}
export interface CombatParams {
  party_size: number; active_slots: number; starting_ap: number; ap_regen: number; max_ap: number;
  switch_ap_cost: number; reposition_ap_cost: number; variance_min: number; variance_max: number;
  defend_percent: number; flee_percent: number;
  /** WILD battles end in a draw when this many rounds have finished without a winner (director F4, D-DES-087; 40). Not applied to NPC, Warden, POI-guard or PvP battles. */
  wild_round_cap: number;
  capture_min: number; capture_max: number; collection_cap: number;
  /** CLIENT-APPROVED tiers [10, 30] (GDD §6.3) */
  harvest_levels: number[];
  exp_divisor: number; exp_to_next: { base: number; per_level_squared: number }; level_cap: number; card_slots: number;
}
export interface CombatData {
  params: CombatParams;
  cards: Record<string, CardDef>;
  statuses: Record<string, StatusDef>;
  species: Record<string, SpeciesDef>;
  /** matrix[attacker][defender] in percent (data/elements/attack_table.json). */
  attackTable: Record<string, Record<string, number>>;
  /** The always-available Basic Attack card id (GDD §8.6). */
}

// ---- randomness ---------------------------------------------------------------------------------------------------
export const RNG_STREAMS = ["combat", "capture", "encounter", "ai", "loot"] as const;
export type RngStreamName = (typeof RNG_STREAMS)[number];
export type RngState = Record<string, [number, number, number, number]>;
/** roll(stream, n) returns an integer in 0..n-1. Tests may pass a scripted implementation. */
export interface Rng { roll(stream: string, n: number): number }

// ---- battle state -------------------------------------------------------------------------------------------------
export type Side = "player" | "enemy";
export type RowName = "front" | "mid" | "back";
export const ROWS: readonly RowName[] = ["front", "mid", "back"];
export type BattleKind = "wild" | "npc" | "pvp";
/** Opt-in TEST rules, fixed per battle (absent = the normal one-card-per-turn rules). combo_p1 = AP_COMBO_v2 with the DES P1 values (several cards per turn). */
export type BattleRules = "combo_p1";

export interface StatusInstance { remaining: number; /** applied during the holder's own turn: skip this turn's countdown */ fresh: boolean }
export interface Unit {
  uid: string; side: Side; speciesId: string; element: string; level: number;
  maxHp: number; hp: number; atk: number; def: number; spd: number; maxAp: number; ap: number;
  cards: string[];
  cooldowns: Record<string, number>;
  usedThisTurn: string | null;
  /** combo_p1 only: the cards this Beast has played in its current turn (each card once per turn) */
  usedList?: string[];
  statuses: Record<string, StatusInstance>;
  defending: boolean;
  everActive: boolean;
  fainted: boolean;
  /** D-DES-095: rounds this Beast was on the field at round start (counting stops at its first faint) and cards/defends it used; both integers, absent in battles saved before the change (read as 0) */
  roundsOnField?: number;
  actions?: number;
  /** for rewards and capture */
  expYield: number;
  captureBase: number;
  /** caller's reference (database Beast id), opaque to the engine */
  ref: string | null;
}
export type Rows = Record<RowName, string | null>;

export interface BattleResult {
  outcome: "victory" | "defeat" | "fled" | "captured" | "draw";
  /** victory or capture only (CR-18): exp each surviving participant receives */
  rewards: { totalExp: number; expEach: number; recipients: string[]; /** D-DES-095: the exact EXP each recipient receives; sums to totalExp. Absent in results stored before the change (use expEach). */ shares?: Array<{ uid: string; exp: number }> } | null;
  captured: { uid: string; speciesId: string; level: number; hp: number } | null;
}
export interface BattleState {
  version: 1;
  kind: BattleKind;
  seq: number;
  round: number;
  units: Record<string, Unit>;
  rows: Record<Side, Rows>;
  /** every uid of the side in party order; reserve = party members not currently in a row */
  party: Record<Side, string[]>;
  /** rows emptied by fainting (or an unusable formation entry); only these are refilled from reserve (CR-01.3, CR-15.2) */
  vacated: Record<Side, RowName[]>;
  order: string[];
  orderIndex: number;
  current: string | null;
  capsules: number;
  collectionFull: boolean;
  /** set only for opt-in test rules; absent in every normal battle (the stored state is then identical to before) */
  rules?: BattleRules;
  rng: RngState;
  result: BattleResult | null;
}

export interface UnitSetup {
  uid: string; speciesId: string; level: number;
  /** current HP; default = full */
  hp?: number;
  /** equipped card ids (at most params.card_slots, each in the species list and unlocked at `level`) */
  cards: string[];
  ref?: string;
}
export interface BattleConfig {
  kind: BattleKind;
  seed: number;
  player: UnitSetup[];
  enemy: UnitSetup[];
  /** uids placed in rows at the start; missing or fainted rows are filled from reserve (CR-01.3) */
  playerFormation: Partial<Record<RowName, string>>;
  enemyFormation: Partial<Record<RowName, string>>;
  capsules?: number;
  collectionFull?: boolean;
  rules?: BattleRules;
}

// ---- commands and events ------------------------------------------------------------------------------------------
export type Command =
  | { type: "card"; seq: number; uid: string; cardId: string; target?: string }
  | { type: "end_turn"; seq: number; uid: string }   // combo_p1 only: ends the turn after at least one card
  | { type: "wait"; seq: number; uid: string }   // D-DES-097: replaces basic_attack and defend; 0 AP, keeps AP
  | { type: "switch"; seq: number; uid: string; reserveUid: string }
  | { type: "reposition"; seq: number; uid: string; toRow: RowName }
  | { type: "capsule"; seq: number; uid: string; target: string }
  | { type: "flee"; seq: number; uid: string };

export type BattleEvent =
  | { type: "round_start"; round: number; order: string[] }
  | { type: "replacement"; uid: string; side: Side; row: RowName }
  | { type: "turn_start"; uid: string }
  | { type: "ap_regen"; uid: string; ap: number }
  | { type: "dot"; uid: string; status: string; damage: number; hp: number }
  | { type: "turn_skipped"; uid: string; status: string }
  | { type: "card_used"; uid: string; cardId: string; cost: number }
  | { type: "damage"; uid: string; source: string; amount: number; hp: number; elementMod: number; variance: number; guarded: boolean; defending: boolean }
  | { type: "heal"; uid: string; amount: number; hp: number }
  | { type: "status_applied"; uid: string; status: string; remaining: number }
  | { type: "status_expired"; uid: string; status: string }
  | { type: "defend"; uid: string }   // legacy: stored logs only, never emitted any more (D-DES-097)
  | { type: "wait"; uid: string; ap: number }
  | { type: "end_turn"; uid: string; ap: number }
  | { type: "switch"; out: string; in: string; row: RowName }
  | { type: "reposition"; uid: string; from: RowName; to: RowName; swappedWith: string | null }
  | { type: "faint"; uid: string }
  | { type: "capture_attempt"; uid: string; target: string; chance: number; roll: number; success: boolean }
  | { type: "flee_attempt"; uid: string; roll: number; success: boolean }
  | { type: "battle_end"; result: BattleResult };

export type ApplyResult =
  | { ok: true; state: BattleState; events: BattleEvent[] }
  | { ok: false; code: string; message: string };

export type LegalAction =
  | { type: "card"; cardId: string; targets: string[] | "auto" }
  | { type: "wait" }
  | { type: "end_turn" }
  | { type: "switch"; reserve: string[] }
  | { type: "reposition"; toRows: RowName[] }
  | { type: "capsule"; targets: string[] }
  | { type: "flee" };
