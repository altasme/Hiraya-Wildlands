// Essence Capsules are consumed one per attempt, whether it works or not (data/items/item_essence_capsule.json). Found by the D1 run: thrown capsules were never
// deducted from the inventory, so the starter kit's 3 capsules were infinite. A fled or won battle that threw none must not change the count.
import { join } from "node:path";
import pg from "pg";
import { afterAll, beforeAll, expect, it } from "vitest";
import { BattleService } from "../packages/battle/src/index.ts";
import { CollectionService } from "../packages/collection/src/index.ts";
import { loadCombatData, loadSkuCatalog } from "../packages/data/src/index.ts";
import { describeDb, newAccount, useTestDb } from "./db_helper.ts";

const DATA_DIR = join(import.meta.dirname, "..", "..", "data");
const COMBAT = loadCombatData(DATA_DIR);

describeDb("capsule consumption", () => {
  const db = useTestDb();
  let pool: pg.Pool, battles: BattleService;
  beforeAll(() => {
    pool = new pg.Pool({ connectionString: db().url, max: 4 });
    pool.on("error", () => undefined);
    pool.on("connect", (c) => void c.query("SET ROLE hiraya_app"));
    const collection = new CollectionService({ pool, combat: COMBAT, skus: loadSkuCatalog(DATA_DIR) });
    battles = new BattleService({ pool, data: COMBAT, onEnd: (c, e) => collection.onBattleEnd(c, e) });
  });
  afterAll(async () => { await pool.end(); });
  const qty = async (a: string) => Number((await db().client.query("SELECT qty FROM inventory WHERE account_id = $1 AND item_id = 'item_essence_capsule'", [a])).rows[0]?.qty ?? 0);

  async function setup(capsules: number) {
    const a = await newAccount(db().client);
    const id = (await db().client.query("INSERT INTO beasts (account_id, species_id, state, level, hp, ap_max, obtained_via) VALUES ($1, 'beast_ph_01', 'tamed', 5, 60, 6, 'starter') RETURNING id", [a])).rows[0].id as string;
    await db().client.query("INSERT INTO inventory (account_id, item_id, qty) VALUES ($1, 'item_essence_capsule', $2)", [a, capsules]);
    return { a, id };
  }
  const wild = (id: string, capsules: number, seed: number) => ({ kind: "wild" as const, seed, capsules, player: [{ uid: id, speciesId: "beast_ph_01", level: 5, cards: [] as string[] }], playerFormation: { front: id }, enemy: [{ uid: "wild_1", speciesId: "beast_ph_02", level: 2, hp: 1, cards: [] as string[] }], enemyFormation: { front: "wild_1" } });

  it("every throw is deducted, a capture ends the battle, the rest stay in the inventory", async () => {
    const { a, id } = await setup(5);
    let v = (await battles.start(a, wild(id, 5, 3))).view, thrown = 0;
    for (let i = 0; i < 40 && !v.result; i++) { v = (await battles.command(a, v.id, { type: "capsule", uid: v.state.current!, seq: v.seq, target: "wild_1" })).view; thrown++; }
    expect(v.result).not.toBeNull();
    expect(thrown).toBeGreaterThan(0);
    expect(await qty(a)).toBe(5 - thrown);
  });

  it("a battle that throws none (fled) leaves the count alone", async () => {
    const { a, id } = await setup(3);
    let v = (await battles.start(a, wild(id, 3, 7))).view;
    for (let i = 0; i < 40 && !v.result; i++) v = (await battles.command(a, v.id, { type: "flee", uid: v.state.current!, seq: v.seq })).view;
    expect(v.result?.outcome).toBe("fled");
    expect(await qty(a)).toBe(3);
  });
});
