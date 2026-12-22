// D-ENG-067: the guest prune deletes stale guests with no protected history, keeps everything else, and never bypasses the append-only rules.
import { createHash, randomUUID } from "node:crypto";
import { expect, it } from "vitest";
import { pruneGuests } from "../db/prune_guests.ts";
import { describeDb, useTestDb } from "./db_helper.ts";

describeDb("guest prune (D-ENG-067)", () => {
  const db = useTestDb();
  let n = 0;
  async function account(guest: boolean, ageDays: number): Promise<string> {
    const c = db().client;
    const id = (await c.query("INSERT INTO accounts (email, password_hash, is_guest, created_at) VALUES ($1, 'x', $2, now() - make_interval(days => $3)) RETURNING id", [`prune${++n}@${guest ? "guest.hiraya.test" : "example.com"}`, guest, ageDays])).rows[0].id as string;
    await c.query("INSERT INTO tamers (account_id, name, appearance) VALUES ($1, $2, '{}'::jsonb)", [id, `Pr${n}x`]).catch(() => undefined);      // a dependent row where the shape allows it
    return id;
  }
  const exists = async (id: string) => (await db().client.query("SELECT 1 FROM accounts WHERE id = $1", [id])).rowCount === 1;

  it("dry run changes nothing; apply deletes only stale guests without protected history", async () => {
    const c = db().client;
    const stale = await account(true, 30);
    const staleWithLedger = await account(true, 30);
    const recent = await account(true, 2);
    const staleReal = await account(false, 30);
    const txn = randomUUID();
    await c.query("INSERT INTO ledger_txn (id, account_id, action, idem_key, request_hash) VALUES ($1, $2, 'test', $3, $4)", [txn, staleWithLedger, randomUUID(), createHash("sha256").update("r").digest()]);
    await c.query("INSERT INTO ledger_bc (txn_id, entry_no, account_id, amount, reason, source_type, source_id) VALUES ($1, 1, $2, 5, 'test', 'test', 't')", [txn, staleWithLedger]);

    const dry = await pruneGuests(c, { days: 14, apply: false });
    expect(dry.candidates).toBe(2);
    for (const id of [stale, staleWithLedger, recent, staleReal]) expect(await exists(id)).toBe(true);

    const done = await pruneGuests(c, { days: 14, apply: true });
    expect(done.candidates).toBe(2);
    expect(done.deleted).toBe(1);
    expect(done.kept).toHaveLength(1);
    expect(done.kept[0]!.id).toBe(staleWithLedger);
    expect(await exists(stale)).toBe(false);
    expect(await exists(staleWithLedger)).toBe(true);        // the append-only ledger refused the delete; nothing was bypassed
    expect(await exists(recent)).toBe(true);                 // too recent
    expect(await exists(staleReal)).toBe(true);              // not a guest
    expect(Number((await c.query("SELECT count(*) AS n FROM ledger_bc WHERE account_id = $1", [staleWithLedger])).rows[0].n)).toBe(1);
  });
});
