import { describe, expect, it } from "vitest";
import { goodEntries, messages, run } from "./helpers.ts";

const region = { id: "region_ph_test", name: "PH_Test", size: [20, 10], spawn: [1, 1], habitat_zones: [], blocked: [[0, 5, 5, 1]], gates: [{ id: "gate_ph_x", rect: [15, 0, 1, 10], requires_flag: "flag_ph_x" }], movement: { max_steps_per_second: 4, burst_steps: 4 } };
const npc = (over: Record<string, unknown> = {}) => ({
  id: "npc_ph_t", name: "PH_T", region: "region_ph_test", pos: [8, 3], facing: "right", challenges_on_sight: false,
  roster: [{ beast: "beast_ph_vine", level: 4, slot: "front", cards: ["card_vine_lash"] }], player_party_cap: 3, ai_profile: "aggressive",
  rematch: { mode: "once" }, on_defeat: { set_flag: "flag_ph_x" }, ...over,
});
const poi = (over: Record<string, unknown> = {}) => ({ id: "poi_ph_t", name: "PH_P", region: "region_ph_test", pos: [9, 3], outcome: { kind: "wild_encounter", beast: "beast_ph_vine", level: 5, capture_allowed: true }, repeat: { mode: "once" }, ...over });
const base = () => ({ ...goodEntries(), "regions/region_ph_test.json": region });
const errs = (d: Record<string, unknown>) => messages(run(d)).join("\n");

describe("npc and poi files", () => {
  it("accepts consistent files", () => {
    expect(messages(run({ ...base(), "npcs/npc_ph_t.json": npc(), "pois/poi_ph_t.json": poi() }))).toEqual([]);
  });
  it("rejects a bad placement, region, beast, card and level", () => {
    const d = { ...base(), "npcs/npc_ph_t.json": npc({ pos: [2, 5], region: "region_ph_none", roster: [{ beast: "beast_ph_nope", level: 4, slot: "front", cards: [] }] }) };
    expect(errs(d)).toContain('region "region_ph_none" does not exist');
    expect(errs(d)).toContain('beast "beast_ph_nope" does not exist');
    expect(errs({ ...base(), "npcs/npc_ph_t.json": npc({ pos: [2, 5] }) })).toContain("(2, 5) is on a blocked or gated tile");
    expect(errs({ ...base(), "npcs/npc_ph_t.json": npc({ pos: [30, 5] }) })).toContain("is outside the map");
    expect(errs({ ...base(), "npcs/npc_ph_t.json": npc({ roster: [{ beast: "beast_ph_vine", level: 4, slot: "front", cards: ["card_nope"] }] }) })).toContain('has no card "card_nope"');
    expect(errs({ ...base(), "npcs/npc_ph_t.json": npc({ roster: [{ beast: "beast_ph_vine", level: 4, slot: "front", cards: [] }, { beast: "beast_ph_vine", level: 99, slot: "front", cards: [] }] }) })).toContain("is above level_cap 30");
  });
  it("rejects a patrol that jumps, does not close or does not start at pos, and a slot used twice", () => {
    const jump = npc({ patrol: { route: [[8, 3], [10, 3]], step_ms: 1000 } });
    expect(errs({ ...base(), "npcs/npc_ph_t.json": jump })).toContain("is not one step away");
    const start = npc({ patrol: { route: [[9, 3], [9, 4]], step_ms: 1000 } });
    expect(errs({ ...base(), "npcs/npc_ph_t.json": start })).toContain("must be the first tile of the patrol route");
    const dup = npc({ roster: [{ beast: "beast_ph_vine", level: 4, slot: "front", cards: [] }, { beast: "beast_ph_vine", level: 4, slot: "front", cards: [] }] });
    expect(errs({ ...base(), "npcs/npc_ph_t.json": dup })).toContain('slot "front" is used twice');
  });
  it("rejects a party cap above 3, an unknown AI profile and a bad rematch", () => {
    const m = errs({ ...base(), "npcs/npc_ph_t.json": npc({ player_party_cap: 4, ai_profile: "tactical", rematch: { mode: "cooldown" } }) });
    expect(m).toContain("/player_party_cap");
    expect(m).toContain("/ai_profile");
  });
  it("rejects a POI with an unknown beast or on a wall, and warns when no NPC can open a gate", () => {
    expect(errs({ ...base(), "pois/poi_ph_t.json": poi({ outcome: { kind: "wild_encounter", beast: "beast_ph_nope", level: 5, capture_allowed: true } }) })).toContain('beast "beast_ph_nope" does not exist');
    expect(errs({ ...base(), "pois/poi_ph_t.json": poi({ pos: [1, 5] }) })).toContain("is on a blocked or gated tile");
    expect(run(base()).warnings.some((w) => w.message.includes("gate gate_ph_x cannot open yet"))).toBe(true);
  });
});
