import { readFileSync } from "node:fs";
import { join } from "node:path";
import { expect, it } from "vitest";
import { OUTPUT, render } from "../cards_fx.ts";

it("client/src/data/card_fx.json is up to date with data/cards (run: node tools/export_client_data/cards_fx.ts)", () => {
  expect(readFileSync(OUTPUT, "utf8")).toBe(render(join(import.meta.dirname, "..", "..", "..", "data")));
});
