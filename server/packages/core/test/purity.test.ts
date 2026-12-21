// Guards the core non-negotiables until a lint rule replaces this (ENG-001b).
// Fails if any core source file reaches for randomness, the clock, or IO.
import { readdirSync, readFileSync, statSync } from "node:fs";
import { join } from "node:path";
import { describe, expect, it } from "vitest";

const SRC = join(import.meta.dirname, "..", "src");

const FORBIDDEN: ReadonlyArray<[RegExp, string]> = [
  [/\bMath\.random\b/, "Math.random (use a seeded named RNG stream)"],
  [/\bDate\.now\b|\bnew Date\b|\bperformance\.now\b/, "clock access (pass time in as data)"],
  [/from\s+["']node:/, "Node built-in import (core does no IO)"],
  [/\bprocess\./, "process access (core does no IO)"],
  [/\bfetch\s*\(/, "network access (core does no IO)"],
];

// Comments may name the forbidden APIs (e.g. "no Math.random"); only code counts.
function code(path: string): string {
  return readFileSync(path, "utf8")
    .replace(/\/\*[\s\S]*?\*\//g, "")
    .replace(/(^|[^:])\/\/.*$/gm, "$1");
}

function sourceFiles(dir: string): string[] {
  return readdirSync(dir).flatMap((name) => {
    const path = join(dir, name);
    if (statSync(path).isDirectory()) return sourceFiles(path);
    return path.endsWith(".ts") ? [path] : [];
  });
}

describe("core purity", () => {
  const files = sourceFiles(SRC);

  it("has source files to check", () => {
    expect(files.length).toBeGreaterThan(0);
  });

  it.each(FORBIDDEN)("no core file uses %s", (pattern, what) => {
    const offenders = files.filter((f) => pattern.test(code(f)));
    expect(offenders, `forbidden in core: ${what}`).toEqual([]);
  });
});
