# Handoff Protocol — three departments, one repo

Three Claude Code sessions work in this repo at the same time:

| Dept | Code | Brief | Handoff file (only this dept writes it) |
|---|---|---|---|
| Game Art & Animation Production | ART | `documentation/departments/ART.md` | `documentation/handoff/art.md` |
| Game Programming & Engineering | ENG | `documentation/departments/ENGINEERING.md` | `documentation/handoff/engineering.md` |
| Game Design | DES | `documentation/departments/DESIGN.md` | `documentation/handoff/design.md` |

The sessions share no memory. **The repo is the only channel.** If it isn't in a handoff file,
`decisions.md` or a spec, the other departments don't know it.

---

## 1. The rules (MUST)

1. **Every change updates your handoff file in the same commit.** No exceptions: code, data, art,
   docs, renames, deletions. CI (`tools/check_handoff`, ENG-003) fails a PR that touches a
   department's owned paths without touching that department's handoff file.
2. **Write only your own handoff file.** Never edit another department's handoff file. You talk to
   another department through the *Requests* table and *Notes for* sections in your own file.
   (One writer per file means three parallel sessions never get merge conflicts on handoffs.)
3. **Read all three handoff files at session start**, after pulling `main`. Act on anything addressed
   to you, and acknowledge it in your own file's log entry (`Ack: H-DES-0004`).
4. **Never break another department silently.** If you change anything another department consumes
   (a schema, ID, file path, naming rule, animation clip name, asset size, a rule value), your log
   entry MUST name the department under *Affects* with the exact action they need to take.
5. **IDs are permanent.** Content IDs (`beast_…`, `card_…`) and handoff IDs are never reused or renamed.
   To rename content, add the new ID, mark the old one deprecated, and log it.

## 2. Handoff file layout

Each handoff file has exactly these four sections, in this order:

```markdown
# Handoff — <Department>

## 1. Current state          (overwrite every session; ≤ 15 lines)
- Working on: <task ID + one line>
- Ready for others: <what can be used now, with paths>
- Blocked by: <request IDs or "nothing">
- Next task: <task ID>

## 2. Requests to other departments   (keep open rows; move closed rows to the log)
| ID | To | Request | Needed for | Status |
|---|---|---|---|---|
| R-DES-003 | ENG | Balance sim must accept a team JSON | DES-004 | open |

## 3. Notes for other departments    (short standing notes, one sub-heading per dept)
### For ART
### For ENG
### For DES

## 4. Log                    (newest first; append only, never edit old entries)
### H-DES-0004 — 2026-12-22 — Element table resolved
- Task: DES-001
- Changed: data/elements/attack_table.json, documentation/design/elements.md
- Why: resolves D-07 (9 contradictions in v1)
- Affects: ENG — re-run combat tests; no schema change. ART — none.
- Ack: H-ENG-0002, R-ENG-001 closed
- Verified: validator passes (`tools/validate_data`)
- Not done: Flora still weak to 3 elements; revisit after sim (DES-004)
```

## 3. Numbering

| Thing | Format | Example |
|---|---|---|
| Handoff log entry | `H-<DEPT>-<4 digits>` | `H-ART-0012` |
| Request | `R-<DEPT>-<3 digits>` (DEPT = the requester) | `R-ENG-004` |
| Task (backlog) | `<DEPT>-<3 digits>` | `DES-003` |
| Decision | baseline `D-01…D-21`; new ones `D-<DEPT>-<3 digits>` | `D-ART-002` |

Each department numbers its own items, so IDs never collide across sessions.

## 4. Session routine

**Start**
1. `git checkout main && git pull`, then create or rebase your branch (`art/<slug>`, `eng/<slug>`, `des/<slug>`).
2. Read `CLAUDE.md`, your brief, the GDD sections your task touches.
3. Read all three handoff files (sections 1–3, and log entries since your last session),
   `documentation/decisions.md` and `documentation/known_issues.md`.
4. State the task ID and the 2–3 files you'll touch.

**End**
1. Run the checks your brief lists (tests, data validator, asset validator).
2. Update your handoff file: rewrite *Current state*, update *Requests*, add one log entry.
3. If you made or assumed a decision, append it to `decisions.md`.
4. Commit everything in one commit, push your branch, open a PR to `main`.
5. Give the end-of-session report (CLAUDE.md §2.5).

## 5. Shared files

| File | Who writes | How |
|---|---|---|
| `documentation/decisions.md` | all | append only, your own D-IDs |
| `documentation/known_issues.md` | all | append only; close an issue by appending a "closed" line |
| `documentation/implementation_status.md` | ENG | ART and DES request changes via handoff |
| GDD v2 | DES | ART/ENG propose changes via handoff requests |
| `CLAUDE.md`, department briefs, this file | director | departments propose via handoff |

## 6. Conflicts between departments
If two departments disagree (e.g. DES wants a 7th animation clip, ART's budget says no), each logs
its position in its own handoff file and both add one line to `known_issues.md` tagged `[DIR]`.
The director decides; the decision goes in `decisions.md`. Until then, the existing documented
default stands.
