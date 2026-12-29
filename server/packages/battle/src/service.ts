// Battle service (ENG-010a): stores every battle, applies player commands through the core engine, plays the AI side,
// and writes a snapshot + log row per resolved action in one transaction (CR-20). Transport-agnostic: the realtime
// gateway (ENG-010b) calls this. The server decides everything; the client only sends commands (CLAUDE.md §4).
import type pg from "pg";
import {
  applyCommand, chooseCommand, createBattle, dataFor, legalActions, stateRng, ROWS,
  type AiProfile, type BattleConfig, type BattleEvent, type BattleResult, type BattleState, type CombatData, type Command, type LegalAction, type RowName,
} from "../../core/src/index.ts";

export class BattleError extends Error {
  readonly code: string;
  readonly status: number;
  constructor(code: string, status: number, message: string) {
    super(message);
    this.code = code;
    this.status = status;
  }
}
export interface BattleView { id: string; kind: string; /** combo_p1 test battles only: the cost and cooldown each card has IN THIS BATTLE (the P1 overlay), so the client shows what the server will charge */ cardRules?: Record<string, { cost: number; cooldown: number }>; status: "setup" | "active" | "ended"; /** only in setup: `pending` = shown or cancelled (the encounter persists), `setup` = confirmation open */ phase: "pending" | "setup" | null; seq: number; state: BattleState; legal: LegalAction[]; result: BattleResult | null; /** only in setup: what the pre-battle confirmation may show (formation_setup.md §2, Q-FM4/U2) */ setup?: SetupInfo }
/**
 * What the confirmation view may know. Q-FM4 / U2 (approved, D-DES-038): only what the first battle frame shows for the enemy side - the active Beasts' species and level
 * (and the NPC's identity); never reserves, stats, cards, rarity, capture chance or rewards. Everything else is removed from the setup `state` too (see `redactSetup`).
 */
export interface SetupInfo {
  encounterId: string; kind: string; habitat: string | null; npcId: string | null;
  enemy: Array<{ uid: string; speciesId: string; level: number }>;
  /** the formation this battle will use (saved formation, corrected for Beasts that are not battle-ready) */
  formation: { positions: Record<RowName, string | null>; reserve: string[] };
  /** positions the server replaced because the saved Beast is no longer battle-ready (U6) */
  corrections: Array<{ position: RowName; was: string; now: string | null }>;
}
/** Why a battle exists; stored with it and handed to `onEnd` (ENG-014). */
/** `guided`: the fixed first forest fight (D-ENG-062); it behaves as a normal habitat wild battle and only marks the guided state at its end */
export type BattleContext = { npc: string } | { poi: string } | { guided: true };
export interface BattleEnded { battleId: string; accountId: string; kind: string; context: BattleContext | null; result: BattleResult; /** the final state: current HP of every unit */ state: BattleState; at: Date }
export interface BattleDeps {
  pool: pg.Pool; data: CombatData; now?: () => Date;
  /** runs inside the transaction that ends a battle, so what it writes (defeat flags, rematch times) commits or rolls back with the result */
  onEnd?: (c: pg.PoolClient, e: BattleEnded) => Promise<void>; /** wild battles idle this long end as fled (CR-20, PROPOSED 10 min) */ wildIdleMs?: number }
export const WILD_IDLE_MS = 10 * 60 * 1000;

interface Row { id: string; account_id: string; context: BattleContext | null; kind: string; status: "setup" | "active" | "ended" | "expired"; phase: "pending" | "setup" | null; habitat: string | null; created_at: Date; ai_profile: AiProfile; config: BattleConfig; state: BattleState; seq: number; result: BattleResult | null; updated_at: Date }
type Entry = { seq: number; actor: "player" | "ai" | "system"; command: unknown; events: BattleEvent[] };
const MAX_AI_STEPS = 1000;
/** key-sorted copy so a jsonb round trip compares equal */
const canon = (v: unknown): unknown => Array.isArray(v) ? v.map(canon) : v && typeof v === "object" ? Object.fromEntries(Object.entries(v as Record<string, unknown>).sort(([a], [b]) => (a < b ? -1 : 1)).map(([k, x]) => [k, canon(x)])) : v;

