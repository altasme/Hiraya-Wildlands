import { readFileSync } from "node:fs";
import { join } from "node:path";
import { describe, expect, it } from "vitest";
import { blockedTiles, deriveCover, distances, parseWorldPackage, WorldPackageError } from "../../../server/packages/core/src/world/index.ts";
import { loadHubInputs, validateWorld } from "../validate.ts";
import type { WorldInputs } from "../validate.ts";

const ROOT = join(import.meta.dirname, "..", "..", "..");
const fresh = (): WorldInputs => structuredClone(loadHubInputs(ROOT));
const rules = (inp: WorldInputs): string[] => [...new Set(validateWorld(inp).errors.map((e) => e.rule))].sort();
const pk = (inp: WorldInputs): Record<string, any> => inp.pkg as Record<string, any>;
const setLetter = (inp: WorldInputs, x: number, y: number, c: string): void => { const t = pk(inp).tiles as string[]; t[y] = t[y]!.slice(0, x) + c + t[y]!.slice(x + 1); };

describe("the approved hub (positive)", () => {
  it("loads and validates with no errors", () => {
    const r = validateWorld(fresh());
    expect(r.errors).toEqual([]);
    expect(r.passed.length).toBeGreaterThanOrEqual(19);
  });
  it("the derived collision cover is the approved 99-rectangle cover, rectangle for rectangle and in order", () => {
    const inp = fresh();
    const cover = deriveCover(parseWorldPackage(inp.pkg));
    expect(cover).toHaveLength(99);
    expect(cover).toEqual(inp.region.blocked);
    const des = JSON.parse(readFileSync(join(ROOT, "documentation/design/world/tilemap/collision_cover_draft_v1.json"), "utf8")) as { blocked_cover: number[][] };
    expect(cover).toEqual(des.blocked_cover);                                // DES's own file, an independent source
    expect(blockedTiles(parseWorldPackage(inp.pkg)).size).toBe(3422);
  });
  it("preserves the NPC, POI, spawn, entrance and interaction positions exactly", () => {
    const p = parseWorldPackage(fresh().pkg);
    expect(p.spawn).toEqual([48, 51]);
    expect(Object.fromEntries(p.npcs.map((n) => [n.id, n.tile]))).toEqual({ npc_ph_01: [28, 51], npc_ph_02: [70, 45], npc_ph_03: [52, 30], npc_ph_04: [47, 26] });
    expect(Object.fromEntries(p.pois.map((n) => [n.id, n.tile]))).toEqual({ poi_ph_01: [86, 40], poi_ph_02: [48, 3] });
    expect(p.buildings).toEqual([{ id: "tamer_center", footprint: [44, 47, 4, 3], door_tile: [46, 50], interaction_tile: [46, 50] }]);
    expect(p.gates).toEqual([{ id: "gate_ph_cave", rect: [45, 24, 6, 1], requires_flag: "flag_ph_warden_defeated" }]);
  });
  it("reproduces DES's measured mandatory-path lengths (3, 27, 20, 23, 31)", () => {
    const p = parseWorldPackage(fresh().pkg);
    const d = distances(p, p.spawn, true);
    expect(p.navigation.map((n) => d.get(`${n.to[0]},${n.to[1]}`))).toEqual([3, 27, 20, 23, 31]);
  });
});

