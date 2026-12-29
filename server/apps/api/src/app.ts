// API request handler (ENG-006a). Routes are listed WITHOUT the /api prefix: Caddy strips it (deploy/Caddyfile).
// JSON in, JSON out; errors are {"error":{"code","message","field?"}}. No game rules here.
import type { IncomingMessage, RequestListener, ServerResponse } from "node:http";
import type pg from "pg";
import { AccountsService, AuthError, RateLimiter, ValidationError, addressBucket, clientAddress, type AuthContext } from "../../../packages/accounts/src/index.ts";
import { CollectionError, FormationError, HarvestError, RecoveryError, type CollectionService, type FormationService, type HarvestService, type RecoveryService } from "../../../packages/collection/src/index.ts";
import { walletView } from "../../../packages/ledger/src/index.ts";
import { PurchaseError, type PaymentsService, type SandboxProvider } from "../../../packages/payments/src/index.ts";

export interface AppOptions {
  pool: pg.Pool;
  accounts: AccountsService;
  /** Purchases and webhooks. Omit to run without payments (routes answer 404). */
  payments?: PaymentsService;
  /** The Tamer's Beasts and the starter choices (ENG-015). Omit to run without them (routes answer 404). */
  collection?: CollectionService;
  /** Harvest preview and confirmation (ENG-016). Omit to run without it (routes answer 404). */
  harvest?: HarvestService;
  recovery?: RecoveryService;
  /** Saved formation (D-DES-035). Omit to run without it (routes answer 404). */
  formation?: FormationService;
  /** Dev only: enables POST /sandbox/pay, which plays the sandbox provider's "paid" webhook for your own purchase. */
  sandbox?: SandboxProvider;
  /** Use CF-Connecting-IP / X-Forwarded-For for the client address (only behind a proxy you control). */
  trustProxy?: boolean;
  /** Whether `guest: true` registrations are accepted (S-2). Default false: fail-closed. apps/api/src/main.ts resolves it from GUEST_REGISTRATION and refuses production. */
  guestRegistration?: boolean;
  /** Registration allowances per hour (D-ENG-067): per address bucket (IPv6 counted by /64) and for the whole server. */
  registerLimits?: { perAddress?: number; global?: number };
  now?: () => number;
}

const MAX_BODY = 8 * 1024;

