// Usage: node tools/validate_assets/cli.ts [--assets <dir>] [--data <dir>]   (exit 1 on any error; warnings never fail)
import { join, resolve } from "node:path";
import { validateAssets } from "./validate.ts";

const args = process.argv.slice(2);
const opt = (name: string, def: string) => { const i = args.indexOf(name); return resolve(i >= 0 && args[i + 1] ? args[i + 1]! : def); };
const root = join(import.meta.dirname, "..", "..");
const r = validateAssets(opt("--assets", join(root, "client", "assets")), opt("--data", join(root, "data")), { fixImports: args.includes("--fix-imports") });
for (const w of r.warnings) console.log(`WARN  ${w.file || "-"}: ${w.message}`);
for (const e of r.errors) console.log(`ERROR ${e.file}: ${e.message}`);
console.log(`validate_assets: ${r.filesChecked} file(s), ${r.errors.length} error(s), ${r.warnings.length} warning(s)`);
process.exit(r.errors.length > 0 ? 1 : 0);
