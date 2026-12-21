// Godot .import settings per asset category (asset_spec §1). Godot writes these files when it imports a texture; they are
// committed next to the PNG. validate checks them; fixImports rewrites the wanted keys in place (it never creates a file).
import { readFileSync, writeFileSync } from "node:fs";

export type ImportKey = "compress/mode" | "mipmaps/generate" | "process/premult_alpha";
/** Wanted values for a PNG at `rel` (path inside client/assets), or null when the spec says nothing. */
export function wantedImport(rel: string): Partial<Record<ImportKey, string>> | null {
  const top = rel.replace(/^_placeholder\//, "").split("/")[0];
  const want: Partial<Record<ImportKey, string>> = { "compress/mode": "0", "process/premult_alpha": "false" };   // lossless, straight alpha
  if (top === "beasts" || top === "world") want["mipmaps/generate"] = "true";     // scaled painted art
  else if (top === "ui") want["mipmaps/generate"] = "false";                       // drawn 1:1
  return want;
}

function paramsOf(text: string): Map<string, string> {
  const m = new Map<string, string>();
  let inParams = false;
  for (const line of text.split(/\r?\n/)) {
    if (line.startsWith("[")) { inParams = line.trim() === "[params]"; continue; }
    const eq = line.indexOf("=");
    if (inParams && eq > 0) m.set(line.slice(0, eq).trim(), line.slice(eq + 1).trim());
  }
  return m;
}

/** Problems with an .import file's settings. Empty list = fine. */
export function checkImport(text: string, rel: string): string[] {
  if (!/^importer="texture"/m.test(text)) return [];
  const want = wantedImport(rel);
  if (!want) return [];
  const have = paramsOf(text);
  return Object.entries(want).flatMap(([k, v]) => (have.get(k) === v ? [] : [`${k} must be ${v}, is ${have.get(k) ?? "unset"} (asset_spec §1)`]));
}

/** Sets the wanted keys in an .import file. Returns true if the file changed. */
export function fixImport(path: string, rel: string): boolean {
  const text = readFileSync(path, "utf8");
  const want = wantedImport(rel);
  if (!want || !/^importer="texture"/m.test(text)) return false;
  let next = text;
  for (const [k, v] of Object.entries(want)) {
    const re = new RegExp(`^${k.replace("/", "\\/")}=.*$`, "m");
    next = re.test(next) ? next.replace(re, `${k}=${v}`) : next.replace(/^\[params\]\r?\n/m, `[params]\n\n${k}=${v}\n`);
  }
  if (next === text) return false;
  writeFileSync(path, next);
  return true;
}
