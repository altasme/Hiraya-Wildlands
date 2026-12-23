import { describe, expect, it } from "vitest";
import { join } from "node:path";
import { loadWorldData } from "../../data/src/index.ts";
import { inSight, npcAvailability, npcPlace, poiAvailability, withinReach, checkStep, type NpcDef, type RegionDef } from "../src/index.ts";

const world = loadWorldData(join(import.meta.dirname, "..", "..", "..", "..", "data"));
const region = world.regions["region_ph_01"]!;
const scout = world.npcs["npc_ph_01"]!;
const none = new Set<string>();
const open = (x: number, y: number, facing: "up" | "down" | "left" | "right") => ({ x, y, facing });
const flat: RegionDef = { ...region, blocked: [], gates: [] };

describe("sight cone", () => {
  it("sees straight ahead up to the range and no further", () => {
    for (let d = 1; d <= 5; d++) expect(inSight(flat, open(20, 20, "right"), { x: 20 + d, y: 20 }, 5, none)).toBe(true);
    expect(inSight(flat, open(20, 20, "right"), { x: 26, y: 20 }, 5, none)).toBe(false);
  });
  it("widens by one tile each side every two tiles, and never sees behind or beside", () => {
    expect(inSight(flat, open(20, 20, "right"), { x: 21, y: 21 }, 5, none)).toBe(false);
    expect(inSight(flat, open(20, 20, "right"), { x: 22, y: 21 }, 5, none)).toBe(true);
    expect(inSight(flat, open(20, 20, "right"), { x: 22, y: 22 }, 5, none)).toBe(false);
    expect(inSight(flat, open(20, 20, "right"), { x: 25, y: 22 }, 5, none)).toBe(true);
    expect(inSight(flat, open(20, 20, "right"), { x: 25, y: 23 }, 5, none)).toBe(false);
    expect(inSight(flat, open(20, 20, "right"), { x: 19, y: 20 }, 5, none)).toBe(false);
    expect(inSight(flat, open(20, 20, "right"), { x: 20, y: 22 }, 5, none)).toBe(false);
    expect(inSight(flat, open(20, 20, "up"), { x: 20, y: 17 }, 5, none)).toBe(true);
    expect(inSight(flat, open(20, 20, "left"), { x: 17, y: 21 }, 5, none)).toBe(true);
    expect(inSight(flat, open(20, 20, "down"), { x: 21, y: 23 }, 5, none)).toBe(true);
  });
  it("is blocked by a wall, and by a closed gate until the flag is held", () => {
    const walled: RegionDef = { ...flat, blocked: [[23, 20, 1, 1]] };
    expect(inSight(walled, open(20, 20, "right"), { x: 25, y: 20 }, 5, none)).toBe(false);
    expect(inSight(walled, open(20, 20, "right"), { x: 22, y: 20 }, 5, none)).toBe(true);
    const gated: RegionDef = { ...flat, gates: [{ id: "gate_ph_t", rect: [22, 20, 1, 1], requires_flag: "flag_ph_t" }] };
    expect(inSight(gated, open(20, 20, "right"), { x: 24, y: 20 }, 5, none)).toBe(false);
    expect(inSight(gated, open(20, 20, "right"), { x: 24, y: 20 }, 5, new Set(["flag_ph_t"]))).toBe(true);
  });
  it("the PH_Trail Scout stands on the west lane (v2 layout) facing down and sees the lane south of it", () => {
    expect(scout.challenges_on_sight).toBe(true);
    expect(inSight(region, npcPlace(scout, 0), { x: scout.pos[0], y: scout.pos[1] + 3 }, scout.sight_range ?? 5, none)).toBe(true);
    expect(inSight(region, npcPlace(scout, 0), { x: scout.pos[0], y: scout.pos[1] - 3 }, 5, none)).toBe(false);
  });
});

describe("patrol", () => {
  const walker: NpcDef = { ...scout, pos: [10, 10], patrol: { route: [[10, 10], [11, 10], [11, 11], [10, 11]], step_ms: 1000 } };
  it("is a closed loop that depends only on the clock, and faces the way it walks", () => {
    expect(npcPlace(walker, 0)).toEqual({ x: 10, y: 10, facing: "right" });
    expect(npcPlace(walker, 999)).toEqual({ x: 10, y: 10, facing: "right" });
    expect(npcPlace(walker, 1000)).toEqual({ x: 11, y: 10, facing: "down" });
    expect(npcPlace(walker, 2500)).toEqual({ x: 11, y: 11, facing: "left" });
    expect(npcPlace(walker, 3000)).toEqual({ x: 10, y: 11, facing: "up" });
    expect(npcPlace(walker, 4000)).toEqual(npcPlace(walker, 0));
    expect(npcPlace(walker, 4_000_000)).toEqual(npcPlace(walker, 0));
  });
  it("a stationary NPC never moves", () => {
    expect(npcPlace(scout, 123456)).toEqual({ x: scout.pos[0], y: scout.pos[1], facing: "down" });
  });
});

describe("availability", () => {
  const warden = world.npcs["npc_ph_04"]!;
  it("a regional challenger can be fought once; ordinary NPCs again after 24 hours", () => {
    expect(npcAvailability(warden, { count: 0, lastAtMs: null }, none, 0)).toEqual({ ok: true });
    expect(npcAvailability(warden, { count: 1, lastAtMs: 1000 }, none, 10 ** 12)).toEqual({ ok: false, reason: "done" });
    expect(npcAvailability(scout, { count: 1, lastAtMs: 1000 }, none, 1000 + 86_400_000 - 1)).toEqual({ ok: false, reason: "cooldown", retryAtMs: 1000 + 86_400_000 });
    expect(npcAvailability(scout, { count: 1, lastAtMs: 1000 }, none, 1000 + 86_400_000)).toEqual({ ok: true });
  });
  it("a flag requirement locks an NPC or POI until the flag is held", () => {
    const hollow = world.pois["poi_ph_02"]!;
    expect(poiAvailability(hollow, { count: 0, lastAtMs: null }, none, 0)).toEqual({ ok: false, reason: "locked" });
    expect(poiAvailability(hollow, { count: 0, lastAtMs: null }, new Set(["flag_ph_warden_defeated"]), 0)).toEqual({ ok: true });
    expect(poiAvailability(hollow, { count: 1, lastAtMs: 5 }, new Set(["flag_ph_warden_defeated"]), 9)).toEqual({ ok: false, reason: "done" });
  });
});

describe("reach and occupied tiles", () => {
  it("interacts from the same or a neighbouring tile, diagonals included", () => {
    expect(withinReach({ x: 5, y: 5 }, { x: 6, y: 6 })).toBe(true);
    expect(withinReach({ x: 5, y: 5 }, { x: 7, y: 5 })).toBe(false);
  });
  it("a tile with an NPC on it cannot be entered", () => {
    expect(checkStep(region, { x: 28, y: 52 }, { x: 28, y: 51 }, none, [{ x: 28, y: 51 }])).toEqual({ ok: false, reason: "occupied" });
    expect(checkStep(region, { x: 28, y: 52 }, { x: 28, y: 51 }, none)).toEqual({ ok: true });
  });
  it("placeholder positions are walkable and the Warden stands outside the gate row", () => {
    for (const n of Object.values(world.npcs)) expect(checkStep(region, { x: n.pos[0], y: n.pos[1] + 1 }, { x: n.pos[0], y: n.pos[1] }, new Set(["flag_ph_warden_defeated"])).ok).toBe(true);
  });
});