export class BattleService {
  private readonly pool: pg.Pool;
  private readonly data: CombatData;
  private readonly now: () => Date;
  private readonly wildIdleMs: number;
  private readonly onEnd: BattleDeps["onEnd"];
  constructor(d: BattleDeps) {
    this.pool = d.pool;
    this.data = d.data;
    this.now = d.now ?? (() => new Date());
    this.wildIdleMs = d.wildIdleMs ?? WILD_IDLE_MS;
    this.onEnd = d.onEnd;
  }

  /** Creates a battle for the account (called by the encounter manager, ENG-013). The account controls the `player` side; the AI the `enemy` side. */
  async start(accountId: string, config: BattleConfig, aiProfile: AiProfile = "aggressive", context: BattleContext | null = null, opts: { setup?: boolean; /** a wild habitat encounter persists when cancelled (U1) */ persistent?: { habitat: string } } = {}): Promise<{ view: BattleView; events: BattleEvent[] }> {
    if (config.kind === "pvp") throw new BattleError("not_supported", 400, "PvP rooms are not built yet");
    // Opt-in TEST rules (combo_p1): only an account whose test flag was set (needs the server test-tools switch) plays by them; every other battle is unchanged.
    if (!config.rules && await this.comboFlag(accountId)) config = { ...config, rules: "combo_p1" };
    let created;
    try { created = createBattle(config, this.data); } catch (e) { throw new BattleError("invalid_battle", 400, (e as Error).message); }
    const state = created.state;
    const entries: Entry[] = [];
    const events = [...created.events];
    if (opts.setup) return this.startSetup(accountId, config, aiProfile, context, state, opts.persistent ?? null);
    this.playAi(state, aiProfile, entries, events);
    const c = await this.pool.connect();
    try {
      await c.query("BEGIN");
      const ins = await c.query(
        `INSERT INTO battles (account_id, kind, ai_profile, config, state, seq, status, result, updated_at, context)
         VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9, $10) RETURNING id`,
        [accountId, config.kind, aiProfile, config, state, state.seq, state.result ? "ended" : "active", state.result, this.now(), context],
      ).catch((e: { code?: string }) => { throw e.code === "23505" ? new BattleError("battle_in_progress", 409, "this account already has a battle in progress") : e; });
      const id = ins.rows[0].id as string;
      await this.log(c, id, entries);
      if (state.result) await this.ended(c, { id, account_id: accountId, kind: config.kind, context }, state.result, state);
      await c.query("COMMIT");
      return { view: this.view(id, config.kind, state), events };
    } catch (e) { await c.query("ROLLBACK").catch(() => undefined); throw e; } finally { c.release(); }
  }

  private async comboFlag(accountId: string): Promise<boolean> {
    const r = await this.pool.query<{ combo_test: boolean; combo_off: boolean }>("SELECT combo_test, combo_off FROM accounts WHERE id = $1", [accountId]);
    const row = r.rows[0];
    // COMBO_DEFAULT=1 (test server only): the combo rules are the default for every account, unless it opted out with ?combo=off
    return row?.combo_test === true || (process.env["COMBO_DEFAULT"] === "1" && row?.combo_off !== true);
  }

  /** The battle waits for the player's formation confirmation (formation_setup.md §2): stored as 'setup', nothing has been played or logged.
   *  A persistent (wild habitat) encounter starts as 'pending' and survives Cancel; NPC and discovery-point battles start with the confirmation open and are deleted on Cancel. */
  private async startSetup(accountId: string, config: BattleConfig, aiProfile: AiProfile, context: BattleContext | null, state: BattleState, persistent: { habitat: string } | null): Promise<{ view: BattleView; events: BattleEvent[] }> {
    const phase = persistent ? "pending" : "setup";
    const ins = await this.pool.query(
      `INSERT INTO battles (account_id, kind, ai_profile, config, state, seq, status, phase, habitat, result, updated_at, created_at, context) VALUES ($1, $2, $3, $4, $5, $6, 'setup', $7, $8, NULL, $9, $9, $10) RETURNING id`,
      [accountId, config.kind, aiProfile, config, state, state.seq, phase, persistent?.habitat ?? null, this.now(), context],
    ).catch((e: { code?: string }) => { throw e.code === "23505" ? new BattleError("battle_in_progress", 409, "this account already has a battle or an unresolved encounter") : e; });
    const id = ins.rows[0].id as string;
    return { view: await this.setupView({ id, account_id: accountId, kind: config.kind, context, habitat: persistent?.habitat ?? null, phase, config, state }), events: [] };
  }

