// Purchases service (ENG-007). TECHNICAL_ARCHITECTURE §9, D-ENG-020 (PROPOSED).
// Rules: the server prices every purchase; a provider redirect is never proof of payment (only a verified
// webhook or a provider status poll is); every webhook is stored as received; fulfilment runs exactly once.
import { randomUUID } from "node:crypto";
import type pg from "pg";
import { runLedgerAction } from "../../ledger/src/index.ts";
import type { SkuCatalog, Sku } from "../../data/src/skus.ts";
import type { StarterKit } from "../../data/src/starter_kit.ts";
import type { GameCatalog, PaymentProvider, WebhookEvent } from "./types.ts";

export class PurchaseError extends Error {
  readonly code: string;
  readonly status: number;
  constructor(code: string, status: number, message: string) {
    super(message);
    this.code = code;
    this.status = status;
  }
}
/** Fulfilment could not be completed; the purchase stays `paid` and is retried. */
class FulfillmentError extends Error {}
class NotFulfillable extends Error {}

export interface PaymentsDeps {
  pool: pg.Pool;
  providers: Record<string, PaymentProvider>;
  activeProvider: string;
  skus: SkuCatalog;
  game: GameCatalog;
  /** One-time item grant that comes with a fulfilled starter purchase (D-DES-044); null/absent = no kit configured. */
  starterKit?: StarterKit | null;
  now?: () => Date;
}
export interface PurchaseView {
  id: string; status: string; skuId: string; targetId: string | null; priceCentavos: number; currency: string;
  checkoutUrl: string | null; expiresAt: string | null;
}
export interface WebhookResult { httpStatus: number; outcome: string }

interface Row {
  id: string; account_id: string; sku_id: string; sku_kind: string; target_id: string | null; price_centavos: string;
  status: string; provider: string; provider_ref: string | null; checkout_url: string | null; expires_at: Date | null; created_at: Date;
}
type Db = pg.Pool | pg.PoolClient;
const UUID = /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i;
const PENDING_CHECK_AFTER_MS = 15 * 60_000;   // GDD/arch §9 step 6
const EXPIRE_AFTER_MS = 24 * 3600_000;        // PROPOSED

export class PaymentsService {
  private readonly d: PaymentsDeps;
  private readonly now: () => Date;
  constructor(deps: PaymentsDeps) {
    this.d = deps;
    this.now = deps.now ?? (() => new Date());
  }

  // ---- create -------------------------------------------------------------------------------------------------

  async createPurchase(accountId: string, input: { skuId: unknown; targetId: unknown; idemKey: unknown }): Promise<PurchaseView> {
    const flag = await this.d.pool.query<{ enabled: boolean }>("SELECT enabled FROM feature_flags WHERE key = 'payments_enabled'");
    if (!flag.rows[0]?.enabled) throw new PurchaseError("payments_disabled", 403, "payments are not available yet");
    if (typeof input.idemKey !== "string" || !UUID.test(input.idemKey)) throw new PurchaseError("invalid_idem_key", 400, "idemKey must be a UUID");
    if (typeof input.skuId !== "string") throw new PurchaseError("unknown_sku", 404, "unknown item");
    const sku = this.d.skus.sku(input.skuId);
    if (!sku) throw new PurchaseError("unknown_sku", 404, "unknown item");
    const target = input.targetId === undefined || input.targetId === null ? null : typeof input.targetId === "string" ? input.targetId : undefined;
    if (target === undefined) throw new PurchaseError("invalid_target", 400, "targetId must be a string");
    const price = await this.resolve(accountId, sku, target);

    let row: Row;
    try {
      const ins = await this.d.pool.query<Row>(
        `INSERT INTO purchases (account_id, sku_id, sku_kind, target_id, price_centavos, provider, idem_key)
         VALUES ($1, $2, $3, $4, $5, $6, $7) ON CONFLICT (account_id, idem_key) DO NOTHING RETURNING *`,
        [accountId, sku.id, sku.kind, target, price, this.d.activeProvider, input.idemKey]);
      if (ins.rows[0]) {
        row = ins.rows[0];
        await this.log(this.d.pool, row.id, null, "created", "purchase_created", { priceCentavos: price });
      } else {
        const ex = await this.d.pool.query<Row>("SELECT * FROM purchases WHERE account_id = $1 AND idem_key = $2", [accountId, input.idemKey]);
        row = ex.rows[0]!;
        if (row.sku_id !== sku.id || (row.target_id ?? null) !== target) throw new PurchaseError("idempotency_key_reused", 409, "that key was used for a different purchase");
      }
    } catch (err) {
      if (err instanceof PurchaseError) throw err;
      const e = err as { code?: string; constraint?: string };
      if (e.code === "23505") {
        if (e.constraint === "purchases_one_starter_idx") throw new PurchaseError("starter_already_purchased", 409, "this account already has a starter Beast purchase");
        throw new PurchaseError("purchase_in_progress", 409, "this item already has a purchase in progress");
      }
      throw err;
    }
    if (row.status === "created") row = await this.openCheckout(row);
    return view(row);
  }

