// Overworld service (ENG-013b): validates every reported step against the server's own saved position, the map and a step-rate
// limit, runs the habitat check on the Tamer's persisted `encounter` stream and, on a hit, starts a wild battle through the
// BattleService. The client only reports the tile it moved to; the server decides (CLAUDE.md §4, TECHNICAL_ARCHITECTURE §6).
import { randomInt } from "node:crypto";
import type pg from "pg";
import { BattleError, type BattleService, type BattleView } from "../../battle/src/index.ts";
import {
  afterBattle, checkStep, encounterCheck, freshEncounterState, habitatAt, newStepBucket, rollWild, seedStreams, stateRng, takeStep,
  type BattleConfig, type BattleEvent, type CombatData, type EncounterState, type RngState, type StepBucket, type StepRejection, type UnitSetup, type WildRoll, type WorldData,
} from "../../core/src/index.ts";
import { defaultLoadout } from "../../data/src/index.ts";

export class WorldError extends Error {
  readonly code: string;
  readonly status: number;
  constructor(code: string, status: number, message: string) {
    super(message);
    this.code = code;
    this.status = status;
  }
}

/** After a battle the Tamer gets this long with no encounter check (GDD §5.6, P: 2 s). */
export const POST_BATTLE_IMMUNITY_MS = 2000;
export const ESSENCE_CAPSULE_ITEM = "item_essence_capsule";

export interface WorldDeps {
  pool: pg.Pool;
  world: WorldData;
  combat: CombatData;
  battles: BattleService;
  now?: () => Date;
  /** a fresh 32-bit seed for a new Tamer's encounter stream (tests may script it) */
  newSeed?: () => number;
  /** per-account overrides for tests are not needed: the limit comes from the region file */
}

export interface Position { regionId: string; x: number; y: number }
export type StepResult =
  | { type: "moved"; x: number; y: number }
  | { type: "rejected"; reason: StepRejection | "too_fast"; x: number; y: number }
  | { type: "encounter"; x: number; y: number; habitat: string; cue: string; wild: WildRoll; battle: { view: BattleView; events: BattleEvent[] } };

interface TamerRow { region_id: string; pos_x: number; pos_y: number }
interface WorldRow { encounter_rng: RngState; pity: number; steps_since_battle: number; battle_seen_at: Date | null }

export class WorldService {
  private readonly d: WorldDeps;
  private readonly now: () => Date;
  /** Step-rate buckets live in memory: one realtime process (KI-ENG-018). A restart gives each Tamer a full burst. */
  private readonly buckets = new Map<string, StepBucket>();

  constructor(d: WorldDeps) {
    this.d = d;
    this.now = d.now ?? (() => new Date());
  }

  async position(accountId: string): Promise<Position> {
    const r = await this.d.pool.query<TamerRow>("SELECT region_id, pos_x, pos_y FROM tamers WHERE account_id = $1", [accountId]);
    const t = r.rows[0];
    if (!t) throw new WorldError("no_tamer", 404, "create a Tamer first");
    return { regionId: t.region_id, x: t.pos_x, y: t.pos_y };
  }

  async hasFlag(accountId: string, key: string): Promise<boolean> {
    return (await this.d.pool.query("SELECT 1 FROM world_flags WHERE account_id = $1 AND key = $2", [accountId, key])).rowCount === 1;
  }
  /** Sets a world flag (idempotent). Callers: NPC and POI results (ENG-014). */
  async setFlag(accountId: string, key: string): Promise<void> {
    await this.d.pool.query("INSERT INTO world_flags (account_id, key) VALUES ($1, $2) ON CONFLICT DO NOTHING", [accountId, key]);
  }

  /** The Tamer reports a move to tile (x, y). */
  async step(accountId: string, x: number, y: number): Promise<StepResult> {
    const nowMs = this.now().getTime();
    const c = await this.d.pool.connect();
    let plan: { result: StepResult; start?: { config: BattleConfig; habitat: string; wild: WildRoll } };
    try {
      await c.query("BEGIN");
      plan = await this.stepTx(c, accountId, x, y, nowMs);
      await c.query("COMMIT");
    } catch (e) { await c.query("ROLLBACK").catch(() => undefined); throw e; } finally { c.release(); }
    if (!plan.start) return plan.result;
    // The step and the roll are committed first; a failure to start the battle loses this one encounter, never the state.
    const { config, habitat, wild } = plan.start;
    const battle = await this.d.battles.start(accountId, config);
    return { type: "encounter", x, y, habitat, cue: `cue_${habitat}`, wild, battle };
  }

