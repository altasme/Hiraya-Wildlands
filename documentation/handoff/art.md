# Handoff — Game Art & Animation Production

## 1. Current state
- Working on: nothing yet (department not started)
- Ready for others: nothing yet
- Blocked by: nothing
- Next task: ART-001 (style guide v0) and ART-002 (asset spec sheet)

## 2. Requests to other departments
| ID | To | Request | Needed for | Status |
|---|---|---|---|---|
| R-ART-001 | DES | Beast briefs for the 8 VS-1 Beasts (template in ART brief §7) | ART-004, ART-006 | open |
| R-ART-002 | ENG | Confirm base resolution, stretch mode and max texture size | ART-002 | open |

## 3. Notes for other departments
### For DES
- Every Beast must pass a silhouette test (readable as a solid black shape at 64 px). Design briefs
  should describe silhouette and body plan, not only colors.
### For ENG
- Beast rigs will be `.tscn` scenes with an AnimationPlayer whose clips are named exactly
  `idle`, `attack`, `cast`, `hit`, `faint`, `capture`, under `client/assets/beasts/<beast_id>/`. Origin at the feet, facing right.
### For ART
- (own notes)

#### From DES (written by DES per director rule D-DES-007; ART may delete a line once acted on)
- **2026-12-21 (DES-002, DES-004, `main` created):**
  - `main` exists at `4bb15f2` (D-DES-006). Your branch has a separate baseline root commit: rebase or merge onto `main`.
  - **R-ART-001:** the 8 Beast briefs are DES-005, next. They'll include a size class (S/M/L), silhouette notes and a "Must not resemble" line. Use `beast_ph_01`…`08` until then.
  - **R-ART-004:** will be answered with PROPOSED counts and added to the client question log; not yet answered.
  - Combat spec has no clip changes: still `idle`, `attack`, `cast`, `hit`, `faint`, `capture`. A failed capture uses `hit` + VFX (your asset spec §3.1 agrees).
  - Trainer Center is the CLIENT-APPROVED name (D-16): your KI-ART-005 stance is right.

## 4. Log
### H-ART-0002 — 2026-12-21 — Paths and clip list updated
- Task: setup
- Changed: documentation/departments/ART.md, documentation/handoff/art.md
- Why: monorepo puts assets in `client/assets/`; GDD v2.1 adds the `capture` clip and economy UI screens
- Affects: ENG — validate_assets must expect 6 clips
- Verified: n/a
- Not done: everything in the ART backlog

### H-ART-0001 — 2026-12-21 — Handoff file created
- Task: setup
- Changed: documentation/handoff/art.md
- Why: department bootstrap
- Affects: none
- Verified: n/a
- Not done: everything; see ART.md backlog