  private async resolve(accountId: string, sku: Sku, target: string | null): Promise<number> {
    const positive = (n: number | null): number => {
      if (n === null || !Number.isSafeInteger(n) || n <= 0) throw new PurchaseError("not_configured", 503, "this item has no price configured");
      return n;
    };
    switch (sku.kind) {
      case "recovery":
        if (target !== null) throw new PurchaseError("invalid_target", 400, "this item takes no target");
        if (!sku.grantsItem) throw new PurchaseError("not_configured", 503, "this item grants nothing");
        return positive(sku.fixedCentavos);
      case "starter_beast": {
        const starters = this.d.game.starterSpecies();
        if (starters.length === 0) throw new PurchaseError("not_configured", 503, "starter Beasts are not available yet");
        if (target === null || !starters.includes(target)) throw new PurchaseError("invalid_target", 400, "pick one of the starter Beasts");
        return positive(sku.fixedCentavos);
      }
      case "tame": {
        if (target === null || !UUID.test(target)) throw new PurchaseError("invalid_target", 400, "pick a captured Beast");
        const b = await this.d.pool.query<{ species_id: string; state: string }>("SELECT species_id, state FROM beasts WHERE id = $1 AND account_id = $2", [target, accountId]);
        if (!b.rows[0] || b.rows[0].state !== "captured") throw new PurchaseError("target_not_eligible", 409, "that Beast cannot be tamed");
        const info = this.d.game.speciesInfo(b.rows[0].species_id);
        if (!info) throw new PurchaseError("not_configured", 503, "taming is not available yet");
        return positive(this.d.skus.tamingPrice(info.rarity));
      }
      default:
        throw new PurchaseError("sku_not_purchasable", 400, "this item cannot be bought yet");
    }
  }

  private async openCheckout(row: Row): Promise<Row> {
    const provider = this.d.providers[row.provider];
    if (!provider) throw new PurchaseError("provider_unavailable", 502, "payment provider is not configured");
    let co;
    try {
      co = await provider.createCheckout({ purchaseId: row.id, accountId: row.account_id, skuId: row.sku_id, amountCentavos: Number(row.price_centavos), currency: "PHP" });
    } catch {
      throw new PurchaseError("provider_unavailable", 502, "could not start the payment, try again");
    }
    // Only the first of several simultaneous requests moves created -> pending; a later one returns the winner's row.
    const up = await this.d.pool.query<Row>(
      `UPDATE purchases SET status = 'pending', provider_ref = $2, checkout_url = $3, expires_at = $4, updated_at = now()
       WHERE id = $1 AND status = 'created' RETURNING *`, [row.id, co.providerRef, co.checkoutUrl, co.expiresAt]);
    if (up.rows[0]) {
      await this.log(this.d.pool, row.id, "created", "pending", "checkout_opened", { provider: row.provider });
      return up.rows[0];
    }
    return (await this.d.pool.query<Row>("SELECT * FROM purchases WHERE id = $1", [row.id])).rows[0]!;
  }

  async getPurchase(accountId: string, id: string): Promise<PurchaseView> {
    if (!UUID.test(id)) throw new PurchaseError("not_found", 404, "no such purchase");
    const r = await this.d.pool.query<Row>("SELECT * FROM purchases WHERE id = $1 AND account_id = $2", [id, accountId]);
    if (!r.rows[0]) throw new PurchaseError("not_found", 404, "no such purchase");
    return view(r.rows[0]);
  }