  /** The setup view: the state with the enemy side and the RNG removed, plus the facts the confirmation screen may show. */
  private async setupView(r: { id: string; account_id: string; kind: string; context: BattleContext | null; habitat: string | null; phase: string | null; config: BattleConfig; state: BattleState }): Promise<BattleView> {
    const st = r.state;
    const rows = st.rows.player;
    const position = (x: RowName): string | null => rows[x] ?? null;
    const positions = { front: position("front"), mid: position("mid"), back: position("back") };
    const active = new Set(Object.values(positions).filter((x): x is string => x !== null));
    const enemyRows = st.rows.enemy;
    const enemy = ROWS.map((x) => enemyRows[x]).filter((u): u is string => !!u).map((u) => ({ uid: u, speciesId: st.units[u]!.speciesId, level: st.units[u]!.level }));
    const saved = (await this.pool.query<{ positions: Record<string, string | null> }>("SELECT positions FROM formations WHERE account_id = $1", [r.account_id])).rows[0];
    const corrections: SetupInfo["corrections"] = [];
    if (saved) for (const x of ROWS) { const was = saved.positions[x] ?? null; if (was && positions[x] !== was) corrections.push({ position: x, was, now: positions[x] }); }
    const units: Record<string, BattleState["units"][string]> = {};
    for (const [uid, u] of Object.entries(st.units)) {
      if (u.side === "player") units[uid] = u;
      else if (enemy.some((e) => e.uid === uid)) units[uid] = { uid, side: "enemy", speciesId: u.speciesId, level: u.level } as BattleState["units"][string];   // nothing else of an enemy is sent
    }
    const state: BattleState = { ...st, units, party: { player: st.party.player, enemy: enemy.map((e) => e.uid) }, order: [], current: null, rng: {} as BattleState["rng"] };
    const npcId = r.context && "npc" in r.context ? r.context.npc : null;
    return {
      id: r.id, kind: r.kind, status: "setup", phase: r.phase as "pending" | "setup" | null, seq: st.seq, state, legal: [], result: null,
      setup: { encounterId: r.id, kind: r.kind, habitat: r.habitat, npcId, enemy, formation: { positions, reserve: st.party.player.filter((u) => !active.has(u)) }, corrections },
    };
  }

  /** Opens the confirmation of a pending encounter (pending -> setup). Idempotent; the encounter is the same one every time. */
  async open(accountId: string, battleId: string): Promise<BattleView> {
    await this.expireIdle();
    const r = await this.pool.query<Row>("UPDATE battles SET phase = 'setup' WHERE id = $1 AND account_id = $2 AND status = 'setup' RETURNING *", [battleId, accountId]);
    if (r.rows[0]) return this.setupView(r.rows[0]);
    const cur = await this.pool.query<Row>("SELECT * FROM battles WHERE id = $1 AND account_id = $2", [battleId, accountId]);
    if (!cur.rows[0]) throw new BattleError("not_found", 404, "no such battle");
    if (cur.rows[0].status === "expired") throw new BattleError("encounter_expired", 410, "this encounter is over");
    return this.fromRowAsync(cur.rows[0]);   // already started: returned unchanged
  }

  /**
   * Confirms a battle that is in setup, optionally with the formation the player chose FOR THIS BATTLE (never saved as the default).
   * One transaction: lock the row, check it is still in setup, validate the formation, build the state, play the AI's opening turns, flip to 'active'.
   * Afterwards positions are locked. A repeated confirm on a battle that already started changes nothing and returns it (idempotent).
   */
  async confirm(accountId: string, battleId: string, formation?: Partial<Record<RowName, string | null>>): Promise<{ view: BattleView; events: BattleEvent[] }> {
    const c = await this.pool.connect();
    try {
      await c.query("BEGIN");
      const r = await c.query<Row>("SELECT * FROM battles WHERE id = $1 AND account_id = $2 FOR UPDATE", [battleId, accountId]);
      const row = r.rows[0];
      if (!row) throw new BattleError("not_found", 404, "no such battle");
      if (row.status === "expired") throw new BattleError("encounter_expired", 410, "this encounter is over");
      if (row.status !== "setup") { await c.query("ROLLBACK"); return { view: await this.fromRowAsync(row), events: [] }; }
      const config: BattleConfig = formation ? this.withFormation(row.config, formation) : row.config;
      let created;
      try { created = createBattle(config, this.data); } catch (e) { throw new BattleError("invalid_formation", 400, (e as Error).message); }
      const state = created.state;
      const entries: Entry[] = [];
      const events = [...created.events];
      this.playAi(state, row.ai_profile, entries, events);
      await c.query("UPDATE battles SET config = $2, state = $3, seq = $4, status = $5, phase = NULL, result = $6, updated_at = $7 WHERE id = $1",
        [row.id, config, state, state.seq, state.result ? "ended" : "active", state.result, this.now()]);
      await this.log(c, row.id, entries);
      if (state.result) await this.ended(c, row, state.result, state);
      await c.query("COMMIT");
      return { view: this.view(row.id, row.kind, state), events };
    } catch (e) { await c.query("ROLLBACK").catch(() => undefined); throw e; } finally { c.release(); }
  }

