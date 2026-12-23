// DES gameplay fixtures (D-DES-093): reusable, DB-backed scenario helpers for the real WorldService. Read-only on repo data.
// Not part of ENG's journey driver; uses only ENG's public service interfaces (WorldService.step, newAccount helper).
// Contract needed from ENG if these change: WorldService.step(accountId, x, y) result types; tamers/beasts insert columns used below.
import { readFileSync } from "node:fs";
import { join } from "node:path";
import pg from "pg";
import { BattleService } from "../../server/packages/battle/src/index.ts";
import { loadCombatData, loadWorldData } from "../../server/packages/data/src/index.ts";
import { WorldService } from "../../server/packages/world/src/index.ts";
import { newAccount } from "../../server/tests/db_helper.ts";
export const ROOT = join(import.meta.dirname, "..", "..");
export const DATA_DIR = join(ROOT, "data");
export type Route = { target: number[]; steps: number; zone: string | null; moves: string; encounter_free?: { target: number[]; steps: number; moves: string } | null };
export const ROUTES = JSON.parse(readFileSync(join(ROOT, "documentation/design/world/tilemap/region_ph_01_v2_routes.json"), "utf8")).routes as Record<string, Route>;
export const SPAWN: [number, number] = [48, 51];
const DIR: Record<string, [number, number]> = { U: [0, -1], D: [0, 1], L: [-1, 0], R: [1, 0] };
export class World {
  clock = Date.parse("2026-12-23T00:00:00Z");
  svc: WorldService; pool: pg.Pool; n = 0; client: pg.Client; seedNo: number;
  constructor(url: string, client: pg.Client, seed = 7) {
    this.client = client; this.seedNo = seed;
    this.pool = new pg.Pool({ connectionString: url, max: 4 }); this.pool.on("error", () => undefined); this.pool.on("connect", (c) => void c.query("SET ROLE hiraya_app"));
    const combat = loadCombatData(DATA_DIR), world = loadWorldData(DATA_DIR);
    const battles = new BattleService({ pool: this.pool, data: combat, now: () => new Date(this.clock), onEnd: (c, e) => this.svc.onBattleEnd(c, e) });
    this.svc = new WorldService({ pool: this.pool, world, combat, battles, now: () => new Date(this.clock), newSeed: () => this.seedNo });
  }
  /** Next encounter seed: call before creating a Tamer to vary the encounter stream (default is one fixed seed per World). */
  reseed(n: number) {
    this.seedNo = n;
  }
  async close() { await this.pool.end(); }
  /** A fresh Tamer at (x,y) with the given Beasts [species, level] already tamed (default: one L10 beast_ph_01 so encounters can start). */
  async tamer(at: [number, number] = SPAWN, team: [string, number][] = [["beast_ph_01", 10]], flags: string[] = []) {
    const a = await newAccount(this.client);
    await this.client.query("INSERT INTO tamers (account_id, name, region_id, pos_x, pos_y) VALUES ($1, $2, 'region_ph_01', $3, $4)", [a, `Fx${++this.n}`, at[0], at[1]]);
    for (const [sp, lv] of team) await this.client.query("INSERT INTO beasts (account_id, species_id, state, level, hp, ap_max, obtained_via) VALUES ($1, $2, 'tamed', $3, 60, 6, 'starter')", [a, sp, lv]);
    for (const f of flags) await this.client.query("INSERT INTO world_flags (account_id, key) VALUES ($1, $2) ON CONFLICT DO NOTHING", [a, f]);
    return a;
  }
  /** Walks a move string (U D L R); stops at the first result that is not `moved`. Returns the final position and the first non-move. */
  async walk(a: string, moves: string, from: [number, number] = SPAWN) {
    let [x, y] = from; let steps = 0;
    for (const m of moves) {
      this.clock += 300; const [dx, dy] = DIR[m]!; const r = await this.svc.step(a, x + dx, y + dy);
      if (r.type !== "moved") return { x, y, steps, stop: r };
      x += dx; y += dy; steps++;
    }
    return { x, y, steps, stop: null };
  }
  /** One step to an arbitrary tile from a given tile (places the Tamer first). Used for collision probes. */
  async probe(from: [number, number], to: [number, number], flags: string[] = []) { const a = await this.tamer(from, [["beast_ph_01", 10]], flags); this.clock += 1000; return this.svc.step(a, to[0], to[1]); }
}