export function createApp(opts: AppOptions): RequestListener {
  const { pool, accounts } = opts;
  const now = opts.now ?? Date.now;
  const hour = 3600_000;
  const limits = {
    register: new RateLimiter(opts.registerLimits?.perAddress ?? 20, hour, now),       // per client address bucket
    registerAll: new RateLimiter(opts.registerLimits?.global ?? 200, hour, now),       // the whole server: a flood from many addresses cannot fill the database (PROPOSED number)
    loginIp: new RateLimiter(60, 15 * 60_000, now), // per client address
    loginEmail: new RateLimiter(10, 15 * 60_000, now), // per email: slows password guessing across addresses
    refresh: new RateLimiter(60, 15 * 60_000, now),
    tamer: new RateLimiter(30, hour, now),
    purchase: new RateLimiter(60, hour, now),
  };

  return (req, res) => {
    handle(req, res).catch((err: unknown) => {
      if (err instanceof AuthError) return send(res, err.status, { error: { code: err.code, message: err.message } });
      if (err instanceof ValidationError) return send(res, 400, { error: { code: err.code, message: err.message, field: err.field } });
      if (err instanceof PurchaseError) return send(res, err.status, { error: { code: err.code, message: err.message } });
      if (err instanceof CollectionError || err instanceof FormationError || err instanceof HarvestError || err instanceof RecoveryError) return send(res, err.status, { error: { code: err.code, message: err.message } });
      if (err instanceof HttpError) return send(res, err.status, { error: { code: err.code, message: err.message } });
      console.error("api: unhandled error", err);
      send(res, 500, { error: { code: "internal", message: "something went wrong" } });
    });
  };

  async function handle(req: IncomingMessage, res: ServerResponse): Promise<void> {
    const url = new URL(req.url ?? "/", "http://x");
    const route = `${req.method} ${url.pathname}`;
    const ip = clientAddress(req.headers, req.socket.remoteAddress, opts.trustProxy ?? false);

    switch (route) {
      case "GET /health": {
        try {
          await pool.query("SELECT 1");
          return send(res, 200, { service: "api", status: "ok", db: "ok" });
        } catch {
          return send(res, 503, { service: "api", status: "degraded", db: "unreachable" });
        }
      }
      case "GET /auth/config":   // public, no secrets: lets the client show the guest button only where the server allows it
        return send(res, 200, { guestRegistration: opts.guestRegistration === true });
      case "POST /auth/register": {
        limit(limits.register, addressBucket(ip));
        limit(limits.registerAll, "all");
        const b = await body(req);
        if (b["guest"] === true && !opts.guestRegistration) return send(res, 403, { error: { code: "guest_registration_disabled", message: "guest accounts are not available on this server; register with an email and password" } });
        return send(res, 201, await accounts.register(b["email"], b["password"], b["guest"] === true));
      }
      case "POST /auth/login": {
        limit(limits.loginIp, ip);
        const b = await body(req);
        if (typeof b["email"] === "string") limit(limits.loginEmail, b["email"].trim().toLowerCase());
        return send(res, 200, await accounts.login(b["email"], b["password"]));
      }
      case "POST /auth/refresh": {
        limit(limits.refresh, ip);
        const b = await body(req);
        return send(res, 200, await accounts.refresh(b["refreshToken"]));
      }
      case "POST /auth/logout": {
        await accounts.logout(await auth(req));
        return send(res, 204, null);
      }
      case "GET /me":
        return send(res, 200, await accounts.me(await auth(req)));
      case "GET /tamer/name-available": {
        await auth(req);
        return send(res, 200, { available: await accounts.nameAvailable(url.searchParams.get("name")) });
      }
      case "POST /tamer": {
        const ctx = await auth(req);
        limit(limits.tamer, ctx.accountId);
        const b = await body(req);
        return send(res, 201, { tamer: await accounts.createTamer(ctx, b["name"], b["appearance"]) });
      }
      case "GET /beasts": {
        const ctx = await auth(req);
        return send(res, 200, { beasts: await collectionSvc().list(ctx.accountId), demoTaming: collectionSvc().demoTamingEnabled(), testTools: collectionSvc().testToolsEnabled() });
      }
      case "GET /formation":
        return send(res, 200, { formation: await formationSvc().get((await auth(req)).accountId) });
      case "PUT /formation": {
        const ctx = await auth(req);
        limit(limits.tamer, ctx.accountId);
        const b = await body(req);
        return send(res, 200, { formation: await formationSvc().save(ctx.accountId, b as never) });
      }
      case "POST /formation/add": {                  // Add one tamed Beast to the party: first free position, else reserve; idempotent, never replaces
        const ctx = await auth(req);
        limit(limits.tamer, ctx.accountId);
        const b = await body(req);
        return send(res, 200, await formationSvc().addToParty(ctx.accountId, b["beastId"] as string));
      }
      case "GET /wallet": {
        return send(res, 200, { wallet: await walletView(pool, (await auth(req)).accountId) });
      }
      case "GET /recovery": {
        return send(res, 200, { center: await recoverySvc().center((await auth(req)).accountId) });
      }
      case "POST /recovery/start": {
        const ctx = await auth(req);
        return send(res, 200, await recoverySvc().start(ctx.accountId, await body(req)));
      }
      case "POST /items/healing-potion/buy": {
        const ctx = await auth(req);
        limit(limits.purchase, ctx.accountId);
        const r = await recoverySvc().buyPotion(ctx.accountId, { idemKey: (await body(req))["idemKey"] });
        return send(res, 200, r);
      }
      case "GET /starters": {
        await auth(req);
        return send(res, 200, { starters: collectionSvc().starters() });
      }
      case "POST /starters/claim": {                 // the free starter (director 2026-12-22): exactly one per account, idempotent, never harvestable; never touches payments
        const ctx = await auth(req);
        limit(limits.purchase, ctx.accountId);
        const b = await body(req);
        const r = await collectionSvc().claimStarter(ctx.accountId, b["speciesId"]);
        return send(res, r.granted ? 201 : 200, r);
      }
      case "POST /purchases": {
        const pay = payments();
        const ctx = await auth(req);
        limit(limits.purchase, ctx.accountId);
        const b = await body(req);
        return send(res, 201, { purchase: await pay.createPurchase(ctx.accountId, { skuId: b["skuId"], targetId: b["targetId"], idemKey: b["idemKey"] }) });
      }
      case "POST /sandbox/pay": {
        const pay = payments();
        if (!opts.sandbox) throw new HttpError(404, "not_found", "no such route");
        const ctx = await auth(req);
        const b = await body(req);
        const found = typeof b["purchaseId"] === "string" ? await pay.providerRef(ctx.accountId, b["purchaseId"]) : null;
        if (!found || found.provider !== "sandbox") throw new HttpError(404, "not_found", "no such sandbox purchase");
        const ev = opts.sandbox.simulate(found.ref, "paid");
        const r = await pay.handleWebhook("sandbox", ev.headers, ev.rawBody);
        return send(res, 200, { outcome: r.outcome });
      }
      default: {
        const mPurchase = /^GET \/purchases\/([^/]+)$/.exec(route);
        if (mPurchase) return send(res, 200, { purchase: await payments().getPurchase((await auth(req)).accountId, mPurchase[1]!) });
        const mDemoTame = /^POST \/beasts\/([^/]+)\/demo-tame$/.exec(route);
        if (mDemoTame) {                               // demo-only taming switch (D-DES-080): server-enforced, off by default; no body is read, nothing the client sends can widen it
          const ctx = await auth(req);
          limit(limits.purchase, ctx.accountId);
          return send(res, 200, { beast: await collectionSvc().demoTame(ctx.accountId, mDemoTame[1]!) });
        }
        if (route === "POST /test/combo") {             // "Test P1 combos": opt-in TEST rules for this account's NEW wild/NPC battles. Server switch only, never in production, off for everyone by default.
          const ctx = await auth(req);
          if (!collectionSvc().testToolsEnabled()) return send(res, 403, { error: { code: "test_tools_disabled", message: "test tools are not enabled on this server" } });
          limit(limits.purchase, ctx.accountId);
          const b = await body(req);
          if (typeof b["enabled"] !== "boolean") return send(res, 400, { error: { code: "invalid_request", message: "enabled must be true or false" } });
          await pool.query("UPDATE accounts SET combo_test = $2, combo_off = NOT $2 WHERE id = $1", [ctx.accountId, b["enabled"]]);
          return send(res, 200, { combo: b["enabled"] });
        }
        const mTestLevel = /^POST \/beasts\/([^/]+)\/test-level$/.exec(route);
        if (mTestLevel) {                              // test-build-only set-level tool (D-DES-097): server switch + never in production; the Beast is marked test_leveled for good
          const ctx = await auth(req);
          limit(limits.purchase, ctx.accountId);
          const b = await body(req);
          return send(res, 200, { beast: await collectionSvc().testSetLevel(ctx.accountId, mTestLevel[1]!, b["level"]) });
        }
        const mPreview = /^GET \/beasts\/([^/]+)\/harvest-preview$/.exec(route);
        if (mPreview) return send(res, 200, { preview: await harvestSvc().preview((await auth(req)).accountId, mPreview[1]!) });
        const mHarvest = /^POST \/beasts\/([^/]+)\/harvest$/.exec(route);
        if (mHarvest) {
          const ctx = await auth(req);
          limit(limits.purchase, ctx.accountId);
          const b = await body(req);
          // The press-and-hold confirmation (GDD §6.5) is the client's; the server insists the request says it was given.
          if (b["confirm"] !== true) throw new HttpError(400, "confirmation_required", "harvesting is permanent: send confirm: true after the player confirms");
          const r = await harvestSvc().harvest(ctx.accountId, mHarvest[1]!, { idemKey: b["idemKey"], expectedBeMicro: b["expectedBeMicro"] });
          return send(res, 200, { harvest: r.result, replayed: r.replayed });
        }
        const mUse = /^POST \/beasts\/([^/]+)\/use-item$/.exec(route);
        if (mUse) {
          const ctx = await auth(req);
          limit(limits.purchase, ctx.accountId);
          return send(res, 200, { used: await recoverySvc().useItem(ctx.accountId, mUse[1]!, (await body(req))["itemId"]) });
        }
        const mCards = /^PUT \/beasts\/([^/]+)\/cards$/.exec(route);
        if (mCards) {
          const ctx = await auth(req);
          const b = await body(req);
          return send(res, 200, { beast: await collectionSvc().equip(ctx.accountId, mCards[1]!, b["cards"] as string[]) });
        }
        const mHook = /^POST \/webhooks\/([a-z0-9_-]{1,32})$/.exec(route);
        if (mHook) {
          const raw = await readRaw(req);
          const headers: Record<string, string> = {};
          for (const [k, v] of Object.entries(req.headers)) if (typeof v === "string") headers[k] = v;
          const r = await payments().handleWebhook(mHook[1]!, headers, raw);
          return send(res, r.httpStatus, { outcome: r.outcome });
        }
        throw new HttpError(404, "not_found", "no such route");
      }
    }
  }

  function payments(): PaymentsService {
    if (!opts.payments) throw new HttpError(404, "not_found", "no such route");
    return opts.payments;
  }

  function formationSvc(): FormationService {
    if (!opts.formation) throw new HttpError(404, "not_found", "no such route");
    return opts.formation;
  }
  function recoverySvc(): RecoveryService {
    if (!opts.recovery) throw new HttpError(404, "not_found", "no such route");
    return opts.recovery;
  }
  function harvestSvc(): HarvestService {
    if (!opts.harvest) throw new HttpError(404, "not_found", "no such route");
    return opts.harvest;
  }
  function collectionSvc(): CollectionService {
    if (!opts.collection) throw new HttpError(404, "not_found", "no such route");
    return opts.collection;
  }

  async function auth(req: IncomingMessage): Promise<AuthContext> {
    const h = req.headers["authorization"];
    const m = typeof h === "string" ? /^Bearer (\S+)$/.exec(h) : null;
    return accounts.authenticate(m ? m[1]! : null);
  }
}

