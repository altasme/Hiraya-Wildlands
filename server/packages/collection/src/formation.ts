// Saved formation and its server-side rules (D-DES-035; documentation/design/ux/formation_setup.md §3-§5).
// - The player arranges up to 3 active Beasts (front, mid, back; one each) and an ordered reserve BEFORE combat and saves it.
// - Saving is refused once combat has begun (`formation_locked`; an encounter that is only pending or in confirmation does not lock the saved default): the lock lives in the database, not in client controls.
// - A battle copies the resolved formation into its own config; combat never writes this table. Faint/refill/Switch change only the battle.
// - Position ids come from POSITIONS so a later stage can add positions; VS-1 has exactly front, mid, back and no position bonuses.
import type pg from "pg";

export const POSITIONS = ["front", "mid", "back"] as const;
export type PositionId = (typeof POSITIONS)[number];
export const RESERVE_MAX = 3;
export const PARTY_MAX = 6;

export class FormationError extends Error {
  readonly code: string;
  readonly status: number;
  constructor(code: string, message: string, status = 400) { super(message); this.name = "FormationError"; this.code = code; this.status = status; }
}

export interface FormationBeast { id: string; speciesId: string; level: number; hp: number; ready: boolean }
export interface FormationInput { positions: Partial<Record<PositionId, string | null>>; reserve: string[]; expectedVersion?: number }
export interface FormationView {
  positions: Record<PositionId, string | null>;
  reserve: string[];
  version: number;
  /** false = nothing saved yet: `positions`/`reserve` are the suggested auto-fill (front, mid, back in party order) */
  saved: boolean;
  /** entries that are no longer battle-ready and were replaced for this view (CR-01.3); the saved row itself is unchanged */
  corrections: Array<{ position: PositionId; was: string; now: string | null }>;
  beasts: FormationBeast[];
  /** true once combat has begun (server accepted Confirm): Save is refused with `formation_locked`. Before that, while an encounter is pending or its confirmation is open, the default may still be edited (formation_setup.md §9.4). */
  locked: boolean;
}

interface BeastRow { id: string; species_id: string; level: number; hp: number; recovering: boolean }
interface SavedRow { positions: Record<string, string | null>; reserve: string[]; version: number }

async function tamedBeasts(c: pg.PoolClient | pg.Pool, accountId: string): Promise<BeastRow[]> {
  return (await c.query<BeastRow>(
    "SELECT b.id, b.species_id, b.level, b.hp, EXISTS (SELECT 1 FROM recoveries r WHERE r.beast_id = b.id AND r.status = 'running') AS recovering FROM beasts b WHERE b.account_id = $1 AND b.state = 'tamed' ORDER BY b.created_at, b.id", [accountId])).rows;
}
const isReady = (b: BeastRow): boolean => b.hp > 0 && !b.recovering;

/** The formation to use now: the saved one corrected for Beasts that are no longer battle-ready, or the auto-fill when none is saved. Pure. */
export function resolveFormation(beasts: BeastRow[], saved: SavedRow | null, partyMax = PARTY_MAX): {
  positions: Record<PositionId, string | null>; reserve: string[]; corrections: FormationView["corrections"];
} {
  const ready = beasts.filter(isReady);
  const readyIds = new Set(ready.map((b) => b.id));
  const positions = { front: null, mid: null, back: null } as Record<PositionId, string | null>;
  if (!saved) {
    const party = ready.slice(0, partyMax);
    POSITIONS.forEach((p, i) => { positions[p] = party[i]?.id ?? null; });
    return { positions, reserve: party.slice(POSITIONS.length).map((b) => b.id).slice(0, RESERVE_MAX), corrections: [] };
  }
  const reserve = saved.reserve.filter((id) => readyIds.has(id));
  const corrections: FormationView["corrections"] = [];
  for (const p of POSITIONS) {
    const id = saved.positions[p] ?? null;
    if (id === null) continue;
    if (readyIds.has(id)) { positions[p] = id; continue; }
    const next = reserve.shift() ?? null;                  // first battle-ready reserve, in saved (party) order; none = the position stays empty
    positions[p] = next;
    corrections.push({ position: p, was: id, now: next });
  }
  return { positions, reserve, corrections };
}

