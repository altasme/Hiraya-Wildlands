import pg from "pg";
import { join } from "node:path";
import { AccountsService } from "../../../packages/accounts/src/index.ts";
import { BattleService } from "../../../packages/battle/src/index.ts";
import { loadCombatData } from "../../../packages/data/src/index.ts";
import { requireEnv, startHealthServer } from "../../health_server.ts";
import { attachGateway } from "./gateway.ts";

const databaseUrl = requireEnv("DATABASE_URL");
const secret = requireEnv("ACCESS_TOKEN_SECRET");
if (secret.length < 32) {
  console.error("ACCESS_TOKEN_SECRET must be at least 32 characters");
  process.exit(1);
}
const pool = new pg.Pool({ connectionString: databaseUrl, max: 10, connectionTimeoutMillis: 3000 });
pool.on("error", (err) => console.error(`realtime: idle database client error: ${err.message}`));

const accounts = new AccountsService(pool, { accessSecret: secret, nameRules: { blockedTerms: [] }, start: { regionId: "unused", x: 0, y: 0 } });
const battles = new BattleService({ pool, data: loadCombatData(process.env["DATA_DIR"] ?? join(import.meta.dirname, "..", "..", "..", "..", "data")) });

const health = startHealthServer("realtime", Number(process.env["PORT"] ?? 3001), databaseUrl);
const gateway = attachGateway(health.server, { battles, authenticate: (t) => accounts.authenticate(t) });
// CR-20: wild battles idle for 10 minutes end as fled.
setInterval(() => void battles.expireIdle().catch((e) => console.error("realtime: expireIdle failed:", e)), 60_000).unref();
process.on("SIGTERM", () => void gateway.close());
process.on("SIGINT", () => void gateway.close());