  /** Provider reference of one of the account's own purchases (used by the dev-only sandbox pay endpoint). */
  async providerRef(accountId: string, id: string): Promise<{ provider: string; ref: string } | null> {
    if (!UUID.test(id)) return null;
    const r = await this.d.pool.query<{ provider: string; provider_ref: string | null }>("SELECT provider, provider_ref FROM purchases WHERE id = $1 AND account_id = $2", [id, accountId]);
    const row = r.rows[0];
    return row?.provider_ref ? { provider: row.provider, ref: row.provider_ref } : null;
  }

  // ---- webhooks -----------------------------------------------------------------------------------------------

  async handleWebhook(providerId: string, headers: Record<string, string>, rawBody: Buffer): Promise<WebhookResult> {
    const provider = this.d.providers[providerId];
    if (!provider) return { httpStatus: 404, outcome: "unknown_provider" };
    const raw = rawBody.toString("utf8");
    const event = provider.verifyWebhook(headers, rawBody);
    if (!event) {
      await this.storeEvent(this.d.pool, providerId, null, null, raw, false, "bad_signature");
      return { httpStatus: 401, outcome: "bad_signature" };
    }
    let fulfillId: string | null = null;
    let outcome: string;
    const client = await this.d.pool.connect();
    try {
      await client.query("BEGIN");
      const r = await this.applyEvent(client, providerId, event);
      outcome = r.outcome;
      fulfillId = r.fulfillId;
      await this.storeEvent(client, providerId, event.providerRef, event.id, raw, true, outcome);
      await client.query("COMMIT");
    } catch (err) {
      await client.query("ROLLBACK").catch(() => undefined);
      await this.storeEvent(this.d.pool, providerId, event.providerRef, event.id, raw, true, "error").catch(() => undefined);
      throw err;
    } finally {
      client.release();
    }
    if (fulfillId) await this.fulfill(fulfillId).catch((e: unknown) => console.error("payments: fulfilment error", e));
    return { httpStatus: 200, outcome };
  }

  private async applyEvent(client: pg.PoolClient, providerId: string, e: WebhookEvent): Promise<{ outcome: string; fulfillId: string | null }> {
    const r = await client.query<Row>("SELECT * FROM purchases WHERE provider = $1 AND provider_ref = $2 FOR UPDATE", [providerId, e.providerRef]);
    const p = r.rows[0];
    if (!p) return { outcome: "unknown_purchase", fulfillId: null };
    const set = async (to: string, reason: string, extra = ""): Promise<void> => {
      await client.query(`UPDATE purchases SET status = $2, updated_at = now() ${extra} WHERE id = $1`, [p.id, to]);
      await this.log(client, p.id, p.status, to, reason, { eventId: e.id });
    };
    switch (e.kind) {
      case "paid": {
        if (["paid", "fulfilled", "refunded", "reversed"].includes(p.status)) return { outcome: "duplicate", fulfillId: null };
        if (e.currency !== "PHP" || e.amountCentavos !== Number(p.price_centavos)) {
          // Money arrived but not the amount we priced: do not fulfil, keep the evidence, let a person look (D-ENG-020).
          await this.log(client, p.id, p.status, p.status, "payment_amount_mismatch", { eventId: e.id, got: e.amountCentavos, currency: e.currency, expected: Number(p.price_centavos) });
          return { outcome: "flagged", fulfillId: null };
        }
        await set("paid", p.status === "expired" || p.status === "failed" ? `paid_after_${p.status}` : "webhook_paid", ", paid_at = now()");
        return { outcome: "applied", fulfillId: p.id };
      }
      case "failed":
      case "expired":
        if (p.status !== "created" && p.status !== "pending") return { outcome: "ignored", fulfillId: null };
        await set(e.kind, `webhook_${e.kind}`);
        return { outcome: "applied", fulfillId: null };
      case "refunded":
        if (p.status !== "paid" && p.status !== "fulfilled") return { outcome: "ignored", fulfillId: null };
        // Taming reversal policy is undecided (Q-P2): record only, never take the Beast back automatically.
        await set("refunded", "webhook_refunded_needs_review");
        return { outcome: "applied", fulfillId: null };
    }
  }

