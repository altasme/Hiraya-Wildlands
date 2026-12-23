// D1 negative-case seeding (review aid, run by tools/d1_godot_journey.sh): registers an account through the real API, then inserts a Tamer standing at the Warden's
// approach and tamed Beasts at the requested levels directly in the throwaway database (stats and cards from the game's own rules, like the server tests do).
// Usage: node tools/d1_seed_negative.ts <apiBase> <databaseUrl> <email> <password> <level,level,...>
import { join } from "node:path";
import pg from "pg";
import { loadCombatData } from "../server/packages/data/src/index.ts";
import { statsAt, unlockedCards } from "../server/packages/core/src/index.ts";

const [base, dbUrl, email, password, levelsArg] = process.argv.slice(2) as [string, string, string, string, string];
const levels = levelsArg.split(",").map(Number);
const COMBAT = loadCombatData(join(import.meta.dirname, "..", "data"));
const res = await fetch(`${base}/auth/register`, { method: "POST", headers: { "content-type": "application/json" }, body: JSON.stringify({ email, password }) });
if (res.status !== 201) throw new Error(`register failed ${res.status}`);
const account = (await res.json() as { accountId: string }).accountId;
const c = new pg.Client({ connectionString: dbUrl });
await c.connect();
await c.query("INSERT INTO tamers (account_id, name, region_id, pos_x, pos_y) VALUES ($1, $2, 'region_ph_01', 48, 27)", [account, `Neg${Math.floor(Math.random() * 1e5)}`]);
const species = ["beast_ph_01", "beast_ph_02", "beast_ph_03"];
for (let i = 0; i < levels.length; i++) {
  const s = COMBAT.species[species[i]!]!;
  await c.query("INSERT INTO beasts (account_id, species_id, state, level, hp, ap_max, obtained_via, equipped_cards) VALUES ($1, $2, 'tamed', $3, $4, $5, $6, $7)",
    [account, species[i], levels[i], statsAt(s, levels[i]!).hp, s.max_ap, i === 0 ? "starter" : "capture_demo", unlockedCards(s, levels[i]!).slice(0, 4)]);
}
await c.end();
console.log(account);
