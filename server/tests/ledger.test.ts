import { createHash } from "node:crypto";
import { randomUUID } from "node:crypto";
import { expect, it } from "vitest";
import type pg from "pg";
import { describeDb, failure, newAccount, useTestDb } from "./db_helper.ts";

const hash = (s: string) => createHash("sha256").update(s).digest();

async function txn(c: pg.Client, account: string, over: { idem?: string; action?: string } = {}): Promise<string> {
  const r = await c.query<{ id: string }>(
    "INSERT INTO ledger_txn (account_id, action, idem_key, request_hash) VALUES ($1, $2, $3, $4) RETURNING id",
    [account, over.action ?? "test", over.idem ?? randomUUID(), hash("req")]);
  return r.rows[0]!.id;
}
const bc = (c: pg.Client, t: string, no: number, acct: string, amount: number) =>
  c.query("INSERT INTO ledger_bc (txn_id, entry_no, account_id, amount, reason, source_type, source_id) VALUES ($1, $2, $3, $4, 'test', 'test', 'x1')", [t, no, acct, amount]);
const be = (c: pg.Client, t: string, no: number, acct: string, amount: number, kind: string) =>
  c.query("INSERT INTO ledger_be (txn_id, entry_no, account_id, amount_micro, kind, reason, source_type, source_id) VALUES ($1, $2, $3, $4, $5, 'test', 'test', 'x1')", [t, no, acct, amount, kind]);

describeDb("ledger idempotency (D-ENG-006)", () => {
  const db = useTestDb();

  it("rejects a repeated idempotency key for the same account, but not for another account", async () => {
    const c = db().client;
    const a = await newAccount(c), b = await newAccount(c);
    const key = randomUUID();
    await txn(c, a, { idem: key });
    expect(await failure(c, "INSERT INTO ledger_txn (account_id, action, idem_key, request_hash) VALUES ($1, 'test', $2, $3)", [a, key, hash("req")])).toMatch(/duplicate key/);
    expect(await txn(c, b, { idem: key })).toBeTruthy();
  });

  it("lets ONE action write several entries, in both ledgers, e.g. a withdrawal hold", async () => {
    const c = db().client;
    const a = await newAccount(c);
    const t = await txn(c, a, { action: "withdrawal_hold" });
    await be(c, t, 1, a, -5_000_000, "available");
    await be(c, t, 2, a, 5_000_000, "hold");
    await bc(c, t, 3, a, 10);
    const n = await c.query("SELECT (SELECT count(*) FROM ledger_be WHERE txn_id = $1) AS be, (SELECT count(*) FROM ledger_bc WHERE txn_id = $1) AS bc", [t]);
    expect(n.rows[0]).toEqual({ be: "2", bc: "1" });
  });

  it("rejects a duplicate entry number inside one action, which stops a double-write on retry", async () => {
    const c = db().client;
    const a = await newAccount(c);
    const t = await txn(c, a);
    await bc(c, t, 1, a, 100);
    await expect(bc(c, t, 1, a, 100)).rejects.toThrow(/duplicate key/);
    // Entry numbers are unique per ledger table within an action: BC and BE may both have an entry 1.
    await expect(be(c, t, 1, a, 1, "available")).resolves.toBeDefined();
    await expect(be(c, t, 1, a, 1, "available")).rejects.toThrow(/duplicate key/);
  });

  it("can credit other accounts inside the actor's transaction (referral commissions)", async () => {
    const c = db().client;
    const buyer = await newAccount(c), sponsor = await newAccount(c);
    const t = await txn(c, buyer, { action: "purchase_fulfil" });
    await bc(c, t, 1, buyer, 50);
    await bc(c, t, 2, sponsor, 5);
    const r = await c.query("SELECT account_id FROM ledger_bc WHERE txn_id = $1 ORDER BY entry_no", [t]);
    expect(r.rows.map((x) => x.account_id)).toEqual([buyer, sponsor]);
  });

  it("requires an existing action, a non-zero amount, a reason and a valid BE kind", async () => {
    const c = db().client;
    const a = await newAccount(c);
    const t = await txn(c, a);
    await expect(bc(c, randomUUID(), 1, a, 5)).rejects.toThrow(/violates foreign key/);
    await expect(bc(c, t, 1, a, 0)).rejects.toThrow(/check constraint/);
    await expect(be(c, t, 1, a, 1, "frozen")).rejects.toThrow(/check constraint/);
    expect(await failure(c, "INSERT INTO ledger_bc (txn_id, entry_no, account_id, amount, reason, source_type, source_id) VALUES ($1, 9, $2, 1, '', 's', 'i')", [t, a])).toMatch(/check constraint/);
  });

  it("sets ledger_txn.result once and nothing else", async () => {
    const c = db().client;
    const a = await newAccount(c);
    const t = await txn(c, a);
    await c.query("UPDATE ledger_txn SET result = '{\"ok\":true}' WHERE id = $1", [t]);
    expect(await failure(c, "UPDATE ledger_txn SET result = '{\"ok\":false}' WHERE id = $1", [t])).toMatch(/except setting result once/);
    const t2 = await txn(c, a);
    expect(await failure(c, "UPDATE ledger_txn SET action = 'other' WHERE id = $1", [t2])).toMatch(/except setting result once/);
    expect(await failure(c, "UPDATE ledger_txn SET idem_key = $2 WHERE id = $1", [t2, randomUUID()])).toMatch(/except setting result once/);
    expect(await failure(c, "DELETE FROM ledger_txn WHERE id = $1", [t])).toMatch(/append-only/);
  });
});

