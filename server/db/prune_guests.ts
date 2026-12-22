// Removes stale throwaway guest accounts (D-ENG-067; director decision KI-ENG-060: "delete after 14 days, guests only, only if they have no purchases or ledger rows").
//   DATABASE_URL=<owner url> node server/db/prune_guests.ts [--days 14] [--apply]       (dry run unless --apply)
// Only accounts flagged is_guest whose newest session activity is older than --days. For each one the rows that depend on it are deleted children first, inside a savepoint.
// The database decides what may go: any append-only table (ledgers, battle log and settlements, grants, harvests, purchases) refuses the delete, the savepoint rolls back, and the
// account is KEPT. No trigger is disabled and no history is rewritten. Run it from the staging host's scheduler (e.g. nightly cron); it is not wired to anything here.
import pg from "pg";

export interface PruneResult { candidates: number; deleted: number; kept: Array<{ id: string; reason: string }> }

interface Fk { child: string; childCols: string[]; parentCols: string[] }

/** Every foreign key (single or composite) that points at `table`. */
async function referencing(c: pg.ClientBase, table: string, cache: Map<string, Fk[]>): Promise<Fk[]> {
  const hit = cache.get(table);
  if (hit) return hit;
  const r = await c.query<{ child: string; ccols: string[]; pcols: string[] }>(
    `SELECT con.conrelid::regclass::text AS child,
            ARRAY(SELECT a.attname::text FROM unnest(con.conkey) k JOIN pg_attribute a ON a.attrelid = con.conrelid AND a.attnum = k) AS ccols,
            ARRAY(SELECT a.attname::text FROM unnest(con.confkey) k JOIN pg_attribute a ON a.attrelid = con.confrelid AND a.attnum = k) AS pcols
       FROM pg_constraint con WHERE con.contype = 'f' AND con.confrelid = $1::regclass`, [table]);
  const out = r.rows.map((x) => ({ child: x.child, childCols: x.ccols, parentCols: x.pcols }));
  cache.set(table, out);
  return out;
}

/** Deletes the rows of `table` matching `where`, after everything that references them (children first). */
async function removeWhere(c: pg.ClientBase, table: string, where: string, params: unknown[], cache: Map<string, Fk[]>, depth = 0): Promise<void> {
  if (depth > 8) throw new Error("foreign key chain too deep");
  for (const fk of await referencing(c, table, cache)) {
    if (fk.child === table) continue;
    const cols = (xs: string[]) => xs.map((x) => `"${x}"`).join(", ");
    await removeWhere(c, fk.child, `(${cols(fk.childCols)}) IN (SELECT ${cols(fk.parentCols)} FROM ${table} WHERE ${where})`, params, cache, depth + 1);
  }
  await c.query(`DELETE FROM ${table} WHERE ${where}`, params);
}

export async function pruneGuests(c: pg.ClientBase, opts: { days: number; apply: boolean }): Promise<PruneResult> {
  const cands = (await c.query<{ id: string }>(
    `SELECT a.id FROM accounts a
      WHERE a.is_guest AND a.created_at < now() - make_interval(days => $1)
        AND COALESCE((SELECT max(s.created_at) FROM sessions s WHERE s.account_id = a.id), a.created_at) < now() - make_interval(days => $1)
      ORDER BY a.created_at`, [opts.days])).rows;
  const res: PruneResult = { candidates: cands.length, deleted: 0, kept: [] };
  const cache = new Map<string, Fk[]>();
  for (const { id } of cands) {
    await c.query("BEGIN");
    try {
      await removeWhere(c, "accounts", "id = $1", [id], cache);
      if (opts.apply) { await c.query("COMMIT"); res.deleted++; } else { await c.query("ROLLBACK"); res.deleted++; }   // dry run: counted as "would delete", nothing kept
    } catch (err) {
      await c.query("ROLLBACK");
      res.kept.push({ id, reason: String((err as Error).message).split("\n")[0]!.slice(0, 120) });
    }
  }
  return res;
}

if (process.argv[1] && import.meta.url === new URL(`file://${process.argv[1]}`).href) {
  const argv = process.argv.slice(2);
  const i = argv.indexOf("--days");
  const days = i >= 0 ? Number(argv[i + 1]) : 14;
  if (!process.env["DATABASE_URL"] || !Number.isFinite(days) || days < 1) { console.error("usage: DATABASE_URL=... node server/db/prune_guests.ts [--days 14] [--apply]"); process.exit(1); }
  const client = new pg.Client({ connectionString: process.env["DATABASE_URL"] });
  await client.connect();
  const apply = argv.includes("--apply");
  const r = await pruneGuests(client, { days, apply });
  console.log(`${apply ? "deleted" : "would delete"} ${r.deleted} of ${r.candidates} stale guest account(s); kept ${r.kept.length} with history the database protects`);
  for (const k of r.kept.slice(0, 5)) console.log(`  kept ${k.id}: ${k.reason}`);
  await client.end();
}
