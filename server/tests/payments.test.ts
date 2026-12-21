import { randomUUID } from "node:crypto";
import { join } from "node:path";
import pg from "pg";
import { afterAll, beforeAll, expect, it } from "vitest";
import { loadSkuCatalog } from "../packages/data/src/index.ts";
import { NO_BEAST_DATA, PaymentsService, PurchaseError, SandboxProvider, type GameCatalog } from "../packages/payments/src/index.ts";
import { describeDb, failure, newAccount, useTestDb } from "./db_helper.ts";

const SKUS = loadSkuCatalog(join(import.meta.dirname, "..", "..", "data"));   // the real DES price files
let speciesOk = true;
const GAME: GameCatalog = {
  speciesInfo: (id) => (speciesOk && id.startsWith("beast_ph_") ? { rarity: id === "beast_ph_08" ? "epic" : "rare", hp: 40, apMax: 6 } : null),
  starterSpecies: () => ["beast_ph_01", "beast_ph_02", "beast_ph_03"],
};

describeDb("payments (ENG-007)", () => {
  const db = useTestDb();
  let pool: pg.Pool;
  let sandbox: SandboxProvider;
  let pay: PaymentsService;
  let payNoData: PaymentsService;
  let clock = Date.now();

  const q = async (sql: string, p: unknown[] = []) => (await db().client.query(sql, p)).rows;
  const flag = (on: boolean) => q("UPDATE feature_flags SET enabled = $1 WHERE key = 'payments_enabled'", [on]);
  const make = (game: GameCatalog) => new PaymentsService({ pool, providers: { sandbox }, activeProvider: "sandbox", skus: SKUS, game, now: () => new Date(clock) });

  beforeAll(async () => {
    pool = new pg.Pool({ connectionString: db().url, max: 8 });
    pool.on("error", () => undefined);
    pool.on("connect", (c) => void c.query("SET ROLE hiraya_app"));
    sandbox = new SandboxProvider("s".repeat(32), () => new Date(clock));
    pay = make(GAME);
    payNoData = make(NO_BEAST_DATA);
    await flag(true);
  });
  afterAll(async () => { await pool.end(); });

  const buy = (acct: string, skuId: string, targetId: string | null = null, idemKey = randomUUID()) => pay.createPurchase(acct, { skuId, targetId, idemKey });
  const hook = (ref: string, kind: "paid" | "failed" | "expired" | "refunded", over = {}) => {
    const e = sandbox.simulate(ref, kind, over);
    return pay.handleWebhook("sandbox", e.headers, e.rawBody);
  };
  const refOf = async (id: string) => (await q("SELECT provider_ref FROM purchases WHERE id = $1", [id]))[0].provider_ref as string;
  const status = async (id: string) => (await q("SELECT status FROM purchases WHERE id = $1", [id]))[0].status as string;
  const candies = async (acct: string) => Number((await q("SELECT qty FROM inventory WHERE account_id = $1 AND item_id = 'item_beast_candy'", [acct]))[0]?.qty ?? 0);
  const code = async (p: Promise<unknown>) => { try { await p; } catch (e) { return (e as PurchaseError).code; } return "no_error"; };
  async function beast(acct: string, species = "beast_ph_04", state = "captured") {
    return (await q("INSERT INTO beasts (account_id, species_id, state, hp, ap_max, obtained_via) VALUES ($1, $2, $3, 30, 5, 'capture') RETURNING id", [acct, species, state]))[0].id as string;
  }

  it("refuses to sell anything while payments_enabled is off", async () => {
    const a = await newAccount(db().client);
    await flag(false);
    expect(await code(buy(a, "sku_beast_candy"))).toBe("payments_disabled");
    await flag(true);
  });

  it("prices from the server's data files and opens a pending sandbox checkout", async () => {
    const a = await newAccount(db().client);
    const p = await buy(a, "sku_beast_candy");
    expect(p).toMatchObject({ status: "pending", priceCentavos: 35000, currency: "PHP", skuId: "sku_beast_candy" });
    expect(p.checkoutUrl).toMatch(/^sandbox:\/\/pay\/sbx_/);
    expect(await code(buy(a, "sku_nope"))).toBe("unknown_sku");
  });

  it("is idempotent on the key: same key returns the same purchase, a different item is rejected", async () => {
    const a = await newAccount(db().client);
    const key = randomUUID();
    const p1 = await buy(a, "sku_beast_candy", null, key);
    const p2 = await buy(a, "sku_beast_candy", null, key);
    expect(p2.id).toBe(p1.id);
    expect(p2.checkoutUrl).toBe(p1.checkoutUrl);
    expect(await code(buy(a, "sku_starter_beast", "beast_ph_01", key))).toBe("idempotency_key_reused");
    expect(Number((await q("SELECT count(*) AS n FROM purchases WHERE account_id = $1", [a]))[0].n)).toBe(1);
  });

  it("fulfils a paid webhook exactly once, even if the provider redelivers it", async () => {
    const a = await newAccount(db().client);
    const p = await buy(a, "sku_beast_candy");
    const ref = await refOf(p.id);
    const first = sandbox.simulate(ref, "paid");
    expect(await pay.handleWebhook("sandbox", first.headers, first.rawBody)).toEqual({ httpStatus: 200, outcome: "applied" });
    expect(await status(p.id)).toBe("fulfilled");
    expect(await candies(a)).toBe(1);
    expect((await pay.handleWebhook("sandbox", first.headers, first.rawBody)).outcome).toBe("duplicate");   // exact redelivery
    expect((await hook(ref, "paid")).outcome).toBe("duplicate");                                          // new event id
    expect(await candies(a)).toBe(1);
    const log = await q("SELECT to_status FROM purchase_log WHERE purchase_id = $1 ORDER BY id", [p.id]);
    expect(log.map((r) => r.to_status)).toEqual(["created", "pending", "paid", "fulfilled"]);
  });

  it("five simultaneous paid webhooks still grant exactly one item", async () => {
    const a = await newAccount(db().client);
    const p = await buy(a, "sku_beast_candy");
    const ref = await refOf(p.id);
    const rs = await Promise.all([1, 2, 3, 4, 5].map(() => hook(ref, "paid")));
    expect(rs.every((r) => r.httpStatus === 200)).toBe(true);
    expect(await candies(a)).toBe(1);
    expect(await status(p.id)).toBe("fulfilled");
  });

  it("rejects a bad signature, stores it, and changes nothing", async () => {
    const a = await newAccount(db().client);
    const p = await buy(a, "sku_beast_candy");
    const ref = await refOf(p.id);
    const forged = sandbox.sign(JSON.stringify({ id: "x", kind: "paid", providerRef: ref, amountCentavos: 35000, currency: "PHP" }));
    forged.headers["x-sandbox-signature"] = "00".repeat(32);
    expect(await pay.handleWebhook("sandbox", forged.headers, forged.rawBody)).toEqual({ httpStatus: 401, outcome: "bad_signature" });
    expect(await status(p.id)).toBe("pending");
    expect(await candies(a)).toBe(0);
    expect((await q("SELECT signature_ok, outcome FROM payment_events WHERE outcome = 'bad_signature' ORDER BY id DESC LIMIT 1"))[0]).toEqual({ signature_ok: false, outcome: "bad_signature" });
    expect((await pay.handleWebhook("nope", {}, Buffer.from("{}"))).httpStatus).toBe(404);
  });

  it("does not fulfil when the paid amount differs from the price, and records why", async () => {
    const a = await newAccount(db().client);
    const p = await buy(a, "sku_beast_candy");
    const r = await hook(await refOf(p.id), "paid", { amountCentavos: 100 });
    expect(r.outcome).toBe("flagged");
    expect(await status(p.id)).toBe("pending");
    expect(await candies(a)).toBe(0);
    const log = await q("SELECT reason, detail FROM purchase_log WHERE purchase_id = $1 AND reason = 'payment_amount_mismatch'", [p.id]);
    expect(log[0].detail).toMatchObject({ got: 100, expected: 35000 });
  });

  it("acknowledges webhooks for purchases it does not know", async () => {
    const r = await hook("sbx_unknown", "paid", { amountCentavos: 1 });
    expect(r).toEqual({ httpStatus: 200, outcome: "unknown_purchase" });
  });

  it("tames a captured Beast at its rarity price and flips its state on payment", async () => {
    const a = await newAccount(db().client);
    const b = await beast(a);
    const p = await buy(a, "sku_tame", b);
    expect(p.priceCentavos).toBe(60000);   // "rare" from data/economy/taming.json, chosen by the server
    expect(await code(buy(a, "sku_tame", b))).toBe("purchase_in_progress");
    await hook(await refOf(p.id), "paid");
    expect((await q("SELECT state, version FROM beasts WHERE id = $1", [b]))[0]).toEqual({ state: "tamed", version: 2 });
    expect(await status(p.id)).toBe("fulfilled");
  });

  it("refuses to tame Beasts that are not the buyer's own captured Beasts, or when species data is missing", async () => {
    const a = await newAccount(db().client);
    const other = await newAccount(db().client);
    expect(await code(buy(a, "sku_tame", await beast(other)))).toBe("target_not_eligible");
    expect(await code(buy(a, "sku_tame", await beast(a, "beast_ph_04", "tamed")))).toBe("target_not_eligible");
    expect(await code(buy(a, "sku_tame", "not-a-uuid"))).toBe("invalid_target");
    expect(await code(payNoData.createPurchase(a, { skuId: "sku_tame", targetId: await beast(a), idemKey: randomUUID() }))).toBe("not_configured");
  });

  it("sells one starter Beast per account and creates it tamed at level 1", async () => {
    const a = await newAccount(db().client);
    expect(await code(payNoData.createPurchase(a, { skuId: "sku_starter_beast", targetId: "beast_ph_01", idemKey: randomUUID() }))).toBe("not_configured");
    expect(await code(buy(a, "sku_starter_beast", "beast_ph_05"))).toBe("invalid_target");
    const p = await buy(a, "sku_starter_beast", "beast_ph_02");
    expect(p.priceCentavos).toBe(30000);
    expect(await code(buy(a, "sku_starter_beast", "beast_ph_03"))).toBe("starter_already_purchased");
    await hook(await refOf(p.id), "paid");
    expect((await q("SELECT species_id, state, level, hp, obtained_via FROM beasts WHERE account_id = $1", [a]))[0])
      .toEqual({ species_id: "beast_ph_02", state: "tamed", level: 1, hp: 40, obtained_via: "starter" });
  });

  it("a failed or expired payment frees the target for a new purchase", async () => {
    const a = await newAccount(db().client);
    const b = await beast(a);
    const p1 = await buy(a, "sku_tame", b);
    await hook(await refOf(p1.id), "failed");
    expect(await status(p1.id)).toBe("failed");
    const p2 = await buy(a, "sku_tame", b);
    expect(p2.id).not.toBe(p1.id);
  });

  it("keeps a paid purchase when fulfilment cannot run, then fulfils it on the next reconcile", async () => {
    const a = await newAccount(db().client);
    const p = await buy(a, "sku_starter_beast", "beast_ph_01");
    speciesOk = false;
    await hook(await refOf(p.id), "paid");
    expect(await status(p.id)).toBe("paid");
    expect((await q("SELECT 1 FROM purchase_log WHERE purchase_id = $1 AND reason = 'fulfillment_failed'", [p.id])).length).toBe(1);
    speciesOk = true;
    expect(await pay.reconcilePending()).toMatchObject({ fulfilled: 1 });
    expect(await status(p.id)).toBe("fulfilled");
    expect(Number((await q("SELECT count(*) AS n FROM beasts WHERE account_id = $1", [a]))[0].n)).toBe(1);
  });

  it("reconcile finds payments whose webhook never arrived, and expires abandoned checkouts", async () => {
    const a = await newAccount(db().client);
    const paidP = await buy(a, "sku_beast_candy");
    const abandoned = await buy(a, "sku_beast_candy");
    const fresh = await buy(a, "sku_beast_candy");
    sandbox.simulate(await refOf(paidP.id), "paid");     // provider took the money; we never got the webhook
    const real = clock;
    clock = real + 16 * 60_000;
    await pay.reconcilePending();
    expect(await status(paidP.id)).toBe("fulfilled");
    expect(await candies(a)).toBe(1);
    expect(await status(abandoned.id)).toBe("pending");  // not old enough to expire yet
    clock = real + 25 * 3600_000;
    await pay.reconcilePending();
    expect(await status(abandoned.id)).toBe("expired");
    expect(await status(fresh.id)).toBe("expired");
    clock = real;
  });

  it("fulfils a payment that arrives after the purchase had expired", async () => {
    const a = await newAccount(db().client);
    const p = await buy(a, "sku_beast_candy");
    const ref = await refOf(p.id);
    await hook(ref, "expired");
    expect(await status(p.id)).toBe("expired");
    await hook(ref, "paid");
    expect(await status(p.id)).toBe("fulfilled");
    expect((await q("SELECT 1 FROM purchase_log WHERE purchase_id = $1 AND reason = 'paid_after_expired'", [p.id])).length).toBe(1);
  });

  it("records a refund for review without taking the Beast back (Q-P2 undecided)", async () => {
    const a = await newAccount(db().client);
    const b = await beast(a);
    const p = await buy(a, "sku_tame", b);
    const ref = await refOf(p.id);
    await hook(ref, "paid");
    await hook(ref, "refunded");
    expect(await status(p.id)).toBe("refunded");
    expect((await q("SELECT state FROM beasts WHERE id = $1", [b]))[0].state).toBe("tamed");
    expect((await q("SELECT 1 FROM purchase_log WHERE purchase_id = $1 AND reason = 'webhook_refunded_needs_review'", [p.id])).length).toBe(1);
  });

  it("never fulfils a purchase that is not paid, however it is called", async () => {
    const a = await newAccount(db().client);
    const p = await buy(a, "sku_beast_candy");
    expect(await pay.fulfill(p.id)).toBe(false);
    expect(await candies(a)).toBe(0);
    await hook(await refOf(p.id), "paid");
    await hook(await refOf(p.id), "refunded");
    expect(await pay.fulfill(p.id)).toBe(false);
    expect(await candies(a)).toBe(1);
  });

  it("keeps purchase history and webhook events append-only, even for the app role", async () => {
    const c = new pg.Client({ connectionString: db().url });
    await c.connect();
    await c.query("SET ROLE hiraya_app");
    expect(await failure(c, "UPDATE purchase_log SET reason = 'x'")).toMatch(/permission denied|append-only/);
    expect(await failure(c, "DELETE FROM payment_events")).toMatch(/permission denied|append-only/);
    expect(await failure(c, "TRUNCATE purchase_log")).toMatch(/permission denied|append-only/);
    expect(await failure(c, "DELETE FROM purchases")).toMatch(/permission denied/);
    await c.end();
  });
});

