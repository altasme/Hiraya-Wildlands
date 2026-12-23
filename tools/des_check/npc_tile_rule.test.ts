// DES ruling R-NPC (D-DES-100), server level: gameplay NPC tiles block movement (no overlap, no pass-through); interaction needs Chebyshev distance <= 1
// (diagonals count), never from 2 tiles away. Checked on all four gameplay NPCs of layout v2 through the real WorldService. Not the Godot scene.
import { readFileSync } from "node:fs";
import { join } from "node:path";
import { afterAll, beforeAll, expect, it } from "vitest";
import { describeDb, useTestDb } from "../../server/tests/db_helper.ts";
import { DATA_DIR, World } from "./fixtures.ts";
const grid = readFileSync(join(DATA_DIR, "..", "documentation/design/world/tilemap/region_ph_01_tilemap_v2.txt"), "utf8").split("\n").filter((l) => l.length === 96);
const free = (x: number, y: number) => x >= 0 && y >= 0 && x < 96 && y < 70 && !"#T~C".includes(grid[y]![x]!);
const NPCS: Record<string, [number, number]> = { npc_ph_01: [28, 51], npc_ph_02: [68, 55], npc_ph_03: [52, 30], npc_ph_04: [47, 26] };
const ring = (x: number, y: number) => { const o: [number, number][] = []; for (let dy = -1; dy <= 1; dy++) for (let dx = -1; dx <= 1; dx++) if (dx || dy) o.push([x + dx, y + dy]); return o; };
describeDb("DES R-NPC: NPC tiles and interaction adjacency", () => {
  const db = useTestDb(); let w: World;
  beforeAll(() => { w = new World(db().url, db().client); });
  afterAll(async () => { await w.close(); });
  for (const [id, [x, y]] of Object.entries(NPCS)) {
    it(`${id} at (${x},${y}): cannot be stepped onto from any orthogonal neighbour`, async () => {
      let tried = 0;
      for (const [nx, ny] of [[x, y - 1], [x, y + 1], [x - 1, y], [x + 1, y]] as [number, number][]) {
        if (!free(nx, ny)) continue; tried++;
        expect(await w.probe([nx, ny], [x, y]), `${id} from ${nx},${ny}`).toMatchObject({ type: "rejected", reason: "occupied" });
      }
      expect(tried).toBeGreaterThan(0);
    });
    it(`${id}: interaction works from every walkable tile within 1 (diagonals included) and is refused from 2 tiles away`, async () => {
      let worked = 0;
      for (const [nx, ny] of ring(x, y)) {
        if (!free(nx, ny)) continue;
        const a = await w.tamer([nx, ny], [["beast_ph_01", 10]], ["flag_ph_warden_defeated"]); w.clock += 5000;
        const r = await w.svc.interactNpc(a, id); expect(r.type, `${id} from ${nx},${ny}`).toBe("challenge"); worked++;
      }
      expect(worked).toBeGreaterThan(0);
      for (const [fx, fy] of [[x, y + 2], [x + 2, y], [x - 2, y], [x, y - 2], [x + 2, y + 2]] as [number, number][]) {
        if (!free(fx, fy)) continue;
        const a = await w.tamer([fx, fy], [["beast_ph_01", 10]], ["flag_ph_warden_defeated"]); w.clock += 5000;
        await expect(w.svc.interactNpc(a, id), `${id} from ${fx},${fy}`).rejects.toMatchObject({ code: "too_far" });
      }
    });
  }
});
