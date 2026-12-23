// World consistency validator (G1, D-ENG-076). Checks one world package against the authoritative data files and the client art layer. Read-only:
// it never writes data and never decides gameplay. Every failure carries a stable rule code (the tests assert on them).
import { readFileSync, readdirSync } from "node:fs";
import { join } from "node:path";
import { Ajv2020 } from "ajv/dist/2020.js";
import { WorldPackageError, blockedTiles, cellKey, deriveCover, distances, inRect, isWalkable, letterAt, parseWorldPackage } from "../../server/packages/core/src/world/index.ts";
import type { Rect, Tile, WorldPackage } from "../../server/packages/core/src/world/index.ts";

export interface RegionData { id: string; size: [number, number]; spawn: Tile; blocked: Rect[]; gates: { id: string; rect: Rect; requires_flag: string }[] }
export interface NpcData { id: string; region: string; pos: Tile }
export interface PoiData { id: string; region: string; pos: Tile; requires_flag?: string }
export interface ArtLayer { tile_px: number; size_tiles: [number, number]; ground: unknown[][]; characters: { id: string; tile?: Tile }[] }
export interface WorldInputs { pkg: unknown; region: RegionData; npcs: NpcData[]; pois: PoiData[]; art: ArtLayer | null }
export interface Finding { rule: string; message: string }
export interface Report { errors: Finding[]; passed: string[] }

const here = import.meta.dirname;
export const SCHEMA_PATH = join(here, "world_package.schema.json");
export const HUB_PACKAGE = join(here, "packages", "hub_sample_v2.world_package.json");
const same = (a: readonly number[], b: readonly number[]): boolean => a.length === b.length && a.every((v, i) => v === b[i]);
const sameRects = (a: readonly Rect[], b: readonly Rect[]): boolean => a.length === b.length && a.every((r, i) => same(r, b[i]!));

export function loadHubInputs(root: string, packagePath = HUB_PACKAGE): WorldInputs {
  const json = (p: string): unknown => JSON.parse(readFileSync(p, "utf8"));
  const pkg = json(packagePath) as { region_id: string };
  const region = json(join(root, "data", "regions", `${pkg.region_id}.json`)) as RegionData;
  const list = <T extends { region: string }>(dir: string): T[] => readdirSync(join(root, "data", dir)).filter((f) => f.endsWith(".json")).map((f) => json(join(root, "data", dir, f)) as T).filter((d) => d.region === pkg.region_id);
  // The placeholder art layer (v2) is drawn for layout v2; if its size differs from the package it is not compared (a package of another layout).
  const art = json(join(root, "client", "data", "world_ph__art_layer_v2.json")) as ArtLayer;
  const sizeOk = same(art.size_tiles, (pkg as { size?: number[] }).size ?? []);
  return { pkg, region, npcs: list<NpcData>("npcs"), pois: list<PoiData>("pois"), art: sizeOk ? art : null };
}

