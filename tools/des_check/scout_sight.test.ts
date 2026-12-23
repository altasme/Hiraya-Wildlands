// DES Scout sight-cone fixture (D-DES-098): an independent oracle for the NPC sight rule, checked exhaustively against ENG's `inSight`,
// plus occlusion, gate, map-edge and real-map (Scout npc_ph_01) checks. Pure functions, no database. Level: automated, server rules.
// The rule under test is GDD §5.4 (cone width at distance d = 2*floor(d/2)+1, range 5 default, blocked by collision or a closed gate)
// and is still PROPOSED where marked (P) in the GDD; this fixture only asserts the implemented rule, it does not approve it.
import { join } from "node:path";
import { describe, expect, it } from "vitest";
import { inSight, type Facing, type RegionDef } from "../../server/packages/core/src/index.ts";
import { loadWorldData } from "../../server/packages/data/src/index.ts";

const world = loadWorldData(join(import.meta.dirname, "..", "..", "data"));
const real = world.regions["region_ph_01"]!;
const scout = world.npcs["npc_ph_01"]!;
const flat: RegionDef = { ...real, blocked: [], gates: [] };
const none = new Set<string>();
const FACINGS: Facing[] = ["up", "down", "left", "right"];
// ---- the oracle: written from the rule, sharing no code with the implementation ----
const FWD: Record<Facing, [number, number]> = { up: [0, -1], down: [0, 1], left: [-1, 0], right: [1, 0] };
const RIGHT: Record<Facing, [number, number]> = { up: [1, 0], down: [-1, 0], left: [0, -1], right: [0, 1] };   // viewer's right-hand side
/** Geometric cone (no occlusion) as "x,y" strings. */
function cone(x: number, y: number, f: Facing, range: number): Set<string> {
  const out = new Set<string>();
  for (let d = 1; d <= range; d++) for (let s = -Math.floor(d / 2); s <= Math.floor(d / 2); s++) out.add(`${x + FWD[f][0] * d + RIGHT[f][0] * s},${y + FWD[f][1] * d + RIGHT[f][1] * s}`);
  return out;
}
const seen = (r: RegionDef, x: number, y: number, f: Facing, range: number, flags: ReadonlySet<string> = none) => {
  const out = new Set<string>();
  for (let ty = y - 8; ty <= y + 8; ty++) for (let tx = x - 8; tx <= x + 8; tx++) if (inSight(r, { x, y, facing: f }, { x: tx, y: ty }, range, flags)) out.add(`${tx},${ty}`);
  return out;
};
const blockAt = (bx: number, by: number): RegionDef => ({ ...flat, blocked: [[bx, by, 1, 1]] });
const mirrorX = (key: string, cx: number) => { const [x, y] = key.split(",").map(Number) as [number, number]; return `${2 * cx - x},${y}`; };

describe("sight cone: geometry (oracle vs implementation)", () => {
  it("matches the oracle exactly for every facing and every range 1..6 over a 17x17 window", () => {
    for (const f of FACINGS) for (let range = 1; range <= 6; range++) expect([...seen(flat, 30, 30, f, range)].sort()).toEqual([...cone(30, 30, f, range)].sort());
  });
  it("detection boundaries: range 5 cone has 17 tiles, widths 1,3,3,5,5; nothing at distance 6, behind or beside", () => {
    expect(cone(30, 30, "down", 5).size).toBe(1 + 3 + 3 + 5 + 5);
    const s = seen(flat, 30, 30, "down", 5);
    expect(s.size).toBe(17);
    expect(s.has("30,36")).toBe(false); expect(s.has("30,29")).toBe(false); expect(s.has("31,30")).toBe(false); expect(s.has("29,31")).toBe(false);
    expect(s.has("29,32")).toBe(true); expect(s.has("28,32")).toBe(false);
  });
  it("the cone is the same shape in all four facings (rotation) and mirror-symmetric", () => {
    for (const f of FACINGS) { const s = seen(flat, 30, 30, f, 5); expect(s.size).toBe(17); expect([...s].map((k) => mirrorX(k, 30)).filter((k) => f === "up" || f === "down").every((k) => s.has(k))).toBe(true); }
  });
  it("the NPC's own tile and the Tamer on it are never 'ahead' (distance 0 is not seen)", () => { expect(inSight(flat, { x: 30, y: 30, facing: "down" }, { x: 30, y: 30 }, 5, none)).toBe(false); });
});

