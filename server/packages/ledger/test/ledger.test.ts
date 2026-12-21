import { randomUUID } from "node:crypto";
import pg from "pg";
import { afterAll, beforeAll, expect, it } from "vitest";
import { describeDb, newAccount, useTestDb } from "../../../tests/db_helper.ts";
import {
  IdempotencyKeyReusedError, InsufficientFundsError, LedgerUsageError, canonicalJson, reconcile, runLedgerAction,
  type LedgerTx,
} from "../src/index.ts";

const src = { reason: "test", sourceType: "test", sourceId: "t1" };
const credit = (accountId: string, amount: number) => (tx: LedgerTx) => tx.bc({ accountId, amount, ...src }).then(() => ({ ok: true }));

describeDb("ledger package (ENG-005)", () => {
  const db = useTestDb();
  let pool: pg.Pool;
  beforeAll(() => {
    // The package must work with the application role's privileges, not the owner's.
    pool = new pg.Pool({ connectionString: db().url, max: 12 });
    pool.on("error", () => undefined); // a dropped test database must not surface as an unhandled error
    pool.on("connect", (c) => void c.query("SET ROLE hiraya_app"));
  });
  afterAll(async () => { await pool.end(); });

  const spec = (accountId: string, request: number = 1, idemKey = randomUUID(), action = "grant") =>
    ({ accountId, action, idemKey, request: { n: request } });
  async function bal(id: string) {
    const r = await db().client.query("SELECT bc, be_available_micro AS a, be_hold_micro AS h, version FROM balances WHERE account_id = $1", [id]);
    return { bc: Number(r.rows[0].bc), a: Number(r.rows[0].a), h: Number(r.rows[0].h), version: Number(r.rows[0].version) };
  }
  async function entries(id: string) {
    return Number((await db().client.query("SELECT count(*) AS n FROM ledger_bc WHERE account_id = $1", [id])).rows[0].n);
  }

  it("writes an entry, updates the balances cache and stores the result", async () => {
    const a = await newAccount(db().client);
    const o = await runLedgerAction(pool, spec(a), async (tx) => { await tx.bc({ accountId: a, amount: 500, ...src }); return { granted: 500 }; });
    expect(o.replayed).toBe(false);
    expect(o.result).toEqual({ granted: 500 });
    expect(await bal(a)).toMatchObject({ bc: 500, version: 1 });
    const t = await db().client.query("SELECT result FROM ledger_txn WHERE id = $1", [o.txnId]);
    expect(t.rows[0].result).toEqual({ granted: 500 });
  });

  it("replays a retry without running the body or writing anything", async () => {
    const a = await newAccount(db().client);
    const s = spec(a);
    let runs = 0;
    const body = async (tx: LedgerTx) => { runs++; await tx.bc({ accountId: a, amount: 100, ...src }); return { n: runs }; };
    const first = await runLedgerAction(pool, s, body);
    const second = await runLedgerAction(pool, s, body);
    expect(runs).toBe(1);
    expect(second).toMatchObject({ replayed: true, result: { n: 1 }, txnId: first.txnId });
    expect(await bal(a)).toMatchObject({ bc: 100 });
    expect(await entries(a)).toBe(1);
  });

  it("rejects a reused key with a different request, and writes nothing", async () => {
    const a = await newAccount(db().client);
    const key = randomUUID();
    await runLedgerAction(pool, spec(a, 1, key), credit(a, 100));
    await expect(runLedgerAction(pool, spec(a, 2, key), credit(a, 999))).rejects.toBeInstanceOf(IdempotencyKeyReusedError);
    await expect(runLedgerAction(pool, spec(a, 1, key, "other_action"), credit(a, 999))).rejects.toBeInstanceOf(IdempotencyKeyReusedError);
    expect(await bal(a)).toMatchObject({ bc: 100 });
  });

  it("scopes idempotency keys to the actor", async () => {
    const a = await newAccount(db().client);
    const b = await newAccount(db().client);
    const key = randomUUID();
    await runLedgerAction(pool, spec(a, 1, key), credit(a, 10));
    const o = await runLedgerAction(pool, spec(b, 1, key), credit(b, 20));
    expect(o.replayed).toBe(false);
    expect(await bal(b)).toMatchObject({ bc: 20 });
  });

  it("writes several entries per action across BC and BE, with contiguous entry numbers", async () => {
    const a = await newAccount(db().client);
    const o = await runLedgerAction(pool, spec(a), async (tx) => {
      await tx.bc({ accountId: a, amount: 300, ...src });
      await tx.be({ accountId: a, amountMicro: 5_000_000, kind: "available", ...src });
      await tx.be({ accountId: a, amountMicro: -2_000_000, kind: "available", ...src });
      await tx.be({ accountId: a, amountMicro: 2_000_000, kind: "hold", ...src });
      return {};
    });
    expect(await bal(a)).toMatchObject({ bc: 300, a: 3_000_000, h: 2_000_000 });
    const be = await db().client.query("SELECT entry_no FROM ledger_be WHERE txn_id = $1 ORDER BY entry_no", [o.txnId]);
    expect(be.rows.map((r) => r.entry_no)).toEqual([1, 2, 3]);
  });

  it("an action can credit other accounts it declared (referral-style fan-out)", async () => {
    const buyer = await newAccount(db().client);
    const up1 = await newAccount(db().client);
    const up2 = await newAccount(db().client);
    await runLedgerAction(pool, { ...spec(buyer), lock: [up1, up2] }, async (tx) => {
      await tx.bc({ accountId: buyer, amount: 1000, ...src });
      await tx.bc({ accountId: up1, amount: 5, ...src });
      await tx.bc({ accountId: up2, amount: 1, ...src });
      return {};
    });
    expect([(await bal(buyer)).bc, (await bal(up1)).bc, (await bal(up2)).bc]).toEqual([1000, 5, 1]);
  });

  it("rejects entries for accounts that were not locked", async () => {
    const a = await newAccount(db().client);
    const other = await newAccount(db().client);
    await expect(runLedgerAction(pool, spec(a), credit(other, 5))).rejects.toBeInstanceOf(LedgerUsageError);
    expect(await entries(other)).toBe(0);
  });

  it("rolls back EVERYTHING when funds are insufficient, so the key can be retried", async () => {
    const a = await newAccount(db().client);
    await runLedgerAction(pool, spec(a), credit(a, 100));
    const key = randomUUID();
    const spend = async (tx: LedgerTx) => {
      await tx.bc({ accountId: a, amount: 40, ...src });          // succeeds, must also roll back
      await tx.bc({ accountId: a, amount: -200, ...src });
      return {};
    };
    await expect(runLedgerAction(pool, spec(a, 7, key, "spend"), spend)).rejects.toBeInstanceOf(InsufficientFundsError);
    expect(await bal(a)).toMatchObject({ bc: 100 });
    expect(await entries(a)).toBe(1);
    const txn = await db().client.query("SELECT 1 FROM ledger_txn WHERE account_id = $1 AND idem_key = $2", [a, key]);
    expect(txn.rowCount).toBe(0);
    const ok = await runLedgerAction(pool, spec(a, 7, key, "spend"), async (tx) => { await tx.bc({ accountId: a, amount: -60, ...src }); return { paid: 60 }; });
    expect(ok.replayed).toBe(false);
    expect(await bal(a)).toMatchObject({ bc: 40 });
  });

  it("rolls back when the body throws", async () => {
    const a = await newAccount(db().client);
    const key = randomUUID();
    await expect(runLedgerAction(pool, spec(a, 1, key), async (tx) => { await tx.bc({ accountId: a, amount: 50, ...src }); throw new Error("boom"); })).rejects.toThrow("boom");
    expect(await bal(a)).toMatchObject({ bc: 0 });
    expect(await entries(a)).toBe(0);
  });

  it("parallel retries of one key apply the action exactly once", async () => {
    const a = await newAccount(db().client);
    const s = spec(a);
    const outs = await Promise.all(Array.from({ length: 10 }, () => runLedgerAction(pool, s, credit(a, 25))));
    expect(outs.filter((o) => !o.replayed)).toHaveLength(1);
    expect(new Set(outs.map((o) => o.txnId)).size).toBe(1);
    expect(await bal(a)).toMatchObject({ bc: 25 });
    expect(await entries(a)).toBe(1);
  });

  it("parallel different spends can never overdraw", async () => {
    const a = await newAccount(db().client);
    await runLedgerAction(pool, spec(a), credit(a, 100));
    const outs = await Promise.allSettled(Array.from({ length: 10 }, () =>
      runLedgerAction(pool, spec(a, 1, randomUUID(), "spend"), async (tx) => { await tx.bc({ accountId: a, amount: -30, ...src }); return {}; })));
    expect(outs.filter((o) => o.status === "fulfilled")).toHaveLength(3);
    expect(outs.filter((o) => o.status === "rejected").every((o) => (o as PromiseRejectedResult).reason instanceof InsufficientFundsError)).toBe(true);
    expect(await bal(a)).toMatchObject({ bc: 10 });
  });

  it("opposite-order fan-out between two accounts does not deadlock", async () => {
    const a = await newAccount(db().client);
    const b = await newAccount(db().client);
    const jobs = Array.from({ length: 20 }, (_, i) => {
      const [x, y] = i % 2 ? [a, b] : [b, a];
      return runLedgerAction(pool, { ...spec(x, i), lock: [y] }, async (tx) => {
        await tx.bc({ accountId: x, amount: 1, ...src });
        await tx.bc({ accountId: y, amount: 1, ...src });
        return {};
      });
    });
    await Promise.all(jobs);
    expect([(await bal(a)).bc, (await bal(b)).bc]).toEqual([20, 20]);
  });

  it("rejects bad input: non-UUID key, zero or fractional amounts, floats in the request", async () => {
    const a = await newAccount(db().client);
    await expect(runLedgerAction(pool, { ...spec(a), idemKey: "nope" }, credit(a, 1))).rejects.toBeInstanceOf(LedgerUsageError);
    await expect(runLedgerAction(pool, spec(a), credit(a, 0))).rejects.toBeInstanceOf(LedgerUsageError);
    await expect(runLedgerAction(pool, spec(a), credit(a, 1.5))).rejects.toBeInstanceOf(LedgerUsageError);
    await expect(runLedgerAction(pool, { ...spec(a), request: { price: 0.1 } }, credit(a, 1))).rejects.toBeInstanceOf(LedgerUsageError);
    expect(await entries(a)).toBe(0);
  });

  it("canonicalJson ignores key order", () => {
    expect(canonicalJson({ b: 1, a: [2, { d: 1, c: 2 }] })).toBe(canonicalJson({ a: [2, { c: 2, d: 1 }], b: 1 }));
  });

  describeDb("reconciliation", () => {
    it("is clean after a randomized mix of valid and failing actions (seeded)", async () => {
      const ids = [await newAccount(db().client), await newAccount(db().client), await newAccount(db().client)];
      let seed = 12345;
      const rnd = (n: number) => { seed = (seed * 1103515245 + 12345) & 0x7fffffff; return seed % n; };
      for (let i = 0; i < 60; i++) {
        const who = ids[rnd(3)]!;
        const amt = (rnd(2) ? 1 : -1) * (1 + rnd(50));
        const beAmt = (rnd(2) ? 1 : -1) * (1 + rnd(5)) * 1_000_000;
        await runLedgerAction(pool, spec(who, i, randomUUID(), "random"), async (tx) => {
          await tx.bc({ accountId: who, amount: amt, ...src });
          await tx.be({ accountId: who, amountMicro: beAmt, kind: rnd(2) ? "available" : "hold", ...src });
          return {};
        }).catch((e) => { if (!(e instanceof InsufficientFundsError)) throw e; });
      }
      const r = await reconcile(db().client);
      expect(r.mismatches).toEqual([]);
      expect(r.gaps).toEqual([]);
      expect(r.ok).toBe(true);
      expect(r.accountsChecked).toBeGreaterThanOrEqual(3);
    });

    it("detects a tampered balances cache", async () => {
      const a = await newAccount(db().client);
      await runLedgerAction(pool, spec(a), credit(a, 100));
      await db().client.query("UPDATE balances SET bc = bc + 7 WHERE account_id = $1", [a]);   // owner-only tampering
      const r = await reconcile(db().client);
      expect(r.ok).toBe(false);
      expect(r.mismatches).toContainEqual({ accountId: a, field: "bc", cached: 107, ledger: 100 });
      await db().client.query("UPDATE balances SET bc = bc - 7 WHERE account_id = $1", [a]);
      expect((await reconcile(db().client)).ok).toBe(true);
    });

    it("detects a gap in entry numbers", async () => {
      const a = await newAccount(db().client);
      const key = randomUUID();
      const t = await db().client.query<{ id: string }>("INSERT INTO ledger_txn (account_id, action, idem_key, request_hash) VALUES ($1, 'x', $2, '\\x00') RETURNING id", [a, key]);
      await db().client.query("INSERT INTO ledger_bc (txn_id, entry_no, account_id, amount, reason, source_type, source_id) VALUES ($1, 2, $2, 1, 'r', 's', 'i')", [t.rows[0]!.id, a]);
      await db().client.query("UPDATE balances SET bc = 1 WHERE account_id = $1", [a]);
      const r = await reconcile(db().client);
      expect(r.gaps).toContainEqual({ table: "ledger_bc", txnId: t.rows[0]!.id, entries: [2] });
      expect(r.ok).toBe(false);
    });
  });
});