  /**
   * Cancel before confirmation. A wild habitat encounter PERSISTS (U1): it goes back to 'pending' and the same encounter, species, level and seed come back on resume;
   * nothing is rerolled and nothing is granted. An NPC or discovery-point battle holds no rolled content and is simply deleted (no flag, no use).
   * A started battle cannot be cancelled. Repeated cancels are idempotent.
   */
  async cancel(accountId: string, battleId: string): Promise<{ persisted: boolean }> {
    const kept = await this.pool.query("UPDATE battles SET phase = 'pending' WHERE id = $1 AND account_id = $2 AND status = 'setup' AND habitat IS NOT NULL", [battleId, accountId]);
    if (kept.rowCount === 1) return { persisted: true };
    const gone = await this.pool.query("DELETE FROM battles WHERE id = $1 AND account_id = $2 AND status = 'setup'", [battleId, accountId]);
    if (gone.rowCount === 1) return { persisted: false };
    const row = (await this.pool.query<Row>("SELECT status FROM battles WHERE id = $1 AND account_id = $2", [battleId, accountId])).rows[0];
    if (!row) throw new BattleError("not_found", 404, "no such battle");
    if (row.status === "expired") throw new BattleError("encounter_expired", 410, "this encounter is over");
    throw new BattleError("formation_locked", 409, "the battle has started and cannot be cancelled");
  }

  /** The player's formation for this battle: only Beasts of this battle's party, each once, battle-ready, at least one placed; the others stay reserve in party order. */
  private withFormation(config: BattleConfig, f: Partial<Record<RowName, string | null>>): BattleConfig {
    for (const k of Object.keys(f)) if (!ROWS.includes(k as RowName)) throw new BattleError("unknown_position", 400, `unknown position "${k}"`);
    const placed: Partial<Record<RowName, string>> = {};
    for (const row of ROWS) { const id = f[row]; if (id) placed[row] = id; }
    const ids = Object.values(placed);
    if (new Set(ids).size !== ids.length) throw new BattleError("duplicate_beast", 400, "a Beast can hold only one position");
    if (ids.length === 0) throw new BattleError("no_active_beast", 400, "at least one position needs a Beast");
    const byUid = new Map(config.player.map((u) => [u.uid, u]));
    for (const id of ids) {
      const u = byUid.get(id);
      if (!u) throw new BattleError("unknown_beast", 400, "that Beast is not part of this battle");
      if (u.hp !== undefined && u.hp <= 0) throw new BattleError("beast_not_ready", 400, "a fainted Beast cannot be placed");
    }
    const rest = config.player.filter((u) => !ids.includes(u.uid));
    const maxActive = config.kind === "npc" ? config.player.length : undefined;   // NPC battles: no reserve, the party is the active Beasts
    if (maxActive !== undefined && ids.length < config.player.length && rest.some((u) => u.hp === undefined || u.hp > 0)) {
      throw new BattleError("invalid_formation", 400, "in this battle every Beast of the party is active");
    }
    return { ...config, player: [...ids.map((id) => byUid.get(id)!), ...rest], playerFormation: placed };
  }

  /** The account's live battle, if any (the client asks this after a reconnect). */
  async active(accountId: string): Promise<BattleView | null> {
    await this.expireIdle();
    const r = await this.pool.query<Row>("SELECT * FROM battles WHERE account_id = $1 AND status IN ('setup', 'active')", [accountId]);
    return r.rows[0] ? this.fromRowAsync(r.rows[0]) : null;
  }

  /** Snapshot for resuming (CR-20). Only the owner can read a battle. */
  async resume(accountId: string, battleId: string): Promise<BattleView> {
    await this.expireIdle();
    const r = await this.pool.query<Row>("SELECT * FROM battles WHERE id = $1 AND account_id = $2", [battleId, accountId]);
    if (!r.rows[0]) throw new BattleError("not_found", 404, "no such battle");
    return this.fromRowAsync(r.rows[0]);
  }

