// tools/validate_assets (ENG-012a): checks client/assets against documentation/art/asset_spec.md (ART-002 v0.1, PROPOSED).
// Errors = a MUST of the spec that a script can check; warnings = missing or unverifiable things. `_placeholder/` is the
// fallback for a missing final (spec §9). Rig scenes are checked by rigs.ts, texture import settings by imports.ts (ENG-012b).
import { existsSync, readdirSync, readFileSync, statSync } from "node:fs";
import { basename, join, relative, sep } from "node:path";
import { checkImport, fixImport } from "./imports.ts";
import { checkRig } from "./rigs.ts";
import { borderIsTransparent, readAlpha, readPngInfo } from "./png.ts";

export interface Issue { file: string; message: string }
export interface Report { errors: Issue[]; warnings: Issue[]; filesChecked: number }

/** Rules per PNG kind (the part after `__`). `exact` = required size, `max` = longest side limit, `pad` = 4 px transparent border. */
interface KindRule { exact?: [number, number]; max?: number; pad?: boolean }
const NAME = /^[a-z0-9]+(?:_[a-z0-9]+)*__[a-z0-9]+(?:_[a-z0-9]+)*\.(png|tscn|tres)$/;
const SOURCE_EXT = new Set([".psd", ".kra", ".ase", ".aseprite", ".xcf", ".blend", ".zip", ".tif", ".tiff", ".clip", ".afphoto"]);
const GLOBAL_MAX = 2048;
const BEAST_FILES = ["rig.tscn", "parts.png", "portrait.png", "card.png"];

/** The rule for a PNG from its owner id and kind, or null for kinds the spec does not size. */
export function ruleFor(rel: string, owner: string, kind: string): KindRule {
  const inDir = (d: string) => rel.startsWith(d + "/");
  if (kind === "portrait") return { exact: [512, 512], pad: true };
  if (kind === "card") return { exact: [512, 720] };
  if (kind === "parts") return { max: GLOBAL_MAX, pad: true };
  if (kind === "icon") {
    if (owner.startsWith("elem_") || owner === "bc" || owner === "be") return { exact: [64, 64] };
    if (owner.startsWith("status_")) return { exact: [48, 48] };
    if (owner.startsWith("item_")) return { exact: [96, 96] };
    return {};
  }
  if (kind === "battle_bg") return { exact: [1920, 1080] };
  if (kind.startsWith("ground")) return { exact: [512, 512] };
  if (kind.startsWith("decor")) return { max: 1024, pad: true };
  if (inDir("vfx")) return { max: 256 };
  return {};
}

function walk(dir: string, out: string[] = []): string[] {
  for (const n of readdirSync(dir).sort()) {
    const p = join(dir, n);
    if (statSync(p).isDirectory()) walk(p, out); else out.push(p);
  }
  return out;
}

