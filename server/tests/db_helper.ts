// Integration-test helper (ENG-004a): a fresh, migrated Postgres database per test file.
// TEST_DATABASE_URL must be a superuser URL (e.g. postgres://postgres:postgres@localhost:5432/postgres).
// Without it the DB suites are skipped locally; CI sets REQUIRE_DB=1 so a missing database fails instead.
import { randomBytes } from "node:crypto";
import { afterAll, beforeAll, describe, expect, it } from "vitest";
import pg from "pg";
import { loadMigrations, migrate, type Migration } from "../db/migrate.ts";

export const ADMIN_URL = process.env["TEST_DATABASE_URL"];

export interface TestDb { client: pg.Client; url: string; name: string }

/** describe() for suites that need Postgres. */
export const describeDb: typeof describe = ((name: string, fn: () => void) => {
  if (ADMIN_URL) return describe(name, fn);
  if (process.env["REQUIRE_DB"]) {
    return describe(name, () => it("TEST_DATABASE_URL is set (REQUIRE_DB=1)", () => expect(ADMIN_URL).toBeDefined()));
  }
  return describe.skip(name, fn);
}) as typeof describe;

export async function createDatabase(migrations: Migration[] | null = loadMigrations()): Promise<TestDb> {
  const admin = new pg.Client({ connectionString: ADMIN_URL });
  await admin.connect();
  const name = `hw_test_${randomBytes(6).toString("hex")}`;
  await admin.query(`CREATE DATABASE ${name}`);
  await admin.end();
  const u = new URL(ADMIN_URL!);
  u.pathname = `/${name}`;
  const client = new pg.Client({ connectionString: u.toString() });
  await client.connect();
  if (migrations) await migrateLocked(client, migrations);
  return { client, url: u.toString(), name };
}

/**
 * Migration 0004 creates a cluster-wide role (check, then CREATE), which races when test files migrate in
 * parallel. A cluster-wide advisory lock serialises migrations across test files. (Not an issue in production:
 * one migrate run at a time, and migrate() takes its own per-database lock.)
 */
export async function migrateLocked(client: pg.Client, migrations: Migration[]) {
  const lock = new pg.Client({ connectionString: ADMIN_URL });
  await lock.connect();
  try {
    await lock.query("SELECT pg_advisory_lock(727274)");
    return await migrate(client, migrations);
  } finally {
    await lock.end();
  }
}

export async function dropDatabase(db: TestDb): Promise<void> {
  await db.client.end();
  const admin = new pg.Client({ connectionString: ADMIN_URL });
  await admin.connect();
  await admin.query(`DROP DATABASE IF EXISTS ${db.name} WITH (FORCE)`);
  await admin.end();
}

/** One migrated database for all tests of a file. */
export function useTestDb(): () => TestDb {
  let db: TestDb;
  beforeAll(async () => { db = await createDatabase(); }, 30_000);
  afterAll(async () => { if (db) await dropDatabase(db); }, 30_000);
  return () => db;
}

let n = 0;
export async function newAccount(c: pg.Client, over: { email?: string } = {}): Promise<string> {
  const email = over.email ?? `user${++n}_${randomBytes(3).toString("hex")}@example.com`;
  const r = await c.query<{ id: string }>("INSERT INTO accounts (email, password_hash) VALUES ($1, 'argon2id$test') RETURNING id", [email]);
  return r.rows[0]!.id;
}

/** Runs sql and returns the error message, or null if it succeeded. */
export async function failure(c: pg.Client, sql: string, params: unknown[] = []): Promise<string | null> {
  try { await c.query(sql, params); return null; } catch (e) { return (e as Error).message; }
}
