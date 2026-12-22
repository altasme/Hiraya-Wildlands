import { checkStep } from "/home/user/Hiraya-Wildlands/server/packages/core/src/encounter/rules.ts";
import { readFileSync } from "node:fs";
const D = "/home/user/Hiraya-Wildlands/documentation/design/world/town_v2";
const base = JSON.parse(readFileSync("/home/user/Hiraya-Wildlands/data/regions/region_ph_01.json", "utf8"));
for (const [tag, map, cov] of [["des_revised","region_ph_01_tilemap_town_v2_des_revised.txt","collision_cover_town_v2_des_draft.json"],["option_east_lane","region_ph_01_tilemap_town_v2_option_east_lane.txt","collision_cover_town_v2_option_east_lane_draft.json"]]) {
  const grid = readFileSync(`${D}/${map}`, "utf8").split("\n").filter((l) => l.length === 96);
  const region = { ...base, size: [96, 70], blocked: JSON.parse(readFileSync(`${D}/${cov}`, "utf8")).blocked_cover };
  const BL = new Set(["#","T","~","C"]);
  const flags = new Set(["flag_ph_warden_defeated"]);
  let n = 0, bad = 0, refused = 0, ok = 0;
  for (let y = 0; y < 70; y++) for (let x = 0; x < 96; x++) for (const [dx, dy] of [[1,0],[-1,0],[0,1],[0,-1]] as const) {
    const tx = x + dx, ty = y + dy; if (tx < 0 || ty < 0 || tx >= 96 || ty >= 70) continue;
    const r = checkStep(region as any, { x, y }, { x: tx, y: ty }, flags);
    const expectOk = !BL.has(grid[ty]![tx]!);
    n++; if (r.ok !== expectOk || (!r.ok && (r as any).reason !== "blocked")) { bad++; if (bad < 5) console.log("MISMATCH", x, y, tx, ty, JSON.stringify(r)); }
    r.ok ? ok++ : refused++;
  }
  const closed = checkStep(region as any, { x: 47, y: 25 }, { x: 47, y: 24 }, new Set());
  console.log(tag, `rects ${region.blocked.length}; step checks ${n} (ok ${ok}, refused ${refused}); mismatches ${bad}; gate closed -> ${JSON.stringify(closed)}; entrance from south ${JSON.stringify(checkStep(region as any,{x:46,y:51},{x:46,y:50},flags))}; into footprint ${JSON.stringify(checkStep(region as any,{x:46,y:50},{x:46,y:49},flags))}`);
}