  private async stepTx(c: pg.PoolClient, accountId: string, x: number, y: number, nowMs: number) {
    const t = (await c.query<TamerRow>("SELECT region_id, pos_x, pos_y FROM tamers WHERE account_id = $1 FOR UPDATE", [accountId])).rows[0];
    if (!t) throw new WorldError("no_tamer", 404, "create a Tamer first");
    const region = this.d.world.regions[t.region_id];
    if (!region) throw new WorldError("unknown_region", 500, `region ${t.region_id} has no data`);
    const here = { x: t.pos_x, y: t.pos_y };
    const reject = (reason: StepRejection | "too_fast") => ({ result: { type: "rejected" as const, reason, ...here } });

    if ((await c.query("SELECT 1 FROM battles WHERE account_id = $1 AND status = 'active'", [accountId])).rowCount) throw new WorldError("in_battle", 409, "finish the battle first");
    const flags = new Set((await c.query<{ key: string }>("SELECT key FROM world_flags WHERE account_id = $1", [accountId])).rows.map((r) => r.key));
    const check = checkStep(region, here, { x, y }, flags);
    if (!check.ok) return reject(check.reason);
    const taken = takeStep(this.buckets.get(accountId) ?? newStepBucket(region, nowMs), nowMs, region.movement);
    this.buckets.set(accountId, taken.bucket);
    if (!taken.allowed) return reject("too_fast");
    await c.query("UPDATE tamers SET pos_x = $2, pos_y = $3 WHERE account_id = $1", [accountId, x, y]);

    // Encounter state: created on first use, with an encounter stream seeded from a server-side random seed.
    let w = (await c.query<WorldRow>("SELECT encounter_rng, pity, steps_since_battle, battle_seen_at FROM tamer_world WHERE account_id = $1 FOR UPDATE", [accountId])).rows[0];
    if (!w) {
      const rng = seedStreams((this.d.newSeed ?? (() => randomInt(0, 2 ** 32)))());
      await c.query("INSERT INTO tamer_world (account_id, encounter_rng) VALUES ($1, $2)", [accountId, rng]);
      w = { encounter_rng: rng, pity: 0, steps_since_battle: 0, battle_seen_at: null };
    }
    let state: EncounterState = { pity: w.pity, stepsSinceBattle: w.steps_since_battle };
    // A battle that ended since the last step restarts the quiet period; for 2 s after it there is no check at all.
    const endedAt = (await c.query<{ t: Date | null }>("SELECT max(updated_at) AS t FROM battles WHERE account_id = $1 AND status = 'ended'", [accountId])).rows[0]!.t;
    let seen = w.battle_seen_at;
    if (endedAt && (!seen || endedAt.getTime() > seen.getTime())) { state = afterBattle(state); seen = endedAt; }
    const immune = endedAt !== null && nowMs - endedAt.getTime() < POST_BATTLE_IMMUNITY_MS;

    const habId = habitatAt(region, x, y);
    const hab = habId ? this.d.world.habitats[habId] : undefined;
    let start: { config: BattleConfig; habitat: string; wild: WildRoll } | undefined;
    const rng = w.encounter_rng;
    if (hab && !immune) {
      const party = await this.party(c, accountId);
      if (party.length > 0) {
        const r = encounterCheck(state, hab, stateRng(rng));
        state = r.state;
        if (r.triggered) {
          const wild = rollWild(hab, this.d.world.speciesRarity, stateRng(rng));
          const seed = stateRng(rng).roll("encounter", 2 ** 32);
          start = { config: await this.wildConfig(c, accountId, party, wild, seed), habitat: hab.id, wild };
        }
      }
    } else if (!hab && !immune) {
      state = { pity: state.pity, stepsSinceBattle: state.stepsSinceBattle + 1 };   // steps outside habitats also count towards the quiet period
    }
    await c.query("UPDATE tamer_world SET encounter_rng = $2, pity = $3, steps_since_battle = $4, battle_seen_at = $5, updated_at = now() WHERE account_id = $1", [accountId, rng, state.pity, state.stepsSinceBattle, seen]);
    return { result: { type: "moved" as const, x, y }, ...(start ? { start } : {}) };
  }

  /** Battle-ready Beasts: tamed and not fainted, oldest first, at most party_size. Which Beasts form the party is a Tamer choice later (KI-ENG-021). */
  private async party(c: pg.PoolClient, accountId: string) {
    const r = await c.query<{ id: string; species_id: string; level: number; hp: number; equipped_cards: string[] }>(
      "SELECT id, species_id, level, hp, equipped_cards FROM beasts WHERE account_id = $1 AND state = 'tamed' AND hp > 0 ORDER BY created_at, id LIMIT $2",
      [accountId, this.d.combat.params.party_size]);
    return r.rows;
  }

  private async wildConfig(c: pg.PoolClient, accountId: string, party: Awaited<ReturnType<WorldService["party"]>>, wild: WildRoll, seed: number): Promise<BattleConfig> {
    const player: UnitSetup[] = party.map((b) => ({
      uid: b.id, speciesId: b.species_id, level: b.level, hp: b.hp,
      cards: b.equipped_cards.length > 0 ? b.equipped_cards : defaultLoadout(this.d.combat, b.species_id, b.level),
    }));
    const caps = (await c.query<{ qty: string }>("SELECT qty FROM inventory WHERE account_id = $1 AND item_id = $2", [accountId, ESSENCE_CAPSULE_ITEM])).rows[0];
    const owned = Number((await c.query<{ n: string }>("SELECT count(*) AS n FROM beasts WHERE account_id = $1", [accountId])).rows[0]!.n);
    const rows = ["front", "mid", "back"] as const;
    const formation: BattleConfig["playerFormation"] = {};
    rows.forEach((row, i) => { if (player[i]) formation[row] = player[i]!.uid; });
    return {
      kind: "wild", seed, player, playerFormation: formation,
      enemy: [{ uid: "wild_1", speciesId: wild.beast, level: wild.level, cards: defaultLoadout(this.d.combat, wild.beast, wild.level) }],
      enemyFormation: { front: "wild_1" },
      capsules: Math.min(Number(caps?.qty ?? 0), 99), collectionFull: owned >= this.d.combat.params.collection_cap,
    };
  }
}

export { BattleError };
