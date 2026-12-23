// World package loader (G2, D-ENG-076). Pure and deterministic: no IO, no clock, no randomness. SAMPLE PHASE: the package format and the hub
// sample prove the architecture; the server still reads data/regions/*.json, which stays DES-owned and hand-edited. Nothing here decides gameplay.
export type Tile = readonly [number, number];
export type Rect = readonly [number, number, number, number];   // [x, y, w, h] in tiles, as data/regions

export interface LegendEntry { readonly kind: "walkable" | "blocked" | "gate"; readonly note?: string }
export interface NpcPlacement { readonly id: string; readonly tile: Tile; readonly art_character?: string }
export interface PoiPlacement { readonly id: string; readonly tile: Tile; readonly requires_flag?: string }
export interface GatePlacement { readonly id: string; readonly rect: Rect; readonly requires_flag: string }
export interface Building { readonly id: string; readonly footprint: Rect; readonly door_tile: Tile; readonly interaction_tile: Tile }
export interface Signpost { readonly id: string; readonly tile: Tile; readonly blocking: boolean; readonly approved: boolean }
export interface NavPath { readonly id: string; readonly from: Tile; readonly to: Tile; readonly steps_today: number; readonly max_steps: number }

export interface WorldPackage {
  readonly schema_version: 1;
  readonly id: string;
  readonly status: string;
  readonly region_id: string;
  readonly size: readonly [number, number];
  readonly tile_px: number;
  readonly legend: Readonly<Record<string, LegendEntry>>;
  readonly tiles: readonly string[];
  readonly spawn: Tile;
  readonly npcs: readonly NpcPlacement[];
  readonly pois: readonly PoiPlacement[];
  readonly gates: readonly GatePlacement[];
  readonly buildings: readonly Building[];
  readonly signposts: readonly Signpost[];
  readonly navigation: readonly NavPath[];
}

export class WorldPackageError extends Error {
  readonly problems: readonly string[];
  constructor(problems: readonly string[]) { super(`invalid world package: ${problems.join("; ")}`); this.problems = problems; }
}

const isInt = (v: unknown): v is number => typeof v === "number" && Number.isInteger(v);
const isTile = (v: unknown): v is Tile => Array.isArray(v) && v.length === 2 && v.every(isInt);
const isRect = (v: unknown): v is Rect => Array.isArray(v) && v.length === 4 && v.every(isInt);

/** Structural parse: shape, grid dimensions, legend coverage and tile bounds. Cross-file consistency is tools/validate_world's job. */
export function parseWorldPackage(raw: unknown): WorldPackage {
  const p: string[] = [];
  const o = (raw ?? {}) as Record<string, unknown>;
  if (o.schema_version !== 1) p.push("schema_version must be 1");
  for (const k of ["id", "status", "region_id"]) if (typeof o[k] !== "string" || o[k] === "") p.push(`${k} must be a non-empty string`);
  const size = o.size;
  if (!Array.isArray(size) || size.length !== 2 || !size.every((n) => isInt(n) && n > 0)) p.push("size must be [w, h] positive integers");
  if (!isInt(o.tile_px) || o.tile_px <= 0) p.push("tile_px must be a positive integer");
  const legend = o.legend as Record<string, LegendEntry> | undefined;
  if (typeof legend !== "object" || legend === null) p.push("legend must be an object");
  else for (const [k, v] of Object.entries(legend)) if (k.length !== 1 || !["walkable", "blocked", "gate"].includes(v?.kind)) p.push(`legend '${k}' must be one char with kind walkable|blocked|gate`);
  const tiles = o.tiles;
  if (!Array.isArray(tiles) || !tiles.every((r) => typeof r === "string")) p.push("tiles must be an array of strings");
  const W = Array.isArray(size) ? Number(size[0]) : 0, H = Array.isArray(size) ? Number(size[1]) : 0;
  if (Array.isArray(tiles) && W > 0) {
    if (tiles.length !== H) p.push(`tiles has ${tiles.length} rows, size says ${H}`);
    tiles.forEach((r, y) => {
      if (typeof r !== "string") return;
      if (r.length !== W) p.push(`tiles row ${y} has ${r.length} columns, size says ${W}`);
      for (const c of new Set(r)) if (legend && !(c in legend)) p.push(`tiles row ${y} uses '${c}' which is not in the legend`);
    });
  }
  const inB = (t: Tile) => t[0] >= 0 && t[1] >= 0 && t[0] < W && t[1] < H;
  const tileField = (name: string, t: unknown) => { if (!isTile(t)) p.push(`${name} must be [x, y] integers`); else if (!inB(t)) p.push(`${name} ${JSON.stringify(t)} is outside the grid`); };
  tileField("spawn", o.spawn);
  const list = (name: string): Record<string, unknown>[] => { const v = o[name]; if (!Array.isArray(v)) { p.push(`${name} must be an array`); return []; } return v as Record<string, unknown>[]; };
  for (const n of list("npcs")) { if (typeof n.id !== "string") p.push("npc id must be a string"); tileField(`npc ${String(n.id)}`, n.tile); }
  for (const n of list("pois")) { if (typeof n.id !== "string") p.push("poi id must be a string"); tileField(`poi ${String(n.id)}`, n.tile); }
  for (const g of list("gates")) { if (!isRect(g.rect)) p.push(`gate ${String(g.id)} rect must be [x, y, w, h]`); if (typeof g.requires_flag !== "string") p.push(`gate ${String(g.id)} requires_flag must be a string`); }
  for (const b of list("buildings")) {
    if (!isRect(b.footprint)) p.push(`building ${String(b.id)} footprint must be [x, y, w, h]`);
    tileField(`building ${String(b.id)} door_tile`, b.door_tile); tileField(`building ${String(b.id)} interaction_tile`, b.interaction_tile);
  }
  for (const s of list("signposts")) tileField(`signpost ${String(s.id)}`, s.tile);
  for (const n of list("navigation")) { tileField(`navigation ${String(n.id)} from`, n.from); tileField(`navigation ${String(n.id)} to`, n.to); if (!isInt(n.max_steps) || !isInt(n.steps_today)) p.push(`navigation ${String(n.id)} needs integer steps_today and max_steps`); }
  if (p.length > 0) throw new WorldPackageError(p);
  return raw as WorldPackage;
}

