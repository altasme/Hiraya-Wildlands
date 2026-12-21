import { describe, expect, it } from "vitest";
import { borderIsTransparent, readAlpha, readPngInfo } from "../png.ts";
import { ruleFor, validateAssets } from "../validate.ts";
import { assetsDir, DATA, png } from "./helpers.ts";

const B = "beasts/beast_ph_01/beast_ph_01";
const LIC = "# licenses\n| asset | source |\n|---|---|\n| beast_ph_01__portrait.png | test |\n| beast_ph_01__card.png | test |\n| beast_ph_01__parts.png | test |\n";
const run = (files: Record<string, Buffer | string>) => validateAssets(assetsDir(files), DATA);
const msgs = (r: ReturnType<typeof run>) => r.errors.map((e) => `${e.file}: ${e.message}`);

describe("png reader", () => {
  it("reads the header and the alpha channel for every row filter", () => {
    for (const filter of [0, 1, 2, 3]) {
      const p = png(20, 12, { filter, alpha: (x, y) => (x + y) % 256 });
      expect(readPngInfo(p)).toMatchObject({ width: 20, height: 12, bitDepth: 8, colorType: 6 });
      const a = readAlpha(p);
      if ("error" in a) throw new Error(a.error);
      expect(a.alpha[3 * 20 + 5]).toBe(8);
      expect(a.alpha[11 * 20 + 19]).toBe(30);
    }
  });
  it("rejects non-PNG and non-RGBA files", () => {
    expect(readPngInfo(Buffer.from("hello world, definitely not a png file at all"))).toEqual({ error: "not a PNG file" });
    expect(readAlpha(png(8, 8, { colorType: 2 }))).toEqual({ error: "alpha needs 8-bit RGBA" });
  });
  it("checks the transparent border", () => {
    const ok = readAlpha(png(16, 16)); const bad = readAlpha(png(16, 16, { alpha: () => 255 }));
    if ("error" in ok || "error" in bad) throw new Error("decode");
    expect(borderIsTransparent(ok, 4)).toBe(true);
    expect(borderIsTransparent(bad, 4)).toBe(false);
  });
});

describe("validateAssets", () => {
  it("is quiet and fine when there is no assets folder yet", () => {
    const r = validateAssets("/nonexistent/assets", DATA);
    expect(r.errors).toEqual([]);
    expect(r.warnings).toHaveLength(1);
  });
  it("accepts a correct Beast asset set", () => {
    const r = run({ "_licenses.md": LIC, [`${B}__portrait.png`]: png(512, 512), [`${B}__card.png`]: png(512, 720, { alpha: () => 255 }), [`${B}__parts.png`]: png(1024, 1024) });
    expect(msgs(r)).toEqual([]);
    expect(r.filesChecked).toBe(3);
  });
  it("reports a wrong size, a missing padding, a bad color type and an oversize texture", () => {
    const r = run({
      "_licenses.md": LIC + "| beast_ph_01__big.png | x |\n",
      [`${B}__portrait.png`]: png(500, 512),
      [`${B}__card.png`]: png(512, 720, { colorType: 2 }),
      [`${B}__parts.png`]: png(64, 64, { alpha: () => 255 }),
      [`${B}__big.png`]: png(2100, 16),
    });
    const m = msgs(r).join("\n");
    expect(m).toMatch(/portrait\.png: must be 512x512/);
    expect(m).toMatch(/card\.png: must be 8-bit RGBA/);
    expect(m).toMatch(/parts\.png: needs 4 px of fully transparent padding/);
    expect(m).toMatch(/big\.png: 2100x16 is over the 2048/);
  });
  it("enforces naming, folders and Beast ids", () => {
    const r = run({
      "_licenses.md": "x",
      "beasts/beast_ph_01/Beast_Ph_01__portrait.png": png(512, 512),
      "beasts/beast_ph_01/beast_ph_01_portrait.png": png(512, 512),
      "beasts/beast_ph_77/beast_ph_77__portrait.png": png(512, 512),
      "beasts/beast_ph_02/beast_ph_01__portrait.png": png(512, 512),
    });
    const m = msgs(r).join("\n");
    expect(m).toMatch(/Beast_Ph_01__portrait\.png: name must be lowercase/);
    expect(m).toMatch(/beast_ph_01_portrait\.png: name must be lowercase/);
    expect(m).toMatch(/beast_ph_77__portrait\.png: folder "beast_ph_77" is not a Beast id/);
    expect(m).toMatch(/beast_ph_02\/beast_ph_01__portrait\.png: file owner "beast_ph_01" must equal its folder/);
  });
  it("refuses source files under client/ and requires a license row per asset", () => {
    const r = run({ "_licenses.md": "nothing here", "ui/icons/elem_flora__icon.png": png(64, 64, { alpha: () => 255 }), "ui/icons/art__master.psd": "x" });
    const m = msgs(r).join("\n");
    expect(m).toMatch(/master\.psd: source or archive files/);
    expect(m).toMatch(/elem_flora__icon\.png: no row in _licenses\.md/);
  });
  it("accepts shared vfx textures by their own naming and ignores ART's _pipeline scripts", () => {
    const r = run({ "vfx/textures/vfx_burst.png": png(64, 64), "vfx/textures/vfx_leaf.png": png(96, 48), "_pipeline/make_vfx_textures.py": "print(1)\n" });
    expect(msgs(r)).toEqual([]);
    expect(msgs(run({ "vfx/textures/Burst.png": png(64, 64) })).join("\n")).toContain("lowercase snake_case");
  });
  it("warns when _licenses.md is missing", () => {
    const r = run({ "ui/icons/elem_flora__icon.png": png(64, 64, { alpha: () => 255 }) });
    expect(r.errors).toEqual([]);
    expect(r.warnings.map((w) => w.message).join()).toMatch(/_licenses\.md is missing/);
  });
  it("sizes icons by owner prefix", () => {
    expect(ruleFor("ui/icons/elem_flora__icon.png", "elem_flora", "icon").exact).toEqual([64, 64]);
    expect(ruleFor("ui/icons/status_burn__icon.png", "status_burn", "icon").exact).toEqual([48, 48]);
    expect(ruleFor("ui/icons/item_beast_candy__icon.png", "item_beast_candy", "icon").exact).toEqual([96, 96]);
    expect(ruleFor("world/hab_cave/hab_cave__battle_bg.png", "hab_cave", "battle_bg").exact).toEqual([1920, 1080]);
    expect(ruleFor("vfx/elem_pyro/flame__spark.png", "flame", "spark").max).toBe(256);
  });
  it("lists Beasts that have neither a final nor a placeholder, and checks placeholder sizes", () => {
    const r = run({
      "_licenses.md": LIC,
      [`${B}__portrait.png`]: png(512, 512),
      [`_placeholder/${B}__portrait.png`]: png(256, 256),
      [`_placeholder/beasts/beast_ph_02/beast_ph_02__rig.tscn`]: "[gd_scene]",
    });
    expect(msgs(r).join()).toMatch(/_placeholder\/.*beast_ph_01__portrait\.png: placeholder is 256x256 but the final is 512x512/);
    const w = r.warnings.map((x) => `${x.file}: ${x.message}`).join("\n");
    expect(w).toMatch(/beasts\/beast_ph_01: missing .*rig\.tscn, parts\.png, card\.png/);
    expect(w).toMatch(/beasts\/beast_ph_02: missing .*parts\.png, portrait\.png, card\.png/);
    expect(w).not.toMatch(/beasts\/beast_ph_02: missing .*rig/);
  });
});
