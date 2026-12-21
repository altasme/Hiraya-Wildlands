import type { AddressInfo } from "node:net";
import type { Server } from "node:http";
import { createServer } from "node:http";
import pg from "pg";
import { afterAll, beforeAll, expect, it } from "vitest";
import { createApp } from "../apps/api/src/app.ts";
import { AccountsService } from "../packages/accounts/src/index.ts";
import { describeDb, useTestDb } from "./db_helper.ts";

const SECRET = "t".repeat(40);
const APPEARANCE = { body_type: "body_ph_01", skin_tone: "skin_ph_01", hair_style: "hair_ph_01", hair_color: "color_ph_01", outfit: "outfit_ph_01" };

describeDb("accounts API (ENG-006a)", () => {
  const db = useTestDb();
  let pool: pg.Pool;
  let server: Server;
  let base: string;
  let clock = Date.now();

  beforeAll(async () => {
    pool = new pg.Pool({ connectionString: db().url, max: 6 });
    pool.on("error", () => undefined);
    pool.on("connect", (c) => void c.query("SET ROLE hiraya_app")); // the real service role, not the owner
    const accounts = new AccountsService(pool, {
      accessSecret: SECRET, nameRules: { blockedTerms: ["badword"] }, start: { regionId: "region_ph_01", x: 0, y: 0 }, now: () => new Date(clock),
    });
    server = createServer(createApp({ pool, accounts, now: () => clock }));
    await new Promise<void>((r) => server.listen(0, "127.0.0.1", r));
    base = `http://127.0.0.1:${(server.address() as AddressInfo).port}`;
  });
  afterAll(async () => { await new Promise((r) => server.close(r)); await pool.end(); });

  let n = 0;
  const email = () => `player${++n}@example.com`;
  async function call(method: string, path: string, opts: { body?: unknown; token?: string; raw?: string; type?: string } = {}) {
    const headers: Record<string, string> = {};
    if (opts.token) headers["authorization"] = `Bearer ${opts.token}`;
    const body = opts.raw ?? (opts.body === undefined ? undefined : JSON.stringify(opts.body));
    if (body !== undefined) headers["content-type"] = opts.type ?? "application/json";
    const res = await fetch(base + path, { method, headers, ...(body === undefined ? {} : { body }) });
    const text = await res.text();
    return { status: res.status, json: text ? JSON.parse(text) : null };
  }
  async function signup(pw = "password123") {
    const e = email();
    const r = await call("POST", "/auth/register", { body: { email: e, password: pw } });
    expect(r.status).toBe(201);
    return { email: e, pw, ...(r.json as { accessToken: string; refreshToken: string; accountId: string }) };
  }

  it("registers, returns tokens, and never stores the password or refresh token in the clear", async () => {
    const u = await signup("my secret pw");
    const row = (await db().client.query("SELECT password_hash FROM accounts WHERE id = $1", [u.accountId])).rows[0];
    expect(row.password_hash).toMatch(/^argon2id\$/);
    expect(row.password_hash).not.toContain("my secret pw");
    const s = await db().client.query("SELECT encode(token_hash, 'escape') AS h FROM sessions WHERE account_id = $1", [u.accountId]);
    expect(JSON.stringify(s.rows)).not.toContain(u.refreshToken);
    expect((await call("GET", "/me", { token: u.accessToken })).json).toMatchObject({ account: { id: u.accountId, email: u.email }, tamer: null });
  });

  it("rejects duplicate emails (case-insensitive), weak passwords and bad input", async () => {
    const u = await signup();
    expect((await call("POST", "/auth/register", { body: { email: u.email.toUpperCase(), password: "password123" } })).json.error.code).toBe("email_taken");
    expect((await call("POST", "/auth/register", { body: { email: email(), password: "short" } })).json.error.code).toBe("password_too_short");
    expect((await call("POST", "/auth/register", { body: { email: "nope", password: "password123" } })).status).toBe(400);
    expect((await call("POST", "/auth/register", { raw: "{not json" })).json.error.code).toBe("invalid_json");
    expect((await call("POST", "/auth/register", { raw: "x", type: "text/plain" })).status).toBe(415);
    expect((await call("POST", "/auth/register", { raw: JSON.stringify({ email: "a@b.co", password: "x".repeat(9000) }) })).status).toBe(413);
  });

  it("logs in with the right password and gives the same error for wrong password and unknown email", async () => {
    const u = await signup();
    expect((await call("POST", "/auth/login", { body: { email: u.email.toUpperCase(), password: u.pw } })).status).toBe(200);
    const wrong = await call("POST", "/auth/login", { body: { email: u.email, password: "wrong-password" } });
    const unknown = await call("POST", "/auth/login", { body: { email: "nobody@example.com", password: "wrong-password" } });
    expect(wrong).toEqual(unknown);
    expect(wrong.status).toBe(401);
  });

  it("refresh rotates the token; reusing an old one revokes every session", async () => {
    const u = await signup();
    const r1 = await call("POST", "/auth/refresh", { body: { refreshToken: u.refreshToken } });
    expect(r1.status).toBe(200);
    expect(r1.json.refreshToken).not.toBe(u.refreshToken);
    expect((await call("GET", "/me", { token: r1.json.accessToken })).status).toBe(200);
    const replay = await call("POST", "/auth/refresh", { body: { refreshToken: u.refreshToken } });
    expect(replay.json.error.code).toBe("invalid_refresh_token");
    expect((await call("GET", "/me", { token: r1.json.accessToken })).status).toBe(401);
    expect((await call("POST", "/auth/refresh", { body: { refreshToken: r1.json.refreshToken } })).status).toBe(401);
  });

  it("logout takes effect immediately, even though the access token has not expired", async () => {
    const u = await signup();
    expect((await call("POST", "/auth/logout", { token: u.accessToken })).status).toBe(204);
    expect((await call("GET", "/me", { token: u.accessToken })).status).toBe(401);
    expect((await call("POST", "/auth/refresh", { body: { refreshToken: u.refreshToken } })).status).toBe(401);
  });

  it("requires a valid, unexpired access token", async () => {
    const u = await signup();
    expect((await call("GET", "/me")).status).toBe(401);
    expect((await call("GET", "/me", { token: "garbage" })).status).toBe(401);
    const saved = clock;
    clock += 16 * 60_000;
    expect((await call("GET", "/me", { token: u.accessToken })).status).toBe(401);
    clock = saved;
  });

  it("refuses a suspended account at login and on existing sessions", async () => {
    const u = await signup();
    await db().client.query("UPDATE accounts SET status = 'suspended' WHERE id = $1", [u.accountId]);
    expect((await call("POST", "/auth/login", { body: { email: u.email, password: u.pw } })).json.error.code).toBe("account_unavailable");
    expect((await call("GET", "/me", { token: u.accessToken })).status).toBe(401);
  });

  it("creates one Tamer per account with a unique, filtered name", async () => {
    const a = await signup();
    const b = await signup();
    expect((await call("POST", "/tamer", { token: a.accessToken, body: { name: "Badword99", appearance: APPEARANCE } })).json.error.code).toBe("name_not_allowed");
    expect((await call("POST", "/tamer", { token: a.accessToken, body: { name: "ab", appearance: APPEARANCE } })).json.error.code).toBe("name_length");
    expect((await call("POST", "/tamer", { token: a.accessToken, body: { name: "Alta", appearance: { ...APPEARANCE, outfit: "Bad Id" } } })).json.error.code).toBe("invalid_appearance");
    expect((await call("GET", `/tamer/name-available?name=Kaya`, { token: a.accessToken })).json).toEqual({ available: true });
    const made = await call("POST", "/tamer", { token: a.accessToken, body: { name: "Kaya", appearance: APPEARANCE } });
    expect(made.status).toBe(201);
    expect(made.json.tamer).toMatchObject({ name: "Kaya", appearance: APPEARANCE, regionId: "region_ph_01", x: 0, y: 0 });
    expect((await call("POST", "/tamer", { token: a.accessToken, body: { name: "Kaya2", appearance: APPEARANCE } })).json.error.code).toBe("tamer_exists");
    expect((await call("GET", `/tamer/name-available?name=kaya`, { token: b.accessToken })).json).toEqual({ available: false });
    expect((await call("POST", "/tamer", { token: b.accessToken, body: { name: "KAYA", appearance: APPEARANCE } })).json.error.code).toBe("name_taken");
    expect((await call("GET", "/me", { token: a.accessToken })).json.tamer.name).toBe("Kaya");
    expect((await call("POST", "/tamer", { body: { name: "Anon", appearance: APPEARANCE } })).status).toBe(401);
  });

  it("two simultaneous registrations of one email create exactly one account", async () => {
    const e = email();
    const rs = await Promise.all([1, 2, 3].map(() => call("POST", "/auth/register", { body: { email: e, password: "password123" } })));
    expect(rs.map((r) => r.status).sort()).toEqual([201, 409, 409]);
    expect(Number((await db().client.query("SELECT count(*) AS n FROM accounts WHERE email = $1", [e])).rows[0].n)).toBe(1);
  });

  it("rate-limits repeated login guesses for one email", async () => {
    const e = email();
    const codes: number[] = [];
    for (let i = 0; i < 12; i++) codes.push((await call("POST", "/auth/login", { body: { email: e, password: "guess-" + i } })).status);
    expect(codes.slice(0, 10).every((c) => c === 401)).toBe(true);
    expect(codes.slice(10)).toEqual([429, 429]);
  });

  it("answers /health and 404s unknown routes", async () => {
    expect((await call("GET", "/health")).json).toMatchObject({ service: "api", status: "ok", db: "ok" });
    expect((await call("GET", "/nope")).status).toBe(404);
  });
});