  // ---- fulfilment ---------------------------------------------------------------------------------------------

  /** Exactly-once: the purchase id is the ledger idempotency key. Returns true if this call fulfilled it. */
  async fulfill(purchaseId: string): Promise<boolean> {
    const head = await this.d.pool.query<{ account_id: string }>("SELECT account_id FROM purchases WHERE id = $1", [purchaseId]);
    if (!head.rows[0]) return false;
    try {
      const out = await runLedgerAction(this.d.pool, {
        accountId: head.rows[0].account_id, action: "purchase_fulfill", idemKey: purchaseId, request: { purchaseId },
      }, async (tx) => {
        const r = await tx.client.query<Row>("SELECT * FROM purchases WHERE id = $1 FOR UPDATE", [purchaseId]);
        const p = r.rows[0]!;
        if (p.status !== "paid") throw new NotFulfillable();   // rolls back: no stored result, so a later retry still works
        await this.grant(tx.client, p);
        await tx.client.query("UPDATE purchases SET status = 'fulfilled', updated_at = now() WHERE id = $1", [p.id]);
        await this.log(tx.client, p.id, "paid", "fulfilled", "fulfilled", {});
        return { fulfilled: true };
      });
      return out.result["fulfilled"] === true && !out.replayed;
    } catch (err) {
      if (err instanceof NotFulfillable) return false;
      if (err instanceof FulfillmentError) {
        await this.log(this.d.pool, purchaseId, "paid", "paid", "fulfillment_failed", { message: err.message });
        return false;
      }
      throw err;
    }
  }

  private async grant(c: pg.PoolClient, p: Row): Promise<void> {
    const sku = this.d.skus.sku(p.sku_id);
    if (!sku) throw new FulfillmentError(`sku ${p.sku_id} no longer exists`);
    switch (sku.kind) {
      case "recovery":
        if (!sku.grantsItem) throw new FulfillmentError("sku grants nothing");
        await c.query(
          `INSERT INTO inventory (account_id, item_id, qty) VALUES ($1, $2, 1)
           ON CONFLICT (account_id, item_id) DO UPDATE SET qty = inventory.qty + 1`, [p.account_id, sku.grantsItem]);
        return;
      case "starter_beast": {
        const info = p.target_id ? this.d.game.speciesInfo(p.target_id) : null;
        if (!info) throw new FulfillmentError(`no species data for ${p.target_id}`);
        await c.query(
          `INSERT INTO beasts (account_id, species_id, state, level, hp, ap_max, obtained_via) VALUES ($1, $2, 'tamed', 1, $3, $4, 'starter')`,
          [p.account_id, p.target_id, info.hp, info.apMax]);
        await this.grantStarterKit(c, p);
        return;
      }
      case "tame": {
        const u = await c.query(
          "UPDATE beasts SET state = 'tamed', version = version + 1 WHERE id = $1 AND account_id = $2 AND state = 'captured'", [p.target_id, p.account_id]);
        if (u.rowCount === 0) throw new FulfillmentError("target Beast is no longer a captured Beast of this account");
        return;
      }
      default:
        throw new FulfillmentError(`no fulfilment for sku kind ${sku.kind}`);
    }
  }

  /**
   * D-DES-044 / starter_kit_spec C3-C6: inside the fulfilment transaction (so the Beast, the grant rows, the inventory change and the purchase
   * status commit together or not at all). Inventory is changed only for a row that THIS statement newly inserted, and by adding the
   * quantity, so a replay, a second callback or a reconciliation retry adds nothing and never replaces an existing stack. No ledger entry.
   */
  private async grantStarterKit(c: pg.PoolClient, p: Row): Promise<void> {
    const kit = this.d.starterKit;
    if (!kit) return;
    for (const it of kit.items) {
      const ins = await c.query(
        `INSERT INTO item_grants (account_id, grant_id, item_id, qty, source_purchase_id) VALUES ($1, $2, $3, $4, $5)
         ON CONFLICT (account_id, grant_id, item_id) DO NOTHING`, [p.account_id, kit.grantId, it.itemId, it.qty, p.id]);
      if (ins.rowCount === 1) {
        await c.query(
          `INSERT INTO inventory (account_id, item_id, qty) VALUES ($1, $2, $3)
           ON CONFLICT (account_id, item_id) DO UPDATE SET qty = inventory.qty + EXCLUDED.qty`, [p.account_id, it.itemId, it.qty]);
      }
    }
  }