  /** Applies one player command, then plays the AI until the player is up again or the battle ends. Stale commands are rejected. */
  async command(accountId: string, battleId: string, cmd: Command): Promise<{ view: BattleView; events: BattleEvent[] }> {
    const c = await this.pool.connect();
    try {
      await c.query("BEGIN");
      const r = await c.query<Row>("SELECT * FROM battles WHERE id = $1 AND account_id = $2 FOR UPDATE", [battleId, accountId]);
      const row = r.rows[0];
      if (!row) throw new BattleError("not_found", 404, "no such battle");
      if (row.status === "setup") throw new BattleError("battle_not_started", 409, "confirm the formation first");
      const again = await this.replayed(c, row, cmd);   // a retry after a lost response: the original result, nothing applied twice
      if (again) { await c.query("COMMIT"); return again; }
      if (row.status === "ended") throw new BattleError("battle_over", 409, "the battle has ended");
      // Positions are locked once combat begins (D-DES-035): refused by the engine too, but named here so no path can reorder a started battle.
      const state = row.state;
      if (!state.current || state.units[state.current]?.side !== "player") throw new BattleError("not_your_turn", 409, "it is not your turn");
      const applied = applyCommand(state, cmd, this.data);
      if (!applied.ok) throw new BattleError(applied.code, applied.code === "stale_command" ? 409 : 400, applied.message);
      const entries: Entry[] = [{ seq: state.seq, actor: "player", command: cmd, events: applied.events }];
      const events = [...applied.events];
      const next = applied.state;
      this.playAi(next, row.ai_profile, entries, events);
      await this.save(c, row.id, next);
      await this.log(c, row.id, entries);
      if (next.result) await this.ended(c, row, next.result, next);
      await c.query("COMMIT");
      return { view: this.view(row.id, row.kind, next), events };
    } catch (e) { await c.query("ROLLBACK").catch(() => undefined); throw e; } finally { c.release(); }
  }

  /** CR-20: a wild battle idle for longer than the limit ends as fled. NPC battles are kept until the player returns. Returns the ids ended. */
  async expireIdle(): Promise<string[]> {
    const cutoff = new Date(this.now().getTime() - this.wildIdleMs);
    const ended: string[] = [];
    const c = await this.pool.connect();
    try {
      await c.query("BEGIN");
      // PROPOSED expiry (formation_setup.md §9.5b): an unconfirmed wild encounter ends as `expired` after the same 10 minutes; no rewards, EXP or defeat, no onEnd.
      const exp = await c.query<{ id: string }>("UPDATE battles SET status = 'expired', phase = NULL, updated_at = $2 WHERE status = 'setup' AND habitat IS NOT NULL AND created_at < $1 RETURNING id", [cutoff, this.now()]);
      ended.push(...exp.rows.map((x) => x.id));
      await c.query("DELETE FROM battles WHERE status = 'setup' AND habitat IS NULL AND updated_at < $1", [cutoff]);   // an abandoned NPC/POI setup has no consequences: it just goes away
      const r = await c.query<Row>("SELECT * FROM battles WHERE status = 'active' AND kind = 'wild' AND updated_at < $1 FOR UPDATE SKIP LOCKED", [cutoff]);
      for (const row of r.rows) {
        const result: BattleResult = { outcome: "fled", rewards: null, captured: null };
        const state: BattleState = { ...row.state, result, current: null, seq: row.state.seq + 1 };
        await this.save(c, row.id, state);
        await this.log(c, row.id, [{ seq: row.state.seq, actor: "system", command: { type: "timeout" }, events: [{ type: "battle_end", result }] }]);
        await this.ended(c, row, result, state);
        ended.push(row.id);
      }
      await c.query("COMMIT");
    } catch (e) { await c.query("ROLLBACK").catch(() => undefined); throw e; } finally { c.release(); }
    return ended;
  }

  // ---- internals ---------------------------------------------------------------------------------------------------

