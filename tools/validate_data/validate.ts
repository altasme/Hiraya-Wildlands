// tools/validate_data (ENG-002b): checks /data against /data/_schema and cross-file rules.
// Reports file + JSON path per problem (R-DES-001). Pure library; cli.ts does the printing.
import { readdirSync, readFileSync } from "node:fs";
import { join } from "node:path";
import { Ajv2020 } from "ajv/dist/2020.js";
import type { ErrorObject } from "ajv/dist/2020.js";
import { checkHarvest, checkReferral, checkTaming, checkWithdrawal, type Mismatch } from "./ca_values.ts";

export interface Issue { file: string; path: string; message: string }
export interface Report { errors: Issue[]; warnings: Issue[]; filesChecked: number }

const SCHEMA_BASE = "https://hiraya-wildlands.local/schema/";

interface Rule {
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

/** data-relative path (posix) -> rule. Entry types (beasts, cards, ...) are added by ENG-002c. */
const FILE_RULES: Record<string, Rule> = {
  "elements/attack_table.json": { schema: "attack_table.schema.json", warn: attackTableReciprocity },
  "economy/taming.json": { schema: "economy.schema.json#/$defs/taming", ca: checkTaming },
  "economy/harvest.json": { schema: "economy.schema.json#/$defs/harvest", ca: checkHarvest },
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

export function validateData(dataDir: string): Report {
  const report: Report = { errors: [], warnings: [], filesChecked: 0 };
  let ajv: Ajv2020;
  try {
    ajv = loadSchemas(join(dataDir, "_schema"));
  } catch (err) {
    report.errors.push({ file: "data/_schema", path: "", message: `schemas do not compile: ${(err as Error).message}` });
    return report;
  }

  for (const rel of listJson(dataDir).sort()) {
    const file = `data/${rel}`;
    report.filesChecked++;
    const rule = FILE_RULES[rel];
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
      for (const e of validate.errors ?? []) report.errors.push({ file, path: e.instancePath, message: describe(e) });
      continue; // value checks assume a well-formed document
    }
    for (const m of rule.ca?.(doc) ?? []) report.errors.push({ file, ...m });
    for (const m of rule.warn?.(doc) ?? []) report.warnings.push({ file, ...m });
  }
  return report;
}
