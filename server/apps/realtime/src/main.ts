import pg from "pg";
import { join } from "node:path";
import { AccountsService } from "../../../packages/accounts/src/index.ts";
import { BattleService } from "../../../packages/battle/src/index.ts";
import { CollectionService } from "../../../packages/collection/src/index.ts";
import { loadCombatData, loadSkuCatalog, loadWorldData } from "../../../packages/data/src/index.ts";
import { WorldService } from "../../../packages/world/src/index.ts";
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
const dataDir = process.env["DATA_DIR"] ?? join(import.meta.dirname, "..", "..", "..", "..", "data");
const combat = loadCombatData(dataDir);
let world: WorldService;   // the battle service ends battles inside the world's rules (defeat flags, rematch times), the world service starts battles
const collection = new CollectionService({ pool, combat, skus: loadSkuCatalog(dataDir) });
const battles = new BattleService({ pool, data: combat, onEnd: async (c, e) => { await world.onBattleEnd(c, e); await collection.onBattleEnd(c, e); } });
world = new WorldService({ pool, world: loadWorldData(dataDir), combat, battles, formationSetup: true });   // D-DES-035: confirm or cancel the formation before combat

const health = startHealthServer("realtime", Number(process.env["PORT"] ?? 3001), databaseUrl);
const gateway = attachGateway(health.server, { battles, world, authenticate: (t) => accounts.authenticate(t) });
// CR-20: wild battles idle for 10 minutes end as fled.
setInterval(() => void battles.expireIdle().catch((e) => console.error("realtime: expireIdle failed:", e)), 60_000).unref();
process.on("SIGTERM", () => void gateway.close());
process.on("SIGINT", () => void gateway.close());
