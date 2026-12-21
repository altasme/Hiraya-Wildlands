import { describe, expect, it } from "vitest";
import { goodEntries, messages, run } from "./helpers.ts";

const region = (over: Record<string, unknown> = {}) => ({
  id: "region_ph_test", name: "PH_Test", size: [20, 10], spawn: [1, 1],
  habitat_zones: [{ habitat: "hab_dense_forest", rects: [[5, 0, 10, 10]] }],
  blocked: [[0, 5, 5, 1]], gates: [{ id: "gate_ph_x", rect: [15, 0, 1, 10], requires_flag: "flag_ph_x" }],
  movement: { max_steps_per_second: 4, burst_steps: 4 }, ...over,
});
const withRegion = (r: Record<string, unknown>) => ({ ...goodEntries(), "regions/region_ph_test.json": r });
const errs = (r: Record<string, unknown>) => messages(run(withRegion(r))).join("\n");

describe("region files", () => {
  it("accepts a consistent region", () => {
    expect(messages(run(withRegion(region())))).toEqual([]);
  });
  it("rejects an unknown habitat, a rectangle outside the map and overlapping zones", () => {
    expect(errs(region({ habitat_zones: [{ habitat: "hab_nowhere", rects: [[0, 0, 2, 2]] }] }))).toContain('habitat "hab_nowhere" does not exist');
    expect(errs(region({ blocked: [[18, 0, 5, 1]] }))).toContain("reaches outside the 20 x 10 map");
    const two = [{ habitat: "hab_dense_forest", rects: [[5, 0, 5, 5]] }, { habitat: "hab_dense_forest", rects: [[8, 2, 5, 5]] }];
    expect(errs(region({ habitat_zones: two }))).toContain("two habitat zones overlap at tile (8, 2)");
  });
  it("rejects a spawn on a blocked tile and warns for a spawn inside a habitat", () => {
    expect(errs(region({ spawn: [1, 5] }))).toContain("/spawn is on a blocked or gated tile");
    const r = run(withRegion(region({ spawn: [6, 1] })));
    expect(r.warnings.some((w) => w.path === "/spawn")).toBe(true);
  });
  it("rejects a bad flag name and a zero step rate", () => {
    const m = errs(region({ gates: [{ id: "gate_ph_x", rect: [15, 0, 1, 1], requires_flag: "warden" }], movement: { max_steps_per_second: 0, burst_steps: 4 } }));
    expect(m).toContain("/gates/0/requires_flag");
    expect(m).toContain("/movement/max_steps_per_second");
  });
});
