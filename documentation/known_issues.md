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
- [KI-ENG-001] closed — `main` exists (created by DES at `4bb15f2`); ENG merged into it (D-ENG-009)
- [KI-ENG-005] closed for ENG and DES — ENG commits rebased onto `b43a356`, the DES root. ART branch (`claude/relaxed-galileo-0f2r49`) still has its own root `551728c` (identical tree): ART must rebase onto `main` — open for ART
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
- [KI-ART-007] MINOR [DIR] Director rule 2026-12-21: ART updates the ENG and DES handoff files after finishing work. Handoff README §1.2 and `tools/check_handoff` (ENG-003) still say one writer per file, so CI could flag or conflict. Director to update the README — open
- [KI-DES-005] MINOR [DIR] D-DES-007 lets DES edit the ART/ENG handoff files, but those files are also edited on their own branches (not yet on `main`), so a rebase can conflict in *Notes for ART/ENG*; the "From DES" block is self-contained and can be kept from either side — open
- [KI-ENG-002] closed — DES answered in `combat_rules.md` CR-10; adopted as D-ENG-011
- [KI-ART-002] update 2026-12-21 — mostly resolved: the vendor pages were read (pricing, FAQ, Terms, API docs). Pro = $20/mo, 250 credits, credits never expire, API+MCP and full commercial rights included; artwork 0.5–1 credit. Still unknown: generative-fill cost, high-quality price, bundle prices, training use of uploads. See `production_plan.md` §2 — open (narrowed)
- [KI-ART-003] update 2026-12-21 — gap narrowed: full VS-1 scope is estimated at ~460–610 credits (≈ $37–49 at Pro rates, mixed quality), i.e. ~2–3 Pro months, not a hard shortfall; one $20 month covers roughly 40–80%. Decision still needed from the director on A–E (`production_plan.md` §6); "$20 budget" must be clarified as one month or monthly (R-ART-003) — open
- [KI-ART-008] MAJOR [DIR] The GameLabStudio API key can't be used by ART: the session's credential form was unavailable, and `api.gamelabstudio.co` is not on the environment allowlist. The key was also uploaded as a file in chat, so treat it as exposed: **rotate it**, then add the new key in the environment's settings (Network secrets, host `api.gamelabstudio.co`, header `X-API-Key`) and start a new session — open
- [KI-ART-009] MAJOR [ART] Style risk: the vendor's docs and free tools emphasise pixel art; Hiraya must be painted 2D (GDD §14.1, CA). ART-001 includes a painted-style test before any Beast is committed. Part separation relies on Studio generative fill (no documented API) — open
- [KI-ART-008] update 2026-12-21 — the stored secret had host `api.gamelabstudio.com` and header `Authorization` (wrong). Director says it is corrected to `api.gamelabstudio.co` / `X-API-Key` and started a new session; verification pending (H-ART-0008) — open
- [KI-DES-006] MINOR [DES] Roster check: the Arcane Beast (`beast_ph_07`) has no counter in the VS-1 roster (only Umbra beats Arcane, GDD §7.4), and Aqua (`beast_ph_04`) is beaten by 3 roster elements. Test in the balance sim (DES-007); no table change — open
- [KI-DES-007] MINOR [DES] `data/_sources.md` entries are from general knowledge, not checked against sources (no web access this session); each carries `[VERIFY]`. Must be sourced before the names or species become final — open
- [KI-DES-008] MINOR [DES] 3 cards per Beast (24, matching "~24") vs GDD §6.2's four unlock levels (1/5/12/20): the level-20 slot is empty in VS-1; DES-006 to decide whether to add a 4th card (32 total) — open
- [KI-DES-009] MINOR [ENG/ART] Defend has no clip in the asset spec; briefs PROPOSE a guard VFX over `idle` (no 7th clip). ENG/ART to confirm (R-DES-004) — open
- [KI-DES-010] MINOR [DES] DES-006 value check is a heuristic (damage-equivalent estimate), not a simulation; watch-list Rune Boon, Bloom Haze (low), Fang Strike, Shock Coil (high). Real balance needs ENG-009 (`tools/balance_sim`) — open
- [KI-DES-011] MINOR [DES] A Beast has 3 cards and 4 equip slots, so there is no equip choice in VS-1 (KI-DES-008 asks about a 4th card). Decide with Q-C2 and the equip UX (DES-010) — open
- [KI-ENG-006] MAJOR [ENG] The compose stack (`compose.yaml`, `Dockerfile`, `deploy/Caddyfile`, `server/db/init/01_app_role.sh`) was never built or started: the ENG container has no Docker daemon. Only `docker compose config` and a by-hand replay of the SQL/Node steps were done. Images are pinned by tag, not digest. Anyone with Docker: `cp .env.example .env`, set passwords, `docker compose up --build`, `curl localhost/api/health` — open
- [KI-ENG-007] MINOR [ENG] Compose builds `postgres://` URLs from the passwords without URL-encoding, so passwords must be letters and digits only (documented in `.env.example`). Revisit when secrets handling is designed — open
- [KI-DES-012] MAJOR [DES/director] Combat has no stalemate rule. Two sides that cannot out-damage each other's healing never end (sim: 100 % of caster+tank mirror fights hit the 60-round cap). PROPOSED: round cap (e.g. 40) then more total HP % wins; not written into `combat_rules.md` without approval. ENG-008 needs a decision before it builds the battle loop — open
- [KI-DES-013] MINOR [DES] Element advantage in the prototype sim is 58–60 % (target 60–70 %, PROPOSED). Multipliers 125/80 come from GDD §7.4; only variance (PROPOSED, 90–110) could be narrowed without touching client-approved numbers. Re-check with ENG-009 — open
- [KI-DES-014] MINOR [DES] All DES-007 balance figures come from `documentation/design/balance/proto_sim.py`, an independent Python implementation (own AI, `random` instead of named streams). It is not authoritative; re-run on `tools/balance_sim` once ENG-009 exists. L30 is ~360+ team-battles even on L12 enemies, there is no level-gap EXP scaling and benching to one active Beast triples levelling speed (progression.md §6) — open
- [KI-ENG-008] MAJOR [ENG] The dev edge Worker is deployed but has no origin: `ORIGIN_URL` is unset, so `/api/*` and `/ws*` return 503 `origin_not_configured`. It needs a running Compose stack plus `cloudflared` creating a Cloudflare Tunnel with a public hostname (a persistent process on a machine with Docker; not possible in the ENG container). Also: the Cloudflare account already holds a Worker `ahmcs-website` that is not Hiraya's; ENG never touches it; the token's exact permission scope was not inspected beyond Workers and Tunnels read/write — open
- [KI-ENG-008] update 2026-12-21 — runbook written: `documentation/runbooks/dev_edge.md` (unverified until run on a machine with Docker) — open
- [KI-ENG-009] MINOR [ENG] Reconciliation reports mismatches but does not write them to `audit_log` or alert (no `audit_log` table, no scheduler yet). The compose stack does not run the nightly job; run it by hand with `reconcile_cli.ts` until a scheduler exists — open
- [KI-ENG-010] MINOR [ENG] Auth rate limits are in-memory (one API process). Client address comes from `CF-Connecting-IP` / `X-Forwarded-For` only when `TRUST_PROXY=1`; the Worker, tunnel and Caddy chain was never run, so the real client IP is unverified. A reused refresh token logs the account out everywhere, including after a legitimate client retry. No password reset, no email verification, no account deletion yet — open
- [KI-ENG-011] MINOR [DES/ART] Tamer creation has no real content: appearance option ids, the blocked-name (profanity) list for Tamer names (TR) and the VS-1 start region/position do not exist. The server accepts any well-formed ids and starts Tamers at placeholder `region_ph_01` (0,0). See R-ENG-005 — open
