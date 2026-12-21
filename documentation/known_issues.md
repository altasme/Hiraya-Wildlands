# Known Issues — Hiraya Wildlands

Append only. Format: `- [KI-<DEPT>-###] [severity] [owner] description — status`.
Severity: BLOCKER (stops a task) / MAJOR / MINOR. `[CLIENT]` = needs a client answer (GDD §19).
Close by appending `- [KI-…] closed — <how>`.

## Baseline (2026-12-21, after client direction)
- [KI-01] MAJOR [CLIENT] No BE→PHP conversion formula (Q-E1). Withdrawal can be built but returns `not_configured` until set — open
- [KI-02] MAJOR [CLIENT] Epic L30 reward 12 BE vs ₱3,750 (Q-E2) — open
- [KI-03] MAJOR [CLIENT] Capture needs a battle, battles need a tamed Beast: is the ₱300 initial Beast required before any capture? (Q-B3) — open
- [KI-04] MAJOR [CLIENT] Element fixes E1–E9 awaiting approval (Q-C1). Engine uses the proposed table meanwhile — open
- [KI-05] MAJOR [CLIENT] Referral basis, payout currency, settlement and rounding undefined (Q-R1–R7) — open
- [KI-06] MAJOR [CLIENT] No payment provider chosen; KantoPay, SikatPay, QuickPay PH not found by web search — need API docs + sandbox (Q-P1) — open
- [KI-07] MAJOR [ART] Art budget ₱8,300 total; per-Beast cost unknown until ART-004/ART-006 — open
- [KI-08] MINOR [CLIENT] Five elements have no habitat in v1 (Q-W1) — open
- [KI-09] MINOR [CLIENT] Platforms not stated in v1 (Q-T1) — open
- [KI-10] MINOR [Director] Uploaded CLAUDE.md lists other projects (LWB, GoB); repo CLAUDE.md adapted — confirm director name — open
- [KI-11] closed — v2 "Legal Gate LG-1" removed as a development blocker per client direction 2026-12-21 (D-14)

## Game Design
- [KI-DES-001] MINOR [Director] Branch protocol deviation: this DES session works on `claude/stoic-bohr-s18sby` (environment-assigned), not `des/<slug>`; the GitHub remote had no commits and no `main`, so no PR can be opened. Baseline docs were imported unchanged as commit 1 on this branch. Follow D-21 again once `main` exists (D-DES-003) — open
- [KI-DES-002] MAJOR [CLIENT] Refund/chargeback of a taming after the Beast was tamed, used or harvested has no policy (Q-P2). Interim D-DES-004: record + flag for review, no automatic Beast change — open
- [KI-DES-003] MINOR [DES] DES-001 and DES-003 held until ENG-001 merges (D-DES-002); R-ENG-002 (sample beast/card/habitat JSON) is held for the same reason — open
- [KI-DES-001] update — `main` created by DES on 2026-12-21 at `a7188e3` per D-DES-006; DES now merges each task into `main`. Still open for ENG/ART: their branches have unrelated baseline commits (KI-ENG-005) and need a rebase or merge onto `main` by their sessions
- [KI-DES-004] MINOR [Director] CLAUDE.md §3 and handoff README §4 still say "never push to `main`; open a PR". D-DES-006 overrides this for DES; director to update those files (DES can't edit them) — open
- [KI-DES-005] MINOR [DIR] D-DES-007 lets DES edit the ART/ENG handoff files, but those files are also edited on their own branches (not yet on `main`), so a rebase can conflict in *Notes for ART/ENG*; the "From DES" block is self-contained and can be kept from either side — open
