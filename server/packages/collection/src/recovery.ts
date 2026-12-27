// Trainer Center and recovery items (ENG-017, GDD §9). Beasts do not heal by themselves. Three ways back to health:
//  - Trainer Center recovery: free, real time (PROPOSED D-28, `data/economy/recovery.json`), parallel per Beast, server clock;
//  - Healing Potion (500 BC, heals a percentage of max HP, not for fainted Beasts: PROPOSED, KI-DES-026);
//  - Beast Candy (PHP purchase through payments, which already stores it in `inventory`): full restore.
// Every number the client shows comes from here; the client never computes HP or prices.
import type pg from "pg";
import { IdempotencyKeyReusedError, InsufficientFundsError, runLedgerAction } from "../../ledger/src/index.ts";
import { statsAt, type CombatData } from "../../core/src/index.ts";
import type { RecoveryData } from "../../data/src/index.ts";

export class RecoveryError extends Error {
  readonly code: string;
  readonly status: number;
  constructor(code: string, status: number, message: string) {
    super(message);
    this.code = code;
    this.status = status;
  }
}
const UUID = /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i;
export const HEALING_POTION = "item_healing_potion";
export const BEAST_CANDY = "item_beast_candy";

export type RecoveryState = "healthy" | "damaged" | "fainted" | "recovering";
export interface RecoveryBeast { beastId: string; speciesId: string; level: number; hp: number; maxHp: number; state: RecoveryState; secondsLeft: number | null }
export interface CenterView {
  beasts: RecoveryBeast[];
  items: { itemId: string; name: string; qty: number; healPercent: number; priceBc: number | null }[];
  bc: number;
  /** seconds a recovery takes, so the screen can say it before starting (PROPOSED) */
  times: { damagedSeconds: number; faintedSeconds: number };
}
export interface UseItemResult { beastId: string; itemId: string; hpBefore: number; hpAfter: number; maxHp: number; qtyLeft: number }

interface Row { id: string; species_id: string; level: number; hp: number; seconds_left: string | null }

export class RecoveryService {
  private readonly d: { pool: pg.Pool; combat: CombatData; data: RecoveryData };
  constructor(d: { pool: pg.Pool; combat: CombatData; data: RecoveryData }) { this.d = d; }

  async center(accountId: string): Promise<CenterView> {
    await this.d.pool.query("SELECT complete_due_recoveries($1)", [accountId]);
    const beasts = await this.rows(this.d.pool, accountId);
    const inv = await this.d.pool.query<{ item_id: string; qty: string }>("SELECT item_id, qty FROM inventory WHERE account_id = $1", [accountId]);
    const qty = new Map(inv.rows.map((r) => [r.item_id, Number(r.qty)]));
    const bal = await this.d.pool.query<{ bc: string }>("SELECT bc FROM balances WHERE account_id = $1", [accountId]);
    return {
      beasts: beasts.map((b) => this.view(b)),
      items: [
        ...Object.values(this.d.data.items).map((i) => ({ itemId: i.id, name: i.name, qty: qty.get(i.id) ?? 0, healPercent: i.healPercent, priceBc: i.shopPriceBc })),
        // display only: the Essence Capsule count the Tamer Center shows (the free starter kit grants them, D-DES-044); not a heal item, not for sale
        { itemId: "item_essence_capsule", name: "Essence Capsule", qty: qty.get("item_essence_capsule") ?? 0, healPercent: 0, priceBc: null },
      ],
      bc: Number(bal.rows[0]?.bc ?? 0),
      times: this.d.data.times,
    };
  }

