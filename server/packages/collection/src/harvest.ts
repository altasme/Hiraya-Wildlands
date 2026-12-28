// Harvest (ENG-016, GDD §6.3-§6.5): a tamed Beast at level 10 or higher is permanently given up for BE. ONE database transaction:
// verify ownership, state and eligibility, set the Beast `harvested`, write the harvest record and the BE ledger credit that
// references it. Idempotent per request key (ledger action). The client must send the BE amount it showed in the confirmation;
// if the server's amount differs now (the Beast changed), nothing happens.
import type pg from "pg";
import { IdempotencyKeyReusedError, runLedgerAction, type Json } from "../../ledger/src/index.ts";
import { harvestTier, nextHarvestTier, type CombatData } from "../../core/src/index.ts";
import type { HarvestTable } from "../../data/src/index.ts";

export class HarvestError extends Error {
  readonly code: string;
  readonly status: number;
  constructor(code: string, status: number, message: string) {
    super(message);
    this.code = code;
    this.status = status;
  }
}
const UUID = /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i;

/** Everything the confirmation screen must show (GDD §6.5 CLIENT-APPROVED list) */
export interface HarvestPreview {
  beastId: string; speciesId: string; rarity: string; level: number;
  eligible: boolean;
  /** why not, when not eligible */
  reason: "starter" | "demo_tamed" | "test_leveled" | "not_tamed" | "too_low" | "in_battle" | null;
  tier: number | null; beMicro: number | null; phpReferenceCentavos: number | null;
  /** the next tier's reward and levels remaining, when the Beast is between tiers */
  next: { tier: number; levelsRemaining: number; beMicro: number | null } | null;
  /** always true: harvesting cannot be undone and the Beast cannot be recovered */
  permanent: true;
}
export interface HarvestResult { [k: string]: Json; harvestId: string; beastId: string; tier: number; beMicro: number; balanceBeAvailableMicro: number }

interface BeastRow { id: string; species_id: string; state: string; level: number; obtained_via: string; test_leveled: boolean }

export class HarvestService {
  private readonly d: { pool: pg.Pool; combat: CombatData; table: HarvestTable };
  constructor(d: { pool: pg.Pool; combat: CombatData; table: HarvestTable }) { this.d = d; }

  async preview(accountId: string, beastId: string): Promise<HarvestPreview> {
    const b = await this.beast(this.d.pool, accountId, beastId, false);
    return this.previewOf(b, await this.inBattle(this.d.pool, accountId));
  }

