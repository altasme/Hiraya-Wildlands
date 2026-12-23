// tools/validate_data (ENG-002b): checks /data against /data/_schema and cross-file rules.
// Reports file + JSON path per problem (R-DES-001). Pure library; cli.ts does the printing.
import { readdirSync, readFileSync } from "node:fs";
import { join } from "node:path";
import { Ajv2020 } from "ajv/dist/2020.js";
import type { ErrorObject } from "ajv/dist/2020.js";
import {
  checkCombatParams, checkHarvest, checkItem, checkReferral, checkSku, checkTaming, checkWithdrawal,
  type Mismatch,
} from "./ca_values.ts";

export interface Issue { file: string; path: string; message: string }
export interface Report { errors: Issue[]; warnings: Issue[]; filesChecked: number }

const SCHEMA_BASE = "https://hiraya-wildlands.local/schema/";

type EntryType = "beast" | "card" | "status" | "habitat" | "item" | "sku" | "region" | "npc" | "poi";

interface Rule {
  entry?: EntryType; // one file per entry: file name must equal the entry id
  schema: string; // file name in data/_schema, optionally with #/$defs/x
  ca?: (doc: unknown) => Mismatch[]; // CLIENT-APPROVED value check -> errors
  warn?: (doc: unknown) => Mismatch[]; // advisory
}

const ELEMENTS = [
  "elem_pyro", "elem_aqua", "elem_terra", "elem_volt", "elem_aero", "elem_cryo",
  "elem_umbra", "elem_lux", "elem_arcane", "elem_venom", "elem_flora", "elem_mecha",
] as const;

type Obj = Record<string, unknown>;
const obj = (v: unknown): Obj => (v !== null && typeof v === "object" ? (v as Obj) : {});

// GDD §7.2: if A is strong against B (A->B = 125), B attacking A is resisted (80), unless mutual (Umbra/Lux, CA).
function attackTableReciprocity(doc: unknown): Mismatch[] {
  const out: Mismatch[] = [];
  const matrix = obj(obj(doc)["matrix"]);
  for (const a of ELEMENTS) {
    for (const b of ELEMENTS) {
      if (a === b) continue;
      const ab = obj(matrix[a])[b];
      const ba = obj(matrix[b])[a];
      if (ab === 125 && ba !== 80 && ba !== 125) {
        out.push({ path: `/matrix/${b}/${a}`, message: `is ${JSON.stringify(ba)} but ${a} is strong against ${b}, so GDD §7.2 expects 80 (or 125 if mutual, as Umbra/Lux)` });
      }
    }
  }
  return out;
}

function conversionNotice(doc: unknown): Mismatch[] {
  return obj(doc)["be_to_php"] === null
    ? [{ path: "/be_to_php", message: "not configured (Q-E1): withdrawals return not_configured" }]
    : [];
}

function referralNotice(doc: unknown): Mismatch[] {
  const d = obj(doc);
  return ["commission_basis", "payout_currency", "settlement_days", "withdrawal_threshold_centavos"]
    .filter((k) => d[k] === undefined || d[k] === null)
    .map((k) => ({ path: `/${k}`, message: "not configured (Q-R1..R4): referral commissions use the documented interim until the client answers" }));
}

/** Entry types live in plural folders: data/<folder>/<id>.json (D-ENG-012). */
const ENTRY_FOLDERS: Record<string, Rule> = {
  beasts: { entry: "beast", schema: "beast.schema.json" },
  cards: { entry: "card", schema: "card.schema.json" },
  statuses: { entry: "status", schema: "status.schema.json" },
  habitats: { entry: "habitat", schema: "habitat.schema.json" },
  regions: { entry: "region", schema: "region.schema.json" },
  npcs: { entry: "npc", schema: "npc.schema.json" },
  pois: { entry: "poi", schema: "poi.schema.json" },
  items: { entry: "item", schema: "item.schema.json", ca: checkItem },
  skus: { entry: "sku", schema: "sku.schema.json", ca: checkSku },
};

