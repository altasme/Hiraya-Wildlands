// Ledger package (ENG-005). TECHNICAL_ARCHITECTURE §8, D-ENG-006.
// Every money-like change is ONE database transaction: idempotency row, balance locks, entries, balances cache,
// stored result. Rules about WHEN money moves live in callers (and core); this package only guarantees HOW:
// atomic, idempotent, append-only, never negative. Units: BC integer, BE micro-units (D-30).
import { createHash } from "node:crypto";
import type pg from "pg";

export type Json = null | boolean | number | string | Json[] | { [k: string]: Json };

export class IdempotencyKeyReusedError extends Error {
  readonly idemKey: string;
  constructor(idemKey: string) {
    super(`idempotency_key_reused: key ${idemKey} was already used for a different request`);
    this.idemKey = idemKey;
  }
}
export class InsufficientFundsError extends Error {
  readonly accountId: string;
  readonly what: string;
  constructor(accountId: string, what: string) {
    super(`insufficient_funds: account ${accountId} cannot cover this ${what} change`);
    this.accountId = accountId;
    this.what = what;
  }
}
export class LedgerUsageError extends Error {}

export interface ActionSpec {
  /** The actor; ledger_txn is unique per (accountId, idemKey). */
  accountId: string;
  /** Business action name, e.g. "taming_purchase". */
  action: string;
  /** Client-generated UUID per user action; server-derived for webhooks and jobs. */
  idemKey: string;
  /** The action and its SERVER-RESOLVED parameters. Hashed; a reused key with a different request is rejected. */
  request: Json;
  /** Every account this action will write entries for (the actor is always included). Locked in sorted order. */
  lock?: string[];
}

export interface EntrySource { reason: string; sourceType: string; sourceId: string }
export interface BcEntry extends EntrySource { accountId: string; amount: number }
export interface BeEntry extends EntrySource { accountId: string; amountMicro: number; kind: "available" | "hold" }
export interface Balance { bc: number; beAvailableMicro: number; beHoldMicro: number }

export interface LedgerTx {
  /** Current balance of a locked account, including entries already written by this action. */
  balance(accountId: string): Promise<Balance>;
  bc(e: BcEntry): Promise<void>;
  be(e: BeEntry): Promise<void>;
  /** The transaction's client, for the item or Beast change that belongs to the same action (step 5). */
  readonly client: pg.PoolClient;
}

export interface ActionOutcome<T> { result: T; replayed: boolean; txnId: string }

/** Stable JSON: keys sorted, integers only (money and ids are never floats). */
export function canonicalJson(v: Json): string {
  if (v === null || typeof v === "boolean" || typeof v === "string") return JSON.stringify(v);
  if (typeof v === "number") {
    if (!Number.isSafeInteger(v)) throw new LedgerUsageError(`request contains a non-integer or unsafe number: ${v}`);
    return String(v);
  }
  if (Array.isArray(v)) return `[${v.map(canonicalJson).join(",")}]`;
  const keys = Object.keys(v).sort();
  return `{${keys.map((k) => `${JSON.stringify(k)}:${canonicalJson(v[k]!)}`).join(",")}}`;
}

export function requestHash(action: string, request: Json): Buffer {
  return createHash("sha256").update(canonicalJson({ action, request })).digest();
}

function safeInt(n: number, what: string): void {
  if (!Number.isSafeInteger(n) || n === 0) throw new LedgerUsageError(`${what} must be a non-zero safe integer, got ${n}`);
}
function fromDb(s: string, what: string): number {
  const n = Number(s);
  if (!Number.isSafeInteger(n)) throw new LedgerUsageError(`${what} ${s} exceeds the safe integer range`);
  return n;
}

const UUID = /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i;

/**
 * Runs `body` as one ledger action. A repeat of the same (accountId, idemKey, request) returns the stored result
 * without running `body` again. If `body` throws, everything (including the idempotency row) rolls back, so the
 * client may retry. `body` must return a JSON object (stored as the replay result).
 */
