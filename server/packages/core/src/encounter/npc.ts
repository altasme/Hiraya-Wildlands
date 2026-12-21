// NPC Tamer and discovery-point rules (ENG-014): where a patrolling NPC is, what it can see, and whether an NPC or POI can be used.
// Pure: time is a number the caller passes in.
import { inRect } from "./rules.ts";
import type { Facing, NpcDef, PoiDef, RegionDef, Used } from "./types.ts";

export const DEFAULT_SIGHT_RANGE = 5;   // GDD §5.4 (P)
export const REACH_TILES = 1;           // interact from the same or a neighbouring tile, diagonals included (PROPOSED, D-ENG-028)

const DIR: Record<Facing, readonly [number, number]> = { up: [0, -1], down: [0, 1], left: [-1, 0], right: [1, 0] };
const facingOf = (dx: number, dy: number): Facing | null => (dx === 0 && dy === 0 ? null : Math.abs(dx) >= Math.abs(dy) ? (dx > 0 ? "right" : "left") : dy > 0 ? "down" : "up");

/** The NPC's tile and facing at a server time. A patrol is a closed loop: tile index = floor(time / step_ms) mod length. */
export function npcPlace(npc: NpcDef, nowMs: number): { x: number; y: number; facing: Facing } {
  const p = npc.patrol;
  if (!p) return { x: npc.pos[0], y: npc.pos[1], facing: npc.facing };
  const i = Math.floor(Math.max(0, nowMs) / p.step_ms) % p.route.length;
  const here = p.route[i]!, next = p.route[(i + 1) % p.route.length]!;
  return { x: here[0], y: here[1], facing: facingOf(next[0] - here[0], next[1] - here[1]) ?? npc.facing };
}

/** Tiles strictly between two tiles on a straight grid line (Bresenham), both ends excluded. */
function between(ax: number, ay: number, bx: number, by: number): [number, number][] {
  const out: [number, number][] = [];
  const dx = Math.abs(bx - ax), dy = Math.abs(by - ay), sx = ax < bx ? 1 : -1, sy = ay < by ? 1 : -1;
  let err = dx - dy, x = ax, y = ay;
  for (;;) {
    const e2 = 2 * err;
    if (e2 > -dy) { err -= dy; x += sx; }
    if (e2 < dx) { err += dx; y += sy; }
    if (x === bx && y === by) return out;
    out.push([x, y]);
  }
}

/**
 * Can the NPC at `from` see the Tamer at `to`? The cone points the way the NPC faces: at distance d (1..range) it is 2 * floor(d / 2) + 1
 * tiles wide. A wall or a closed gate on the line of sight hides the Tamer (GDD §5.4: blocked by collision).
 */
export function inSight(region: RegionDef, from: { x: number; y: number; facing: Facing }, to: { x: number; y: number }, range: number, flags: ReadonlySet<string>): boolean {
  const [fx, fy] = DIR[from.facing];
  const dx = to.x - from.x, dy = to.y - from.y;
  const ahead = dx * fx + dy * fy;
  const side = Math.abs(dx * fy + dy * fx);
  if (ahead < 1 || ahead > range || side > Math.floor(ahead / 2)) return false;
  const closed = (x: number, y: number) => region.blocked.some((r) => inRect(r, x, y)) || region.gates.some((g) => !flags.has(g.requires_flag) && inRect(g.rect, x, y));
  return !between(from.x, from.y, to.x, to.y).some(([x, y]) => closed(x, y));
}

export const withinReach = (a: { x: number; y: number }, b: { x: number; y: number }): boolean => Math.max(Math.abs(a.x - b.x), Math.abs(a.y - b.y)) <= REACH_TILES;

export type Availability = { ok: true } | { ok: false; reason: "locked" | "done" | "cooldown"; retryAtMs?: number };

function availability(rule: NpcDef["rematch"], used: Used, requires: string | undefined, flags: ReadonlySet<string>, nowMs: number): Availability {
  if (requires && !flags.has(requires)) return { ok: false, reason: "locked" };
  if (used.count === 0 || used.lastAtMs === null) return { ok: true };
  if (rule.mode === "once") return { ok: false, reason: "done" };
  const at = used.lastAtMs + rule.cooldown_seconds * 1000;
  return nowMs >= at ? { ok: true } : { ok: false, reason: "cooldown", retryAtMs: at };
}
/** An NPC Tamer can be fought when its flag is held and it is not on rematch cooldown (regional challengers: once). */
export const npcAvailability = (npc: NpcDef, used: Used, flags: ReadonlySet<string>, nowMs: number): Availability => availability(npc.rematch, used, npc.requires_flag, flags, nowMs);
export const poiAvailability = (poi: PoiDef, used: Used, flags: ReadonlySet<string>, nowMs: number): Availability => availability(poi.repeat, used, poi.requires_flag, flags, nowMs);