export function validateAssets(assetsDir: string, dataDir: string, opts: { fixImports?: boolean } = {}): Report {
  const errors: Issue[] = [], warnings: Issue[] = [];
  const err = (file: string, message: string) => errors.push({ file, message });
  const warn = (file: string, message: string) => warnings.push({ file, message });
  if (!existsSync(assetsDir)) { warn("", "no assets directory yet (nothing to check)"); return { errors, warnings, filesChecked: 0 }; }

  const beasts = new Set(readdirSync(join(dataDir, "beasts")).filter((f) => f.endsWith(".json")).map((f) => f.replace(/\.json$/, "")));
  const files = walk(assetsDir).map((p) => ({ abs: p, rel: relative(assetsDir, p).split(sep).join("/") }));
  const licenses = existsSync(join(assetsDir, "_licenses.md")) ? readFileSync(join(assetsDir, "_licenses.md"), "utf8") : null;
  const present = new Set(files.map((f) => f.rel));
  let checked = 0;

  for (const { abs, rel } of files) {
    const name = basename(rel);
    if (name.endsWith(".import")) {
      const pngRel = rel.slice(0, -".import".length);
      if (opts.fixImports && fixImport(abs, pngRel)) warn(rel, "import settings rewritten to match the spec");
      for (const m of checkImport(readFileSync(abs, "utf8"), pngRel)) err(rel, m);
      continue;
    }
    if (name === "_licenses.md" || name === ".gitkeep" || name.endsWith(".uid")) continue;
    if (rel.startsWith("_pipeline/")) continue;          // ART's build scripts for the art, not game assets
    checked++;
    // Shared effect textures (ART combat_vfx_spec §1): `vfx/textures/vfx_<name>.png`, white + alpha, not owned by a Beast.
    if (/^vfx\/textures\/vfx_[a-z0-9]+\.png$/.test(rel)) { if (licenses === null) warn(rel, `_licenses.md is missing, so the source and license of this asset are not recorded`); continue; }
    // UI font files (KI-ENG-039): `fonts/<name>.ttf`, not Beast art; the name must have a row in _licenses.md.
    if (/^fonts\/[a-z0-9_]+\.ttf$/.test(rel)) { if (licenses === null || !licenses.includes(rel)) err(rel, `fonts need a row in _licenses.md (source and licence)`); continue; }
    const ext = name.includes(".") ? name.slice(name.lastIndexOf(".")).toLowerCase() : "";
    if (SOURCE_EXT.has(ext)) { err(rel, `source or archive files do not belong under client/ (spec §1): keep them in art_source/ or outside the repo`); continue; }
    if (!NAME.test(name)) { err(rel, `name must be lowercase snake_case "<owner_id>__<kind>.<ext>" with a double underscore (spec §2)`); continue; }
    const [owner, kindExt] = [name.slice(0, name.indexOf("__")), name.slice(name.indexOf("__") + 2)];
    const kind = kindExt.replace(/\.[a-z]+$/, "");
    const isPlaceholder = rel.startsWith("_placeholder/");

    const parts = (isPlaceholder ? rel.slice("_placeholder/".length) : rel).split("/");
    if (parts[0] === "beasts") {
      if (parts.length !== 3) err(rel, `beast assets live in beasts/<beast_id>/ (spec §2)`);
      else {
        if (!beasts.has(parts[1]!)) err(rel, `folder "${parts[1]}" is not a Beast id in data/beasts`);
        if (owner !== parts[1]) err(rel, `file owner "${owner}" must equal its folder "${parts[1]}"`);
      }
    }

    if (!isPlaceholder && licenses !== null && !licenses.includes(name) && !licenses.includes(rel)) err(rel, `no row in _licenses.md (spec §2: one row per asset)`);
    if (!isPlaceholder && licenses === null) warn(rel, `_licenses.md is missing, so the source and license of this asset are not recorded`);

    if (name.endsWith("__rig.tscn")) for (const i of checkRig(readFileSync(abs, "utf8"), owner)) err(rel, i.message);
    if (ext === ".png") checkPng(abs, rel, owner, kind, err, warn);
  }

  // Completeness: every Beast needs rig, parts, portrait and card, final or placeholder (spec §9).
  for (const id of [...beasts].sort()) {
    const missing = BEAST_FILES.filter((k) => !present.has(`beasts/${id}/${id}__${k}`) && !present.has(`_placeholder/beasts/${id}/${id}__${k}`));
    if (missing.length) warn(`beasts/${id}`, `missing (no final, no placeholder): ${missing.join(", ")}`);
  }
  // Placeholders must match the final's size so swapping does not move anything (spec §9).
  for (const { abs, rel } of files) {
    if (!rel.startsWith("_placeholder/") || !rel.endsWith(".png")) continue;
    const finalRel = rel.slice("_placeholder/".length);
    if (!present.has(finalRel)) continue;
    const a = readPngInfo(readFileSync(abs)), b = readPngInfo(readFileSync(join(assetsDir, finalRel)));
    if (!("error" in a) && !("error" in b) && (a.width !== b.width || a.height !== b.height)) err(rel, `placeholder is ${a.width}x${a.height} but the final is ${b.width}x${b.height}`);
  }
  return { errors, warnings, filesChecked: checked };
}

function checkPng(abs: string, rel: string, owner: string, kind: string, err: (f: string, m: string) => void, warn: (f: string, m: string) => void): void {
  const buf = readFileSync(abs);
  const info = readPngInfo(buf);
  if ("error" in info) { err(rel, info.error); return; }
  if (info.bitDepth !== 8 || info.colorType !== 6) err(rel, `must be 8-bit RGBA (spec §1); this is bit depth ${info.bitDepth}, color type ${info.colorType}`);
  if (info.width > GLOBAL_MAX || info.height > GLOBAL_MAX) err(rel, `${info.width}x${info.height} is over the ${GLOBAL_MAX}x${GLOBAL_MAX} texture limit (spec §1)`);
  const rule = ruleFor(rel, owner, kind);
  if (rule.exact && (info.width !== rule.exact[0] || info.height !== rule.exact[1])) err(rel, `must be ${rule.exact[0]}x${rule.exact[1]} for "${kind}", is ${info.width}x${info.height}`);
  if (rule.max && Math.max(info.width, info.height) > rule.max) err(rel, `longest side must be at most ${rule.max}px for "${kind}", is ${Math.max(info.width, info.height)}`);
  if (rule.pad && info.bitDepth === 8 && info.colorType === 6) {
    const a = readAlpha(buf);
    if ("error" in a) warn(rel, `padding not checked: ${a.error}`);
    else if (!borderIsTransparent(a, 4)) err(rel, `needs 4 px of fully transparent padding at the edges (spec §1)`);
  }
}
