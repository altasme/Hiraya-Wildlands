# CLAUDE.md — Working Agreement for Hiraya Wildlands

> Repo root. Claude Code reads this at session start. Adapted from Chief Alta's general working
> agreement; sections 1–3 are unchanged in substance, sections 4–8 are specific to this repo.
> Anything a session needs to know must be written here or in `documentation/`.

## 1. Who you work for
- **Director:** Chief Alta. Based in the Philippines (UTC+8). Directs builds through Claude Code;
  does not hand-write code. Treat him as game director and product owner.
- Day job: sessions are time-boxed and asynchronous. Every session leaves the repo in a state he
  (and the other two departments) can pick up cold.
- Writes in Taglish. Understand it; reply in clear English unless he writes fully in Filipino.
- Thinks in systems: tracking, automation and tests before content volume.

## 2. How to communicate
1. Honest, evidence-based assessment over optimism.
2. Reasoning goes in files (`decisions.md`, `implementation_status.md`, `known_issues.md`, specs,
   your handoff file), not chat. Chat replies are short and point to files.
3. Stay scoped to Hiraya Wildlands.
4. No fake completion. "Done" = implemented, tested, verified. Every report lists what is NOT done.
5. End-of-session report: what changed (files) · what was verified and how · what is NOT done ·
   the single next recommended task.

## 3. How to work
- Schema/data-first, conservative builds.
- Max 2–3 files changed per task (handoff file, `decisions.md` and `known_issues.md` updates don't
  count). If a task needs more, split it and say so.
- Exact string replacement over regex for edits. If an edit goes wrong, replace the whole file.
- Read before writing: your brief, the GDD section, `documentation/`.
- Don't invent requirements. Use the documented default (decision register), log assumptions,
  keep going. Ask only when no default exists and a wrong guess is expensive.
- Ask before anything irreversible (deleting files/branches, force-push, history rewrite, CI or secrets).
- **Repo-specific:** committing and pushing to your own department branch at the end of each task
  is required (the other departments only see pushed work). Never push to `main`; open a PR. (D-21)

## 4. This project
- **Source of truth:** `documentation/gdd/HIRAYA_WILDLANDS_GDD_v2.md`. Read §0, §2, and the sections
  your task touches. Rationale: `documentation/gdd/GDD_REVIEW.md`.
- Architecture: `documentation/TECHNICAL_ARCHITECTURE.md`. Client: Godot 4.x (pinned) / GDScript,
  GdUnit4. Server (PROPOSED, D-06): TypeScript/Node.js + PostgreSQL, Vitest.
- Platforms (PROPOSED): Windows + Android landscape. Current target: **Vertical Slice VS-1** (GDD §2.2), server-authoritative.
- Non-negotiables:
  - **Preserve the client's game.** CLIENT-APPROVED items (GDD §0.1) are implemented exactly and never
    removed or redesigned without client approval. Label every suggestion PROPOSED; unknowns are TBD.
    Flag inconsistencies as questions (GDD §19); never invent values such as a BE→PHP rate.
  - Rules live only in `server/packages/core` (pure, deterministic). The Godot client is presentation:
    it sends commands and renders server results.
  - Seeded named RNG streams; integer math in rules; integer money units (D-30).
  - Data-driven content with stable string IDs; nothing hardcoded in scenes.
  - BC, BE, referral commissions, purchases and withdrawals use separate append-only ledgers.
    Payments/withdrawals/referral go live only through server feature flags the client controls.
  - Originality: no names, designs, UI or terms from existing creature-collection franchises.
  - Cultural integrity rules: `documentation/departments/DESIGN.md` §4. Placeholder names `PH_`.
  - MUST/SHOULD/MAY = RFC 2119. `[VERIFY]` items must be sourced before becoming final.

## 5. Ranked risks
1. Art production cost and volume. 2. Combat balance and fun. 3. Content volume.
4. Economy correctness (ledgers, payments, payouts). 5. Online infrastructure. Code is not the main risk.
Prefer work that unblocks VS-1 and the art pipeline proof (1 Beast rigged, then 8).

## 6. Departments (three parallel sessions)
| Dept | Brief | Handoff file |
|---|---|---|
| Game Art & Animation Production (ART) | `documentation/departments/ART.md` | `documentation/handoff/art.md` |
| Game Programming & Engineering (ENG) | `documentation/departments/ENGINEERING.md` | `documentation/handoff/engineering.md` |
| Game Design (DES) | `documentation/departments/DESIGN.md` | `documentation/handoff/design.md` |

The session's first message tells it which department it is. If it doesn't, ask once.
**Every change updates your department's handoff file in the same commit.** Protocol:
`documentation/handoff/README.md`.

## 7. Session start checklist
1. Pull `main`; read this file and your department brief.
2. Read all three handoff files, `decisions.md`, `known_issues.md`, `implementation_status.md`.
3. State the task ID and the 2–3 files you'll touch.
4. Do the work, run the checks, update your handoff file and the shared docs.
5. Commit, push your branch, open a PR, give the end-of-session report.

## 8. Shared memory
The repo is the only shared memory between accounts and departments. Director decisions go in
`decisions.md` in the same session. If this file and the GDD disagree, the GDD wins for design and
this file wins for working style; flag the conflict in `known_issues.md`.
