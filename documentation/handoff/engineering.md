# Handoff — Game Programming & Engineering

## 1. Current state
- Working on: nothing yet (department not started)
- Ready for others: nothing yet
- Blocked by: nothing
- Next task: ENG-001 (Godot project, folder skeleton, CI)

## 2. Requests to other departments
| ID | To | Request | Needed for | Status |
|---|---|---|---|---|
| R-ENG-001 | ART | Confirm asset spec sheet (sizes, pivots, clip names) in `documentation/art/asset_spec.md` | ENG-012 | open |
| R-ENG-002 | DES | One sample beast + card + habitat entry filled to Appendix B, to test the loader | ENG-002 | open |

## 3. Notes for other departments
### For ART
- Until ENG-012 lands, put assets under `client/assets/` at the paths in ART brief §5; the importer will follow that convention.
### For DES
- Data goes in `data/<type>/<id>.json`; economy values in `data/economy/` (server-only). Schemas will live in `data/_schema/`; don't edit those.
- Back end is PROPOSED as TypeScript/Node + PostgreSQL (D-06); see `documentation/TECHNICAL_ARCHITECTURE.md`.
### For ENG
- (own notes)

## 4. Log
### H-ENG-0002 — 2026-12-21 — Architecture baseline per client direction
- Task: setup
- Changed: documentation/TECHNICAL_ARCHITECTURE.md, documentation/departments/ENGINEERING.md, documentation/implementation_status.md
- Why: client asked for an implementation-ready architecture covering payments, withdrawals, referral and multiplayer
- Affects: ART — assets move to `client/assets/`. DES — economy values go in `data/economy/` (server-only).
- Verified: n/a (documents)
- Not done: D-06 (TypeScript server) is PROPOSED, awaiting approval

### H-ENG-0001 — 2026-12-21 — Handoff file created
- Task: setup
- Changed: documentation/handoff/engineering.md
- Why: department bootstrap
- Affects: none
- Verified: n/a
- Not done: everything; see ENGINEERING.md backlog
