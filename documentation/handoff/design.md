# Handoff — Game Design

## 1. Current state
- Working on: nothing yet (department not started)
- Ready for others: GDD v2.1 at `documentation/gdd/HIRAYA_WILDLANDS_GDD_v2.md` (client direction applied)
- Blocked by: client answers in GDD §19 for some items (see KI list); nothing blocks DES-001–DES-005
- Next task: DES-001 (element attack table from GDD §7.4)

## 2. Requests to other departments
| ID | To | Request | Needed for | Status |
|---|---|---|---|---|
| R-DES-001 | ENG | JSON Schemas + validator for beast, card, element table, habitat, economy (ENG-002) | DES-001, DES-003 | open |
| R-DES-002 | ENG | Balance simulator CLI (ENG-009) | DES-007 | open |
| R-DES-003 | ART | Per-Beast cost and time quote, to confirm the VS-1 roster size | DES-005 | open |

## 3. Notes for other departments
### For ART
- VS-1 roster is 8 Beasts from the elements of 3 habitats (forest, river/lake, cave). Briefs come in
  DES-005; until then use placeholder IDs `beast_ph_01` … `beast_ph_08`.
- The recovery location is called **Trainer Center** (client name).
### For ENG
- Implement CLIENT-APPROVED economy values exactly from `data/economy/` (DES-003). Unset values
  (`be_to_php`, referral basis) must stay unset; don't default them.
- Build combat to GDD §7–§8; every number from data.
### For DES
- Client direction 2026-12-21: preserve client systems; label everything; ask, don't assume.

## 4. Log
### H-DES-0002 — 2026-12-21 — GDD v2.1 per client direction
- Task: setup
- Changed: documentation/gdd/HIRAYA_WILDLANDS_GDD_v2.md, documentation/decisions.md, documentation/known_issues.md
- Why: client direction — restore all v1 systems as CLIENT-APPROVED, remove the legal gate as a
  blocker, add status labels, resolve elements without rebalancing, define missing rules, raise
  arithmetic questions instead of assuming
- Affects: ENG — new `documentation/TECHNICAL_ARCHITECTURE.md`; PHP taming, starter purchase,
  withdrawals and referral are in scope (M2/M4). ART — clip list adds `capture`; economy UI screens added.
- Verified: n/a (documents)
- Not done: all PROPOSED items and GDD §19 questions await the client

### H-DES-0001 — 2026-12-21 — Baseline created by lead review
- Task: setup
- Changed: documentation/gdd/HIRAYA_WILDLANDS_GDD_v2.md, documentation/gdd/GDD_REVIEW.md
- Why: v1 reviewed and rewritten as v2 (superseded by H-DES-0002)
- Affects: superseded
- Verified: n/a
- Not done: superseded
