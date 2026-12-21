// Reconciliation (ENG-005): balances cache must equal the sum of the ledgers; entry numbering must be gap-free.
// Read-only, runs in one REPEATABLE READ snapshot so concurrent writes cannot cause false alarms.
import type pg from "pg";

export interface BalanceMismatch {
  accountId: string;
  field: "bc" | "be_available_micro" | "be_hold_micro";
  cached: number;
  ledger: number;
}
export interface EntryGap { table: "ledger_bc" | "ledger_be"; txnId: string; entries: number[] }
export interface ReconcileReport {
  accountsChecked: number;
  mismatches: BalanceMismatch[];
  gaps: EntryGap[];
  ok: boolean;
}

export async function reconcile(client: pg.Client | pg.PoolClient): Promise<ReconcileReport> {
  await client.query("BEGIN ISOLATION LEVEL REPEATABLE READ READ ONLY");
  try {
    const rows = await client.query<{ account_id: string; field: BalanceMismatch["field"]; cached: string; ledger: string }>(`
      WITH sums AS (
        SELECT b.account_id,
               b.bc AS c_bc, COALESCE((SELECT SUM(amount) FROM ledger_bc l WHERE l.account_id = b.account_id), 0) AS l_bc,
               b.be_available_micro AS c_a, COALESCE((SELECT SUM(amount_micro) FROM ledger_be l WHERE l.account_id = b.account_id AND l.kind = 'available'), 0) AS l_a,
               b.be_hold_micro AS c_h, COALESCE((SELECT SUM(amount_micro) FROM ledger_be l WHERE l.account_id = b.account_id AND l.kind = 'hold'), 0) AS l_h
        FROM balances b)
      SELECT account_id, 'bc' AS field, c_bc AS cached, l_bc AS ledger FROM sums WHERE c_bc <> l_bc
      UNION ALL SELECT account_id, 'be_available_micro', c_a, l_a FROM sums WHERE c_a <> l_a
      UNION ALL SELECT account_id, 'be_hold_micro', c_h, l_h FROM sums WHERE c_h <> l_h
      ORDER BY account_id, field`);
    const count = await client.query<{ n: string }>("SELECT count(*) AS n FROM balances");
    const gaps: EntryGap[] = [];
    for (const table of ["ledger_bc", "ledger_be"] as const) {
      const g = await client.query<{ txn_id: string; entries: number[] }>(
        `SELECT txn_id, array_agg(entry_no ORDER BY entry_no) AS entries FROM ${table}
         GROUP BY txn_id HAVING max(entry_no) <> count(*) ORDER BY txn_id`);
      for (const r of g.rows) gaps.push({ table, txnId: r.txn_id, entries: r.entries });
    }
    const mismatches = rows.rows.map((r) => ({ accountId: r.account_id, field: r.field, cached: Number(r.cached), ledger: Number(r.ledger) }));
    return { accountsChecked: Number(count.rows[0]!.n), mismatches, gaps, ok: mismatches.length === 0 && gaps.length === 0 };
  } finally {
    await client.query("ROLLBACK");
  }
}