/** data-relative path (posix) -> rule for single-file documents. */
const FILE_RULES: Record<string, Rule> = {
  "combat/params.json": { schema: "combat_params.schema.json", ca: checkCombatParams },
  "elements/attack_table.json": { schema: "attack_table.schema.json", warn: attackTableReciprocity },
  "economy/taming.json": { schema: "economy.schema.json#/$defs/taming", ca: checkTaming },
  "economy/harvest.json": { schema: "economy.schema.json#/$defs/harvest", ca: checkHarvest },
  "economy/recovery.json": { schema: "economy.schema.json#/$defs/recovery" },
  "onboarding/onboarding_vs1.json": { schema: "onboarding.schema.json" },
  "economy/starter_kit.json": { schema: "economy.schema.json#/$defs/starter_kit" },
  "economy/starter_kit_demo.json": { schema: "economy.schema.json#/$defs/starter_kit" },
  "economy/withdrawal.json": { schema: "economy.schema.json#/$defs/withdrawal", ca: checkWithdrawal },
  "economy/conversion.json": { schema: "economy.schema.json#/$defs/conversion", warn: conversionNotice },
  "economy/referral.json": { schema: "economy.schema.json#/$defs/referral", ca: checkReferral, warn: referralNotice },
};

function listJson(dir: string, rel = ""): string[] {
  return readdirSync(join(dir, rel), { withFileTypes: true }).flatMap((e) => {
    const r = rel === "" ? e.name : `${rel}/${e.name}`;
    if (e.isDirectory()) return e.name === "_schema" ? [] : listJson(dir, r);
    return e.name.endsWith(".json") ? [r] : [];
  });
}

function describe(e: ErrorObject): string {
  const p = e.params as Record<string, unknown>;
  switch (e.keyword) {
    case "enum": return `${e.message ?? "must be one of"}: ${JSON.stringify(p["allowedValues"])}`;
    case "const": return `must equal ${JSON.stringify(p["allowedValue"])}`;
    case "additionalProperties": return `unknown field "${String(p["additionalProperty"])}"`;
    case "required": return `missing required field "${String(p["missingProperty"])}"`;
    case "false schema": return "this field is not allowed here";
    case "propertyNames": return `field name "${String(p["propertyName"])}" is not allowed`;
    default: return e.message ?? e.keyword;
  }
}

export function loadSchemas(schemaDir: string): Ajv2020 {
  const ajv = new Ajv2020({ allErrors: true, strict: true });
  for (const f of readdirSync(schemaDir).filter((n) => n.endsWith(".schema.json")).sort()) {
    ajv.addSchema(JSON.parse(readFileSync(join(schemaDir, f), "utf8")) as object);
  }
  return ajv;
}

interface Loaded { rel: string; file: string; doc: Obj; entry?: EntryType }

function ruleFor(rel: string): Rule | undefined {
  const fixed = FILE_RULES[rel];
  if (fixed) return fixed;
  const m = /^([a-z]+)\/[^/]+\.json$/.exec(rel);
  return m ? ENTRY_FOLDERS[m[1]!] : undefined;
}

export function validateData(dataDir: string): Report {
  const report: Report = { errors: [], warnings: [], filesChecked: 0 };
  let ajv: Ajv2020;
  try {
    ajv = loadSchemas(join(dataDir, "_schema"));
  } catch (err) {
    report.errors.push({ file: "data/_schema", path: "", message: `schemas do not compile: ${(err as Error).message}` });
    return report;
  }

  const loaded: Loaded[] = [];
  for (const rel of listJson(dataDir).sort()) {
    const file = `data/${rel}`;
    report.filesChecked++;
    const rule = ruleFor(rel);
    if (!rule) {
      report.errors.push({ file, path: "", message: "no schema is registered for this path (check the folder and file name, or ask ENG for a new data type)" });
      continue;
    }
    let doc: unknown;
    try {
      doc = JSON.parse(readFileSync(join(dataDir, rel), "utf8"));
    } catch (err) {
      report.errors.push({ file, path: "", message: `invalid JSON: ${(err as Error).message}` });
      continue;
    }
    const validate = ajv.getSchema(SCHEMA_BASE + rule.schema);
    if (!validate) {
      report.errors.push({ file, path: "", message: `internal: schema ${rule.schema} not found` });
      continue;
    }
    if (!validate(doc)) {
      // "if" errors only say that a then/else branch failed; the branch already reported the specific problem.
      for (const e of validate.errors ?? []) if (e.keyword !== "if") report.errors.push({ file, path: e.instancePath, message: describe(e) });
      continue; // value checks assume a well-formed document
    }
    if (rule.entry) {
      const fileId = rel.slice(rel.lastIndexOf("/") + 1, -".json".length);
      if (obj(doc)["id"] !== fileId) {
        report.errors.push({ file, path: "/id", message: `is ${JSON.stringify(obj(doc)["id"])} but the file name says "${fileId}"; they must match` });
        continue;
      }
    }
    for (const m of rule.ca?.(doc) ?? []) report.errors.push({ file, ...m });
    for (const m of rule.warn?.(doc) ?? []) report.warnings.push({ file, ...m });
    const item: Loaded = { rel, file, doc: obj(doc) };
    if (rule.entry) item.entry = rule.entry;
    loaded.push(item);
  }
  crossCheck(loaded, report);
  return report;
}