  // ---- reconciliation job (arch §9 step 6) --------------------------------------------------------------------

  /** Polls the provider for stale pending purchases, expires abandoned ones, retries `paid` purchases that failed to fulfil. */
  async reconcilePending(): Promise<{ checked: number; paid: number; closed: number; fulfilled: number }> {
    const t = this.now().getTime();
    const stale = await this.d.pool.query<Row>(
      "SELECT * FROM purchases WHERE status IN ('created', 'pending') AND created_at < $1 ORDER BY created_at", [new Date(t - PENDING_CHECK_AFTER_MS)]);
    let paid = 0, closed = 0;
    for (const p of stale.rows) {
      const provider = this.d.providers[p.provider];
      const age = t - p.created_at.getTime();
      let kind: WebhookEvent["kind"] | null = null;
      if (provider && p.provider_ref) {
        const s = await provider.getStatus(p.provider_ref).catch(() => "pending" as const);
        if (s === "paid") kind = "paid";
        else if (s === "failed" || s === "expired") kind = s;
      }
      if (!kind && age > EXPIRE_AFTER_MS) kind = "expired";
      if (!kind) continue;
      const ev: WebhookEvent = { id: `reconcile_${randomUUID()}`, kind, providerRef: p.provider_ref ?? "", amountCentavos: Number(p.price_centavos), currency: "PHP" };
      const client = await this.d.pool.connect();
      try {
        await client.query("BEGIN");
        // A purchase that never got a provider ref cannot be looked up by ref; expire it directly.
        if (!p.provider_ref) {
          const c = await client.query("UPDATE purchases SET status = 'expired', updated_at = now() WHERE id = $1 AND status = 'created'", [p.id]);
          if (c.rowCount) await this.log(client, p.id, "created", "expired", "reconcile_never_opened", {});
        } else {
          const r = await this.applyEvent(client, p.provider, ev);
          await this.storeEvent(client, p.provider, p.provider_ref, ev.id, JSON.stringify({ source: "reconcile", kind }), true, r.outcome);
        }
        await client.query("COMMIT");
      } catch (err) {
        await client.query("ROLLBACK").catch(() => undefined);
        throw err;
      } finally {
        client.release();
      }
      if (kind === "paid") paid++; else closed++;
    }
    const toFulfill = await this.d.pool.query<{ id: string }>("SELECT id FROM purchases WHERE status = 'paid' ORDER BY paid_at");
    let fulfilled = 0;
    for (const r of toFulfill.rows) if (await this.fulfill(r.id)) fulfilled++;
    return { checked: stale.rows.length, paid, closed, fulfilled };
  }

  // ---- helpers ------------------------------------------------------------------------------------------------

  private async log(db: Db, id: string, from: string | null, to: string, reason: string, detail: object): Promise<void> {
    await db.query("INSERT INTO purchase_log (purchase_id, from_status, to_status, reason, detail) VALUES ($1, $2, $3, $4, $5)", [id, from, to, reason, JSON.stringify(detail)]);
  }
  private async storeEvent(db: Db, provider: string, ref: string | null, eventId: string | null, raw: string, ok: boolean, outcome: string): Promise<void> {
    await db.query("INSERT INTO payment_events (provider, provider_ref, event_id, raw, signature_ok, outcome) VALUES ($1, $2, $3, $4, $5, $6)", [provider, ref, eventId, raw, ok, outcome]);
  }
}

function view(r: Row): PurchaseView {
  return {
    id: r.id, status: r.status, skuId: r.sku_id, targetId: r.target_id, priceCentavos: Number(r.price_centavos), currency: "PHP",
    checkoutUrl: r.checkout_url, expiresAt: r.expires_at ? r.expires_at.toISOString() : null,
  };
}
