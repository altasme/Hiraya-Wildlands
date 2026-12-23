// Overworld service (ENG-013b): validates every reported step against the server's own saved position, the map and a step-rate
// limit, runs the habitat check on the Tamer's persisted `encounter` stream and, on a hit, starts a wild battle through the
// BattleService. The client only reports the tile it moved to; the server decides (CLAUDE.md §4, TECHNICAL_ARCHITECTURE §6).
import { randomInt } from "node:crypto";
import type pg from "pg";
import { BattleError, type BattleContext, type BattleEnded, type BattleService, type BattleView } from "../../battle/src/index.ts";
import {
  afterBattle, checkStep, encounterCheck, habitatAt, inSight, newStepBucket, npcAvailability, npcPlace, poiAvailability, relocate, rollWild, seedStreams, stateRng, takeStep, withinReach,
  DEFAULT_SIGHT_RANGE,
  type AiProfile, type Availability, type BattleConfig, type BattleEvent, type CombatData, type EncounterState, type Facing, type HabitatDef, type NpcDef, type PoiDef, type RegionDef, type RngState,
  type StepBucket, type StepRejection, type UnitSetup, type Used, type WildRoll, type WorldData,
} from "../../core/src/index.ts";
import { formationForBattle, POSITIONS as POSITION_IDS } from "../../collection/src/index.ts";
import { defaultLoadout } from "../../data/src/index.ts";

/** PROPOSED (formation_setup.md §9.5b, needs director approval): an unconfirmed wild encounter expires after 10 minutes. */
export const ENCOUNTER_PENDING_MS = 10 * 60 * 1000;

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
  /** Start battles in 'setup' so the player confirms (or cancels) the formation first (formation_setup.md §2). Default off; the realtime service turns it on. */
  formationSetup?: boolean;
  now?: () => Date;
  /** a fresh 32-bit seed for a new Tamer's encounter stream (tests may script it) */
  newSeed?: () => number;
  /** per-account overrides for tests are not needed: the limit comes from the region file */
}

export interface Position { regionId: string; x: number; y: number }
export type Started = { view: BattleView; events: BattleEvent[] };
export type StepResult =
  | { type: "moved"; x: number; y: number }
  | { type: "rejected"; reason: StepRejection | "too_fast"; x: number; y: number }
  | { type: "encounter"; x: number; y: number; habitat: string; cue: string; wild: WildRoll; battle: Started }
  /** an NPC Tamer saw the Tamer (GDD §5.4): the battle exists already, the client plays the NPC's walk and dialogue first */
  | { type: "challenge"; x: number; y: number; npcId: string; battle: Started };
export type InteractResult =
  | { type: "challenge"; npcId: string; battle: Started }
  | { type: "discovery"; poiId: string; wild: WildRoll; battle: Started };
export interface WorldSnapshot extends Position {
  serverTimeMs: number;
  npcs: { id: string; x: number; y: number; facing: Facing; available: boolean; reason?: string; retryAtMs?: number }[];
  pois: { id: string; x: number; y: number; available: boolean; reason?: string; retryAtMs?: number }[];
}

