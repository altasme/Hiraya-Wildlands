import { describe, expect, it } from "vitest";
import { BE, goodData, messages, run } from "./helpers.ts";

describe("validate_data", () => {
  it("accepts an empty data folder", () => {
    const r = run({});
    expect(r.errors).toEqual([]);
    expect(r.filesChecked).toBe(0);
  });

  it("accepts a complete data set equal to the CLIENT-APPROVED values", () => {
    const r = run(goodData());
    expect(messages(r)).toEqual([]);
    expect(r.filesChecked).toBe(6);
  });

  it("warns, but does not fail, when be_to_php and referral basis are unset", () => {
    const r = run(goodData());
    expect(r.warnings.map((w) => w.path)).toEqual(expect.arrayContaining(["/be_to_php", "/commission_basis", "/settlement_days"]));
  });

  it("accepts a configured fixed BE rate", () => {
    const d = goodData();
    d["economy/conversion.json"] = { be_to_php: { mode: "fixed", centavos_per_be: 30000 } };
    expect(run(d).errors).toEqual([]);
  });

  it("reports file and field for a type error", () => {
    const d = goodData();
    d["economy/taming.json"] = { price_centavos: { common: "300", rare: 60000, epic: 150000, mythic: 450000, legendary: 1500000 } };
    const r = run(d);
    expect(r.errors).toContainEqual({ file: "data/economy/taming.json", path: "/price_centavos/common", message: "must be integer" });
  });

  it("rejects a fractional amount (money is integer)", () => {
    const d = goodData();
    d["economy/withdrawal.json"] = { fee_bps: 1000.5, min_gross_centavos: 100000, payout_currency: "PHP" };
    expect(run(d).errors.some((e) => e.path === "/fee_bps")).toBe(true);
  });

  it("rejects a missing rarity, an unknown field and a bad rarity key", () => {
    const d = goodData();
    d["economy/taming.json"] = { price_centavos: { common: 1, rare: 1, epic: 1, mythic: 1, legend: 1 }, extra: true };
    const m = messages(run(d)).join("\n");
    expect(m).toContain('missing required field "legendary"');
    expect(m).toContain('unknown field "extra"');
  });

  it("flags a CLIENT-APPROVED value that was changed", () => {
    const d = goodData();
    d["economy/withdrawal.json"] = { fee_bps: 1200, min_gross_centavos: 100000, payout_currency: "PHP" };
    const r = run(d);
    expect(r.errors).toHaveLength(1);
    expect(r.errors[0]!.path).toBe("/fee_bps");
    expect(r.errors[0]!.message).toContain("CLIENT-APPROVED value is 1000");
  });

  it("flags a changed referral rate and a changed harvest reward", () => {
    const d = goodData();
    d["economy/referral.json"] = { level_rates_bps: [500, 100, 100, 100, 50, 60] };
    (d["economy/harvest.json"] as { tiers: Record<string, Record<string, { be_micro: number }>> }).tiers["30"]!["epic"]!.be_micro = 12.5 * BE;
    const paths = run(d).errors.map((e) => e.path);
    expect(paths).toContain("/level_rates_bps/5");
    expect(paths).toContain("/tiers/30/epic/be_micro");
  });

  it("requires the CLIENT-APPROVED element modifiers 125 / 80 / 100", () => {
    const d = goodData();
    (d["elements/attack_table.json"] as { modifiers: { strong: number } }).modifiers.strong = 130;
    expect(run(d).errors.some((e) => e.path === "/modifiers/strong")).toBe(true);
  });

  it("requires a full 12x12 attack matrix", () => {
    const d = goodData();
    delete ((d["elements/attack_table.json"] as { matrix: Record<string, unknown> }).matrix)["elem_mecha"];
    expect(run(d).errors.some((e) => e.path === "/matrix")).toBe(true);
  });

  it("warns when a strong matchup has no resisted reciprocal (GDD §7.2)", () => {
    const d = goodData();
    (d["elements/attack_table.json"] as { matrix: Record<string, Record<string, number>> }).matrix["elem_flora"]!["elem_pyro"] = 100;
    const r = run(d);
    expect(r.errors).toEqual([]);
    expect(r.warnings.some((w) => w.path === "/matrix/elem_flora/elem_pyro")).toBe(true);
  });

  it("reports invalid JSON with the file name", () => {
    const d = goodData();
    d["economy/taming.json"] = "{ not json";
    const r = run(d);
    expect(r.errors[0]).toMatchObject({ file: "data/economy/taming.json" });
    expect(r.errors[0]!.message).toContain("invalid JSON");
  });

  it("rejects a JSON file with no registered schema, so typos are caught", () => {
    const d = goodData();
    d["economy/taming_prices.json"] = {};
    expect(run(d).errors).toContainEqual(expect.objectContaining({ file: "data/economy/taming_prices.json", message: expect.stringContaining("no schema is registered") }));
  });

  it("ignores non-JSON files such as data/_sources.md", () => {
    const d = goodData();
    d["_sources.md"] = "# sources";
    expect(run(d).errors).toEqual([]);
  });
});
