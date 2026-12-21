import { mkdtempSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { describe, expect, it } from "vitest";
import { checkImport, fixImport } from "../imports.ts";
import { checkRig } from "../rigs.ts";
import { validateAssets } from "../validate.ts";
import { assetsDir, DATA, png } from "./helpers.ts";

// Written by Godot 4.8 itself (a script builds the rig and ResourceSaver saves it), so the parser is tested on real output.
const RIG = readFileSync(join(import.meta.dirname, "fixtures", "beast_ph_99__rig.tscn"), "utf8");
const problems = (t: string) => checkRig(t, "beast_ph_99").map((i) => i.message);

describe("checkRig", () => {
  it("accepts a rig built to the spec", () => {
    expect(problems(RIG)).toEqual([]);
  });
  it("wants the Beast id as the root name and a Node2D root", () => {
    expect(checkRig(RIG, "beast_ph_01").map((i) => i.message).join()).toMatch(/root node is "beast_ph_99", must be the Beast id "beast_ph_01"/);
    expect(problems(RIG.replace('[node name="beast_ph_99" type="Node2D"', '[node name="beast_ph_99" type="Node"'))).toContain("root node must be a Node2D, is Node");
  });
  it("wants the markers, skeleton and animation player", () => {
    expect(problems(RIG.replace(/\[node name="fx_cast"[^\n]*\n/, ""))).toContain("missing node Markers/fx_cast (Marker2D)");
    expect(problems(RIG.replace('name="Skeleton2D" type="Skeleton2D"', 'name="Skeleton2D" type="Node2D"'))).toContain("node Skeleton2D must be a Skeleton2D, is Node2D");
    expect(problems(RIG.replace('name="AnimationPlayer" type="AnimationPlayer"', 'name="Anim" type="AnimationPlayer"'))).toContain("missing node AnimationPlayer (AnimationPlayer)");
  });
  it("wants every clip, with the right length and loop", () => {
    expect(problems(RIG.replace('&"capture": SubResource', '&"victory": SubResource'))).toContain('missing clip "capture" (spec §3.2)');
    expect(problems(RIG.replace("length = 2.5", "length = 4"))).toContain('clip "idle" is 4s long, must be 2-3s');
    expect(problems(RIG.replace("loop_mode = 1\n", ""))).toContain('clip "idle" must loop');
    expect(problems(RIG.replace("[sub_resource type=\"Animation\" id=\"Animation_guqev\"]\nlength = 0.35", "[sub_resource type=\"Animation\" id=\"Animation_guqev\"]\nlength = 0.35\nloop_mode = 1"))).toContain('clip "hit" must not loop');
  });
  it("wants the anim_event keys on attack and cast, and exact clip names", () => {
    expect(problems(RIG.replace('"args": ["impact"]', '"args": ["hit"]'))).toContain('clip "attack" needs a method track on "." calling anim_event("impact") at the impact frame');
    expect(problems(RIG.replace('"args": ["release"]', '"args": []'))).toContain('clip "cast" needs a method track on "." calling anim_event("release") at the release frame');
    expect(problems(RIG.replace('&"hit": SubResource', '&"hurt": SubResource'))).toEqual(expect.arrayContaining(['unknown clip "hurt": clip names are fixed (spec §3.2)', 'missing clip "hit" (spec §3.2)']));
  });
  it("forbids moving the root and scripts in the rig", () => {
    expect(problems(RIG.replaceAll('NodePath("Parts/Body:rotation")', 'NodePath(".:position")')).join()).toMatch(/moves the root position/);
    expect(problems(RIG.replace('[node name="Parts" type="Node2D" parent="." unique_id=108399625]', '[node name="Parts" type="Node2D" parent="." unique_id=108399625]\nscript = ExtResource("1")')).join()).toMatch(/node "Parts" has a script/);
  });
});

const IMPORT = (extra: string) => `[remap]\n\nimporter="texture"\ntype="CompressedTexture2D"\n\n[params]\n\n${extra}\n`;

describe("import settings", () => {
  it("wants mipmaps on for Beasts and world, off for UI, lossless and straight alpha everywhere", () => {
    const good = IMPORT("compress/mode=0\nmipmaps/generate=true\nprocess/premult_alpha=false");
    expect(checkImport(good, "beasts/beast_ph_01/beast_ph_01__portrait.png")).toEqual([]);
    expect(checkImport(good, "ui/icons/elem_flora__icon.png")).toEqual(["mipmaps/generate must be false, is true (asset_spec §1)"]);
    expect(checkImport(IMPORT("compress/mode=2\nmipmaps/generate=true"), "world/hab_cave/hab_cave__battle_bg.png")).toEqual([
      "compress/mode must be 0, is 2 (asset_spec §1)", "process/premult_alpha must be false, is unset (asset_spec §1)",
    ]);
  });
  it("ignores non-texture imports and categories the spec does not cover", () => {
    expect(checkImport('[remap]\nimporter="scene"\n[params]\ncompress/mode=2', "beasts/x/x__rig.tscn")).toEqual([]);
    expect(checkImport(IMPORT("compress/mode=0\nprocess/premult_alpha=false"), "tamer/body/body_a__down.png")).toEqual([]);
  });
  it("fixImport rewrites wrong keys and adds missing ones, never touching other lines", () => {
    const dir = mkdtempSync(join(tmpdir(), "hw-imp-"));
    try {
      const f = join(dir, "a.png.import");
      writeFileSync(f, IMPORT("compress/mode=2\nmipmaps/generate=false\nprocess/fix_alpha_border=true"));
      expect(fixImport(f, "beasts/beast_ph_01/beast_ph_01__portrait.png")).toBe(true);
      const out = readFileSync(f, "utf8");
      expect(out).toMatch(/^compress\/mode=0$/m);
      expect(out).toMatch(/^mipmaps\/generate=true$/m);
      expect(out).toMatch(/^process\/premult_alpha=false$/m);
      expect(out).toMatch(/^process\/fix_alpha_border=true$/m);
      expect(checkImport(out, "beasts/beast_ph_01/beast_ph_01__portrait.png")).toEqual([]);
      expect(fixImport(f, "beasts/beast_ph_01/beast_ph_01__portrait.png")).toBe(false);
    } finally { rmSync(dir, { recursive: true, force: true }); }
  });
});

describe("validateAssets with rigs and imports", () => {
  const B = "beasts/beast_ph_01/beast_ph_01";
  const rig = RIG.replace('name="beast_ph_99"', 'name="beast_ph_01"');
  it("checks the rig and the import file of a Beast, and can fix imports", () => {
    const files = {
      "_licenses.md": "beast_ph_01__rig.tscn beast_ph_01__portrait.png",
      [`${B}__rig.tscn`]: rig.replace("length = 2.5", "length = 9"),
      [`${B}__portrait.png`]: png(512, 512),
      [`${B}__portrait.png.import`]: IMPORT("compress/mode=0\nmipmaps/generate=false\nprocess/premult_alpha=false"),
    };
    const dir = assetsDir(files);
    const r = validateAssets(dir, DATA);
    const m = r.errors.map((e) => `${e.file}: ${e.message}`).join("\n");
    expect(m).toMatch(/__rig\.tscn: clip "idle" is 9s long/);
    expect(m).toMatch(/portrait\.png\.import: mipmaps\/generate must be true/);
    const fixed = validateAssets(dir, DATA, { fixImports: true });
    expect(fixed.errors.map((e) => e.file).join()).not.toMatch(/\.import/);
    expect(validateAssets(dir, DATA).errors.map((e) => e.file).join()).not.toMatch(/\.import/);
  });
});
