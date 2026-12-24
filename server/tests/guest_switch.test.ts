// S-2 (director decision 2026-12-24): guest registration is an environment-controlled switch. Off by default, never on in production, fail-closed config.
import { createServer, type Server } from "node:http";
import type { AddressInfo } from "node:net";
import pg from "pg";
import { afterAll, beforeAll, describe, expect, it } from "vitest";
import { AccountsService, resolveGuestRegistration } from "../packages/accounts/src/index.ts";
import { createApp } from "../apps/api/src/app.ts";
import { describeDb, useTestDb } from "./db_helper.ts";

describe("guest registration switch: configuration is fail-closed", () => {
  it("is off unless explicitly requested", () => {
    for (const v of [undefined, "", "0"]) expect(resolveGuestRegistration({ GUEST_REGISTRATION: v, HIRAYA_ENV: "demo" }).enabled).toBe(false);
    expect(resolveGuestRegistration({}).enabled).toBe(false);
    expect(resolveGuestRegistration({ NODE_ENV: "production" }).enabled).toBe(false);
  });
  it("is on only with GUEST_REGISTRATION=1 in local, demo or test", () => {
    for (const e of ["local", "demo", "test"]) expect(resolveGuestRegistration({ GUEST_REGISTRATION: "1", HIRAYA_ENV: e }).enabled).toBe(true);
  });
  it("refuses to start in production, in an unknown or missing environment, or with a typo", () => {
    expect(() => resolveGuestRegistration({ GUEST_REGISTRATION: "1", NODE_ENV: "production", HIRAYA_ENV: "demo" })).toThrow(/production/);
    expect(() => resolveGuestRegistration({ GUEST_REGISTRATION: "1", HIRAYA_ENV: "production" })).toThrow(/HIRAYA_ENV/);
    expect(() => resolveGuestRegistration({ GUEST_REGISTRATION: "1", HIRAYA_ENV: "staging" })).toThrow(/HIRAYA_ENV/);
    expect(() => resolveGuestRegistration({ GUEST_REGISTRATION: "1" })).toThrow(/HIRAYA_ENV/);
    expect(() => resolveGuestRegistration({ GUEST_REGISTRATION: "true", HIRAYA_ENV: "demo" })).toThrow(/must be 1 or 0/);
  });
});

describeDb("guest registration switch: the API", () => {
  const db = useTestDb();
  let pool: pg.Pool, off: Server, on: Server, offUrl = "", onUrl = "", n = 0;
  const post = (base: string, body: object) => fetch(`${base}/auth/register`, { method: "POST", headers: { "content-type": "application/json" }, body: JSON.stringify(body) });
  const count = async (like: string) => Number((await db().client.query("SELECT count(*) AS c FROM accounts WHERE email LIKE $1", [like])).rows[0].c);

  beforeAll(async () => {
    pool = new pg.Pool({ connectionString: db().url, max: 4 }); pool.on("error", () => undefined); pool.on("connect", (c) => void c.query("SET ROLE hiraya_app"));
    const accounts = new AccountsService(pool, { accessSecret: "t".repeat(40), nameRules: { blockedTerms: [] }, start: { regionId: "region_ph_01", x: 12, y: 46 } });
    off = createServer(createApp({ pool, accounts, registerLimits: { perAddress: 1000, global: 1000 } }));          // default: switch not given = off
    on = createServer(createApp({ pool, accounts, guestRegistration: true, registerLimits: { perAddress: 1000, global: 1000 } }));
    await new Promise<void>((r) => off.listen(0, "127.0.0.1", r)); await new Promise<void>((r) => on.listen(0, "127.0.0.1", r));
    offUrl = `http://127.0.0.1:${(off.address() as AddressInfo).port}`; onUrl = `http://127.0.0.1:${(on.address() as AddressInfo).port}`;
  });
  afterAll(async () => { await new Promise<void>((r) => off.close(() => r())); await new Promise<void>((r) => on.close(() => r())); await pool.end(); });

  it("switch off (the default): a guest registration is refused with 403 and creates no account", async () => {
    const email = `g${++n}x@guest.hiraya.test`;
    const r = await post(offUrl, { email, password: "correct horse battery", guest: true });
    expect(r.status).toBe(403); expect(((await r.json()) as any).error.code).toBe("guest_registration_disabled");
    expect(await count(email)).toBe(0);
  });
  it("switch off: normal registration and login still work, and the guest domain stays reserved", async () => {
    const email = `p${++n}x@example.test`;
    expect((await post(offUrl, { email, password: "correct horse battery" })).status).toBe(201);
    const login = await fetch(`${offUrl}/auth/login`, { method: "POST", headers: { "content-type": "application/json" }, body: JSON.stringify({ email, password: "correct horse battery" }) });
    expect(login.status).toBe(200);
    expect((await post(offUrl, { email: `g${++n}x@guest.hiraya.test`, password: "correct horse battery" })).status).toBe(400);   // not a guest, reserved domain
  });
  it("switch on: a guest registration works and is labelled", async () => {
    const email = `g${++n}y@guest.hiraya.test`;
    expect((await post(onUrl, { email, password: "correct horse battery", guest: true })).status).toBe(201);
    expect((await db().client.query("SELECT is_guest FROM accounts WHERE email = $1", [email])).rows[0].is_guest).toBe(true);
  });
  it("GET /auth/config tells the client whether to show the guest button, and exposes nothing else", async () => {
    expect(await (await fetch(`${offUrl}/auth/config`)).json()).toEqual({ guestRegistration: false });
    expect(await (await fetch(`${onUrl}/auth/config`)).json()).toEqual({ guestRegistration: true });
  });
});
