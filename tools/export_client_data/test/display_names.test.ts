import { readFileSync } from "node:fs";
import { join } from "node:path";
import { expect, it } from "vitest";
import { OUTPUT, render, buildNames } from "../display_names.ts";

const DATA = join(import.meta.dirname, "..", "..", "..", "data");
it("client/src/data/display_names.json is up to date with data/ (run: node tools/export_client_data/display_names.ts)", () => {
  expect(readFileSync(OUTPUT, "utf8")).toBe(render(DATA));
});
it("every Beast, card, NPC and discovery point has a name", () => {
  const n = buildNames(DATA);
  for (const id of ["beast_ph_01", "beast_ph_08", "card_leaf_dart", "card_basic_attack", "npc_ph_01", "npc_ph_04", "poi_ph_01", "status_burn", "item_essence_capsule"]) expect(n[id], id).toBeTruthy();
});
