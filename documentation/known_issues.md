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

## ART (2026-12-21)
- [KI-ART-001] MINOR [DIR] Branch-name deviation: this ART session uses `claude/relaxed-galileo-0f2r49`, not `art/<slug>` (handoff README §4), per director direction (D-ART-002). The GitHub repo had no `main` and no commits; ART pushed a baseline import of the director's documentation zip on this branch. If ENG imports the same files, identical add/add files merge cleanly — accepted deviation, open until `main` exists
- [KI-ART-002] MAJOR [CLIENT] GameLabStudio Pro limits and license unverified: `gamelabstudio.co` is unreachable from the cloud session; third-party listings say $20/month, ~250 credits. Credits per operation, max resolution, transparency, style reference, inpainting, license and rights after cancellation are unknown. Director checklist: `documentation/art/production_plan.md` §2.3 (R-ART-003) — open
- [KI-ART-003] MAJOR [CLIENT] Likely art capacity gap: estimated 613–649 generation operations for the VS-1 art scope (766–811 with 25% contingency) vs ~250 credits for one $20 Pro month (~40% of scope at 1 credit/op). PROPOSED options A–E in `documentation/art/production_plan.md` §6. Recommended: A — spend the first month on the pipeline proof (ART-004/005), measure, then re-quote. Fewer Beasts and lower quality not offered (client direction) — open
- [KI-ART-004] MAJOR [ART] Cutout rigs need separated parts with hidden areas filled; generated images are flat. Needs the tool's edit/inpaint operations or a paint-over artist (not budgeted). Measured in ART-004 — open
- [KI-ART-005] MINOR [CLIENT] Client direction of 2026-12-21 says "Tamer Center"; the CLIENT-APPROVED name is "Trainer Center" (D-16). ART keeps "Trainer Center" until the client confirms — open
- [KI-ART-006] MINOR [DIR] ART brief §2/§6 describe painted masters from vendor painters; D-ART-001 makes GameLabStudio Pro (AI-assisted) the production tool. Director to update the brief wording; ART follows D-ART-001 meanwhile — open
- [KI-07] update — per-Beast cost now depends on GameLabStudio credits per op (KI-ART-002/003); estimate 33 ops per Beast, to be measured in ART-004
- [KI-DES-001] update — `main` created by DES on 2026-12-21 at `a7188e3` per D-DES-006; DES now merges each task into `main`. Still open for ENG/ART: their branches have unrelated baseline commits (KI-ENG-005) and need a rebase or merge onto `main` by their sessions
- [KI-DES-004] MINOR [Director] CLAUDE.md §3 and handoff README §4 still say "never push to `main`; open a PR". D-DES-006 overrides this for DES; director to update those files (DES can't edit them) — open