  /** Plays the enemy side until the player is up or the battle ends. Mutates `state` (own copy). */
  private playAi(state: BattleState, profile: AiProfile, entries: Entry[], events: BattleEvent[]): void {
    let s = state;
    for (let i = 0; i < MAX_AI_STEPS && !s.result && s.current && s.units[s.current]!.side === "enemy"; i++) {
      const cmd = chooseCommand(s, this.data, profile, stateRng(s.rng));   // draws from the `ai` stream, saved in the state
      const r = applyCommand(s, cmd, this.data);
      if (!r.ok) throw new Error(`AI produced an illegal command: ${r.code} ${r.message}`);   // engine bug, not a client error
      entries.push({ seq: s.seq, actor: "ai", command: cmd, events: r.events });
      events.push(...r.events);
      s = r.state;
    }
    if (!s.result && s.current && s.units[s.current]!.side === "enemy") throw new Error("AI loop did not settle");
    Object.assign(state, s);
  }

  private async ended(c: pg.PoolClient, row: Pick<Row, "id" | "account_id" | "kind" | "context">, result: BattleResult, state: BattleState): Promise<void> {
    // The settlement row is the idempotency key (migration 0015): only the transaction that inserts it runs the settlement hooks (EXP/HP, capture Beast, NPC/POI state).
    const first = await c.query("INSERT INTO battle_settlements (battle_id, account_id, outcome, result, settled_at) VALUES ($1, $2, $3, $4, $5) ON CONFLICT (battle_id) DO NOTHING", [row.id, row.account_id, result.outcome, result, this.now()]);
    if (first.rowCount !== 1) return;
    if (this.onEnd) await this.onEnd(c, { battleId: row.id, accountId: row.account_id, kind: row.kind, context: row.context, result, state, at: this.now() });
  }

  /** A retried command (same seq, same content) that was already applied gets the stored events back instead of an error or a second application. */
  private async replayed(c: pg.PoolClient, row: Row, cmd: Command): Promise<{ view: BattleView; events: BattleEvent[] } | null> {
    const seq = (cmd as { seq?: unknown }).seq;
    if (typeof seq !== "number" || seq >= row.seq) return null;
    const logged = await c.query<{ seq: number; actor: string; command: unknown; events: BattleEvent[] }>("SELECT seq, actor, command, events FROM battle_log WHERE battle_id = $1 AND seq >= $2 ORDER BY seq", [row.id, seq]);
    const first = logged.rows[0];
    if (!first || first.seq !== seq || first.actor !== "player" || JSON.stringify(canon(first.command)) !== JSON.stringify(canon(cmd))) return null;
    const events: BattleEvent[] = [...first.events];
    for (const e of logged.rows.slice(1)) { if (e.actor === "player") break; events.push(...e.events); }
    return { view: this.fromRow(row), events };
  }

  private view(id: string, kind: string, state: BattleState): BattleView {
    // S-1 (security): the named RNG streams are server-only. A client that could read them could predict card order, AI choices and critical hits, so every view sent to a client carries an empty `rng`.
    // The stored state in the database keeps the real streams; `legal` and `result` are computed from the real state above.
    const base = { id, kind, status: state.result ? "ended" : "active", phase: null, seq: state.seq, state: { ...state, rng: {} as BattleState["rng"] }, legal: legalActions(state, this.data), result: state.result } as BattleView;
    if (state.rules === "combo_p1") {
      const d = dataFor(state, this.data), ids = new Set(Object.values(state.units).flatMap((u) => u.cards));
      base.cardRules = Object.fromEntries([...ids].map((c) => [c, { cost: d.cards[c]!.cost, cooldown: d.cards[c]!.cooldown ?? 0 }]));
    }
    return base;
  }
  private async fromRowAsync(r: Row): Promise<BattleView> { return r.status === "setup" ? this.setupView(r) : this.fromRow(r); }
  private fromRow(r: Row): BattleView {
    const v = this.view(r.id, r.kind, r.state);
    return r.status === "setup" ? { ...v, status: "setup", phase: r.phase, legal: [] } : v;   // a battle in setup has no actions yet
  }

  private async save(c: pg.PoolClient, id: string, s: BattleState): Promise<void> {
    await c.query("UPDATE battles SET state = $2, seq = $3, status = $4, result = $5, updated_at = $6 WHERE id = $1", [id, s, s.seq, s.result ? "ended" : "active", s.result, this.now()]);
  }
  private async log(c: pg.PoolClient, id: string, entries: Entry[]): Promise<void> {
    for (const e of entries) await c.query("INSERT INTO battle_log (battle_id, seq, actor, command, events) VALUES ($1, $2, $3, $4, $5)", [id, e.seq, e.actor, e.command, JSON.stringify(e.events)]);
  }
}
