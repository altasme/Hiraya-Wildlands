// Usage: node tools/check_handoff/cli.ts [--base <ref>] [--head <ref>] [--repo <dir>]
// Checks the files changed between merge-base(base, head) and head. Defaults: base origin/main, head HEAD.
// Exit 0 = ok, 1 = a department changed its files without its handoff file, 2 = could not read git.
import { execFileSync } from "node:child_process";
import { checkHandoff, formatViolation } from "./check.ts";

function arg(name: string, fallback: string): string {
  const i = process.argv.indexOf(name);
  return i >= 0 && process.argv[i + 1] ? process.argv[i + 1]! : fallback;
}
const base = arg("--base", "origin/main");
const head = arg("--head", "HEAD");
const repo = arg("--repo", process.cwd());

let changed: string[];
try {
  const out = execFileSync("git", ["diff", "--name-only", "-z", `${base}...${head}`], { cwd: repo, encoding: "utf8", stdio: ["ignore", "pipe", "pipe"] });
  changed = out.split("\0").filter((p) => p !== "");
} catch (err) {
  const e = err as { stderr?: string; message: string };
  console.error(`check_handoff: cannot diff ${base}...${head} in ${repo}: ${(e.stderr ?? e.message).trim()}`);
  console.error("In CI the checkout needs fetch-depth: 0.");
  process.exit(2);
}

const result = checkHandoff(changed);
console.log(`check_handoff: ${changed.length} file(s) changed in ${base}...${head}`);
for (const v of result.violations) console.log(`ERROR ${formatViolation(v)}`);
if (result.ok) console.log("check_handoff: ok");
process.exit(result.ok ? 0 : 1);