/** Beasts for a battle in engine order (active first, then reserve) plus the position map. `activeOnly`: NPC battles have no reserves (cap). */
export async function formationForBattle(c: pg.PoolClient, accountId: string, opts: { activeOnly?: boolean; cap?: number } = {}): Promise<{ order: string[]; formation: Partial<Record<PositionId, string>> }> {
  const beasts = await tamedBeasts(c, accountId);
  const saved = (await c.query<SavedRow>("SELECT positions, reserve, version FROM formations WHERE account_id = $1", [accountId])).rows[0] ?? null;
  const r = resolveFormation(beasts, saved);
  const formation: Partial<Record<PositionId, string>> = {};
  for (const p of POSITIONS) if (r.positions[p]) formation[p] = r.positions[p]!;
  let order = [...POSITIONS.map((p) => r.positions[p]).filter((x): x is string => x !== null), ...(opts.activeOnly ? [] : r.reserve)];
  if (opts.cap !== undefined) {
    // the NPC's player_party_cap: keep the first `cap` in position order and drop the rest from the formation too
    const keep = new Set(order.slice(0, opts.cap));
    order = order.filter((id) => keep.has(id));
    for (const p of POSITIONS) if (formation[p] && !keep.has(formation[p]!)) delete formation[p];
  }
  return { order, formation };
}

export class FormationService {
  private readonly pool: pg.Pool;
  constructor(d: { pool: pg.Pool }) { this.pool = d.pool; }

  async get(accountId: string): Promise<FormationView> {
    const beasts = await tamedBeasts(this.pool, accountId);
    const saved = (await this.pool.query<SavedRow>("SELECT positions, reserve, version FROM formations WHERE account_id = $1", [accountId])).rows[0] ?? null;
    const r = resolveFormation(beasts, saved);
    const live = (await this.pool.query("SELECT 1 FROM battles WHERE account_id = $1 AND status = 'active'", [accountId])).rowCount! > 0;
    return {
      ...r, version: saved?.version ?? 0, saved: saved !== null, locked: live,
      beasts: beasts.map((b) => ({ id: b.id, speciesId: b.species_id, level: b.level, hp: b.hp, ready: isReady(b) })),
    };
  }

  /** Validates (server-side, always) and stores the formation. Rejects while a battle is live (the lock) and on any invalid assignment. */
  async save(accountId: string, input: FormationInput): Promise<FormationView> {
    const input2 = this.shape(input);
    const c = await this.pool.connect();
    try {
      await c.query("BEGIN");
      await c.query("SELECT id FROM accounts WHERE id = $1 FOR UPDATE", [accountId]);   // serialises concurrent saves and the battle-start read
      const live = await c.query("SELECT 1 FROM battles WHERE account_id = $1 AND status = 'active'", [accountId]);
      if (live.rowCount! > 0) throw new FormationError("formation_locked", "formation cannot change while a battle is in progress", 409);
      const beasts = await tamedBeasts(c, accountId);
      const byId = new Map(beasts.map((b) => [b.id, b]));
      const placed = POSITIONS.map((p) => input2.positions[p] ?? null);
      const all = [...placed.filter((x): x is string => x !== null), ...input2.reserve];
      if (new Set(all).size !== all.length) throw new FormationError("duplicate_beast", "a Beast can hold only one position or reserve slot");
      for (const id of all) {
        const b = byId.get(id);
        if (!b) throw new FormationError("unknown_beast", "every Beast must be one of your tamed Beasts");
        if (!isReady(b)) throw new FormationError("beast_not_ready", "a fainted or recovering Beast cannot be placed");
      }
      if (placed.every((x) => x === null)) throw new FormationError("no_active_beast", "at least one position needs a Beast");
      if (input2.reserve.length > RESERVE_MAX) throw new FormationError("reserve_too_large", `at most ${RESERVE_MAX} reserve Beasts`);
      if (all.length > PARTY_MAX) throw new FormationError("party_too_large", `a party holds at most ${PARTY_MAX} Beasts`);
      const cur = (await c.query<{ version: number }>("SELECT version FROM formations WHERE account_id = $1 FOR UPDATE", [accountId])).rows[0];
      if (input2.expectedVersion !== undefined && input2.expectedVersion !== (cur?.version ?? 0)) throw new FormationError("version_conflict", "the formation changed elsewhere; reload it", 409);
      const positions = Object.fromEntries(POSITIONS.map((p, i) => [p, placed[i]]));
      await c.query(
        "INSERT INTO formations (account_id, positions, reserve) VALUES ($1, $2, $3) ON CONFLICT (account_id) DO UPDATE SET positions = $2, reserve = $3, version = formations.version + 1, updated_at = now()",
        [accountId, JSON.stringify(positions), JSON.stringify(input2.reserve)]);
      await c.query("COMMIT");
    } catch (e) {
      await c.query("ROLLBACK").catch(() => undefined);
      throw e;
    } finally { c.release(); }
    return this.get(accountId);
  }

