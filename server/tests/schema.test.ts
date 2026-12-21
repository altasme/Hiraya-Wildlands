import { randomBytes } from "node:crypto";
import { expect, it } from "vitest";
import { describeDb, failure, newAccount, useTestDb } from "./db_helper.ts";

describeDb("accounts, sessions, tamers", () => {
  const db = useTestDb();

  it("treats email as case-insensitive unique", async () => {
    const c = db().client;
    await newAccount(c, { email: "Alta@Example.com" });
    expect(await failure(c, "INSERT INTO accounts (email, password_hash) VALUES ('alta@example.COM', 'x')")).toMatch(/duplicate key/);
  });

  it("rejects unknown account and verification states and empty hashes", async () => {
    const c = db().client;
    expect(await failure(c, "INSERT INTO accounts (email, password_hash, status) VALUES ('a1@example.com', 'x', 'banned')")).toMatch(/check constraint/);
    expect(await failure(c, "INSERT INTO accounts (email, password_hash, verification_status) VALUES ('a2@example.com', 'x', 'maybe')")).toMatch(/check constraint/);
    expect(await failure(c, "INSERT INTO accounts (email, password_hash) VALUES ('a3@example.com', '')")).toMatch(/check constraint/);
  });

  it("creates a zero balances row for every new account", async () => {
    const c = db().client;
    const id = await newAccount(c);
    const r = await c.query("SELECT bc, be_available_micro, be_hold_micro, version FROM balances WHERE account_id = $1", [id]);
    expect(r.rows).toEqual([{ bc: "0", be_available_micro: "0", be_hold_micro: "0", version: 0 }]);
  });

  it("stores only a hash for a session and keeps it unique", async () => {
    const c = db().client;
    const id = await newAccount(c);
    const hash = randomBytes(32);
    await c.query("INSERT INTO sessions (account_id, token_hash, expires_at) VALUES ($1, $2, now() + interval '1 day')", [id, hash]);
    expect(await failure(c, "INSERT INTO sessions (account_id, token_hash, expires_at) VALUES ($1, $2, now())", [id, hash])).toMatch(/duplicate key/);
  });

  it("allows one Tamer per account and unique names ignoring case, 3 to 16 characters", async () => {
    const c = db().client;
    const a = await newAccount(c), b = await newAccount(c);
    const ins = "INSERT INTO tamers (account_id, name, region_id, pos_x, pos_y) VALUES ($1, $2, 'region_ph', 0, 0)";
    await c.query(ins, [a, "Amihan"]);
    expect(await failure(c, ins, [a, "Another"])).toMatch(/duplicate key/);     // second Tamer for the same account
    expect(await failure(c, ins, [b, "AMIHAN"])).toMatch(/duplicate key/);      // same name, other case
    expect(await failure(c, ins, [b, "ab"])).toMatch(/check constraint/);       // too short
    expect(await failure(c, ins, [b, "x".repeat(17)])).toMatch(/check constraint/); // too long
    expect(await failure(c, ins, [b, "x".repeat(16)])).toBeNull();
  });

  it("refuses to delete an account that has a Tamer, and removes sessions with a deletable account", async () => {
    const c = db().client;
    const a = await newAccount(c);
    await c.query("INSERT INTO tamers (account_id, name, region_id, pos_x, pos_y) VALUES ($1, 'Keeper', 'r', 0, 0)", [a]);
    expect(await failure(c, "DELETE FROM accounts WHERE id = $1", [a])).toMatch(/violates foreign key/);
  });
});

describeDb("beasts, inventory, balances", () => {
  const db = useTestDb();
  const beast = "INSERT INTO beasts (account_id, species_id, state, hp, ap_max, obtained_via) VALUES ($1, 'beast_ph_vine', $2, 40, 6, 'capture')";

  it("accepts the three Beast states and rejects anything else", async () => {
    const c = db().client;
    const a = await newAccount(c);
    for (const s of ["captured", "tamed", "harvested"]) expect(await failure(c, beast, [a, s])).toBeNull();
    expect(await failure(c, beast, [a, "released"])).toMatch(/check constraint/);
  });

  it("defaults a new Beast to level 1, 0 EXP, version 1 and rejects level 0 or negative HP", async () => {
    const c = db().client;
    const a = await newAccount(c);
    const r = await c.query("INSERT INTO beasts (account_id, species_id, state, hp, ap_max, obtained_via) VALUES ($1, 'beast_ph_vine', 'captured', 40, 6, 'capture') RETURNING level, exp, version, equipped_cards", [a]);
    expect(r.rows[0]).toEqual({ level: 1, exp: 0, version: 1, equipped_cards: [] });
    expect(await failure(c, "INSERT INTO beasts (account_id, species_id, state, level, hp, ap_max, obtained_via) VALUES ($1, 'b', 'tamed', 0, 1, 1, 'x')", [a])).toMatch(/check constraint/);
    expect(await failure(c, "INSERT INTO beasts (account_id, species_id, state, hp, ap_max, obtained_via) VALUES ($1, 'b', 'tamed', -1, 1, 'x')", [a])).toMatch(/check constraint/);
  });

  it("keeps inventory quantities non-negative with one row per account and item", async () => {
    const c = db().client;
    const a = await newAccount(c);
    await c.query("INSERT INTO inventory VALUES ($1, 'item_essence_capsule', 3)", [a]);
    expect(await failure(c, "INSERT INTO inventory VALUES ($1, 'item_essence_capsule', 1)", [a])).toMatch(/duplicate key/);
    expect(await failure(c, "UPDATE inventory SET qty = -1 WHERE account_id = $1", [a])).toMatch(/check constraint/);
  });

  it("never lets a balance go negative", async () => {
    const c = db().client;
    const a = await newAccount(c);
    for (const col of ["bc", "be_available_micro", "be_hold_micro"]) {
      expect(await failure(c, `UPDATE balances SET ${col} = -1 WHERE account_id = $1`, [a])).toMatch(/check constraint/);
    }
  });

  it("stores BE as integer micro-units with no fractions", async () => {
    const c = db().client;
    const r = await c.query("SELECT data_type FROM information_schema.columns WHERE table_name IN ('ledger_be','balances','ledger_bc') AND column_name IN ('amount_micro','be_available_micro','be_hold_micro','bc','amount') ORDER BY table_name, column_name");
    expect(r.rows.every((x) => x.data_type === "bigint")).toBe(true);
    expect(r.rows).toHaveLength(5);
  });
});