// ---- region rules (ENG-013a): rectangles stay inside the map, zones do not overlap, the spawn is walkable ----------------------
type RectT = [number, number, number, number];
function regionChecks(
  l: Loaded, habitats: Map<string, Loaded>,
  err: (l: Loaded, path: string, message: string) => void, warn: (l: Loaded, path: string, message: string) => void,
): void {
  const d = l.doc;
  const [w, h] = d["size"] as [number, number];
  const inMap = (r: RectT) => r[0] + r[2] <= w && r[1] + r[3] <= h;
  const has = (r: RectT, x: number, y: number) => x >= r[0] && y >= r[1] && x < r[0] + r[2] && y < r[1] + r[3];
  const zones = d["habitat_zones"] as Array<{ habitat: string; rects: RectT[] }>;
  const blocked = d["blocked"] as RectT[];
  const gates = d["gates"] as Array<{ id: string; rect: RectT }>;
  zones.forEach((z, i) => {
    if (habitats.size === 0) warn(l, `/habitat_zones/${i}/habitat`, `habitat "${z.habitat}" cannot be checked yet: no habitat files exist`);
    else if (!habitats.has(z.habitat)) err(l, `/habitat_zones/${i}/habitat`, `habitat "${z.habitat}" does not exist`);
    z.rects.forEach((r, j) => { if (!inMap(r)) err(l, `/habitat_zones/${i}/rects/${j}`, `reaches outside the ${w} x ${h} map`); });
  });
  blocked.forEach((r, i) => { if (!inMap(r)) err(l, `/blocked/${i}`, `reaches outside the ${w} x ${h} map`); });
  gates.forEach((g, i) => { if (!inMap(g.rect)) err(l, `/gates/${i}/rect`, `reaches outside the ${w} x ${h} map`); });
  const gateIds = new Set<string>();
  gates.forEach((g, i) => { if (gateIds.has(g.id)) err(l, `/gates/${i}/id`, `gate "${g.id}" is listed twice`); gateIds.add(g.id); });
  const zoneAt = (x: number, y: number) => zones.filter((z) => z.rects.some((r) => has(r, x, y)));
  let overlap = false;
  for (let y = 0; y < h && !overlap; y++) for (let x = 0; x < w; x++) if (zoneAt(x, y).length > 1) { err(l, "/habitat_zones", `two habitat zones overlap at tile (${x}, ${y}); a tile has one habitat`); overlap = true; break; }
  const [sx, sy] = d["spawn"] as [number, number];
  if (sx >= w || sy >= h) err(l, "/spawn", "is outside the map");
  else {
    if (blocked.some((r) => has(r, sx, sy)) || gates.some((g) => has(g.rect, sx, sy))) err(l, "/spawn", "is on a blocked or gated tile");
    if (zoneAt(sx, sy).length > 0) warn(l, "/spawn", "is inside a habitat zone: a new Tamer could meet a wild Beast on the first step");
  }
}

