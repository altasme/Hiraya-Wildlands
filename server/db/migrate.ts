// Forward-only SQL migrations (ENG-004a). Files: server/db/migrations/NNNN_name.sql, applied in order,
// one transaction each, recorded with a checksum. A changed or missing applied file, or a new file with an
// older number than one already applied, stops the run: fix by adding a NEW migration, never by editing one.
// CLI: DATABASE_URL=postgres://owner:pw@host/db node server/db/migrate.ts
import { createHash } from "node:crypto";
import { readdirSync, readFileSync } from "node:fs";
import { join } from "node:path";
import pg from "pg";

export interface Migration { version: string; name: string; sql: string; checksum: string }
export interface MigrateResult { applied: string[]; alreadyApplied: string[] }

const FILE = /^(\d{4})_([a-z0-9_]+)\.sql$/;
const LOCK_KEY = 7_265_810_001; // pg_advisory_lock key: one migrator at a time

export const DEFAULT_DIR = join(import.meta.dirname, "migrations");

export function loadMigrations(dir: string = DEFAULT_DIR): Migration[] {
  const files = readdirSync(dir).filter((f) => !f.startsWith(".")).sort();
  const out: Migration[] = [];
  for (const f of files) {
    const m = FILE.exec(f);
    if (!m) throw new Error(`migration file "${f}" must be named NNNN_snake_case.sql`);
    const sql = readFileSync(join(dir, f), "utf8");
    out.push({ version: m[1]!, name: f, sql, checksum: createHash("sha256").update(sql).digest("hex") });
  }
  out.forEach((m, i) => {
    const expected = String(i + 1).padStart(4, "0");
    if (m.version !== expected) throw new Error(`migration numbers must be 0001, 0002, ... without gaps or duplicates: found ${m.name} where ${expected} was expected`);
  });
  return out;
}

export async function migrate(client: pg.Client, migrations: Migration[] = loadMigrations()): Promise<MigrateResult> {
  await client.query("SELECT pg_advisory_lock($1)", [LOCK_KEY]);
  try {
    await client.query(`CREATE TABLE IF NOT EXISTS schema_migrations (
      version    text        PRIMARY KEY,
      name       text        NOT NULL,
      checksum   text        NOT NULL,
      applied_at timestamptz NOT NULL DEFAULT now()
    )`);
    const rows = (await client.query<{ version: string; name: string; checksum: string }>(
      "SELECT version, name, checksum FROM schema_migrations ORDER BY version")).rows;

    const byVersion = new Map(migrations.map((m) => [m.version, m]));
    for (const r of rows) {
      const file = byVersion.get(r.version);
      if (!file) throw new Error(`migration ${r.name} was applied but its file is missing`);
      if (file.checksum !== r.checksum) throw new Error(`migration ${r.name} was changed after it was applied; add a new migration instead of editing it`);
    }
    const lastApplied = rows.length > 0 ? rows[rows.length - 1]!.version : "0000";
    const appliedSet = new Set(rows.map((r) => r.version));
    const pending = migrations.filter((m) => !appliedSet.has(m.version));
    const stale = pending.find((m) => m.version < lastApplied);
    if (stale) throw new Error(`migration ${stale.name} is older than the newest applied migration (${lastApplied}); renumber it`);

    const applied: string[] = [];
    for (const m of pending) {
      try {
        await client.query("BEGIN");
        await client.query(m.sql);
        await client.query("INSERT INTO schema_migrations (version, name, checksum) VALUES ($1, $2, $3)", [m.version, m.name, m.checksum]);
        await client.query("COMMIT");
      } catch (err) {
        await client.query("ROLLBACK").catch(() => undefined);
        throw new Error(`migration ${m.name} failed and was rolled back: ${(err as Error).message}`);
      }
      applied.push(m.name);
    }
    return { applied, alreadyApplied: rows.map((r) => r.name) };
  } finally {
    await client.query("SELECT pg_advisory_unlock($1)", [LOCK_KEY]).catch(() => undefined);
  }
}

// CLI entry: only when run directly (node server/db/migrate.ts), not when imported by tests.
if (process.argv[1] && import.meta.filename === process.argv[1]) {
  const url = process.env["DATABASE_URL"];
  if (!url) {
    console.error("migrate: DATABASE_URL is not set");
    process.exit(2);
  }
  const client = new pg.Client({ connectionString: url });
  try {
    await client.connect();
    const r = await migrate(client);
    console.log(`migrate: ${r.applied.length} applied${r.applied.length ? ` (${r.applied.join(", ")})` : ""}, ${r.alreadyApplied.length} already applied`);
  } catch (err) {
    console.error(`migrate: ${(err as Error).message}`);
    process.exitCode = 1;
  } finally {
    await client.end();
  }
}