describe("deliberately broken fixtures fail for the right reason", () => {
  it("a wall tile made walkable: cover mismatch (rectangles and tiles)", () => { const i = fresh(); setLetter(i, 9, 30, "f"); expect(rules(i)).toEqual(["cover_mismatch", "cover_tiles_mismatch"]); });
  it("a tree made into an extra blocked tile: cover mismatch", () => { const i = fresh(); setLetter(i, 48, 40, "T"); expect(rules(i)).toEqual(expect.arrayContaining(["cover_mismatch", "cover_tiles_mismatch"])); });
  it("a changed server cover (data side): cover mismatch", () => { const i = fresh(); i.region.blocked.pop(); expect(rules(i)).toEqual(expect.arrayContaining(["cover_mismatch", "cover_tiles_mismatch"])); });
  it("a moved NPC in the package: npc mismatch", () => { const i = fresh(); pk(i).npcs[0].tile = [29, 51]; expect(rules(i)).toContain("npc_mismatch"); });
  it("a moved POI in the data: poi mismatch", () => { const i = fresh(); i.pois[0]!.pos = [85, 40]; expect(rules(i)).toContain("poi_mismatch"); });
  it("a missing NPC: npc mismatch", () => { const i = fresh(); pk(i).npcs.pop(); expect(rules(i)).toContain("npc_mismatch"); });
  it("an NPC standing in water: anchor blocked", () => { const i = fresh(); setLetter(i, 70, 45, "~"); expect(rules(i)).toContain("anchor_blocked"); });
  it("a door tile inside a footprint: footprint", () => { const i = fresh(); pk(i).buildings[0].door_tile = [45, 48]; expect(rules(i)).toEqual(expect.arrayContaining(["footprint", "anchor_blocked"])); });
  it("a footprint over walkable ground: footprint", () => { const i = fresh(); pk(i).buildings[0].footprint = [44, 47, 4, 4]; expect(rules(i)).toContain("footprint"); });
  it("an interaction tile away from the building: footprint", () => { const i = fresh(); pk(i).buildings[0].interaction_tile = [46, 53]; expect(rules(i)).toContain("footprint"); });
  it("a footprint leaving the map: footprint", () => { const i = fresh(); pk(i).buildings[0].footprint = [94, 62, 4, 3]; expect(rules(i)).toContain("footprint"); });
  it("two buildings overlapping: footprint", () => { const i = fresh(); pk(i).buildings.push({ id: "shed", footprint: [45, 48, 2, 2], door_tile: [45, 50], interaction_tile: [45, 50] }); expect(rules(i)).toContain("footprint"); });
  it("a sealed Glimmer Hollow route (cave floor walled in): unreachable", () => { const i = fresh(); for (let x = 45; x < 51; x++) setLetter(i, x, 24, "#"); expect(rules(i)).toEqual(expect.arrayContaining(["unreachable"])); });
  it("a wall opened beside the Cave Gate: the Hollow is reachable while the gate is closed", () => { const i = fresh(); for (const x of [44, 51]) for (let y = 21; y <= 24; y++) setLetter(i, x, y, "c"); expect(rules(i)).toContain("gate_leak"); });
  it("a gate whose flag differs from the region: gate mismatch", () => { const i = fresh(); pk(i).gates[0].requires_flag = "flag_other"; expect(rules(i)).toContain("gate_mismatch"); });
  it("a mandatory path longer than DES's limit: nav limit", () => { const i = fresh(); pk(i).navigation[0].max_steps = 2; expect(rules(i)).toContain("nav_limit"); });
  it("a stale recorded step count: nav baseline", () => { const i = fresh(); pk(i).navigation[2].steps_today = 19; expect(rules(i)).toEqual(["nav_baseline"]); });
  it("a walkable pocket sealed from the rest: disconnected", () => { const i = fresh(); for (const [x, y] of [[20, 45], [21, 45], [22, 45], [20, 47], [21, 47], [22, 47], [20, 46], [22, 46]] as const) setLetter(i, x, y, "T"); expect(rules(i)).toEqual(expect.arrayContaining(["disconnected"])); });
  it("a different art layer size: art size", () => { const i = fresh(); i.art!.size_tiles = [97, 64]; expect(rules(i)).toContain("art_size"); });
  it("an art layer tile size mismatch: art size", () => { const i = fresh(); i.art!.tile_px = 32; expect(rules(i)).toContain("art_size"); });
  it("an art character drawn off its NPC tile: art character", () => { const i = fresh(); i.art!.characters[0]!.tile = [30, 51]; expect(rules(i)).toContain("art_character"); });
  it("a blocking signpost on walkable ground: signpost blocking", () => { const i = fresh(); pk(i).signposts[0].blocking = true; expect(rules(i)).toContain("signpost_blocking"); });
  it("an unknown tile letter: structure", () => { const i = fresh(); setLetter(i, 5, 5, "Z"); expect(rules(i)).toEqual(["structure"]); });
  it("a ragged row: structure", () => { const i = fresh(); pk(i).tiles[3] += "#"; expect(rules(i)).toEqual(["structure"]); });
  it("an unexpected field: schema", () => { const i = fresh(); pk(i).extra = 1; expect(rules(i)).toEqual(["schema"]); });
  it("a region mismatch: region", () => { const i = fresh(); i.region.spawn = [49, 51]; expect(rules(i)).toContain("region"); });
  it("the loader refuses a malformed package with the problems listed", () => { expect(() => parseWorldPackage({ schema_version: 2 })).toThrow(WorldPackageError); });
});