describeDb("ledgers are append-only", () => {
  const db = useTestDb();

  it("rejects UPDATE, DELETE and TRUNCATE on both ledgers, even for the database owner", async () => {
    const c = db().client;
    const a = await newAccount(c);
    const t = await txn(c, a);
    await bc(c, t, 1, a, 100);
    await be(c, t, 2, a, 1_000_000, "available");
    for (const sql of [
      "UPDATE ledger_bc SET amount = 1", "DELETE FROM ledger_bc", "TRUNCATE ledger_bc",
      "UPDATE ledger_be SET amount_micro = 1", "DELETE FROM ledger_be", "TRUNCATE ledger_be",
      "TRUNCATE ledger_txn CASCADE", "TRUNCATE accounts CASCADE",
    ]) {
      expect(await failure(c, sql), sql).toMatch(/append-only/);
    }
    // Without CASCADE, Postgres itself refuses to truncate a table other tables reference.
    expect(await failure(c, "TRUNCATE ledger_txn")).toMatch(/cannot truncate a table referenced in a foreign key/);
    expect((await c.query("SELECT count(*) AS n FROM ledger_bc WHERE txn_id = $1", [t])).rows[0]!.n).toBe("1");
  });

  it("limits the application role to SELECT and INSERT on the ledgers", async () => {
    const c = db().client;
    const a = await newAccount(c);
    await c.query("SET ROLE hiraya_app");
    try {
      const t = await txn(c, a);
      await bc(c, t, 1, a, 100);
      await be(c, t, 2, a, 7, "hold");
      await c.query("UPDATE ledger_txn SET result = '{}' WHERE id = $1", [t]);
      expect((await c.query("SELECT count(*) AS n FROM ledger_bc")).rows[0]!.n).toBeDefined();
      for (const sql of ["UPDATE ledger_bc SET amount = 1", "DELETE FROM ledger_bc", "UPDATE ledger_be SET amount_micro = 1", "DELETE FROM ledger_be", "DELETE FROM ledger_txn", "UPDATE ledger_txn SET action = 'x'", "TRUNCATE ledger_bc"]) {
        expect(await failure(c, sql), sql).toMatch(/permission denied|append-only/);
      }
    } finally { await c.query("RESET ROLE"); }
  });

  it("lets the application role update balances and use the app tables, but not delete accounts or Beasts", async () => {
    const c = db().client;
    const a = await newAccount(c);
    await c.query("SET ROLE hiraya_app");
    try {
      await c.query("UPDATE balances SET bc = 5, version = version + 1 WHERE account_id = $1", [a]);
      await c.query("INSERT INTO tamers (account_id, name, region_id, pos_x, pos_y) VALUES ($1, 'RoleTest', 'r', 1, 1)", [a]);
      await c.query("INSERT INTO beasts (account_id, species_id, state, hp, ap_max, obtained_via) VALUES ($1, 'b', 'tamed', 1, 1, 'x')", [a]);
      await c.query("INSERT INTO inventory VALUES ($1, 'item_x', 1)", [a]);
      expect(await failure(c, "DELETE FROM accounts WHERE id = $1", [a])).toMatch(/permission denied/);
      expect(await failure(c, "DELETE FROM beasts WHERE account_id = $1", [a])).toMatch(/permission denied/);
      expect(await failure(c, "DELETE FROM balances WHERE account_id = $1", [a])).toMatch(/permission denied/);
      expect(await failure(c, "DROP TABLE ledger_bc")).toMatch(/must be owner/);
    } finally { await c.query("RESET ROLE"); }
  });
});