// ---- NPC and POI rules (ENG-014): placed on walkable tiles of an existing region, rosters follow the Beast files ------------------
type Err = (l: Loaded, path: string, message: string) => void;
function walkable(region: Loaded, x: number, y: number): "outside" | "blocked" | "ok" {
  const [w, h] = region.doc["size"] as [number, number];
  if (x >= w || y >= h) return "outside";
  const hit = (r: RectT) => x >= r[0] && y >= r[1] && x < r[0] + r[2] && y < r[1] + r[3];
  const blocked = region.doc["blocked"] as RectT[];
  const gates = region.doc["gates"] as Array<{ rect: RectT }>;
  return blocked.some(hit) || gates.some((g) => hit(g.rect)) ? "blocked" : "ok";
}
function placeCheck(l: Loaded, path: string, tile: [number, number], regions: Map<string, Loaded>, err: Err): void {
  const region = regions.get(String(l.doc["region"]));
  if (!region) { if (regions.size > 0) err(l, "/region", `region "${String(l.doc["region"])}" does not exist`); return; }
  const w = walkable(region, tile[0], tile[1]);
  if (w === "outside") err(l, path, `(${tile[0]}, ${tile[1]}) is outside the map`);
  else if (w === "blocked") err(l, path, `(${tile[0]}, ${tile[1]}) is on a blocked or gated tile`);
}
function npcChecks(l: Loaded, regions: Map<string, Loaded>, beasts: Map<string, Loaded>, levelCap: number | undefined, err: Err, warn: Err): void {
  const d = l.doc;
  placeCheck(l, "/pos", d["pos"] as [number, number], regions, err);
  const patrol = d["patrol"] as { route: Array<[number, number]> } | undefined;
  if (patrol) {
    patrol.route.forEach((t, i) => {
      placeCheck(l, `/patrol/route/${i}`, t, regions, err);
      const n = patrol.route[(i + 1) % patrol.route.length]!;
      if (Math.abs(n[0] - t[0]) + Math.abs(n[1] - t[1]) !== 1) err(l, `/patrol/route/${i}`, `the next tile (${n[0]}, ${n[1]}) is not one step away (the route is a loop, so the last tile must be next to the first)`);
    });
    const p = d["pos"] as [number, number];
    if (patrol.route[0]![0] !== p[0] || patrol.route[0]![1] !== p[1]) err(l, "/pos", "must be the first tile of the patrol route");
  }
  const slots = new Set<string>();
  (d["roster"] as Array<{ beast: string; level: number; slot: string; cards: string[] }>).forEach((r, i) => {
    if (slots.has(r.slot)) err(l, `/roster/${i}/slot`, `slot "${r.slot}" is used twice`);
    slots.add(r.slot);
    if (levelCap !== undefined && r.level > levelCap) err(l, `/roster/${i}/level`, `is above level_cap ${levelCap}`);
    const b = beasts.get(r.beast);
    if (!b) { if (beasts.size > 0) err(l, `/roster/${i}/beast`, `beast "${r.beast}" does not exist`); return; }
    const owned = new Map((b.doc["cards"] as Array<{ id: string; unlock_level: number }>).map((c) => [c.id, c.unlock_level]));
    r.cards.forEach((c, j) => {
      const unlock = owned.get(c);
      if (unlock === undefined) err(l, `/roster/${i}/cards/${j}`, `${r.beast} has no card "${c}"`);
      else if (unlock > r.level) err(l, `/roster/${i}/cards/${j}`, `"${c}" unlocks at level ${unlock}, but the Beast is level ${r.level}`);
    });
    if (new Set(r.cards).size !== r.cards.length) err(l, `/roster/${i}/cards`, "lists a card twice");
  });
  if (d["challenges_on_sight"] === false && d["sight_range"] !== undefined) warn(l, "/sight_range", "has no effect: this NPC does not challenge on sight");
}
function poiChecks(l: Loaded, regions: Map<string, Loaded>, beasts: Map<string, Loaded>, err: Err): void {
  placeCheck(l, "/pos", l.doc["pos"] as [number, number], regions, err);
  const o = l.doc["outcome"] as { beast: string };
  if (!beasts.has(o.beast) && beasts.size > 0) err(l, "/outcome/beast", `beast "${o.beast}" does not exist`);
}