export function validateWorld(inp: WorldInputs): Report {
  const errors: Finding[] = [];
  const passed: string[] = [];
  const check = (rule: string, bad: string[], ok: string): void => { if (bad.length === 0) passed.push(`${rule}: ${ok}`); else for (const m of bad) errors.push({ rule, message: m }); };

  // schema + structure (everything below needs a well-formed package)
  const ajv = new Ajv2020({ allErrors: true, strict: true });
  const validate = ajv.compile(JSON.parse(readFileSync(SCHEMA_PATH, "utf8")) as object);
  if (!validate(inp.pkg)) { for (const e of validate.errors ?? []) errors.push({ rule: "schema", message: `${e.instancePath || "/"} ${e.message ?? ""}` }); return { errors, passed }; }
  passed.push("schema: package matches world_package.schema.json");
  let pkg: WorldPackage;
  try { pkg = parseWorldPackage(inp.pkg); } catch (e) { for (const m of e instanceof WorldPackageError ? e.problems : [String(e)]) errors.push({ rule: "structure", message: m }); return { errors, passed }; }
  passed.push("structure: grid dimensions, legend coverage and tile bounds");

  const { region, npcs, pois, art } = inp;
  const [W, H] = pkg.size;
  check("region", [...(pkg.region_id !== region.id ? [`package region ${pkg.region_id} != data region ${region.id}`] : []), ...(!same(pkg.size, region.size) ? [`package size ${pkg.size} != region size ${region.size}`] : []), ...(!same(pkg.spawn, region.spawn) ? [`package spawn ${pkg.spawn} != region spawn ${region.spawn}`] : [])], "id, size and spawn equal data/regions");

  // collision cover: exact rectangles, and (separately, for a clearer message) the same tile set
  const cover = deriveCover(pkg);
  check("cover_mismatch", sameRects(cover, region.blocked) ? [] : [`derived cover has ${cover.length} rectangles, data/regions blocked has ${region.blocked.length} (or they differ in content or order)`], `${cover.length} rectangles identical to data/regions blocked, in order`);
  const regionCells = new Set<string>();
  for (const r of region.blocked) for (let y = r[1]; y < r[1] + r[3]; y++) for (let x = r[0]; x < r[0] + r[2]; x++) regionCells.add(cellKey(x, y));
  const own = blockedTiles(pkg);
  const onlyPkg = [...own].filter((k) => !regionCells.has(k)), onlyRegion = [...regionCells].filter((k) => !own.has(k));
  check("cover_tiles_mismatch", [...(onlyPkg.length ? [`${onlyPkg.length} tile(s) blocked in the package but walkable in data/regions, first ${onlyPkg[0]}`] : []), ...(onlyRegion.length ? [`${onlyRegion.length} tile(s) blocked in data/regions but walkable in the package, first ${onlyRegion[0]}`] : [])], `${own.size} blocked tiles identical`);

  // gates
  const gateBad: string[] = [];
  if (pkg.gates.length !== region.gates.length) gateBad.push(`package has ${pkg.gates.length} gate(s), data/regions has ${region.gates.length}`);
  for (const g of pkg.gates) { const d = region.gates.find((x) => x.id === g.id); if (!d) gateBad.push(`gate ${g.id} not in data/regions`); else if (!same(d.rect, g.rect) || d.requires_flag !== g.requires_flag) gateBad.push(`gate ${g.id} differs from data/regions (rect or flag)`); }
  const gateCells = new Set<string>();
  for (const g of pkg.gates) for (let y = g.rect[1]; y < g.rect[1] + g.rect[3]; y++) for (let x = g.rect[0]; x < g.rect[0] + g.rect[2]; x++) gateCells.add(cellKey(x, y));
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) if (pkg.legend[letterAt(pkg, x, y)]?.kind === "gate" !== gateCells.has(cellKey(x, y))) gateBad.push(`gate tile letters disagree with the gate rectangle at ${x},${y}`);
  check("gate_mismatch", [...new Set(gateBad)].slice(0, 6), "gate rectangles, flags and gate letters agree");

  // NPCs and POIs: same set, same tiles as data/
  const ent = (rule: string, label: string, mine: { id: string; tile: Tile }[], theirs: { id: string; pos: Tile }[]): void => {
    const bad: string[] = [];
    for (const m of mine) { const t = theirs.find((x) => x.id === m.id); if (!t) bad.push(`${label} ${m.id} is in the package but not in data/`); else if (!same(t.pos, m.tile)) bad.push(`${label} ${m.id} at ${m.tile} in the package, ${t.pos} in data/`); }
    for (const t of theirs) if (!mine.some((m) => m.id === t.id)) bad.push(`${label} ${t.id} is in data/ but not in the package`);
    check(rule, bad, `${mine.length} ${label}(s) at the same tiles as data/`);
  };
  ent("npc_mismatch", "npc", pkg.npcs.map((n) => ({ id: n.id, tile: n.tile })), npcs);
  ent("poi_mismatch", "poi", pkg.pois.map((n) => ({ id: n.id, tile: n.tile })), pois);
  check("poi_flag_mismatch", pkg.pois.filter((p) => pois.find((d) => d.id === p.id)?.requires_flag !== p.requires_flag).map((p) => `poi ${p.id} requires_flag differs from data/pois`), "poi flags equal data/pois");

  // anchors stand on walkable terrain
  const anchors: [string, Tile][] = [["spawn", pkg.spawn], ...pkg.npcs.map((n): [string, Tile] => [`npc ${n.id}`, n.tile]), ...pkg.pois.map((p): [string, Tile] => [`poi ${p.id}`, p.tile]), ...pkg.buildings.flatMap((b): [string, Tile][] => [[`building ${b.id} door`, b.door_tile], [`building ${b.id} interaction`, b.interaction_tile]]), ...pkg.signposts.filter((s) => !s.blocking).map((s): [string, Tile] => [`signpost ${s.id}`, s.tile])];
  check("anchor_blocked", anchors.filter(([, t]) => !isWalkable(pkg, t[0], t[1], true)).map(([n, t]) => `${n} at ${t} is on a blocked tile`), `${anchors.length} anchors on walkable tiles`);
  check("signpost_blocking", pkg.signposts.filter((s) => s.blocking && isWalkable(pkg, s.tile[0], s.tile[1], true)).map((s) => `blocking signpost ${s.id} at ${s.tile} stands on a walkable tile (it must be in the collision cover)`), "blocking signposts are in the cover");

  // building footprints
  const fp: string[] = [];
  pkg.buildings.forEach((b, i) => {
    const [x, y, w, h] = b.footprint;
    if (x + w > W || y + h > H) { fp.push(`building ${b.id} footprint ${b.footprint} leaves the grid`); return; }
    for (let yy = y; yy < y + h; yy++) for (let xx = x; xx < x + w; xx++) if (pkg.legend[letterAt(pkg, xx, yy)]?.kind !== "blocked") { fp.push(`building ${b.id} footprint tile ${xx},${yy} is not blocked`); yy = y + h; break; }
    for (const [n, t] of [["door", b.door_tile], ["interaction", b.interaction_tile]] as const) if (inRect(b.footprint, t[0], t[1])) fp.push(`building ${b.id} ${n} tile ${t} is inside its own footprint`);
    const it = b.interaction_tile, adj = (it[0] >= x && it[0] < x + w && (it[1] === y - 1 || it[1] === y + h)) || (it[1] >= y && it[1] < y + h && (it[0] === x - 1 || it[0] === x + w));
    if (!adj) fp.push(`building ${b.id} interaction tile ${it} is not next to its footprint`);
    for (const o of pkg.buildings.slice(i + 1)) if (b.footprint[0] < o.footprint[0] + o.footprint[2] && o.footprint[0] < b.footprint[0] + b.footprint[2] && b.footprint[1] < o.footprint[1] + o.footprint[3] && o.footprint[1] < b.footprint[1] + b.footprint[3]) fp.push(`buildings ${b.id} and ${o.id} overlap`);
  });
  check("footprint", fp, `${pkg.buildings.length} building footprint(s) blocked, inside the grid, with walkable doors beside them`);

  // reachability with the gate open and closed
  const open = distances(pkg, pkg.spawn, true), closed = distances(pkg, pkg.spawn, false);
  const npcIds = new Set(pkg.npcs.map((n) => `npc ${n.id}`));
  const targets: [string, Tile, string | undefined][] = [...pkg.npcs.map((n): [string, Tile, undefined] => [`npc ${n.id}`, n.tile, undefined]), ...pkg.pois.map((p): [string, Tile, string | undefined] => [`poi ${p.id}`, p.tile, p.requires_flag]), ...pkg.buildings.map((b): [string, Tile, undefined] => [`building ${b.id} interaction`, b.interaction_tile, undefined])];
  // an NPC tile is an obstacle (R-NPC): the NPC counts as reachable when a tile within reach (Chebyshev 1, REACH_TILES) beside it is
  const reachable = (n: string, t: Tile): boolean => open.has(cellKey(t[0], t[1])) || (npcIds.has(n) && [-1, 0, 1].some((dx) => [-1, 0, 1].some((dy) => (dx || dy) && open.has(cellKey(t[0] + dx, t[1] + dy)))));
  check("unreachable", targets.filter(([n, t]) => !reachable(n, t)).map(([n, t]) => `${n} at ${t} cannot be reached from spawn with the gate open`), `${targets.length} targets reachable with the gate open`);
  check("gate_leak", targets.filter(([, t, flag]) => flag !== undefined && closed.has(cellKey(t[0], t[1]))).map(([n, t]) => `${n} at ${t} needs a flag but is reachable with the gate closed`), "flag-gated targets unreachable while the gate is closed");
  const walk = [...open.keys()].length;
  let totalWalk = 0; for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) if (isWalkable(pkg, x, y, true) && !pkg.npcs.some((n) => n.tile[0] === x && n.tile[1] === y)) totalWalk++;   // an NPC tile is an obstacle (R-NPC)
  check("disconnected", totalWalk === walk ? [] : [`${totalWalk - walk} walkable tile(s) are not connected to the spawn with the gate open`], `all ${totalWalk} walkable tiles connected`);

  // DES navigation limits (PROPOSED in documentation/design/world/town_adaptation_review_protocol.md section 3)
  const nav: string[] = [], navStale: string[] = [];
  for (const n of pkg.navigation) {
    const d = distances(pkg, n.from, true).get(cellKey(n.to[0], n.to[1]));
    if (d === undefined) nav.push(`${n.id}: ${n.to} is not reachable from ${n.from}`);
    else { if (d > n.max_steps) nav.push(`${n.id}: ${d} steps, limit ${n.max_steps}`); if (d !== n.steps_today) navStale.push(`${n.id}: measured ${d} steps, package records ${n.steps_today}`); }
  }
  check("nav_limit", nav, `${pkg.navigation.length} mandatory paths within DES limits`);
  check("nav_baseline", navStale, "recorded step counts equal the measured ones");

  // client art layer
  if (art) {
    check("art_size", [...(!same(art.size_tiles, pkg.size) ? [`art layer size_tiles ${art.size_tiles} != package size ${pkg.size}`] : []), ...(art.tile_px !== pkg.tile_px ? [`art layer tile_px ${art.tile_px} != package tile_px ${pkg.tile_px}`] : []), ...(art.ground.length !== H || art.ground.some((r) => r.length !== W) ? [`art ground matrix is ${art.ground[0]?.length}x${art.ground.length}, package is ${W}x${H}`] : [])], `art layer ${W}x${H} tiles at ${pkg.tile_px} px`);
    check("art_character", pkg.npcs.filter((n) => n.art_character !== undefined).flatMap((n) => { const c = art.characters.find((x) => x.id === n.art_character); return !c ? [`npc ${n.id}: art character ${n.art_character} not in the art layer`] : c.tile && !same(c.tile, n.tile) ? [`npc ${n.id}: art character ${n.art_character} is drawn at ${c.tile}, the NPC stands at ${n.tile}`] : []; }), "art characters stand on their NPC tiles");
  } else passed.push("art_size: skipped (no art layer of this package size)");
  return { errors, passed };
}
