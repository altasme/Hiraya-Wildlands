// DES encounter regression (D-DES-095), server level: per-habitat encounter timing and contents through the real WorldService.
// Pass criteria come from the habitat data (base chance, pity, free steps) with generous bands: it detects breakage, it does not tune balance.
// Run: tools/des_check/des_check.sh --walk (needs TEST_DATABASE_URL). Not the Godot scene, not human play.
import { readFileSync } from "node:fs";
import { join } from "node:path";
import { afterAll, beforeAll, expect, it } from "vitest";
import { describeDb, useTestDb } from "../../server/tests/db_helper.ts";
import { DATA_DIR, World } from "./fixtures.ts";
const region = JSON.parse(readFileSync(join(DATA_DIR, "regions/region_ph_01.json"), "utf8"));
const grid = readFileSync(join(DATA_DIR, "..", "documentation/design/world/tilemap/region_ph_01_tilemap_v2.txt"), "utf8").split("\n").filter((l) => l.length === 96);
const inRect = (r: number[], x: number, y: number) => x >= r[0]! && x < r[0]! + r[2]! && y >= r[1]! && y < r[1]! + r[3]!;
const zoneAt = (x: number, y: number) => region.habitat_zones.find((z: { rects: number[][] }) => z.rects.some((r) => inRect(r, x, y)))?.habitat ?? null;
const free = (x: number, y: number) => y >= 0 && y < 70 && x >= 0 && x < 96 && !"#T~C".includes(grid[y]![x]!);
/** A horizontal run of 4 walkable tiles that are all inside the habitat (for pacing). */
function lane(hab: string): [number, number] {
  for (let y = 5; y < 69; y++) for (let x = 1; x < 90; x++) if ([0, 1, 2, 3].every((d) => free(x + d, y) && zoneAt(x + d, y) === hab && grid[y]![x + d] !== "B")) return [x, y];
  throw new Error("no lane for " + hab);
}
const N = 40, MAX = 300;
describeDb("DES encounter regression (habitats)", () => {
  const db = useTestDb(); let w: World;
  beforeAll(() => { w = new World(db().url, db().client); });
  afterAll(async () => { await w.close(); });
  for (const hab of ["hab_dense_forest", "hab_river_lake", "hab_cave"]) {
    it(`${hab}: encounters fire at a sane rate with the right Beasts and levels`, async () => {
      const data = JSON.parse(readFileSync(join(DATA_DIR, "habitats", `${hab}.json`), "utf8"));
      const [x0, y0] = lane(hab); const species = new Set(data.species.map((s: { beast: string }) => s.beast));
      const steps: number[] = [];
      for (let i = 0; i < N; i++) {
        w.reseed(1000 + i);
        const a = await w.tamer([x0, y0], [["beast_ph_01", 10]], hab === "hab_cave" ? ["flag_ph_warden_defeated"] : []);
        let x = x0, dir = 1, found = false;
        for (let s = 1; s <= MAX && !found; s++) {
          w.clock += 300; if (x + dir > x0 + 3 || x + dir < x0) dir = -dir;
          const r = await w.svc.step(a, x + dir, y0);
          if (r.type === "encounter") {
            found = true; steps.push(s);
            expect(species.has(r.wild.beast), `${hab}: ${r.wild.beast} is not in the habitat list`).toBe(true);
            const [lo, hi] = data.level_range as [number, number];
            const early = r.wild.level >= 2 && r.wild.level <= 3;   // the early band (first six wild encounters) may sit below the habitat minimum
            expect(r.wild.level >= lo && r.wild.level <= hi || early, `${hab}: level ${r.wild.level} outside ${lo}-${hi}`).toBe(true);
          } else if (r.type === "moved") x += dir; else throw new Error(JSON.stringify(r));
        }
        expect(found, `${hab}: no encounter in ${MAX} steps (tamer ${i})`).toBe(true);
      }
      const mean = steps.reduce((a, b) => a + b, 0) / steps.length;
      console.log(`ENCOUNTER ${hab}: ${N} fresh Tamers, steps to first encounter mean ${mean.toFixed(1)} min ${Math.min(...steps)} max ${Math.max(...steps)}`);
      expect(mean).toBeGreaterThan(3); expect(mean).toBeLessThan(25);
    });
  }
  it("no encounter fires on a town road lane (control)", async () => {
    w.reseed(5); const a = await w.tamer([45, 51]); let x = 45, n = 0;
    for (let i = 0; i < 200; i++) { w.clock += 300; const nx = x + (i % 2 ? -1 : 1); const r = await w.svc.step(a, nx, 51); if (r.type === "encounter") n++; else if (r.type === "moved") x = nx; }
    expect(n).toBe(0);
  });
});
