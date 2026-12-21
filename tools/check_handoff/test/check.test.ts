import { execFileSync, spawnSync } from "node:child_process";
import { mkdirSync, mkdtempSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { dirname, join } from "node:path";
import { afterEach, describe, expect, it } from "vitest";
import { checkHandoff, HANDOFF_FILE, ownerOf } from "../check.ts";

describe("ownerOf", () => {
  it.each([
    ["client/project.godot", "ENG"],
    ["client/src/battle/BattleEventPlayer.gd", "ENG"],
    ["client/test/smoke_test.gd", "ENG"],
    ["client/assets/beasts/beast_ph_vine/beast_ph_vine__rig.tscn", "ART"],
    ["documentation/art/asset_spec.md", "ART"],
    ["server/packages/core/src/index.ts", "ENG"],
    ["tools/validate_data/cli.ts", "ENG"],
    [".github/workflows/ci.yml", "ENG"],
    ["data/_schema/beast.schema.json", "ENG"],
    ["data/beasts/beast_ph_vine.json", "DES"],
    ["data/economy/taming.json", "DES"],
    ["data/_sources.md", "DES"],
    ["documentation/gdd/HIRAYA_WILDLANDS_GDD_v2.md", "DES"],
    ["documentation/design/combat_rules.md", "DES"],
    ["documentation/TECHNICAL_ARCHITECTURE.md", "ENG"],
    ["documentation/implementation_status.md", "ENG"],
    ["package.json", "ENG"],
    ["tsconfig.json", "ENG"],
    ["docker-compose.yml", "ENG"],
    ["server/apps/api/Dockerfile", "ENG"],
  ] as const)("%s is owned by %s", (path, dept) => {
    expect(ownerOf(path)).toBe(dept);
  });

  it.each([
    "documentation/handoff/art.md", "documentation/handoff/engineering.md", "documentation/handoff/design.md",
    "documentation/handoff/README.md", "documentation/decisions.md", "documentation/known_issues.md",
    "CLAUDE.md", "documentation/departments/ENGINEERING.md", "README.md",
  ])("%s needs no handoff entry", (path) => {
    expect(ownerOf(path)).toBeNull();
  });
});

describe("checkHandoff", () => {
  it("passes when nothing changed", () => {
    expect(checkHandoff([]).ok).toBe(true);
  });

  it("fails when ENG code changes without engineering.md", () => {
    const r = checkHandoff(["server/packages/core/src/index.ts", "tools/validate_data/validate.ts"]);
    expect(r.ok).toBe(false);
    expect(r.violations).toEqual([{ dept: "ENG", handoff: HANDOFF_FILE.ENG, files: ["server/packages/core/src/index.ts", "tools/validate_data/validate.ts"] }]);
  });

  it("passes when the department's handoff file changes with its files", () => {
    expect(checkHandoff(["server/packages/core/src/index.ts", HANDOFF_FILE.ENG]).ok).toBe(true);
    expect(checkHandoff(["data/economy/taming.json", HANDOFF_FILE.DES]).ok).toBe(true);
    expect(checkHandoff(["client/assets/x.png", HANDOFF_FILE.ART]).ok).toBe(true);
  });

  it("does not accept another department's handoff file", () => {
    const r = checkHandoff(["data/economy/taming.json", HANDOFF_FILE.ENG, HANDOFF_FILE.ART]);
    expect(r.violations.map((v) => v.dept)).toEqual(["DES"]);
  });

  it("reports every department that is missing its handoff file", () => {
    const r = checkHandoff(["client/assets/x.png", "data/beasts/beast_ph_a.json", "tools/a.ts"]);
    expect(r.violations.map((v) => v.dept)).toEqual(["ART", "ENG", "DES"]);
  });

  it("is only about handoff and shared files: handoff-only and decision-only changes pass", () => {
    expect(checkHandoff([HANDOFF_FILE.ART, HANDOFF_FILE.DES]).ok).toBe(true);
    expect(checkHandoff(["documentation/decisions.md", "documentation/known_issues.md", "CLAUDE.md"]).ok).toBe(true);
  });

  it("treats data/_schema as ENG and client/assets as ART", () => {
    expect(checkHandoff(["data/_schema/card.schema.json", HANDOFF_FILE.DES]).violations.map((v) => v.dept)).toEqual(["ENG"]);
    expect(checkHandoff(["client/assets/a.png", HANDOFF_FILE.ENG]).violations.map((v) => v.dept)).toEqual(["ART"]);
  });
});

describe("cli (real git repo)", () => {
  const dirs: string[] = [];
  afterEach(() => { for (const d of dirs.splice(0)) rmSync(d, { recursive: true, force: true }); });

  const CLI = join(import.meta.dirname, "..", "cli.ts");
  function repo(): string {
    const dir = mkdtempSync(join(tmpdir(), "hw-handoff-"));
    dirs.push(dir);
    git(dir, "init", "-q", "-b", "main");
    git(dir, "config", "user.email", "t@example.com");
    git(dir, "config", "user.name", "t");
    git(dir, "config", "commit.gpgsign", "false");
    commit(dir, { "README.md": "x" }, "base");
    return dir;
  }
  const git = (dir: string, ...args: string[]) => execFileSync("git", args, { cwd: dir, encoding: "utf8" });
  function commit(dir: string, files: Record<string, string>, msg: string): void {
    for (const [p, c] of Object.entries(files)) {
      mkdirSync(dirname(join(dir, p)), { recursive: true });
      writeFileSync(join(dir, p), c);
    }
    git(dir, "add", "-A");
    git(dir, "commit", "-q", "-m", msg);
  }
  const run = (dir: string, ...args: string[]) => spawnSync("node", [CLI, "--repo", dir, ...args], { encoding: "utf8" });

  it("exits 1 and names the missing handoff file when ENG paths change alone", () => {
    const dir = repo();
    git(dir, "checkout", "-q", "-b", "work");
    commit(dir, { "server/a.ts": "1" }, "code only");
    const r = run(dir, "--base", "main", "--head", "work");
    expect(r.status).toBe(1);
    expect(r.stdout).toContain("ENG-owned paths changed (1)");
    expect(r.stdout).toContain("documentation/handoff/engineering.md");
  });

  it("exits 0 when the handoff file changes in the same range, even in a later commit", () => {
    const dir = repo();
    git(dir, "checkout", "-q", "-b", "work");
    commit(dir, { "server/a.ts": "1" }, "code");
    commit(dir, { "documentation/handoff/engineering.md": "log" }, "handoff");
    expect(run(dir, "--base", "main", "--head", "work").status).toBe(0);
  });

  it("compares from the merge base, so changes already on main are ignored", () => {
    const dir = repo();
    git(dir, "checkout", "-q", "-b", "work");
    commit(dir, { "documentation/art/a.md": "1", "documentation/handoff/art.md": "log" }, "art");
    git(dir, "checkout", "-q", "main");
    commit(dir, { "server/on_main.ts": "1" }, "someone else's code on main");
    git(dir, "checkout", "-q", "work");
    expect(run(dir, "--base", "main", "--head", "work").status).toBe(0);
  });

  it("exits 2 with a hint when the base ref does not exist", () => {
    const dir = repo();
    const r = run(dir, "--base", "origin/main", "--head", "HEAD");
    expect(r.status).toBe(2);
    expect(r.stderr).toContain("fetch-depth: 0");
  });
});