  async harvest(accountId: string, beastId: string, req: { idemKey: unknown; expectedBeMicro: unknown }): Promise<{ result: HarvestResult; replayed: boolean }> {
    if (typeof req.idemKey !== "string" || !UUID.test(req.idemKey)) throw new HarvestError("invalid_request", 400, "send idemKey, a UUID per harvest attempt");
    if (!Number.isSafeInteger(req.expectedBeMicro)) throw new HarvestError("invalid_request", 400, "send expectedBeMicro, the BE amount the confirmation screen showed");
    const expected = req.expectedBeMicro as number;
    // A retry of a harvest that already went through (lost response, double tap) gets the stored answer, although the Beast is gone now.
    const done = await this.d.pool.query<{ result: HarvestResult }>(
      `SELECT l.result FROM ledger_txn l JOIN harvests h ON h.txn_id = l.id WHERE l.account_id = $1 AND l.idem_key = $2 AND h.beast_id = $3 AND l.result IS NOT NULL`,
      [accountId, req.idemKey, beastId]);
    if (done.rows[0]) {
      if (done.rows[0].result.beMicro !== expected) throw new HarvestError("reward_changed", 409, "the reward is not what was shown");
      return { result: done.rows[0].result, replayed: true };
    }
    // The request hash covers what the server resolved now (Beast, level, tier, amount): the same key with other facts is refused.
    const pre = this.previewOf(await this.beast(this.d.pool, accountId, beastId, false), false);
    if (pre.reason === "starter") throw new HarvestError("starter_not_harvestable", 409, "the starter Beast can never be harvested");
    if (pre.reason === "demo_tamed") throw new HarvestError("demo_tamed_not_harvestable", 409, "a Beast tamed through the demo switch can never be harvested");
    if (pre.reason === "test_leveled") throw new HarvestError("test_leveled_not_harvestable", 409, "a Beast whose level was set by the test tool can never be harvested");
    if (pre.reason === "not_tamed") throw new HarvestError("not_tamed", 409, "only a tamed Beast can be harvested");
    if (pre.tier === null || pre.beMicro === null) throw new HarvestError("not_eligible", 409, "this Beast has not reached a harvest level");
    if (pre.beMicro !== expected) throw new HarvestError("reward_changed", 409, "the reward is not what was shown; open the Beast again");
    const reward = pre;
    const out = await runLedgerAction<HarvestResult>(this.d.pool, {
      accountId, action: "harvest", idemKey: req.idemKey,
      request: { beastId, speciesId: pre.speciesId, level: pre.level, tier: pre.tier, beMicro: pre.beMicro },
    }, async (tx) => {
      const b = await this.beast(tx.client, accountId, beastId, true);
      const now = this.previewOf(b, await this.inBattle(tx.client, accountId));
      if (now.reason === "starter") throw new HarvestError("starter_not_harvestable", 409, "the starter Beast can never be harvested");
      if (now.reason === "demo_tamed") throw new HarvestError("demo_tamed_not_harvestable", 409, "a Beast tamed through the demo switch can never be harvested");
      if (now.reason === "test_leveled") throw new HarvestError("test_leveled_not_harvestable", 409, "a Beast whose level was set by the test tool can never be harvested");
      if (now.reason === "in_battle") throw new HarvestError("in_battle", 409, "finish the battle first");
      if (!now.eligible || now.tier !== reward.tier || now.beMicro !== reward.beMicro) throw new HarvestError("reward_changed", 409, "the Beast changed; open it again");
      const ins = await tx.client.query<{ id: string }>(
        `INSERT INTO harvests (account_id, beast_id, species_id, rarity, level, tier, be_micro, php_reference_centavos, txn_id)
         SELECT $1, $2, $3, $4, $5, $6, $7, $8, id FROM ledger_txn WHERE account_id = $1 AND idem_key = $9 RETURNING id`,
        [accountId, beastId, now.speciesId, now.rarity, now.level, now.tier, now.beMicro, now.phpReferenceCentavos, req.idemKey]);
      const harvestId = ins.rows[0]!.id;
      await tx.client.query("UPDATE beasts SET state = 'harvested', version = version + 1 WHERE id = $1 AND state = 'tamed'", [beastId]);
      await tx.be({ accountId, amountMicro: now.beMicro!, kind: "available", reason: "harvest", sourceType: "harvest", sourceId: harvestId });
      const bal = await tx.balance(accountId);
      return { harvestId, beastId, tier: now.tier!, beMicro: now.beMicro!, balanceBeAvailableMicro: bal.beAvailableMicro };
    }).catch((e: unknown) => { throw e instanceof IdempotencyKeyReusedError ? new HarvestError("idempotency_key_reused", 409, "this request key was used for something else") : e; });
    return { result: out.result, replayed: out.replayed };
  }

  private async beast(q: pg.Pool | pg.PoolClient, accountId: string, beastId: string, lock: boolean): Promise<BeastRow> {
    if (!UUID.test(beastId)) throw new HarvestError("not_found", 404, "no such Beast");
    const r = await q.query<BeastRow>(`SELECT id, species_id, state, level, obtained_via, test_leveled FROM beasts WHERE id = $1 AND account_id = $2${lock ? " FOR UPDATE" : ""}`, [beastId, accountId]);
    if (!r.rows[0] || r.rows[0].state === "harvested") throw new HarvestError("not_found", 404, "no such Beast");
    return r.rows[0];
  }
  private async inBattle(q: pg.Pool | pg.PoolClient, accountId: string): Promise<boolean> {
    return (await q.query("SELECT 1 FROM battles WHERE account_id = $1 AND status IN ('setup', 'active')", [accountId])).rowCount === 1;
  }

  private previewOf(b: BeastRow, inBattle: boolean): HarvestPreview {
    const sp = this.d.combat.species[b.species_id];
    if (!sp) throw new HarvestError("not_configured", 503, "no data for this species");
    const tiers = this.d.table.tiers;
    const tier = harvestTier(b.level, tiers);
    const reward = tier === null ? null : this.d.table.reward(tier, sp.rarity);
    const next = nextHarvestTier(b.level, tiers);
    // Director 2026-12-22: the free starter is never harvestable, at any level (also enforced by a database trigger, migration 0017).
    const reason = b.obtained_via === "starter" ? "starter" : b.obtained_via === "capture_demo" ? "demo_tamed" : b.test_leveled ? "test_leveled" : b.state !== "tamed" ? "not_tamed" : tier === null ? "too_low" : inBattle ? "in_battle" : null;
    return {
      beastId: b.id, speciesId: b.species_id, rarity: sp.rarity, level: b.level,
      eligible: reason === null && reward !== null, reason,
      tier, beMicro: reward?.beMicro ?? null, phpReferenceCentavos: reward?.phpReferenceCentavos ?? null,
      next: next ? { ...next, beMicro: this.d.table.reward(next.tier, sp.rarity)?.beMicro ?? null } : null,
      permanent: true,
    };
  }
}
