// DES world acceptance checks (D-DES-093), server level: layout v2 routes, collision, gate, habitats, Tamer Center, NPC occupancy,
// walked through the real WorldService with a database. Run: tools/des_check/des_check.sh --walk   (needs TEST_DATABASE_URL)
// Proof level: automated, server. It is NOT the Godot scene, not human play.
import { readFileSync } from "node:fs";
import { join } from "node:path";
import { afterAll, beforeAll, expect, it } from "vitest";
import { describeDb, useTestDb } from "../../server/tests/db_helper.ts";
import { DATA_DIR, ROUTES, SPAWN, World } from "./fixtures.ts";
const region = JSON.parse(readFileSync(join(DATA_DIR, "regions/region_ph_01.json"), "utf8"));
const grid = readFileSync(join(DATA_DIR, "..", "documentation/design/world/tilemap/region_ph_01_tilemap_v2.txt"), "utf8").split("\n").filter((l) => l.length === 96);
const FLAG = "flag_ph_warden_defeated";
describeDb("DES world acceptance (layout v2)", () => {
  const db = useTestDb(); let w: World;
  beforeAll(() => { w = new World(db().url, db().client); });
  afterAll(async () => { await w.close(); });
  it("the tile map and region data agree on size and spawn", () => {
    expect(grid.length).toBe(region.size[1]); expect(grid[0]!.length).toBe(region.size[0]); expect(region.spawn).toEqual(SPAWN);
  });
  for (const [name, r0] of Object.entries(ROUTES)) {
    const r = r0.encounter_free ?? r0; 
    it(`route ${name}: ${r.steps} steps`, async () => {
      const a = await w.tamer(SPAWN, [["beast_ph_01", 10]]);
      const res = await w.walk(a, r.moves);
      if (/^(first_tile|inside)_/.test(name) || name === "eel_pool_poi_ph_01") {
        // routes into habitats may meet a wild encounter (random, seeded): arriving or an encounter stop on a habitat tile are both correct
        if (res.stop) expect(res.stop.type).toBe("encounter"); else expect([res.x, res.y]).toEqual(r.target);
      } else if (name.startsWith("scout")) {
        if (res.stop) expect(res.stop.type).toBe("challenge"); else expect([res.x, res.y]).toEqual(r.target);   // the Scout's sight cone fires before the approach tile
      } else { expect(res.stop, JSON.stringify(res.stop)).toBeNull(); expect([res.x, res.y]).toEqual(r.target); }
    });
  }
  it("the Tamer Center footprint refuses entry from the west, north and south and the entrance is enterable from the south", async () => {
    expect(await w.probe([45, 51], [45, 50])).toEqual({ type: "moved", x: 45, y: 50 });
    expect(await w.probe([45, 50], [45, 49])).toMatchObject({ type: "rejected", reason: "blocked" });
    expect(await w.probe([38, 46], [39, 46])).toMatchObject({ type: "rejected", reason: "blocked" });
    expect(await w.probe([45, 41], [45, 42])).toMatchObject({ type: "rejected", reason: "blocked" });
  });
  it("row 41 behind the Tamer Center stays walkable (D-DES-081)", async () => {
    expect(await w.probe([45, 40], [45, 41])).toEqual({ type: "moved", x: 45, y: 41 });
  });
  it("the Cave Gate refuses with `gated` until the Warden flag is set, then opens", async () => {
    const closed = await w.probe([47, 25], [47, 24]); expect(closed).toMatchObject({ type: "rejected", reason: "gated" });
    expect(await w.probe([47, 25], [47, 24], [FLAG])).toEqual({ type: "moved", x: 47, y: 24 });
  });
  it("NPC tiles are occupied (cannot be walked onto)", async () => {
    expect(await w.probe([52, 31], [52, 30])).toMatchObject({ type: "rejected", reason: "occupied" });
    expect(await w.probe([47, 27], [47, 26])).toMatchObject({ type: "rejected", reason: "occupied" });
    expect(await w.probe([68, 56], [68, 55])).toMatchObject({ type: "rejected", reason: "occupied" });
  });
  it("water and the map edge are refused", async () => {
    expect(await w.probe([0, 35], [-1, 35])).toMatchObject({ type: "rejected", reason: "out_of_bounds" });
    const t = (() => { for (let y = 1; y < 69; y++) for (let x = 1; x < 95; x++) if (grid[y]![x] === "~" && grid[y]![x - 1] !== "~" && grid[y]![x - 1] !== "T" && grid[y]![x - 1] !== "#") return [x, y] as const; return null; })();
    expect(t).not.toBeNull(); expect(await w.probe([t![0] - 1, t![1]], [t![0], t![1]])).toMatchObject({ type: "rejected", reason: "blocked" });
  });
  it("no habitat encounter fires in town, on the bridge or at the Tamer Center (400 steps of pacing on road tiles)", async () => {
    const a = await w.tamer([45, 51]); let enc = 0; let x = 45;
    for (let i = 0; i < 400; i++) { w.clock += 300; const nx = x + (i % 2 === 0 ? 1 : -1); const r = await w.svc.step(a, nx, 51); if (r.type === "encounter") enc++; else if (r.type === "moved") x = nx; }
    expect(enc).toBe(0);
  });
});