  /**
   * Adds ONE tamed, battle-ready Beast to the party (Journey step: Taming -> Add to party). Server-authoritative and retry-safe: a Beast that is already
   * a member returns the current formation with `added: false` and writes nothing, so a retried request never duplicates and never fails.
   * It takes the first empty position (Front, Mid, Back), else a reserve slot; it NEVER replaces or moves an existing member (a full party is refused with
   * `party_too_large`, a Beast that is not tamed, not yours or unknown with `unknown_beast`: a captured Beast cannot enter a party or a battle).
   * With no saved formation the suggested auto-fill already holds the first six ready Beasts; a Beast outside it is added to the explicit formation.
   */
  async addToParty(accountId: string, beastId: string): Promise<{ formation: FormationView; added: boolean }> {
    if (typeof beastId !== "string" || beastId === "") throw new FormationError("invalid_formation", "beastId is required");
    const c = await this.pool.connect();
    let added = false;
    try {
      await c.query("BEGIN");
      await c.query("SELECT id FROM accounts WHERE id = $1 FOR UPDATE", [accountId]);
      const live = await c.query("SELECT 1 FROM battles WHERE account_id = $1 AND status = 'active'", [accountId]);
      if (live.rowCount! > 0) throw new FormationError("formation_locked", "formation cannot change while a battle is in progress", 409);
      const beasts = await tamedBeasts(c, accountId);
      const b = beasts.find((x) => x.id === beastId);
      if (!b) throw new FormationError("unknown_beast", "only your tamed Beasts can join the party");
      const saved = (await c.query<SavedRow>("SELECT positions, reserve, version FROM formations WHERE account_id = $1 FOR UPDATE", [accountId])).rows[0] ?? null;
      const base = saved
        ? { positions: { ...saved.positions } as Record<string, string | null>, reserve: [...saved.reserve] }
        : (() => { const r = resolveFormation(beasts, null); return { positions: { ...r.positions } as Record<string, string | null>, reserve: [...r.reserve] }; })();
      const member = POSITIONS.some((p) => base.positions[p] === beastId) || base.reserve.includes(beastId);
      if (!member) {
        if (!isReady(b)) throw new FormationError("beast_not_ready", "a fainted or recovering Beast cannot be placed");
        const free = POSITIONS.find((p) => !base.positions[p]);
        if (free) base.positions[free] = beastId;
        else if (base.reserve.length < RESERVE_MAX) base.reserve.push(beastId);
        else throw new FormationError("party_too_large", `a party holds at most ${PARTY_MAX} Beasts`);
        await c.query(
          "INSERT INTO formations (account_id, positions, reserve) VALUES ($1, $2, $3) ON CONFLICT (account_id) DO UPDATE SET positions = $2, reserve = $3, version = formations.version + 1, updated_at = now()",
          [accountId, JSON.stringify(Object.fromEntries(POSITIONS.map((p) => [p, base.positions[p] ?? null]))), JSON.stringify(base.reserve)]);
        added = true;
      }
      await c.query("COMMIT");
    } catch (e) {
      await c.query("ROLLBACK").catch(() => undefined);
      throw e;
    } finally { c.release(); }
    return { formation: await this.get(accountId), added };
  }

  private shape(input: FormationInput): { positions: Record<string, string | null>; reserve: string[]; expectedVersion?: number } {
    const raw = input as unknown as Record<string, unknown>;
    const pos = raw["positions"];
    if (typeof pos !== "object" || pos === null || Array.isArray(pos)) throw new FormationError("invalid_formation", "positions must be an object");
    for (const k of Object.keys(pos)) if (!(POSITIONS as readonly string[]).includes(k)) throw new FormationError("unknown_position", `unknown position "${k}"`);
    const positions: Record<string, string | null> = {};
    for (const p of POSITIONS) {
      const v = (pos as Record<string, unknown>)[p];
      if (v !== undefined && v !== null && typeof v !== "string") throw new FormationError("invalid_formation", `position ${p} must be a Beast id or null`);
      positions[p] = (v as string | null | undefined) ?? null;
    }
    const reserve = raw["reserve"] ?? [];
    if (!Array.isArray(reserve) || reserve.some((x) => typeof x !== "string")) throw new FormationError("invalid_formation", "reserve must be a list of Beast ids");
    const ev = raw["expectedVersion"];
    if (ev !== undefined && !Number.isInteger(ev)) throw new FormationError("invalid_formation", "expectedVersion must be an integer");
    return { positions, reserve: reserve as string[], ...(ev !== undefined ? { expectedVersion: ev as number } : {}) };
  }
}
