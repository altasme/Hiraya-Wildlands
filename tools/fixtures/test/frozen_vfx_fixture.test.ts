import { createHash } from "node:crypto";
import { readFileSync } from "node:fs";
import { join } from "node:path";
import { expect, it } from "vitest";

// client/test/fixtures/vfx_sequence.json is FROZEN VFX review evidence (D-ENG-048). Do not regenerate or edit it; see client/test/fixtures/README.md.
export const FROZEN_VFX_SHA256 = "b38874f582f86e449aef99f0901ca596fa327644949c68ac1d293ea88180979d";

it("client/test/fixtures/vfx_sequence.json is unchanged (frozen review evidence, D-ENG-048)", () => {
  const file = join(import.meta.dirname, "..", "..", "..", "client", "test", "fixtures", "vfx_sequence.json");
  expect(createHash("sha256").update(readFileSync(file)).digest("hex")).toBe(FROZEN_VFX_SHA256);
});