class HttpError extends Error {
  readonly status: number;
  readonly code: string;
  constructor(status: number, code: string, message: string) {
    super(message);
    this.status = status;
    this.code = code;
  }
}

function limit(l: RateLimiter, key: string): void {
  if (!l.allow(key)) throw new HttpError(429, "rate_limited", "too many attempts, try again later");
}

async function readRaw(req: IncomingMessage): Promise<Buffer> {
  const chunks: Buffer[] = [];
  let size = 0;
  for await (const c of req) {
    size += (c as Buffer).length;
    if (size > MAX_BODY) throw new HttpError(413, "body_too_large", "request body too large");
    chunks.push(c as Buffer);
  }
  return Buffer.concat(chunks);
}

async function body(req: IncomingMessage): Promise<Record<string, unknown>> {
  if (!/^application\/json\b/i.test(req.headers["content-type"] ?? "")) throw new HttpError(415, "unsupported_media_type", "send application/json");
  const raw = await readRaw(req);   // may throw 413; must not be swallowed by the JSON catch below
  let parsed: unknown;
  try {
    parsed = JSON.parse(raw.toString("utf8"));
  } catch {
    throw new HttpError(400, "invalid_json", "body is not valid JSON");
  }
  if (typeof parsed !== "object" || parsed === null || Array.isArray(parsed)) throw new HttpError(400, "invalid_json", "body must be a JSON object");
  return parsed as Record<string, unknown>;
}

function send(res: ServerResponse, status: number, payload: object | null): void {
  if (status === 204) {
    res.writeHead(204, { "cache-control": "no-store" });
    res.end();
    return;
  }
  res.writeHead(status, { "content-type": "application/json", "cache-control": "no-store" });
  res.end(JSON.stringify(payload));
}
