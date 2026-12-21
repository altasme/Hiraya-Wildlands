import { mkdirSync, mkdtempSync, rmSync, writeFileSync, cpSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { describe, expect, it } from "vitest";
import { DEFAULT_DIR, loadMigrations, migrate } from "../db/migrate.ts";
import { createDatabase, describeDb, dropDatabase, migrateLocked } from "./db_helper.ts";

describe("loadMigrations", () => {
  const tmp = () => mkdtempSync(join(tmpdir(), "hw-mig-"));
  it("loads the repo migrations in order with checksums", () => {
    const m = loadMigrations();
    expect(m.map((x) => x.version)).toEqual(m.map((_, i) => String(i + 1).padStart(4, "0")));
    expect(m.length).toBeGreaterThanOrEqual(5);
    expect(new Set(m.map((x) => x.checksum)).size).toBe(m.length);
  });
  it("rejects a badly named file, a gap and a duplicate number", () => {
    const d = tmp();
    writeFileSync(join(d, "0001_a.sql"), "SELECT 1");
    writeFileSync(join(d, "oops.sql"), "SELECT 1");
    expect(() => loadMigrations(d)).toThrow(/must be named NNNN_snake_case.sql/);
    rmSync(join(d, "oops.sql"));
    writeFileSync(join(d, "0003_c.sql"), "SELECT 1");
    expect(() => loadMigrations(d)).toThrow(/without gaps or duplicates/);
    rmSync(join(d, "0003_c.sql"));
    writeFileSync(join(d, "0001_dup.sql"), "SELECT 1");
    expect(() => loadMigrations(d)).toThrow(/without gaps or duplicates/);
    rmSync(d, { recursive: true });
  });
});

describeDb("migrate (real Postgres)", () => {
  it("applies everything to an empty database, records checksums, and a second run does nothing", async () => {
    const db = await createDatabase(null);
    try {
      const first = await migrate(db.client);
      expect(first.applied).toEqual(loadMigrations().map((m) => m.name));
      const rows = (await db.client.query("SELECT version, checksum FROM schema_migrations ORDER BY version")).rows;
      expect(rows.map((r) => r.version)).toEqual(loadMigrations().map((m) => m.version));
      const second = await migrate(db.client);
      expect(second.applied).toEqual([]);
      expect(second.alreadyApplied).toHaveLength(loadMigrations().length);
    } finally { await dropDatabase(db); }
  });

  it("refuses to continue when an applied migration file was edited", async () => {
    const dir = mkdtempSync(join(tmpdir(), "hw-mig-"));
    cpSync(DEFAULT_DIR, dir, { recursive: true });
    const db = await createDatabase(null);
    try {
      await migrateLocked(db.client, loadMigrations(dir));
      writeFileSync(join(dir, "0002_beasts_inventory.sql"), "-- edited\nSELECT 1;");
      await expect(migrateLocked(db.client, loadMigrations(dir))).rejects.toThrow(/0002_beasts_inventory.sql was changed after it was applied/);
    } finally { await dropDatabase(db); rmSync(dir, { recursive: true }); }
  });

  it("refuses when an applied migration file is missing", async () => {
    const dir = mkdtempSync(join(tmpdir(), "hw-mig-"));
    cpSync(DEFAULT_DIR, dir, { recursive: true });
    const db = await createDatabase(null);
    try {
      await migrateLocked(db.client, loadMigrations(dir));
      const last = loadMigrations(dir).at(-1)!.name;
      rmSync(join(dir, last));
      await expect(migrateLocked(db.client, loadMigrations(dir))).rejects.toThrow(new RegExp(`${last} was applied but its file is missing`));
    } finally { await dropDatabase(db); rmSync(dir, { recursive: true }); }
  });

  it("rolls a failing migration back completely and leaves earlier ones applied", async () => {
    const dir = mkdtempSync(join(tmpdir(), "hw-mig-"));
    mkdirSync(dir, { recursive: true });
    writeFileSync(join(dir, "0001_ok.sql"), "CREATE TABLE ok_table (id int);");
    writeFileSync(join(dir, "0002_bad.sql"), "CREATE TABLE half_done (id int); SELECT * FROM does_not_exist;");
    const db = await createDatabase(null);
    try {
      await expect(migrateLocked(db.client, loadMigrations(dir))).rejects.toThrow(/0002_bad.sql failed and was rolled back/);
      const tables = (await db.client.query("SELECT table_name FROM information_schema.tables WHERE table_schema = 'public'")).rows.map((r) => r.table_name);
      expect(tables).toContain("ok_table");
      expect(tables).not.toContain("half_done");
      expect((await db.client.query("SELECT version FROM schema_migrations")).rows.map((r) => r.version)).toEqual(["0001"]);
    } finally { await dropDatabase(db); rmSync(dir, { recursive: true }); }
  });
});
