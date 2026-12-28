import { createServer } from "node:http";
import { readFileSync } from "node:fs";
import pg from "pg";
import { AccountsService, resolveGuestRegistration } from "../../../packages/accounts/src/index.ts";
import { join } from "node:path";
import { CollectionService, FormationService, HarvestService, RecoveryService, resolveDemoTaming, resolveTestTools } from "../../../packages/collection/src/index.ts";
import { createGameCatalog, loadCombatData, loadHarvestTable, loadRecoveryData, loadSkuCatalog, loadStarterKit, loadWorldData } from "../../../packages/data/src/index.ts";
import { PaymentsService, SandboxProvider } from "../../../packages/payments/src/index.ts";
import { createApp } from "./app.ts";

function need(name: string): string {
  const v = process.env[name];
  if (!v) {
    console.error(`${name} is not set`);
    process.exit(1);
  }
  return v;
}

const secret = need("ACCESS_TOKEN_SECRET");
if (secret.length < 32) {
  console.error("ACCESS_TOKEN_SECRET must be at least 32 characters");
  process.exit(1);
}
// Optional profanity/blocked-name list: one term per line (DES content, R-ENG-005). Empty until DES provides it.
const blockedFile = process.env["BLOCKED_NAMES_FILE"];
const blockedTerms = blockedFile ? readFileSync(blockedFile, "utf8").split(/\r?\n/).map((s) => s.trim()).filter(Boolean) : [];

const pool = new pg.Pool({ connectionString: need("DATABASE_URL"), max: 10, connectionTimeoutMillis: 3000 });
pool.on("error", (err) => console.error(`api: idle database client error: ${err.message}`));

const dataDir = process.env["DATA_DIR"] ?? join(import.meta.dirname, "..", "..", "..", "..", "data");
const startRegion = loadWorldData(dataDir).regions[process.env["START_REGION_ID"] ?? "region_ph_01"];
if (!startRegion) { console.error("api: START_REGION_ID names no region in data/regions"); process.exit(1); }
const accounts = new AccountsService(pool, {
  accessSecret: secret,
  nameRules: { blockedTerms },
  // New Tamers appear at the region's spawn tile (ENG-013; the region layout is an ENG placeholder, D-ENG-027).
  start: { regionId: startRegion.id, x: startRegion.spawn[0], y: startRegion.spawn[1] },
});

// Payments: only the sandbox provider exists (ENG-007, M0). The real provider arrives with Q-P1 (M4).
// Selling still needs the payments_enabled feature flag, which only the database owner can switch on.
const providerName = process.env["PAYMENT_PROVIDER"] ?? "sandbox";
const combat = loadCombatData(dataDir);
const skus = loadSkuCatalog(dataDir);
// The demo switch is resolved here, before anything uses it: it is fail-closed in production (resolveDemoTaming throws), and the demo-only five-capsule kit follows it.
let demoTaming = false;
try { demoTaming = resolveDemoTaming(process.env).enabled; } catch (e) { console.error(`api: ${(e as Error).message}`); process.exit(1); }
// Test-only tools switch (D-DES-097 set-level tool): off unless TEST_TOOLS=1 with HIRAYA_ENV=local|demo|test; refuses to start in any other environment (never in production).
let testTools = false;
try { testTools = resolveTestTools(process.env).enabled; } catch (e) { console.error(`api: ${(e as Error).message}`); process.exit(1); }
if (testTools) console.warn("api: TEST TOOLS ARE ON (test environment only; set-level marks Beasts test_leveled for good)");
// Guest registration switch (S-2): off unless GUEST_REGISTRATION=1 with HIRAYA_ENV=local|demo|test; refuses to start in production.
let guestRegistration = false;
try { guestRegistration = resolveGuestRegistration(process.env).enabled; } catch (e) { console.error(`api: ${(e as Error).message}`); process.exit(1); }
if (guestRegistration) console.warn("api: GUEST REGISTRATION IS ON (test environment only; never in production)");
const starterKit = loadStarterKit(dataDir, demoTaming ? "demo" : undefined);   // data/economy/starter_kit.json (D-DES-044: 3 capsules) or, demo build only, starter_kit_demo.json (5)
if (!starterKit) console.warn("api: no starter kit file: a fulfilled starter purchase will not grant the starter kit");
let payments: PaymentsService | undefined;
let sandbox: SandboxProvider | undefined;
if (providerName === "sandbox") {
  sandbox = new SandboxProvider(need("SANDBOX_WEBHOOK_SECRET"));
  payments = new PaymentsService({
    pool, providers: { sandbox }, activeProvider: "sandbox",
    skus, starterKit,
    game: createGameCatalog(combat),   // real species data: starter picks and taming prices (ENG-015)
  });
} else {
  console.error(`api: unknown PAYMENT_PROVIDER "${providerName}"`);
  process.exit(1);
}
// Demo-only taming switch (D-DES-080): off unless DEMO_TAMING=1 with HIRAYA_ENV=local|demo|test; refuses to start in any other environment (never in production).
if (demoTaming) console.warn("api: DEMO TAMING IS ON (demo environment only; no purchase, ledger entry or reward)");
const server = createServer(createApp({
  pool, accounts, payments, collection: new CollectionService({ pool, combat, skus, starterKit, demoTaming, testTools }),
  formation: new FormationService({ pool }),
  recovery: new RecoveryService({ pool, combat, data: loadRecoveryData(dataDir) }),
  harvest: new HarvestService({ pool, combat, table: loadHarvestTable(dataDir) }), trustProxy: process.env["TRUST_PROXY"] === "1", guestRegistration,
  ...(process.env["SANDBOX_PAYMENTS"] === "1" && sandbox ? { sandbox } : {}),   // dev-only "pay" button
}));
const port = Number(process.env["PORT"] ?? 3000);
server.listen(port, process.env["BIND_HOST"] ?? "0.0.0.0", () => console.log(`api: listening on :${port} (blocked names: ${blockedTerms.length})`));
const stop = () => server.close(() => void pool.end().then(() => process.exit(0)));
process.on("SIGTERM", stop);
process.on("SIGINT", stop);
