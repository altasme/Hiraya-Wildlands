// D-ENG-067: guest registrations are labelled, the reserved domain cannot be used by a normal signup, and registrations have a per-address and a global allowance.
import type { AddressInfo } from "node:net";
import type { Server } from "node:http";
import { createServer } from "node:http";
import pg from "pg";
import { afterAll, beforeAll, expect, it } from "vitest";
import { createApp } from "../apps/api/src/app.ts";
import { AccountsService } from "../packages/accounts/src/index.ts";
import { describeDb, useTestDb } from "./db_helper.ts";

describeDb("guest accounts and registration allowances (D-ENG-067)", () => {
  const db = useTestDb();
  let pool: pg.Pool;
  const servers: Server[] = [];
  beforeAll(() => {
    pool = new pg.Pool({ connectionString: db().url, max: 4 });
    pool.on("error", () => undefined);
    pool.on("connect", (c) => void c.query("SET ROLE hiraya_app"));
  });
  afterAll(async () => { for (const s of servers) await new Promise((r) => s.close(r)); await pool.end(); });

  async function start(registerLimits: { perAddress?: number; global?: number }, trustProxy = false): Promise<string> {
    const accounts = new AccountsService(pool, { accessSecret: "t".repeat(40), nameRules: { blockedTerms: [] }, start: { regionId: "region_ph_01", x: 0, y: 0 } });
    const server = createServer(createApp({ pool, accounts, registerLimits, trustProxy, guestRegistration: true }));
    await new Promise<void>((r) => server.listen(0, "127.0.0.1", r));
    servers.push(server);
    return `http://127.0.0.1:${(server.address() as AddressInfo).port}`;
  }
  async function register(base: string, email: string, extra: Record<string, unknown> = {}, headers: Record<string, string> = {}): Promise<number> {
    const r = await fetch(base + "/auth/register", { method: "POST", headers: { "content-type": "application/json", ...headers }, body: JSON.stringify({ email, password: "password123", ...extra }) });
    return r.status;
  }
  let n = 0;
  const id = () => `${Date.now()}${++n}`;

  it("labels a guest and keeps the reserved domain out of normal signups", async () => {
    const base = await start({});
    expect(await register(base, `g${id()}@guest.hiraya.test`, { guest: true })).toBe(201);
    expect(await register(base, `g${id()}@guest.hiraya.test`)).toBe(400);                       // normal signup: reserved
    expect(await register(base, `g${id()}@guest.hiraya.test`, { guest: false })).toBe(400);
    expect(await register(base, `p${id()}@example.com`, { guest: true })).toBe(400);            // a guest must use the guest domain
    expect(await register(base, `p${id()}@example.com`)).toBe(201);
    const rows = (await db().client.query("SELECT email, is_guest FROM accounts WHERE email LIKE 'g%@guest.hiraya.test' OR email LIKE 'p%@example.com'")).rows;
    for (const r of rows) expect(r.is_guest).toBe(String(r.email).endsWith("@guest.hiraya.test"));
  });

  it("has a global allowance that many addresses cannot get around", async () => {
    const base = await start({ perAddress: 100, global: 3 }, true);
    const codes: number[] = [];
    for (let i = 0; i < 5; i++) codes.push(await register(base, `g${id()}@guest.hiraya.test`, { guest: true }, { "cf-connecting-ip": `198.51.100.${i + 1}` }));
    expect(codes).toEqual([201, 201, 201, 429, 429]);
  });

  it("counts an IPv6 visitor by /64, and ignores a forged X-Forwarded-For", async () => {
    const base = await start({ perAddress: 2, global: 100 }, true);
    const v6 = (i: number) => ({ "cf-connecting-ip": `2001:db8:77:1:${i}::${i}` });
    expect([await register(base, `p${id()}@example.com`, {}, v6(1)), await register(base, `p${id()}@example.com`, {}, v6(2)), await register(base, `p${id()}@example.com`, {}, v6(3))]).toEqual([201, 201, 429]);
    // a different /64 has its own allowance, and a forged X-Forwarded-For never creates a fresh one
    expect(await register(base, `p${id()}@example.com`, {}, { "cf-connecting-ip": "2001:db8:78:1::1" })).toBe(201);
    const same = { "cf-connecting-ip": "203.0.113.50" };
    const forged = [1, 2, 3].map((i) => ({ ...same, "x-forwarded-for": `10.9.9.${i}` }));
    const codes: number[] = [];
    for (const h of forged) codes.push(await register(base, `p${id()}@example.com`, {}, h));
    expect(codes).toEqual([201, 201, 429]);
  });
});
