import { describe, expect, it } from "vitest";
import { beastDoc, cardDoc, goodEntries, habitatDoc, messages, paramsDoc, run, statusDoc } from "./helpers.ts";

const errs = (d: Record<string, unknown>) => messages(run(d));

describe("entry types", () => {
  it("accepts a consistent set of beast, card, status, habitat, items, SKUs and params", () => {
    const r = run(goodEntries());
    expect(messages(r)).toEqual([]);
    expect(r.filesChecked).toBe(16);
    expect(r.warnings.filter((w) => w.file.includes("beast"))).toEqual([]);
  });

  it("requires the file name to equal the id", () => {
    const d = goodEntries();
    d["beasts/beast_ph_other.json"] = beastDoc("beast_ph_vine");
    expect(errs(d).join("\n")).toContain('data/beasts/beast_ph_other.json /id is "beast_ph_vine" but the file name says "beast_ph_other"');
  });

  it("rejects a wrong id prefix, uppercase id and a fractional stat", () => {
    const d = goodEntries();
    d["beasts/beast_ph_vine.json"] = beastDoc("beast_ph_vine", { base: { hp: 40.5, atk: 10, def: 8, spd: 9 } });
    d["cards/Card_Bad.json"] = cardDoc("Card_Bad");
    d["cards/card_wrong.json"] = cardDoc("beast_wrong");
    const r = run(d);
    expect(r.errors.some((e) => e.file.endsWith("beast_ph_vine.json") && e.path === "/base/hp")).toBe(true);
    expect(r.errors.some((e) => e.file.endsWith("Card_Bad.json"))).toBe(true);
    expect(r.errors.some((e) => e.file.endsWith("card_wrong.json") && e.path === "/id")).toBe(true);
  });

  it("requires art IDs to follow <beast_id>__rig / __portrait / __card", () => {
    const d = goodEntries();
    d["beasts/beast_ph_vine.json"] = beastDoc("beast_ph_vine", { art: { rig: "wrong", portrait: "beast_ph_vine__portrait", card: "beast_ph_vine__card" } });
    const r = run(d);
    expect(r.errors).toContainEqual({ file: "data/beasts/beast_ph_vine.json", path: "/art/rig", message: 'must be "beast_ph_vine__rig" (ART asset naming)' });
  });

  it("reports a dangling card, habitat or status reference once the target type exists", () => {
    const d = goodEntries();
    d["beasts/beast_ph_vine.json"] = beastDoc("beast_ph_vine", { habitats: ["hab_nowhere"], cards: [{ id: "card_missing", unlock_level: 1 }] });
    d["cards/card_vine_lash.json"] = cardDoc("card_vine_lash", { effects: [{ type: "status", status: "status_gone" }] });
    const m = errs(d).join("\n");
    expect(m).toContain('habitat "hab_nowhere" does not exist');
    expect(m).toContain('card "card_missing" does not exist');
    expect(m).toContain('status "status_gone" does not exist');
  });

  it("only warns about a reference when no file of the target type exists yet", () => {
    const d = goodEntries();
    delete d["habitats/hab_dense_forest.json"];
    const r = run(d);
    expect(r.errors).toEqual([]);
    expect(r.warnings.some((w) => w.message.includes('habitat "hab_dense_forest" cannot be checked yet'))).toBe(true);
  });

  it("rejects a card unlock level above level_cap and warns when nothing unlocks at level 1", () => {
    const d = goodEntries();
    d["beasts/beast_ph_vine.json"] = beastDoc("beast_ph_vine", { cards: [{ id: "card_vine_lash", unlock_level: 31 }] });
    const r = run(d);
    expect(r.errors.some((e) => e.path === "/cards/0/unlock_level")).toBe(true);
    expect(r.warnings.some((w) => w.message.includes("no card unlocks at level 1"))).toBe(true);
  });

  it("flags a habitat whose species can never be rolled, and a rarity with no species", () => {
    const d = goodEntries();
    d["habitats/hab_dense_forest.json"] = habitatDoc("hab_dense_forest", { rarity_weights: { common: 0, rare: 50, epic: 0, mythic: 0, legendary: 0 } });
    const m = errs(d).join("\n");
    expect(m).toContain("beast_ph_vine is common but rarity_weights.common is 0");
    expect(m).toContain("is 50 but no rare species is listed");
  });

  it("rejects an inverted level range, a duplicate species and a status without percent", () => {
    const d = goodEntries();
    d["habitats/hab_dense_forest.json"] = habitatDoc("hab_dense_forest", { level_range: [6, 3], species: [{ beast: "beast_ph_vine", weight: 1 }, { beast: "beast_ph_vine", weight: 2 }] });
    d["statuses/status_burn.json"] = { id: "status_burn", name: "PH_Burn", kind: "dot", duration_turns: 3 };
    const m = errs(d).join("\n");
    expect(m).toContain("minimum is above maximum");
    expect(m).toContain('"beast_ph_vine" is listed twice');
    expect(m).toContain('missing required field "percent"');
  });

  it("requires skip_turn statuses to have no percent and heal items to have heal_percent", () => {
    const d = goodEntries();
    d["statuses/status_stun.json"] = statusDoc("status_stun", { kind: "skip_turn", percent: 50, duration_turns: 1 });
    d["items/item_bad_heal.json"] = { id: "item_bad_heal", name: "PH_x", kind: "heal" };
    expect(run(d).errors.map((e) => e.file).sort()).toEqual(["data/items/item_bad_heal.json", "data/statuses/status_stun.json"]);
  });

  it("flags changed CLIENT-APPROVED SKU, item and harvest-level values", () => {
    const d = goodEntries();
    d["skus/sku_beast_candy.json"] = { id: "sku_beast_candy", name: "PH_Candy", kind: "recovery", pricing: { mode: "fixed", centavos: 40000 }, qualifies_for_referral: true };
    d["skus/sku_tame.json"] = { id: "sku_tame", name: "PH_Tame", kind: "tame", pricing: { mode: "fixed", centavos: 30000 }, qualifies_for_referral: true };
    d["items/item_healing_potion.json"] = { id: "item_healing_potion", name: "PH_Healing Potion", kind: "heal", heal_percent: 30, shop_price_bc: 450 };
    d["combat/params.json"] = paramsDoc({ harvest_levels: [10, 25] });
    const paths = run(d).errors.map((e) => `${e.file.split("/").pop()} ${e.path}`);
    expect(paths).toEqual(expect.arrayContaining([
      "sku_beast_candy.json /pricing/centavos", "sku_tame.json /pricing/mode",
      "item_healing_potion.json /shop_price_bc", "params.json /harvest_levels/1",
    ]));
  });

  it("does not let a PROPOSED value fail: potion heal percent and capsule price are free", () => {
    const d = goodEntries();
    d["items/item_healing_potion.json"] = { id: "item_healing_potion", name: "PH_Healing Potion", kind: "heal", heal_percent: 40, shop_price_bc: 500 };
    d["items/item_essence_capsule.json"] = { id: "item_essence_capsule", name: "PH_Essence Capsule", kind: "capsule", shop_price_bc: 999 };
    expect(errs(d)).toEqual([]);
  });

  it("rejects more than 3 active slots: three rows are CLIENT-APPROVED", () => {
    const d = goodEntries();
    d["combat/params.json"] = paramsDoc({ active_slots: 4 });
    expect(run(d).errors.some((e) => e.path === "/active_slots")).toBe(true);
  });

  it("rejects inconsistent params: inverted variance, capture range, active_slots above party_size, AP above cap", () => {
    const d = goodEntries();
    d["combat/params.json"] = paramsDoc({ variance_min: 120, capture_min: 96, party_size: 2, starting_ap: 7 });
    const paths = run(d).errors.map((e) => e.path);
    expect(paths).toEqual(expect.arrayContaining(["/variance_min", "/capture_min", "/active_slots", "/starting_ap"]));
  });

  it("reports a card effect with an unknown type", () => {
    const d = goodEntries();
    d["cards/card_vine_lash.json"] = cardDoc("card_vine_lash", { effects: [{ type: "explode" }] });
    expect(run(d).errors.length).toBeGreaterThan(0);
  });
});