export const cellKey = (x: number, y: number): string => `${x},${y}`;
export const inRect = (r: Rect, x: number, y: number): boolean => x >= r[0] && y >= r[1] && x < r[0] + r[2] && y < r[1] + r[3];

/** The letter at a tile ("" outside the grid). */
export function letterAt(pkg: WorldPackage, x: number, y: number): string { return pkg.tiles[y]?.[x] ?? ""; }

/** Tiles whose legend kind is "blocked" (gate tiles are not part of the collision cover: the server treats them as gates). */
export function blockedTiles(pkg: WorldPackage): Set<string> {
  const out = new Set<string>();
  for (let y = 0; y < pkg.size[1]; y++) for (let x = 0; x < pkg.size[0]; x++) if (pkg.legend[letterAt(pkg, x, y)]?.kind === "blocked") out.add(cellKey(x, y));
  return out;
}

/** True when a step onto (x, y) is allowed by terrain alone (bounds, blocked letters, closed gate). NPC occupancy is dynamic and not part of terrain. */
export function isWalkable(pkg: WorldPackage, x: number, y: number, gateOpen: boolean): boolean {
  if (x < 0 || y < 0 || x >= pkg.size[0] || y >= pkg.size[1]) return false;
  const kind = pkg.legend[letterAt(pkg, x, y)]?.kind;
  return kind === "walkable" || (kind === "gate" && gateOpen);
}

/**
 * The collision cover: the "rows then merge" rectangle cover of the blocked tiles used for DES's approved cover (verify_layout.py): horizontal runs per
 * row, then a run merges into the rectangle above it when it has the same x and width and sits directly beneath it. Deterministic, same order.
 */
export function deriveCover(pkg: WorldPackage): Rect[] {
  const blocked = blockedTiles(pkg);
  const [W, H] = pkg.size;
  const merged: [number, number, number, number][] = [];
  const active = new Map<string, [number, number, number, number]>();
  for (let y = 0; y < H; y++) {
    let x = 0;
    while (x < W) {
      if (!blocked.has(cellKey(x, y))) { x++; continue; }
      const s = x;
      while (x < W && blocked.has(cellKey(x, y))) x++;
      const key = `${s},${x - s}`;
      const above = active.get(key);
      if (above && above[1] + above[3] === y) above[3]++;
      else { const r: [number, number, number, number] = [s, y, x - s, 1]; merged.push(r); active.set(key, r); }
    }
  }
  return merged;
}

/** Number of 4-directional steps from `from` to every reachable tile (breadth first). Gameplay NPC tiles are obstacles (DES ruling R-NPC, D-DES-100: the server refuses a step onto an NPC with `occupied`), so a route to an NPC ends on an approach tile beside it. */
export function distances(pkg: WorldPackage, from: Tile, gateOpen: boolean): Map<string, number> {
  const d = new Map<string, number>();
  if (!isWalkable(pkg, from[0], from[1], gateOpen)) return d;
  const npc = new Set(pkg.npcs.map((n) => cellKey(n.tile[0], n.tile[1])));
  if (npc.has(cellKey(from[0], from[1]))) return d;
  d.set(cellKey(from[0], from[1]), 0);
  const q: Tile[] = [from];
  for (let i = 0; i < q.length; i++) {
    const [x, y] = q[i]!;
    const base = d.get(cellKey(x, y))!;
    for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]] as const) {
      const nx = x + dx, ny = y + dy, k = cellKey(nx, ny);
      if (!d.has(k) && !npc.has(k) && isWalkable(pkg, nx, ny, gateOpen)) { d.set(k, base + 1); q.push([nx, ny]); }
    }
  }
  return d;
}