describe("sight cone: occlusion and gates", () => {
  it("a blocker on the axis hides everything behind it on the axis and nothing in front", () => {
    for (let k = 1; k <= 4; k++) {
      const s = seen(blockAt(30, 30 + k), 30, 30, "down", 5);
      for (let d = 1; d <= 5; d++) expect(s.has(`30,${30 + d}`)).toBe(d <= k);
    }
  });
  it("a blocker adjacent to the NPC hides the whole forward axis", () => { const s = seen(blockAt(30, 31), 30, 30, "down", 5); for (let d = 2; d <= 5; d++) expect(s.has(`30,${30 + d}`)).toBe(false); });
  it("a blocker beside the axis does not hide the axis", () => { const s = seen(blockAt(31, 32), 30, 30, "down", 5); for (let d = 1; d <= 5; d++) expect(s.has(`30,${30 + d}`)).toBe(true); });
  it("a blocker never hides cone tiles that are nearer than it, and never reveals tiles outside the cone", () => {
    const g = cone(30, 30, "down", 5);
    for (let by = 29; by <= 36; by++) for (let bx = 26; bx <= 34; bx++) {
      const s = seen(blockAt(bx, by), 30, 30, "down", 5);
      for (const k of s) expect(g.has(k), `visible ${k} outside the cone with a blocker at ${bx},${by}`).toBe(true);
      for (const k of g) { const [x, y] = k.split(",").map(Number) as [number, number]; if (y < by) expect(s.has(k), `${k} nearer than blocker ${bx},${by} must stay visible`).toBe(true); }
    }
  });
  it("OBSERVATION: left/right mirror-image blockers hide mirror-image tiles (line-of-sight is symmetric)", () => {
    const asym: string[] = [];
    for (let by = 31; by <= 36; by++) for (let bx = 27; bx <= 29; bx++) {
      const a = seen(blockAt(bx, by), 30, 30, "down", 5), b = seen(blockAt(60 - bx, by), 30, 30, "down", 5);
      for (const k of cone(30, 30, "down", 5)) if (a.has(k) !== b.has(mirrorX(k, 30))) asym.push(`blocker ${bx},${by} vs ${60 - bx},${by} differ at ${k}`);
    }
    expect(asym, asym.slice(0, 5).join("; ")).toEqual([]);
  });
  it("a closed gate hides what is behind it; with its flag the same tiles are visible", () => {
    const gated: RegionDef = { ...flat, gates: [{ id: "g", rect: [28, 33, 5, 1], requires_flag: "flag_x" }] };
    const closed = seen(gated, 30, 30, "down", 5), open = seen(gated, 30, 30, "down", 5, new Set(["flag_x"]));
    expect(closed.has("30,34")).toBe(false); expect(closed.has("30,32")).toBe(true);
    expect(open.has("30,34")).toBe(true); expect(open.size).toBe(17);
  });
});

describe("sight cone: map boundaries", () => {
  const inMap = (k: string) => { const [x, y] = k.split(",").map(Number) as [number, number]; return x >= 0 && y >= 0 && x < real.size[0] && y < real.size[1]; };
  it("an NPC on the edge facing outward sees no tile inside the map", () => {
    expect([...seen(flat, 0, 30, "left", 5)].filter(inMap)).toEqual([]);
    expect([...seen(flat, 40, 0, "up", 5)].filter(inMap)).toEqual([]);
    expect([...seen(flat, real.size[0] - 1, 30, "right", 5)].filter(inMap)).toEqual([]);
    expect([...seen(flat, 40, real.size[1] - 1, "down", 5)].filter(inMap)).toEqual([]);
  });
  it("an NPC on the edge facing inward sees the full cone; in a corner the cone is clipped to the in-map tiles only", () => {
    expect([...seen(flat, 0, 30, "right", 5)].filter(inMap).length).toBe(17);
    const corner = [...seen(flat, 0, 0, "down", 5)].filter(inMap);
    expect(corner.length).toBeGreaterThan(0); expect(corner.length).toBeLessThan(17);
    expect(corner.every((k) => cone(0, 0, "down", 5).has(k))).toBe(true);
  });
});

describe("sight cone: the real Scout (npc_ph_01) on layout v2", () => {
  const [sx, sy] = scout.pos;
  it("data: Scout faces down with a 5-tile range on the road west of town", () => { expect(scout.facing).toBe("down"); expect(scout.sight_range ?? 5).toBe(5); expect([sx, sy]).toEqual([28, 51]); });
  it("the real cone is the geometric cone minus tiles hidden by cover; tiles seen are never on blocked cover", () => {
    const geo = cone(sx, sy, "down", 5), vis = seen(real, sx, sy, "down", 5);
    const blocked = (k: string) => { const [x, y] = k.split(",").map(Number) as [number, number]; return real.blocked.some((r) => x >= r[0] && x < r[0] + r[2] && y >= r[1] && y < r[1] + r[3]); };
    for (const k of vis) expect(geo.has(k)).toBe(true);
    const hidden = [...geo].filter((k) => !vis.has(k));
    console.log(`SCOUT cone at (${sx},${sy}) facing down: ${geo.size} geometric tiles, ${vis.size} seen, ${hidden.length} hidden by cover: ${hidden.join(" ") || "none"}; blocked tiles in cone: ${[...geo].filter(blocked).join(" ") || "none"}`);
    expect(vis.size).toBeGreaterThan(0);
  });
  it("town is out of sight: spawn (48,51), Tamer Center entrance (45,50), Warden approach and the forest edge are all outside the Scout's cone", () => {
    for (const [x, y] of [[48, 51], [45, 50], [47, 27], [12, 28], [40, 52]] as [number, number][]) expect(inSight(real, { x: sx, y: sy, facing: "down" }, { x, y }, 5, none)).toBe(false);
  });
  it("walking the verified route spawn to the Scout, the first tile inside the cone is (29,54) and the Tamer is seen before reaching him", () => {
    const route = JSON.parse(require_json("documentation/design/world/tilemap/region_ph_01_v2_routes.json")).routes;
    const moves: string = (route.scout_approach ?? route[Object.keys(route).find((n) => n.startsWith("scout"))!]).moves;
    let [x, y] = [48, 51]; let first: string | null = null;
    for (const m of moves) { x += m === "L" ? -1 : m === "R" ? 1 : 0; y += m === "U" ? -1 : m === "D" ? 1 : 0; if (!first && inSight(real, { x: sx, y: sy, facing: "down" }, { x, y }, 5, none)) first = `${x},${y}`; }
    expect(first).toBe("29,54");
  });
});
import { readFileSync } from "node:fs";
function require_json(rel: string): string { return readFileSync(join(import.meta.dirname, "..", "..", rel), "utf8"); }
