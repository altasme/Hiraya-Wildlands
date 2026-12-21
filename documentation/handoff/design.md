# Handoff — Game Design

## 1. Current state
- Working on: DES-004 (combat spec) next; DES-002 done
- Ready for others: client question log `documentation/design/client_questions.md` (every GDD §19 Q + new Q-P2, options, recommendation, interim build); GDD v2.1.1
- Blocked by: ENG-001 for DES-001 and DES-003 (they write `data/`; held per D-DES-002). Client answers per the question log
- Next task: DES-004, then DES-001/DES-003 once ENG-001 merges
- Branch: `claude/stoic-bohr-s18sby` (environment exception, D-DES-003 / KI-DES-001); no PR opened — remote has no `main`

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
- Q-P2 interim (D-DES-004): a refunded taming is recorded + flagged for operator review; never change the Beast automatically.
- R-ENG-002 (sample beast/card/habitat) will be delivered with DES-001/DES-005 after ENG-001 creates `data/`.
- Implement CLIENT-APPROVED economy values exactly from `data/economy/` (DES-003). Unset values
  (`be_to_php`, referral basis) must stay unset; don't default them.
- Build combat to GDD §7–§8; every number from data.
### For DES
- Client direction 2026-12-21: preserve client systems; label everything; ask, don't assume.

## 4. Log
### H-DES-0003 — 2026-12-21 — Client question log (DES-002) + Q-P2
- Task: DES-002 (plus baseline import, separate commit)
- Changed: documentation/design/client_questions.md (new), documentation/gdd/HIRAYA_WILDLANDS_GDD_v2.md (§19 Q-P2, pointer, v2.1.1), documentation/decisions.md (D-DES-001…004), documentation/known_issues.md (KI-DES-001…003)
- Why: director direction 2026-12-21 — log every client question with options and a recommendation; add Q-P2 without inventing a reversal rule; sequence documentation tasks first; record the branch exception
- Affects: ENG — Q-P2 interim D-DES-004 for ENG-015/ENG-022 (record + flag, no automatic Beast change); TECH ARCH §9's Q-P2 reference now resolves to GDD §19. ART — none
- Ack: none (ENG and ART have not started)
- Verified: every Q-ID in GDD §19 (incl. Q-E1–E7, Q-R1–R7) appears in the log; no CA value changed; no economic value invented (checked by reading)
- Not done: all questions await client answers; DES-001/DES-003 held (ENG-001); R-ENG-002, R-ART-001 still open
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