  /** Starts recovery for the given Beasts (or all damaged ones). Beasts that need nothing are skipped, not an error. */
  async start(accountId: string, req: { beastIds?: unknown; all?: unknown }): Promise<{ started: string[]; skipped: { beastId: string; reason: string }[] }> {
    const c = await this.d.pool.connect();
    try {
      await c.query("BEGIN");
      await c.query("SELECT complete_due_recoveries($1)", [accountId]);
      if (await this.inBattle(c, accountId)) throw new RecoveryError("in_battle", 409, "finish the battle first");
      const all = await this.rows(c, accountId, true);
      let want: string[];
      if (req.all === true) want = all.map((b) => b.id);
      else if (Array.isArray(req.beastIds) && req.beastIds.length > 0 && req.beastIds.length <= 100 && req.beastIds.every((x) => typeof x === "string" && UUID.test(x))) want = req.beastIds as string[];
      else throw new RecoveryError("invalid_request", 400, "send beastIds (a list of Beast ids) or all: true");
      const started: string[] = [];
      const skipped: { beastId: string; reason: string }[] = [];
      for (const id of want) {
        const b = all.find((x) => x.id === id);
        if (!b) { skipped.push({ beastId: id, reason: "not_found" }); continue; }
        const v = this.view(b);
        if (v.state === "recovering") { skipped.push({ beastId: id, reason: "already_recovering" }); continue; }
        if (v.state === "healthy") { skipped.push({ beastId: id, reason: "already_healthy" }); continue; }
        const secs = v.state === "fainted" ? this.d.data.times.faintedSeconds : this.d.data.times.damagedSeconds;
        await c.query(
          `INSERT INTO recoveries (account_id, beast_id, hp_before, target_hp, finish_at) VALUES ($1, $2, $3, $4, now() + make_interval(secs => $5))`,
          [accountId, id, b.hp, v.maxHp, secs]);
        started.push(id);
      }
      await c.query("COMMIT");
      return { started, skipped };
    } catch (e) { await c.query("ROLLBACK").catch(() => undefined); throw e; } finally { c.release(); }
  }

  /** Buys one Healing Potion with BC. One ledger action; a retry with the same key does not charge twice. */
  async buyPotion(accountId: string, req: { idemKey: unknown }): Promise<{ qty: number; bc: number; replayed: boolean }> {
    if (typeof req.idemKey !== "string" || !UUID.test(req.idemKey)) throw new RecoveryError("invalid_request", 400, "send idemKey, a UUID per purchase");
    const item = this.d.data.items[HEALING_POTION];
    if (!item || item.shopPriceBc === null) throw new RecoveryError("not_configured", 503, "the Healing Potion has no price");
    const price = item.shopPriceBc;
    try {
      const out = await runLedgerAction<{ qty: number; bc: number }>(this.d.pool, {
        accountId, action: "buy_healing_potion", idemKey: req.idemKey, request: { itemId: HEALING_POTION, priceBc: price },
      }, async (tx) => {
        await tx.bc({ accountId, amount: -price, reason: "healing_potion_purchase", sourceType: "item", sourceId: HEALING_POTION });
        const r = await tx.client.query<{ qty: string }>(
          `INSERT INTO inventory (account_id, item_id, qty) VALUES ($1, $2, 1) ON CONFLICT (account_id, item_id) DO UPDATE SET qty = inventory.qty + 1 RETURNING qty`,
          [accountId, HEALING_POTION]);
        return { qty: Number(r.rows[0]!.qty), bc: (await tx.balance(accountId)).bc };
      });
      return { ...out.result, replayed: out.replayed };
    } catch (e) {
      if (e instanceof InsufficientFundsError) throw new RecoveryError("not_enough_bc", 402, "not enough BC");
      if (e instanceof IdempotencyKeyReusedError) throw new RecoveryError("idempotency_key_reused", 409, "this request key was used for something else");
      throw e;
    }
  }

