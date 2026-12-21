// Wallet read model (ENG-017, UX wallet.md): the two balances and the last entries of each ledger, straight from the server.
// BC and BE are never added together and no PHP figure is returned for BE (Q-E1).
import type pg from "pg";

export interface WalletEntry { amount: number; reason: string; at: string }
export interface WalletView {
  bc: number;
  be: { availableMicro: number; holdMicro: number };
  bcActivity: WalletEntry[];
  beActivity: WalletEntry[];
}

export async function walletView(pool: pg.Pool, accountId: string, limit = 20): Promise<WalletView> {
  const bal = await pool.query<{ bc: string; a: string; h: string }>("SELECT bc, be_available_micro AS a, be_hold_micro AS h FROM balances WHERE account_id = $1", [accountId]);
  const bc = await pool.query<{ amount: string; reason: string; at: Date }>("SELECT amount, reason, created_at AS at FROM ledger_bc WHERE account_id = $1 ORDER BY id DESC LIMIT $2", [accountId, limit]);
  const be = await pool.query<{ amount: string; reason: string; at: Date }>("SELECT amount_micro AS amount, reason, created_at AS at FROM ledger_be WHERE account_id = $1 AND kind = 'available' ORDER BY id DESC LIMIT $2", [accountId, limit]);
  const map = (r: { amount: string; reason: string; at: Date }): WalletEntry => ({ amount: Number(r.amount), reason: r.reason, at: r.at.toISOString() });
  return {
    bc: Number(bal.rows[0]?.bc ?? 0),
    be: { availableMicro: Number(bal.rows[0]?.a ?? 0), holdMicro: Number(bal.rows[0]?.h ?? 0) },
    bcActivity: bc.rows.map(map), beActivity: be.rows.map(map),
  };
}
