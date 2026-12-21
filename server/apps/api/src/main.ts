import { createServer } from "node:http";
import { readFileSync } from "node:fs";
import pg from "pg";
import { AccountsService } from "../../../packages/accounts/src/index.ts";
import { join } from "node:path";
import { loadSkuCatalog } from "../../../packages/data/src/index.ts";
import { NO_BEAST_DATA, PaymentsService, SandboxProvider } from "../../../packages/payments/src/index.ts";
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

const accounts = new AccountsService(pool, {
  accessSecret: secret,
  nameRules: { blockedTerms },
  // PLACEHOLDERS: the VS-1 start region and position are not defined yet (D-ENG-019).
  start: { regionId: process.env["START_REGION_ID"] ?? "region_ph_01", x: 0, y: 0 },
});

// Payments: only the sandbox provider exists (ENG-007, M0). The real provider arrives with Q-P1 (M4).
// Selling still needs the payments_enabled feature flag, which only the database owner can switch on.
const providerName = process.env["PAYMENT_PROVIDER"] ?? "sandbox";
let payments: PaymentsService | undefined;
let sandbox: SandboxProvider | undefined;
if (providerName === "sandbox") {
  sandbox = new SandboxProvider(need("SANDBOX_WEBHOOK_SECRET"));
  payments = new PaymentsService({
    pool, providers: { sandbox }, activeProvider: "sandbox",
    skus: loadSkuCatalog(process.env["DATA_DIR"] ?? join(import.meta.dirname, "..", "..", "..", "..", "data")),
    game: NO_BEAST_DATA,   // replaced by the real species catalog when data/beasts exists (ENG-013)
  });
} else {
  console.error(`api: unknown PAYMENT_PROVIDER "${providerName}"`);
  process.exit(1);
}
const server = createServer(createApp({
  pool, accounts, payments, trustProxy: process.env["TRUST_PROXY"] === "1",
  ...(process.env["SANDBOX_PAYMENTS"] === "1" && sandbox ? { sandbox } : {}),   // dev-only "pay" button
}));
const port = Number(process.env["PORT"] ?? 3000);
server.listen(port, "0.0.0.0", () => console.log(`api: listening on :${port} (blocked names: ${blockedTerms.length})`));
const stop = () => server.close(() => void pool.end().then(() => process.exit(0)));
process.on("SIGTERM", stop);
process.on("SIGINT", stop);
