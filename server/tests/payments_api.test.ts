import { randomUUID } from "node:crypto";
import { createServer, type Server } from "node:http";
import type { AddressInfo } from "node:net";
import { join } from "node:path";
import pg from "pg";
import { afterAll, beforeAll, expect, it } from "vitest";
import { createApp } from "../apps/api/src/app.ts";
import { AccountsService } from "../packages/accounts/src/index.ts";
import { loadSkuCatalog } from "../packages/data/src/index.ts";
import { NO_BEAST_DATA, PaymentsService, SandboxProvider } from "../packages/payments/src/index.ts";
import { describeDb, useTestDb } from "./db_helper.ts";

describeDb("payments API (ENG-007)", () => {
  const db = useTestDb();
  let pool: pg.Pool;
  let server: Server;
  let base: string;
  let sandbox: SandboxProvider;
  let withSandboxEndpoint = true;

  beforeAll(async () => {
    pool = new pg.Pool({ connectionString: db().url, max: 6 });
    pool.on("error", () => undefined);
    pool.on("connect", (c) => void c.query("SET ROLE hiraya_app"));
    sandbox = new SandboxProvider("w".repeat(32));
    const payments = new PaymentsService({ pool, providers: { sandbox }, activeProvider: "sandbox", skus: loadSkuCatalog(join(import.meta.dirname, "..", "..", "data")), game: NO_BEAST_DATA });
    const accounts = new AccountsService(pool, { accessSecret: "t".repeat(40), nameRules: { blockedTerms: [] }, start: { regionId: "region_ph_01", x: 0, y: 0 } });
    const app = createApp({ pool, accounts, payments, sandbox });
    const appNoSandbox = createApp({ pool, accounts, payments });
    server = createServer((req, res) => (withSandboxEndpoint ? app : appNoSandbox)(req, res));
    await new Promise<void>((r) => server.listen(0, "127.0.0.1", r));
    base = `http://127.0.0.1:${(server.address() as AddressInfo).port}`;
  });
  afterAll(async () => { await new Promise((r) => server.close(r)); await pool.end(); });

  async function call(method: string, path: string, o: { body?: unknown; token?: string; raw?: Buffer; headers?: Record<string, string> } = {}) {
    const headers: Record<string, string> = { ...(o.headers ?? {}) };
    if (o.token) headers["authorization"] = `Bearer ${o.token}`;
    let body: BodyInit | undefined;
    if (o.raw) body = new Uint8Array(o.raw);
    else if (o.body !== undefined) { headers["content-type"] = "application/json"; body = JSON.stringify(o.body); }
    const res = await fetch(base + path, { method, headers, ...(body === undefined ? {} : { body }) });
    const text = await res.text();
    return { status: res.status, json: text ? JSON.parse(text) : null };
  }
  const signup = async () => (await call("POST", "/auth/register", { body: { email: `p${randomUUID()}@example.com`, password: "password123" } })).json as { accessToken: string; accountId: string };
  const flag = (on: boolean) => db().client.query("UPDATE feature_flags SET enabled = $1 WHERE key = 'payments_enabled'", [on]);
  const candies = async (id: string) => Number((await db().client.query("SELECT qty FROM inventory WHERE account_id = $1", [id])).rows[0]?.qty ?? 0);

  it("needs sign-in, and is off until the director turns payments_enabled on", async () => {
    const u = await signup();
    expect((await call("POST", "/purchases", { body: { skuId: "sku_beast_candy", idemKey: randomUUID() } })).status).toBe(401);
    const off = await call("POST", "/purchases", { token: u.accessToken, body: { skuId: "sku_beast_candy", idemKey: randomUUID() } });
    expect(off.status).toBe(403);
    expect(off.json.error.code).toBe("payments_disabled");
  });

  it("buys Beast Candy end to end: create, sandbox pay, signed webhook redelivery, read back", async () => {
    await flag(true);
    const u = await signup();
    const key = randomUUID();
    const made = await call("POST", "/purchases", { token: u.accessToken, body: { skuId: "sku_beast_candy", idemKey: key, priceCentavos: 1 } });
    expect(made.status).toBe(201);
    expect(made.json.purchase).toMatchObject({ status: "pending", priceCentavos: 35000 });   // a client price is ignored
    const id = made.json.purchase.id as string;
    expect((await call("GET", `/purchases/${id}`, { token: u.accessToken })).json.purchase.status).toBe("pending");
    expect((await call("GET", `/purchases/${id}`, { token: (await signup()).accessToken })).status).toBe(404);   // not yours

    expect((await call("POST", "/sandbox/pay", { token: u.accessToken, body: { purchaseId: id } })).json.outcome).toBe("applied");
    expect((await call("GET", `/purchases/${id}`, { token: u.accessToken })).json.purchase.status).toBe("fulfilled");
    expect(await candies(u.accountId)).toBe(1);

    const ref = (await db().client.query("SELECT provider_ref FROM purchases WHERE id = $1", [id])).rows[0].provider_ref as string;
    const ev = sandbox.simulate(ref, "paid");
    const again = await call("POST", "/webhooks/sandbox", { raw: ev.rawBody, headers: ev.headers });
    expect(again).toEqual({ status: 200, json: { outcome: "duplicate" } });
    expect(await candies(u.accountId)).toBe(1);
  });

  it("answers 401 to a webhook with a bad signature and 404 to an unknown provider", async () => {
    const bad = await call("POST", "/webhooks/sandbox", { raw: Buffer.from("{}"), headers: { "x-sandbox-signature": "abcd" } });
    expect(bad.status).toBe(401);
    expect((await call("POST", "/webhooks/other", { raw: Buffer.from("{}") })).status).toBe(404);
  });

  it("does not expose the sandbox pay endpoint unless it is switched on", async () => {
    const u = await signup();
    withSandboxEndpoint = false;
    expect((await call("POST", "/sandbox/pay", { token: u.accessToken, body: { purchaseId: randomUUID() } })).status).toBe(404);
    withSandboxEndpoint = true;
  });

  it("reports items that are not configured yet instead of guessing", async () => {
    await flag(true);
    const u = await signup();
    const r = await call("POST", "/purchases", { token: u.accessToken, body: { skuId: "sku_starter_beast", targetId: "beast_ph_01", idemKey: randomUUID() } });
    expect(r.status).toBe(503);
    expect(r.json.error.code).toBe("not_configured");
  });
});