interface TamerRow { region_id: string; pos_x: number; pos_y: number }
interface WorldRow { encounter_rng: RngState; pity: number; steps_since_battle: number; battle_seen_at: Date | null; wild_resolved: number; guided_state: "pending" | "done" | "skipped"; guided_attempts: number }
type PartyRow = { id: string; species_id: string; level: number; hp: number; equipped_cards: string[] };
/** The player's side for a battle: rows in engine order (active Beasts in position order, then reserve), the saved formation corrected for Beasts that are not battle-ready (D-DES-035). */
type Party = { rows: PartyRow[]; formation: Partial<Record<(typeof POSITION_IDS)[number], string>>; active: string[] };
const NO_PARTY: Party = { rows: [], formation: {}, active: [] };
type Plan = { config: BattleConfig; ai: AiProfile; context: BattleContext | null; /** a wild habitat encounter: persisted until resolved or expired (U1) */ habitat?: string };
const sec = (a: Availability): { available: boolean; reason?: string; retryAtMs?: number } =>
  a.ok ? { available: true } : { available: false, reason: a.reason, ...(a.retryAtMs !== undefined ? { retryAtMs: a.retryAtMs } : {}) };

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
    const region = this.d.world.regions[t.region_id];
    if (region) {
      const to = relocate(region, { x: t.pos_x, y: t.pos_y }, await this.flags(this.d.pool, accountId), this.npcTiles(region, this.now().getTime()));
      if (to.x !== t.pos_x || to.y !== t.pos_y) {
        const fixed = await this.tx((c) => this.lock(c, accountId));   // persists the relocation (KI-ENG-072)
        return { regionId: fixed.region_id, x: fixed.pos_x, y: fixed.pos_y };
      }
    }
    return { regionId: t.region_id, x: t.pos_x, y: t.pos_y };
  }

  /** Position plus where every NPC and discovery point of the region is now and whether this Tamer can use it. */
  async snapshot(accountId: string): Promise<WorldSnapshot> {
    const pos = await this.position(accountId);
    const nowMs = this.now().getTime();
    const flags = await this.flags(this.d.pool, accountId);
    const npcUsed = await this.used(this.d.pool, "npc_state", "npc_id", accountId), poiUsed = await this.used(this.d.pool, "poi_state", "poi_id", accountId, "uses");
    return {
      ...pos, serverTimeMs: nowMs,
      npcs: Object.values(this.d.world.npcs).filter((n) => n.region === pos.regionId).map((n) => {
        const at = npcPlace(n, nowMs);
        return { id: n.id, x: at.x, y: at.y, facing: at.facing, ...sec(npcAvailability(n, npcUsed.get(n.id) ?? NEVER, flags, nowMs)) };
      }),
      pois: Object.values(this.d.world.pois).filter((p) => p.region === pos.regionId).map((p) => ({
        id: p.id, x: p.pos[0], y: p.pos[1], ...sec(poiAvailability(p, poiUsed.get(p.id) ?? NEVER, flags, nowMs)),
      })),
    };
  }

  async hasFlag(accountId: string, key: string): Promise<boolean> {
    return (await this.d.pool.query("SELECT 1 FROM world_flags WHERE account_id = $1 AND key = $2", [accountId, key])).rowCount === 1;
  }
  /** Sets a world flag (idempotent). */
  async setFlag(accountId: string, key: string): Promise<void> {
    await this.d.pool.query("INSERT INTO world_flags (account_id, key) VALUES ($1, $2) ON CONFLICT DO NOTHING", [accountId, key]);
  }

  /** Runs inside the transaction that ends a battle (BattleService.onEnd): a won NPC fight sets its defeat flag and rematch time; a used POI is marked. */
  async onBattleEnd(c: pg.PoolClient, e: BattleEnded): Promise<void> {
    const ctx = e.context;
    if (e.kind === "wild" && (!ctx || "guided" in ctx)) { await this.onWildResolved(c, e, ctx !== null); return; }
    if (!ctx || "guided" in ctx) return;
    if ("npc" in ctx) {
      if (e.result.outcome !== "victory") return;   // a lost fight can be retried at once (CR-19)
      await c.query(
        `INSERT INTO npc_state (account_id, npc_id, defeats, first_defeated_at, last_defeated_at) VALUES ($1, $2, 1, $3, $3)
         ON CONFLICT (account_id, npc_id) DO UPDATE SET defeats = npc_state.defeats + 1, last_defeated_at = $3`, [e.accountId, ctx.npc, e.at]);
      const flag = this.d.world.npcs[ctx.npc]?.on_defeat?.set_flag;
      if (flag) await c.query("INSERT INTO world_flags (account_id, key) VALUES ($1, $2) ON CONFLICT DO NOTHING", [e.accountId, flag]);
    } else if (e.result.outcome !== "fled" && e.result.outcome !== "draw") {   // a POI is used up unless the Tamer ran away from it or the wild fight was a stalemate draw (D-DES-091 a)
      await c.query(
        `INSERT INTO poi_state (account_id, poi_id, uses, last_used_at) VALUES ($1, $2, 1, $3)
         ON CONFLICT (account_id, poi_id) DO UPDATE SET uses = poi_state.uses + 1, last_used_at = $3`, [e.accountId, ctx.poi, e.at]);
    }
  }

  /** The Tamer reports a move to tile (x, y). */
  async step(accountId: string, x: number, y: number): Promise<StepResult> {
    const nowMs = this.now().getTime();
    const out = await this.tx(async (c) => this.stepTx(c, accountId, x, y, nowMs));
    if (!out.plan) return out.result;
    // The step and the roll are committed first; a failure to start the battle loses this one encounter, never the state.
    const battle = await this.d.battles.start(accountId, out.plan.config, out.plan.ai, out.plan.context, this.setupOpts(out.plan));
    return out.after(battle);
  }

  /** The Tamer talks to an NPC Tamer (interact trigger, GDD §5.4). */
  async interactNpc(accountId: string, npcId: string): Promise<InteractResult> {
    const npc = this.d.world.npcs[npcId];
    if (!npc) throw new WorldError("unknown_npc", 404, "no such NPC");
    const nowMs = this.now().getTime();
    const plan = await this.tx(async (c) => {
      const t = await this.lock(c, accountId);
      if (t.region_id !== npc.region) throw new WorldError("too_far", 409, "that NPC is in another region");
      const at = npcPlace(npc, nowMs);
      if (!withinReach({ x: t.pos_x, y: t.pos_y }, at)) throw new WorldError("too_far", 409, "move next to the NPC first");
      await this.expirePending(c, accountId);   // PROPOSED expiry (c): starting an NPC challenge ends a pending wild encounter
      await this.noActiveBattle(c, accountId);
      const av = npcAvailability(npc, (await this.used(c, "npc_state", "npc_id", accountId)).get(npc.id) ?? NEVER, await this.flags(c, accountId), nowMs);
      if (!av.ok) throw new WorldError("npc_unavailable", 409, `this NPC cannot be fought now (${av.reason})`);
      const party = await this.party(c, accountId);
      if (party.rows.length === 0) throw new WorldError("no_beasts", 409, "you need a healthy tamed Beast first");
      const w = await this.worldRow(c, accountId);
      const config = this.npcConfig(npc, party, stateRng(w.encounter_rng).roll("encounter", 2 ** 32));
      await this.saveRng(c, accountId, w.encounter_rng);
      return { config, ai: npc.ai_profile, context: { npc: npc.id } } as Plan;
    });
    return { type: "challenge", npcId, battle: await this.d.battles.start(accountId, plan.config, plan.ai, plan.context, this.setupOpts(plan)) };
  }

  /** The Tamer investigates a discovery point (GDD §5.3). */
  async interactPoi(accountId: string, poiId: string): Promise<InteractResult> {
    const poi = this.d.world.pois[poiId];
    if (!poi) throw new WorldError("unknown_poi", 404, "no such discovery point");
    const nowMs = this.now().getTime();
    const wild: WildRoll = { beast: poi.outcome.beast, level: poi.outcome.level, rarity: this.d.world.speciesRarity[poi.outcome.beast] ?? "common" };
    const plan = await this.tx(async (c) => {
      const t = await this.lock(c, accountId);
      if (t.region_id !== poi.region) throw new WorldError("too_far", 409, "that place is in another region");
      if (!withinReach({ x: t.pos_x, y: t.pos_y }, { x: poi.pos[0], y: poi.pos[1] })) throw new WorldError("too_far", 409, "move next to it first");
      await this.expirePending(c, accountId);   // PROPOSED expiry (c), same for a discovery point
      await this.noActiveBattle(c, accountId);
      const av = poiAvailability(poi, (await this.used(c, "poi_state", "poi_id", accountId, "uses")).get(poi.id) ?? NEVER, await this.flags(c, accountId), nowMs);
      if (!av.ok) throw new WorldError("poi_unavailable", 409, `nothing to find here now (${av.reason})`);
      const party = await this.party(c, accountId);
      if (party.rows.length === 0) throw new WorldError("no_beasts", 409, "you need a healthy tamed Beast first");
      const w = await this.worldRow(c, accountId);
      const config = await this.wildConfig(c, accountId, party, wild, stateRng(w.encounter_rng).roll("encounter", 2 ** 32), poi.outcome.capture_allowed);
      await this.saveRng(c, accountId, w.encounter_rng);
      return { config, ai: "aggressive", context: { poi: poi.id } } as Plan;
    });
    return { type: "discovery", poiId, wild, battle: await this.d.battles.start(accountId, plan.config, plan.ai, plan.context, this.setupOpts(plan)) };
  }

  // ---- internals -------------------------------------------------------------------------------------------------------

  private async tx<T>(fn: (c: pg.PoolClient) => Promise<T>): Promise<T> {
    const c = await this.d.pool.connect();
    try {
      await c.query("BEGIN");
      const r = await fn(c);
      await c.query("COMMIT");
      return r;
    } catch (e) { await c.query("ROLLBACK").catch(() => undefined); throw e; } finally { c.release(); }
  }

  private async lock(c: pg.PoolClient, accountId: string): Promise<TamerRow> {
    const t = (await c.query<TamerRow>("SELECT region_id, pos_x, pos_y FROM tamers WHERE account_id = $1 FOR UPDATE", [accountId])).rows[0];
    if (!t) throw new WorldError("no_tamer", 404, "create a Tamer first");
    const region = this.d.world.regions[t.region_id];
    if (!region) throw new WorldError("unknown_region", 500, `region ${t.region_id} has no data`);
    // KI-ENG-072: a saved position that the current layout blocks is moved to the nearest standable tile reachable from the spawn (the layout can change between releases).
    const flags = await this.flags(c, accountId);
    const to = relocate(region, { x: t.pos_x, y: t.pos_y }, flags, this.npcTiles(region, this.now().getTime()));
    if (to.x !== t.pos_x || to.y !== t.pos_y) {
      await c.query("UPDATE tamers SET pos_x = $2, pos_y = $3 WHERE account_id = $1", [accountId, to.x, to.y]);
      return { ...t, pos_x: to.x, pos_y: to.y };
    }
    return t;
  }
  private async noActiveBattle(c: pg.PoolClient, accountId: string): Promise<void> {
    if ((await c.query("SELECT 1 FROM battles WHERE account_id = $1 AND status IN ('setup', 'active')", [accountId])).rowCount) throw new WorldError("in_battle", 409, "finish the battle first");
  }
  /** The account's pending wild encounter (created, shown or cancelled, confirmation not open), if any. */
  private async pendingEncounter(c: pg.PoolClient, accountId: string): Promise<{ id: string; habitat: string; created_at: Date } | null> {
    return (await c.query<{ id: string; habitat: string; created_at: Date }>("SELECT id, habitat, created_at FROM battles WHERE account_id = $1 AND status = 'setup' AND phase = 'pending' AND habitat IS NOT NULL", [accountId])).rows[0] ?? null;
  }
  /** Ends a pending wild encounter as `expired`: no rewards, EXP, defeat or counters. PROPOSED rules, formation_setup.md §9.5. */
  private async expirePending(c: pg.PoolClient, accountId: string): Promise<void> {
    await c.query("UPDATE battles SET status = 'expired', phase = NULL, updated_at = now() WHERE account_id = $1 AND status = 'setup' AND phase = 'pending' AND habitat IS NOT NULL", [accountId]);
  }
  private async flags(q: pg.Pool | pg.PoolClient, accountId: string): Promise<Set<string>> {
    return new Set((await q.query<{ key: string }>("SELECT key FROM world_flags WHERE account_id = $1", [accountId])).rows.map((r) => r.key));
  }
  private async used(q: pg.Pool | pg.PoolClient, table: "npc_state" | "poi_state", idCol: "npc_id" | "poi_id", accountId: string, countCol: "defeats" | "uses" = "defeats"): Promise<Map<string, Used>> {
    const lastCol = table === "npc_state" ? "last_defeated_at" : "last_used_at";
    const r = await q.query<{ id: string; n: number; t: Date | null }>(`SELECT ${idCol} AS id, ${countCol} AS n, ${lastCol} AS t FROM ${table} WHERE account_id = $1`, [accountId]);
    return new Map(r.rows.map((x) => [x.id, { count: x.n, lastAtMs: x.t ? x.t.getTime() : null }]));
  }

  /** The Tamer's encounter state, created on first use with an encounter stream seeded from a server-side random seed. */
  private async worldRow(c: pg.PoolClient, accountId: string): Promise<WorldRow> {
    const w = (await c.query<WorldRow>("SELECT encounter_rng, pity, steps_since_battle, battle_seen_at, wild_resolved, guided_state, guided_attempts FROM tamer_world WHERE account_id = $1 FOR UPDATE", [accountId])).rows[0];
    if (w) return w;
    const rng = seedStreams((this.d.newSeed ?? (() => randomInt(0, 2 ** 32)))());
    await c.query("INSERT INTO tamer_world (account_id, encounter_rng) VALUES ($1, $2)", [accountId, rng]);
    return { encounter_rng: rng, pity: 0, steps_since_battle: 0, battle_seen_at: null, wild_resolved: 0, guided_state: "pending", guided_attempts: 0 };
  }
  private async saveRng(c: pg.PoolClient, accountId: string, rng: RngState): Promise<void> {
    await c.query("UPDATE tamer_world SET encounter_rng = $2, updated_at = now() WHERE account_id = $1", [accountId, rng]);
  }

  private npcTiles(region: RegionDef, nowMs: number): { x: number; y: number }[] {
    return Object.values(this.d.world.npcs).filter((n) => n.region === region.id).map((n) => npcPlace(n, nowMs));
  }

  private async stepTx(c: pg.PoolClient, accountId: string, x: number, y: number, nowMs: number): Promise<{ result: StepResult; plan?: Plan; after: (b: Started) => StepResult }> {
    const t = await this.lock(c, accountId);
    const region = this.d.world.regions[t.region_id]!;
    const here = { x: t.pos_x, y: t.pos_y };
    const reject = (reason: StepRejection | "too_fast") => ({ result: { type: "rejected" as const, reason, ...here }, after: () => ({ type: "moved" as const, x, y }) });

    // A pending wild encounter does not stop the Tamer from walking; an open confirmation or a started battle does (formation_setup.md §9).
    const pending = await this.pendingEncounter(c, accountId);
    if ((await c.query("SELECT 1 FROM battles WHERE account_id = $1 AND (status = 'active' OR (status = 'setup' AND phase = 'setup'))", [accountId])).rowCount) throw new WorldError("in_battle", 409, "finish the battle first");
    const flags = await this.flags(c, accountId);
    const check = checkStep(region, here, { x, y }, flags, this.npcTiles(region, nowMs));
    if (!check.ok) return reject(check.reason);
    const taken = takeStep(this.buckets.get(accountId) ?? newStepBucket(region, nowMs), nowMs, region.movement);
    this.buckets.set(accountId, taken.bucket);
    if (!taken.allowed) return reject("too_fast");
    await c.query("UPDATE tamers SET pos_x = $2, pos_y = $3 WHERE account_id = $1", [accountId, x, y]);

    // PROPOSED expiry (a): leaving the habitat zone the encounter was created in ends it. While it stays pending in its zone no new check runs and the counters do not move.
    let holdsEncounter = false;
    if (pending) {
      // PROPOSED expiry (b): 10 minutes without Confirm (also swept by BattleService.expireIdle); the four-step spacing then applies like after any ended encounter.
      if (habitatAt(region, x, y) === pending.habitat && nowMs - pending.created_at.getTime() < ENCOUNTER_PENDING_MS) holdsEncounter = true;
      else await this.expirePending(c, accountId);
    }
    const w = await this.worldRow(c, accountId);
    let state: EncounterState = { pity: w.pity, stepsSinceBattle: w.steps_since_battle };
    // A battle that ended or an encounter that expired since the last step restarts the quiet period; for 2 s after it there is no check and no NPC sight (GDD §5.6).
    const endedAt = (await c.query<{ t: Date | null }>("SELECT max(updated_at) AS t FROM battles WHERE account_id = $1 AND status IN ('ended', 'expired')", [accountId])).rows[0]!.t;
    let seen = w.battle_seen_at;
    if (endedAt && (!seen || endedAt.getTime() > seen.getTime())) { state = afterBattle(state); seen = endedAt; }
    const immune = endedAt !== null && nowMs - endedAt.getTime() < POST_BATTLE_IMMUNITY_MS;

    const rng = w.encounter_rng;
    let plan: Plan | undefined;
    let after: (b: Started) => StepResult = () => ({ type: "moved", x, y });
    const party = immune ? NO_PARTY : await this.party(c, accountId);

    // 1. an NPC Tamer who challenges on sight and sees the Tamer
    if (party.rows.length > 0) {
      const used = await this.used(c, "npc_state", "npc_id", accountId);
      for (const npc of Object.values(this.d.world.npcs)) {
        if (npc.region !== region.id || !npc.challenges_on_sight) continue;
        if (!npcAvailability(npc, used.get(npc.id) ?? NEVER, flags, nowMs).ok) continue;
        if (!inSight(region, npcPlace(npc, nowMs), { x, y }, npc.sight_range ?? DEFAULT_SIGHT_RANGE, flags)) continue;
        if (holdsEncounter) { await this.expirePending(c, accountId); holdsEncounter = false; }   // PROPOSED expiry (c)
        plan = { config: this.npcConfig(npc, party, stateRng(rng).roll("encounter", 2 ** 32)), ai: npc.ai_profile, context: { npc: npc.id } };
        after = (battle) => ({ type: "challenge", x, y, npcId: npc.id, battle });
        break;
      }
    }

    // 2. the habitat check
    const habId = habitatAt(region, x, y);
    const hab = habId ? this.d.world.habitats[habId] : undefined;
    if (holdsEncounter) {
      // the same encounter is still waiting: no new check, no pity or step change, nothing rerolled
    } else if (!plan && hab && !immune) {
      if (party.rows.length > 0) {
        const r = encounterCheck(state, hab, stateRng(rng));
        state = r.state;
        if (r.triggered) {
          const { wild, guided } = await this.rollEncounter(c, accountId, hab, w, rng);
          const seed = stateRng(rng).roll("encounter", 2 ** 32);
          plan = { config: await this.wildConfig(c, accountId, party, wild, seed, true), ai: "aggressive", context: guided ? { guided: true } : null, habitat: hab.id };
          after = (battle) => ({ type: "encounter", x, y, habitat: hab.id, cue: `cue_${hab.id}`, wild, battle });
        }
      }
    } else if (!hab && !immune) {
      state = { pity: state.pity, stepsSinceBattle: state.stepsSinceBattle + 1 };   // steps outside habitats also count towards the quiet period
    }
    await c.query("UPDATE tamer_world SET encounter_rng = $2, pity = $3, steps_since_battle = $4, battle_seen_at = $5, updated_at = now() WHERE account_id = $1", [accountId, rng, state.pity, state.stepsSinceBattle, seen]);
    return { result: { type: "moved", x, y }, ...(plan ? { plan } : {}), after };
  }

  /**
   * The wild Beast for a habitat check that triggered (guided_first_battle_spec.md G3, G4, G6, G7; data/onboarding/onboarding_vs1.json).
   * An account whose guided fight is pending, that owns its tamed starter and is in the guided habitat gets the fixed encounter; otherwise the normal roll,
   * with the level taken from the early band while fewer than `encounters` wild encounters have resolved and the habitat minimum is within the band.
   */
  private async rollEncounter(c: pg.PoolClient, accountId: string, hab: HabitatDef, w: WorldRow, rng: RngState): Promise<{ wild: WildRoll; guided: boolean }> {
    const ob = this.d.world.onboarding;
    if (ob && w.guided_state === "pending" && hab.id === ob.guided_fight.habitat) {
      const starter = (await c.query<{ species_id: string }>("SELECT species_id FROM beasts WHERE account_id = $1 AND obtained_via = 'starter' AND state = 'tamed' LIMIT 1", [accountId])).rows[0];
      const fixed = starter ? ob.guided_fight.by_starter[starter.species_id] : undefined;
      if (fixed) return { wild: { beast: fixed, level: ob.guided_fight.level, rarity: this.d.world.speciesRarity[fixed] ?? "common" }, guided: true };
    }
    const wild = rollWild(hab, this.d.world.speciesRarity, stateRng(rng));
    if (ob && w.wild_resolved < ob.early_band.encounters) {
      const lo = Math.max(ob.early_band.level_min, hab.level_range[0]);
      if (hab.level_range[0] <= ob.early_band.level_max && lo <= ob.early_band.level_max) wild.level = lo + stateRng(rng).roll("encounter", ob.early_band.level_max - lo + 1);
    }
    return { wild, guided: false };
  }

  /** A habitat wild battle ended (inside the ending transaction, so it runs once per battle): the early-band counter moves, and the guided fight is settled (G2, G5). */
  private async onWildResolved(c: pg.PoolClient, e: BattleEnded, guided: boolean): Promise<void> {
    const ob = this.d.world.onboarding;
    const row = (await c.query<{ guided_state: string; guided_attempts: number }>("SELECT guided_state, guided_attempts FROM tamer_world WHERE account_id = $1 FOR UPDATE", [e.accountId])).rows[0];
    if (!row) return;
    let state = row.guided_state, attempts = row.guided_attempts;
    if (guided && state === "pending") {
      if (e.result.outcome === "victory" || e.result.outcome === "captured") state = "done";
      else { attempts += 1; if (attempts >= (ob?.guided_fight.max_attempts ?? 3)) state = "skipped"; }
    }
    await c.query("UPDATE tamer_world SET wild_resolved = wild_resolved + 1, guided_state = $2, guided_attempts = $3, updated_at = now() WHERE account_id = $1", [e.accountId, state, attempts]);
  }

  private setupOpts(plan: Plan): { setup: boolean; persistent?: { habitat: string } } {
    const setup = this.d.formationSetup === true;
    return setup && plan.habitat ? { setup, persistent: { habitat: plan.habitat } } : { setup };
  }

  /** The Tamer's saved formation resolved for a battle (D-DES-035): the saved positions and reserve, corrected for Beasts that are not battle-ready; the auto-fill when nothing is saved. The battle copies it. */
  private async party(c: pg.PoolClient, accountId: string): Promise<Party> {
    await c.query("SELECT complete_due_recoveries($1)", [accountId]);
    const f = await formationForBattle(c, accountId);
    const order = f.order.slice(0, this.d.combat.params.party_size);
    if (order.length === 0) return NO_PARTY;
    const r = await c.query<PartyRow>("SELECT id, species_id, level, hp, equipped_cards FROM beasts WHERE id = ANY($1::uuid[])", [order]);
    const byId = new Map(r.rows.map((b) => [b.id, b]));
    return { rows: order.map((id) => byId.get(id)!), formation: f.formation, active: POSITION_IDS.map((p) => f.formation[p]).filter((x): x is string => !!x) };
  }

  private playerSide(party: Party): Pick<BattleConfig, "player" | "playerFormation"> {
    const player: UnitSetup[] = party.rows.map((b) => ({
      uid: b.id, speciesId: b.species_id, level: b.level, hp: b.hp,
      cards: b.equipped_cards.length > 0 ? b.equipped_cards : defaultLoadout(this.d.combat, b.species_id, b.level),
    }));
    return { player, playerFormation: { ...party.formation } };
  }

  private npcConfig(npc: NpcDef, party: Party, seed: number): BattleConfig {
    const enemy: UnitSetup[] = npc.roster.map((r, i) => ({ uid: `${npc.id}_${i + 1}`, speciesId: r.beast, level: r.level, cards: r.cards }));
    const enemyFormation: BattleConfig["enemyFormation"] = {};
    npc.roster.forEach((r, i) => { enemyFormation[r.slot] = enemy[i]!.uid; });
    return { kind: "npc", seed, ...this.playerSide(this.capped(party, npc.player_party_cap)), enemy, enemyFormation };
  }

  /** NPC battles: the player's active Beasts only (no reserve), at most the NPC's `player_party_cap`, each in the position the player chose. */
  private capped(party: Party, cap: number): Party {
    const keep = new Set(party.active.slice(0, cap));
    const formation: Party["formation"] = {};
    for (const p of POSITION_IDS) if (party.formation[p] && keep.has(party.formation[p]!)) formation[p] = party.formation[p]!;
    return { rows: party.rows.filter((b) => keep.has(b.id)), formation, active: party.active.filter((id) => keep.has(id)) };
  }

  private async wildConfig(c: pg.PoolClient, accountId: string, party: Party, wild: WildRoll, seed: number, captureAllowed: boolean): Promise<BattleConfig> {
    const caps = (await c.query<{ qty: string }>("SELECT qty FROM inventory WHERE account_id = $1 AND item_id = $2", [accountId, ESSENCE_CAPSULE_ITEM])).rows[0];
    const owned = Number((await c.query<{ n: string }>("SELECT count(*) AS n FROM beasts WHERE account_id = $1", [accountId])).rows[0]!.n);
    return {
      kind: "wild", seed, ...this.playerSide(party),
      enemy: [{ uid: "wild_1", speciesId: wild.beast, level: wild.level, cards: defaultLoadout(this.d.combat, wild.beast, wild.level) }],
      enemyFormation: { front: "wild_1" },
      capsules: captureAllowed ? Math.min(Number(caps?.qty ?? 0), 99) : 0, collectionFull: owned >= this.d.combat.params.collection_cap,
    };
  }
}

const NEVER: Used = { count: 0, lastAtMs: null };
export { BattleError };
export type { PoiDef };