export async function runLedgerAction<T extends { [k: string]: Json }>(
  pool: pg.Pool,
  spec: ActionSpec,
  body: (tx: LedgerTx) => Promise<T>,
): Promise<ActionOutcome<T>> {
  if (!UUID.test(spec.idemKey)) throw new LedgerUsageError("idemKey must be a UUID");
  if (!spec.action) throw new LedgerUsageError("action must not be empty");
  const hash = requestHash(spec.action, spec.request);
  const locked = [...new Set([spec.accountId, ...(spec.lock ?? [])])].sort();

  const client = await pool.connect();
  try {
    await client.query("BEGIN");
    const ins = await client.query<{ id: string }>(
      `INSERT INTO ledger_txn (account_id, action, idem_key, request_hash) VALUES ($1, $2, $3, $4)
       ON CONFLICT (account_id, idem_key) DO NOTHING RETURNING id`,
      [spec.accountId, spec.action, spec.idemKey, hash],
    );
    if (ins.rowCount === 0) {
      // A concurrent first attempt makes the INSERT above wait for its commit, so the row is visible here.
      const ex = await client.query<{ id: string; request_hash: Buffer; result: T | null }>(
        "SELECT id, request_hash, result FROM ledger_txn WHERE account_id = $1 AND idem_key = $2",
        [spec.accountId, spec.idemKey],
      );
      const row = ex.rows[0];
      if (!row) throw new LedgerUsageError("idempotency row vanished");
      if (!row.request_hash.equals(hash)) throw new IdempotencyKeyReusedError(spec.idemKey);
      if (row.result === null) throw new LedgerUsageError("idempotency row has no stored result");
      await client.query("ROLLBACK");
      return { result: row.result, replayed: true, txnId: row.id };
    }
    const txnId = ins.rows[0]!.id;

    for (const id of locked) {
      const r = await client.query("SELECT 1 FROM balances WHERE account_id = $1 FOR UPDATE", [id]);
      if (r.rowCount === 0) throw new LedgerUsageError(`no balances row for account ${id}`);
    }

    let bcNo = 0;
    let beNo = 0;
    const requireLocked = (id: string): void => {
      if (!locked.includes(id)) throw new LedgerUsageError(`account ${id} is not in this action's lock list`);
    };
    const tx: LedgerTx = {
      client,
      async balance(accountId) {
        requireLocked(accountId);
        const r = await client.query<{ bc: string; a: string; h: string }>(
          "SELECT bc, be_available_micro AS a, be_hold_micro AS h FROM balances WHERE account_id = $1", [accountId]);
        const b = r.rows[0]!;
        return { bc: fromDb(b.bc, "bc"), beAvailableMicro: fromDb(b.a, "be available"), beHoldMicro: fromDb(b.h, "be hold") };
      },
      async bc(e) {
        requireLocked(e.accountId);
        safeInt(e.amount, "BC amount");
        await client.query(
          `INSERT INTO ledger_bc (txn_id, entry_no, account_id, amount, reason, source_type, source_id)
           VALUES ($1, $2, $3, $4, $5, $6, $7)`,
          [txnId, ++bcNo, e.accountId, e.amount, e.reason, e.sourceType, e.sourceId]);
        await bump(client, e.accountId, "bc", e.amount, "BC");
      },
      async be(e) {
        requireLocked(e.accountId);
        safeInt(e.amountMicro, "BE amount");
        await client.query(
          `INSERT INTO ledger_be (txn_id, entry_no, account_id, amount_micro, kind, reason, source_type, source_id)
           VALUES ($1, $2, $3, $4, $5, $6, $7, $8)`,
          [txnId, ++beNo, e.accountId, e.amountMicro, e.kind, e.reason, e.sourceType, e.sourceId]);
        await bump(client, e.accountId, e.kind === "available" ? "be_available_micro" : "be_hold_micro", e.amountMicro, `BE ${e.kind}`);
      },
    };

    const result = await body(tx);
    await client.query("UPDATE ledger_txn SET result = $1 WHERE id = $2", [JSON.stringify(result), txnId]);
    await client.query("COMMIT");
    return { result, replayed: false, txnId };
  } catch (err) {
    await client.query("ROLLBACK").catch(() => undefined);
    throw err;
  } finally {
    client.release();
  }
}

async function bump(client: pg.PoolClient, accountId: string, column: string, delta: number, what: string): Promise<void> {
  try {
    await client.query(
      `UPDATE balances SET ${column} = ${column} + $1, version = version + 1, updated_at = now() WHERE account_id = $2`,
      [delta, accountId]);
  } catch (err) {
    if ((err as { code?: string }).code === "23514") throw new InsufficientFundsError(accountId, what);
    throw err;
  }
}