  /** Uses a Healing Potion or Beast Candy on a Beast. Nothing is consumed unless the Beast actually gains HP. */
  async useItem(accountId: string, beastId: string, itemId: unknown): Promise<UseItemResult> {
    const item = typeof itemId === "string" ? this.d.data.items[itemId] : undefined;
    if (!item) throw new RecoveryError("invalid_request", 400, "itemId must be item_healing_potion or item_beast_candy");
    if (!UUID.test(beastId)) throw new RecoveryError("not_found", 404, "no such Beast");
    const c = await this.d.pool.connect();
    try {
      await c.query("BEGIN");
      await c.query("SELECT complete_due_recoveries($1)", [accountId]);
      if (await this.inBattle(c, accountId)) throw new RecoveryError("in_battle", 409, "items cannot be used in battle yet");
      const r = await c.query<Row>("SELECT id, species_id, level, hp, NULL::text AS seconds_left FROM beasts WHERE id = $1 AND account_id = $2 AND state = 'tamed' FOR UPDATE", [beastId, accountId]);
      const b = r.rows[0];
      if (!b) throw new RecoveryError("not_found", 404, "no such Beast");
      const sp = this.d.combat.species[b.species_id];
      if (!sp) throw new RecoveryError("not_configured", 503, "no data for this species");
      const maxHp = statsAt(sp, b.level).hp;
      if (b.hp >= maxHp) throw new RecoveryError("already_full", 409, "this Beast is already at full health");
      if (b.hp === 0 && item.healPercent < 100) throw new RecoveryError("fainted", 409, "a fainted Beast needs the Trainer Center or Beast Candy");
      const gain = item.healPercent >= 100 ? maxHp - b.hp : Math.max(1, Math.floor((maxHp * item.healPercent) / 100));
      const hpAfter = Math.min(maxHp, b.hp + gain);
      const used = await c.query<{ qty: string }>("UPDATE inventory SET qty = qty - 1 WHERE account_id = $1 AND item_id = $2 AND qty >= 1 RETURNING qty", [accountId, item.id]);
      if (!used.rows[0]) throw new RecoveryError("no_item", 409, "you do not have this item");
      await c.query("UPDATE beasts SET hp = $2, version = version + 1 WHERE id = $1", [beastId, hpAfter]);
      // a Beast that is whole again no longer needs its recovery
      if (hpAfter >= maxHp) await c.query("UPDATE recoveries SET status = 'cancelled', completed_at = now() WHERE beast_id = $1 AND status = 'running'", [beastId]);
      await c.query("COMMIT");
      return { beastId, itemId: item.id, hpBefore: b.hp, hpAfter, maxHp, qtyLeft: Number(used.rows[0].qty) };
    } catch (e) { await c.query("ROLLBACK").catch(() => undefined); throw e; } finally { c.release(); }
  }

  private async rows(q: pg.Pool | pg.PoolClient, accountId: string, lock = false): Promise<Row[]> {
    const r = await q.query<Row>(
      `SELECT b.id, b.species_id, b.level, b.hp,
              (SELECT GREATEST(0, CEIL(EXTRACT(EPOCH FROM (r.finish_at - now()))))::text FROM recoveries r WHERE r.beast_id = b.id AND r.status = 'running') AS seconds_left
         FROM beasts b WHERE b.account_id = $1 AND b.state = 'tamed' ORDER BY b.created_at, b.id${lock ? " FOR UPDATE OF b" : ""}`, [accountId]);
    return r.rows;
  }
  private async inBattle(q: pg.Pool | pg.PoolClient, accountId: string): Promise<boolean> {
    return (await q.query("SELECT 1 FROM battles WHERE account_id = $1 AND status IN ('setup', 'active')", [accountId])).rowCount === 1;
  }
  private view(b: Row): RecoveryBeast & { maxHp: number } {
    const sp = this.d.combat.species[b.species_id];
    const maxHp = sp ? statsAt(sp, b.level).hp : b.hp;
    const state: RecoveryState = b.seconds_left !== null ? "recovering" : b.hp <= 0 ? "fainted" : b.hp < maxHp ? "damaged" : "healthy";
    return { beastId: b.id, speciesId: b.species_id, level: b.level, hp: b.hp, maxHp, state, secondsLeft: b.seconds_left === null ? null : Number(b.seconds_left) };
  }
}
