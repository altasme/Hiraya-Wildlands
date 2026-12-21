// tools/check_handoff (ENG-003): a change to a department's owned paths must come with a change to
// that department's handoff file (handoff README §1 rule 1; ENGINEERING.md §3). Pure logic; cli.ts runs git.

export type Dept = "ART" | "ENG" | "DES";

export const HANDOFF_FILE: Record<Dept, string> = {
  ART: "documentation/handoff/art.md",
  ENG: "documentation/handoff/engineering.md",
  DES: "documentation/handoff/design.md",
};

const HANDOFF_FILES: ReadonlySet<string> = new Set(Object.values(HANDOFF_FILE));

const ENG_ROOT_FILES: ReadonlySet<string> = new Set([
  "package.json", "package-lock.json", "tsconfig.json", ".nvmrc", ".gitignore",
  "documentation/TECHNICAL_ARCHITECTURE.md", "documentation/implementation_status.md",
]);
const DOCKER_FILE = /^(docker-compose.*\.ya?ml|compose\.ya?ml|Dockerfile.*|\.dockerignore)$/;

/**
 * Who owns a path, from the department briefs (ART.md §3, DESIGN.md §3, ENGINEERING.md §2).
 * First match wins, so the exceptions come first: client/assets is ART's inside ENG's client/,
 * and data/_schema is ENG's inside DES's data/.
 * Returns null for handoff files themselves, shared files (decisions, known_issues) and director files
 * (CLAUDE.md, departments/, handoff/README.md): those never require a handoff entry.
 */
export function ownerOf(path: string): Dept | null {
  if (HANDOFF_FILES.has(path)) return null;
  if (path.startsWith("client/assets/") || path.startsWith("documentation/art/")) return "ART";
  if (path.startsWith("data/_schema/")) return "ENG";
  if (path.startsWith("data/") || path.startsWith("documentation/gdd/") || path.startsWith("documentation/design/")) return "DES";
  if (path.startsWith("client/") || path.startsWith("server/") || path.startsWith("tools/") || path.startsWith(".github/")) return "ENG";
  if (ENG_ROOT_FILES.has(path)) return "ENG";
  if (DOCKER_FILE.test(path.slice(path.lastIndexOf("/") + 1))) return "ENG";
  return null;
}

export interface Violation { dept: Dept; handoff: string; files: string[] }
export interface Result { ok: boolean; violations: Violation[]; touched: Record<Dept, string[]> }

export function checkHandoff(changed: readonly string[]): Result {
  const changedSet = new Set(changed);
  const touched: Record<Dept, string[]> = { ART: [], ENG: [], DES: [] };
  for (const path of [...changed].sort()) {
    const dept = ownerOf(path);
    if (dept) touched[dept].push(path);
  }
  const violations: Violation[] = [];
  for (const dept of ["ART", "ENG", "DES"] as const) {
    if (touched[dept].length > 0 && !changedSet.has(HANDOFF_FILE[dept])) {
      violations.push({ dept, handoff: HANDOFF_FILE[dept], files: touched[dept] });
    }
  }
  return { ok: violations.length === 0, violations, touched };
}

export function formatViolation(v: Violation): string {
  const shown = v.files.slice(0, 5).map((f) => `    ${f}`).join("\n");
  const more = v.files.length > 5 ? `\n    ... and ${v.files.length - 5} more` : "";
  return (
    `${v.dept}-owned paths changed (${v.files.length}) but ${v.handoff} was not:\n${shown}${more}\n` +
    `  Add a log entry and update "Current state" in ${v.handoff} (documentation/handoff/README.md §2, §4).`
  );
}
