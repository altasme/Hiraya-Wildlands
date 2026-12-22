// Usage: node tools/validate_world/cli.ts [--package <file>]   (exit 1 on any error)
import { join, resolve } from "node:path";
import { HUB_PACKAGE, loadHubInputs, validateWorld } from "./validate.ts";

const a = process.argv.slice(2);
const i = a.indexOf("--package");
const root = resolve(join(import.meta.dirname, "..", ".."));
const r = validateWorld(loadHubInputs(root, i >= 0 && a[i + 1] ? resolve(a[i + 1]!) : HUB_PACKAGE));
for (const p of r.passed) console.log(`ok    ${p}`);
for (const e of r.errors) console.log(`ERROR ${e.rule}: ${e.message}`);
console.log(`validate_world: ${r.passed.length} check group(s) passed, ${r.errors.length} error(s)`);
process.exit(r.errors.length > 0 ? 1 : 0);
