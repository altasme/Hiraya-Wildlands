// Usage: node tools/validate_data/cli.ts [--data <dir>]   (exit 1 on any error; warnings never fail)
import { join, resolve } from "node:path";
import { validateData } from "./validate.ts";

const args = process.argv.slice(2);
const i = args.indexOf("--data");
const dataDir = resolve(i >= 0 && args[i + 1] ? args[i + 1]! : join(import.meta.dirname, "..", "..", "data"));

const r = validateData(dataDir);
for (const w of r.warnings) console.log(`WARN  ${w.file} ${w.path || "/"}: ${w.message}`);
for (const e of r.errors) console.log(`ERROR ${e.file} ${e.path || "/"}: ${e.message}`);
console.log(`validate_data: ${r.filesChecked} file(s), ${r.errors.length} error(s), ${r.warnings.length} warning(s)`);
process.exit(r.errors.length > 0 ? 1 : 0);
