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

## ENG (2026-12-21)
- [KI-ENG-001] MAJOR [Director] `main` does not exist on GitHub; the handoff protocol (PRs to `main`, other departments pulling `main`) can't start until the baseline is on `main` (D-ENG-008) — open
- [KI-ENG-002] MAJOR [DES] Damage rounding/order in GDD §8.10 ambiguous; provisional floor-every-step rule D-ENG-004 until R-ENG-003 is answered — open
- [KI-ENG-003] MINOR [ENG] GdUnit4 v6.2.3 lists support up to Godot 4.8.dev7, not 4.8-stable. Verified locally: suite runs on 4.8-stable, passing tests exit 0, a failing test exits 100. Upgrade when a release lists 4.8-stable — open
- [KI-ENG-004] MINOR [ENG] CI workflow verified by running each job's commands in a clean copy locally; it has not yet run on GitHub Actions — open
- [KI-ENG-004] closed — CI ran green on GitHub Actions (run 50735520573, both jobs)
- [KI-ENG-005] MAJOR [Director] The DES session (`claude/stoic-bohr-s18sby`) and this ENG branch each imported the baseline as separate root commits (`b43a356`, `328d870`; identical file trees), so the branches share no history. Proposed fix: create `main` at `b43a356`, and rebase the ENG commits onto it — open
- [KI-ENG-001] closed — `main` created at `b43a356` (D-ENG-009)
- [KI-ENG-005] closed — ENG commits rebased onto `b43a356`. DES branch already shares that root. ART branch (`claude/relaxed-galileo-0f2r49`) still has its own root `551728c` (identical tree): ART must rebase onto `main` — open for ART
