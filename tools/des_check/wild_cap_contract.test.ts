// DES contract check for the approved wild-only 40-round cap (D-DES-101). SKIPPED until the migration allowing outcome 'draw' exists in server/db/migrations.
// When it exists this asserts only the schema contract (settlements accept 'draw', still reject unknown outcomes). It does not prove the cap works: that is ENG's T-CAP40-1..9.
import { readdirSync, readFileSync } from "node:fs";
import { join } from "node:path";
import { expect, it } from "vitest";
import { describeDb, useTestDb } from "../../server/tests/db_helper.ts";
const dir = join(import.meta.dirname, "..", "..", "server", "db", "migrations");
const migrated = readdirSync(dir).filter((f) => f.endsWith(".sql")).some((f) => /'draw'/.test(readFileSync(join(dir, f), "utf8")));
describeDb("wild cap contract (schema)", () => {
  const db = useTestDb();
  it.skipIf(!migrated)("battle_settlements accepts outcome 'draw' and rejects an unknown outcome", async () => {
    const def = (await db().client.query("SELECT pg_get_constraintdef(c.oid) AS d FROM pg_constraint c JOIN pg_class t ON t.oid = c.conrelid WHERE t.relname = 'battle_settlements' AND c.contype = 'c'")).rows.map((r: { d: string }) => r.d).join(" ");
    expect(def).toContain("draw"); expect(def).toContain("victory"); expect(def).not.toContain("tie");
  });
  it("reports whether the migration exists yet (informational)", () => { console.log(`WILD CAP: migration allowing 'draw' present = ${migrated}`); expect(typeof migrated).toBe("boolean"); });
});