// ---- cross-file rules (ENG-002c) -------------------------------------------------------------
function crossCheck(loaded: Loaded[], report: Report): void {
  const of = (t: EntryType) => loaded.filter((l) => l.entry === t);
  const ids = (t: EntryType) => new Set(of(t).map((l) => String(l.doc["id"])));
  const beasts = new Map(of("beast").map((l) => [String(l.doc["id"]), l]));
  const habitats = new Map(of("habitat").map((l) => [String(l.doc["id"]), l]));
  const cardIds = ids("card"), statusIds = ids("status"), itemIds = ids("item");
  const params = loaded.find((l) => l.rel === "combat/params.json")?.doc;
  const levelCap = typeof params?.["level_cap"] === "number" ? params["level_cap"] : undefined;

  const err = (l: Loaded, path: string, message: string) => report.errors.push({ file: l.file, path, message });
  const warn = (l: Loaded, path: string, message: string) => report.warnings.push({ file: l.file, path, message });
  // A dangling reference is an error, but only once the target type exists at all, so DES can add types in any order.
  const ref = (l: Loaded, path: string, target: string, known: Set<string>, what: string) => {
    if (known.size === 0) warn(l, path, `${what} "${target}" cannot be checked yet: no ${what} files exist`);
    else if (!known.has(target)) err(l, path, `${what} "${target}" does not exist`);
  };

  if (params) {
    const n = (k: string) => params[k] as number;
    if (n("variance_min") > n("variance_max")) report.errors.push({ file: "data/combat/params.json", path: "/variance_min", message: "must not exceed variance_max" });
    if (n("capture_min") > n("capture_max")) report.errors.push({ file: "data/combat/params.json", path: "/capture_min", message: "must not exceed capture_max" });
    if (n("active_slots") > n("party_size")) report.errors.push({ file: "data/combat/params.json", path: "/active_slots", message: "must not exceed party_size" });
    if (n("starting_ap") > n("max_ap")) report.errors.push({ file: "data/combat/params.json", path: "/starting_ap", message: "must not exceed max_ap" });
  }

  for (const l of of("beast")) {
    const d = l.doc, id = String(d["id"]);
    const art = obj(d["art"]);
    for (const k of ["rig", "portrait", "card"] as const) {
      if (art[k] !== `${id}__${k}`) err(l, `/art/${k}`, `must be "${id}__${k}" (ART asset naming)`);
    }
    (d["habitats"] as string[]).forEach((h, i) => ref(l, `/habitats/${i}`, h, new Set(habitats.keys()), "habitat"));
    const cards = d["cards"] as Array<{ id: string; unlock_level: number }>;
    const seen = new Set<string>();
    cards.forEach((c, i) => {
      ref(l, `/cards/${i}/id`, c.id, cardIds, "card");
      if (seen.has(c.id)) err(l, `/cards/${i}/id`, `card "${c.id}" is listed twice`);
      seen.add(c.id);
      if (levelCap !== undefined && c.unlock_level > levelCap) err(l, `/cards/${i}/unlock_level`, `is above level_cap ${levelCap}, so the card could never unlock`);
    });
    if (!cards.some((c) => c.unlock_level === 1)) warn(l, "/cards", "no card unlocks at level 1: a new Beast would only have Basic Attack and Defend");
    for (const h of d["habitats"] as string[]) {
      const hab = habitats.get(h);
      if (hab && !(hab.doc["species"] as Array<{ beast: string }>).some((s) => s.beast === id)) warn(l, "/habitats", `lists ${h}, but ${h} does not list ${id} as a species`);
    }
  }

  for (const l of of("habitat")) {
    const d = l.doc, id = String(d["id"]);
    const range = d["level_range"] as number[];
    if (range[0]! > range[1]!) err(l, "/level_range", "minimum is above maximum");
    if (levelCap !== undefined && range[1]! > levelCap) err(l, "/level_range/1", `is above level_cap ${levelCap}`);
    const weights = d["rarity_weights"] as Record<string, number>;
    const present = new Set<string>();
    const seen = new Set<string>();
    (d["species"] as Array<{ beast: string }>).forEach((s, i) => {
      if (seen.has(s.beast)) err(l, `/species/${i}/beast`, `"${s.beast}" is listed twice`);
      seen.add(s.beast);
      const b = beasts.get(s.beast);
      if (!b) { ref(l, `/species/${i}/beast`, s.beast, new Set(beasts.keys()), "beast"); return; }
      const rarity = String(b.doc["rarity"]);
      present.add(rarity);
      if ((weights[rarity] ?? 0) === 0) err(l, `/species/${i}/beast`, `${s.beast} is ${rarity} but rarity_weights.${rarity} is 0, so it can never appear`);
      if (!(b.doc["habitats"] as string[]).includes(id)) warn(l, `/species/${i}/beast`, `${s.beast} does not list ${id} in its habitats`);
    });
    if (beasts.size > 0) {
      for (const [r, w] of Object.entries(weights)) {
        if (w > 0 && !present.has(r)) err(l, `/rarity_weights/${r}`, `is ${w} but no ${r} species is listed; a ${r} roll would find no Beast`);
      }
    }
  }

  for (const l of of("region")) regionChecks(l, habitats, err, warn);
  const regions = new Map(of("region").map((l) => [String(l.doc["id"]), l]));
  for (const l of of("npc")) npcChecks(l, regions, beasts, levelCap, err, warn);
  for (const l of of("poi")) poiChecks(l, regions, beasts, err);
  const onboarding = loaded.find((l) => l.rel === "onboarding/onboarding_vs1.json");
  if (onboarding) {
    const g = onboarding.doc["guided_fight"] as { habitat: string; level: number; by_starter: Record<string, string> };
    const hab = habitats.get(g.habitat);
    if (!hab && habitats.size > 0) err(onboarding, "/guided_fight/habitat", `habitat "${g.habitat}" does not exist`);
    const range = hab?.doc["level_range"] as [number, number] | undefined;
    if (range && (g.level < range[0] || g.level > range[1])) warn(onboarding, "/guided_fight/level", `level ${g.level} is outside ${g.habitat}'s level_range ${range[0]}-${range[1]}`);
    for (const [starter, wild] of Object.entries(g.by_starter)) {
      const sb = beasts.get(starter), wb = beasts.get(wild);
      if (beasts.size > 0 && !sb) err(onboarding, `/guided_fight/by_starter/${starter}`, `beast "${starter}" does not exist`);
      else if (sb && sb.doc["starter"] !== true) err(onboarding, `/guided_fight/by_starter/${starter}`, `${starter} is not a starter`);
      if (beasts.size > 0 && !wb) err(onboarding, `/guided_fight/by_starter/${starter}`, `beast "${wild}" does not exist`);
      else if (wb && hab && !(hab.doc["species"] as Array<{ beast: string }>).some((x) => x.beast === wild)) warn(onboarding, `/guided_fight/by_starter/${starter}`, `${wild} is not a species of ${g.habitat}`);
    }
    const starters = [...beasts.values()].filter((b) => b.doc["starter"] === true).map((b) => String(b.doc["id"]));
    for (const st of starters) if (!(st in g.by_starter)) err(onboarding, "/guided_fight/by_starter", `starter ${st} has no guided encounter`);
    const band = onboarding.doc["early_band"] as { level_min: number; level_max: number };
    if (band.level_min > band.level_max) err(onboarding, "/early_band", "level_min is above level_max");
  }
  // A gate whose flag nothing can ever set is a closed door for good.
  const settable = new Set(of("npc").map((l) => (l.doc["on_defeat"] as { set_flag?: string } | undefined)?.set_flag).filter((f): f is string => typeof f === "string"));
  for (const l of of("region")) {
    (l.doc["gates"] as Array<{ id: string; requires_flag: string }>).forEach((g, i) => { if (!settable.has(g.requires_flag)) warn(l, `/gates/${i}/requires_flag`, `no NPC sets ${g.requires_flag} when defeated, so gate ${g.id} cannot open yet (quests may set it later)`); });
  }

  for (const l of of("card")) {
    (l.doc["effects"] as Array<{ type: string; status?: string }> | undefined)?.forEach((e, i) => {
      if (e.type === "status" && e.status) ref(l, `/effects/${i}/status`, e.status, statusIds, "status");
    });
  }
  for (const l of of("sku")) {
    const g = l.doc["grants_item"];
    if (typeof g === "string") ref(l, "/grants_item", g, itemIds, "item");
  }
}
