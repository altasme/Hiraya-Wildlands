# Roadmap to a client-review prototype — PROPOSAL (DES, 2026-12-29)

Update 2026-12-29 (Director typed "Defer the four characters and any MMO related stuff", relayed by QA): the four Tamer Center NPC characters (T2) and all MMO items (shared presence, PvP, chat, marketplace) are **DEFERRED** and are not client-review must-haves.

Director decisions 2026-12-30 (typed, relayed by QA): **money in the review is SIMULATED**; the peso rate and legal review are **on hold**; the review date waits on the client; **review devices are a browser and an Android phone via PWA**; NPCs stay standing (no walking); walk speed is unchanged. NPC display names: Scout Jake, Fisher Angus, Gatekeeper Harald, Old Miner Mario.

Status: **PLAN ONLY. Nothing here is approved, built or scheduled.** Requested by QA after the Director's "Draft the roadmap" (relayed). Goal: a working prototype the client can open and review. Dates are not given; effort is rough (S ≤ 1 session, M 2–4, L 5+). Credit amounts are ART's to confirm; DES invents none.

## 1. What is live today (checked in repo files, not assumed)
Sources: `docs/VS1_ACCEPTANCE_AUDIT.md`, `docs/MULTIPLAYER_AUDIT.md`, `docs/PERFORMANCE.md`, `docs/VS1_INVENTORY.md` (Phaser repo), pinned backend `.backend`. Class V = verified by an automated run against the real server; no human has played it.
- **Playable now (V):** account/guest entry, Tamer creation, free starter (3 choices), one 96×70 region with 3 habitats, 8 Beasts, 24 cards, wild battles, capture, Collection and Formation, 3 NPC Tamers + Warden, cave gate, 2 discovery spots, Tamer Center recovery and potions, level-up, harvest (BE credited once by the server), wallet screen, reconnect and session recovery, test build on a Cloudflare staging URL (staging only).
- **Server-side only / sandbox:** payments (sandbox provider, Beast Candy only), BC/BE ledgers with reconciliation, harvest ledger credit.
- **Not verified:** any human playtest, Android/Redmi 14C, phone-size layouts below 20:9 checks, performance on real hardware (the 10.7 fps figure is software rendering and not valid), the staging URL going offline when the ENG container stops, GitHub Actions.
- **Latest design work waiting:** attack steps 1–3 on the test link; combo P1 is built and live behind `?combo=test` (Director typed "Test P1 combos", relayed by QA, 2026-12-29), awaiting their playtest; this is a test, not an approval of P1; cave route and grass/reed/mist layers waiting on ENG; Tamer Center interior approved but unbuilt.

## 2. Must-have / nice-to-have / after review
**Must-have before client review (M)**
1. Stable hosted build that stays up (not tied to an ENG container) + a one-page "how to play it" and known-limits list.
2. Human playtest of the full 10-minute route in a browser and on an Android phone as an installed PWA (Redmi 14C as the test phone); fix blockers.
3. Female Tamer fix and card paintings published (pub86); trading-card layout redesign applied.
4. Tamer Center: painted background T1 is made and approved (QA, relayed); NPC sprites T2 are DEFERRED (Director); door/exit transition and collision still to build.
5. Combat: P1 combos are live behind `?combo=test`; the Director's playtest decides keep / change / drop. Not approved.
6. Performance and server stability numbers measured on real hardware (load, memory, 30-minute session, reconnect).
**Nice-to-have (S–M each):** hair style 2 behind a flag, Tamer customisation Stage 2 (5 hair styles, needs typed credit approval), river fords and town landmarks, mist/grass layers, audio pass, card text fixes.
**After review:** PvP, shared-world presence, chat, marketplace, withdrawals and live payments, HIRAYA NETWORK referrals, DB port (on hold by the Director), more regions and Beasts.

## 3. Order, owner, effort, dependencies
| # | Item | Owner | Effort | Depends on | Credits / decision |
|---|---|---|---|---|---|
| 1 | Always-on staging host, build label, restart safety | ENG | M | Cloudflare staging (approved direction) | none; **no production/live payments** |
| 2 | P1 combo playtest, then keep / change / drop | Director, DES, ENG | S–M | `?combo=test` live | decision after playtest |
| 3 | Female Tamer fix (no credits needed, QA) + card paintings (pub86) | ART | S | none known for the fix | none |
| 4 | Trading-card layout (approved) in battle UI, stand-in art for non-Specials | ENG + ART | ~1.5 days (ENG estimate, relayed) | #3, #2 | none known |
| 5 | ~~Tamer Center NPC sprites (T2)~~ DEFERRED; door transition and collision only | ART then ENG, DES | M | T1 background approved; collision never ahead of art | T2 needs credits + typed approval; ART estimate |
| 6 | Cave route + grass/reed/mist merge | ENG | S | backend pin bump | none |
| 7 | Human playtest PC + Redmi 14C, fix list | QA, Director | M | #1 | Director's time |
| 8 | Performance + stability measurements on device | ENG, QA | S–M | #7 | none |
| 9 | Audio pass (music, key SFX) | AUDIO | M | music direction (memory: modern, Pokemon-like) | tools/credits: AUDIO to estimate |
| 10 | Client review script (route, talking points, limits) | DES + QA | S | #1–#8 | none |
Suggested order: 1, 2 and 6 in parallel; then 3, 4, 5; then 7, 8; 9 alongside; 10 last. Art-first rule applies to any collision or layout change.

## 4. Gaps the client may ask about
- **PvP: does not exist and is DEFERRED (not a review item).** No protocol, no queue, no rules (Q-M1 open). Server finding S-1 (RNG state in the battle view) is fixed in the pin but PvP also needs presence, timers and anti-abuse. Not possible before review without cutting other items; recommend showing PvP as a roadmap slide only. Effort L.
- **Play-to-earn loop (what the client expects):** *Exists:* capture, taming (sandbox), levelling, harvest at L10/L30 giving BE through an append-only ledger, wallet view, BC ledger for potions. *Missing:* BE→PHP rate (never invented; Q-E2 typo question also open), withdrawals, withdrawal fees and holds, KYC/age and legal review for the Philippines `[VERIFY]`, live payment provider, referral commissions and HIRAYA NETWORK, an economy simulation (sinks, inflation), anti-abuse. All of these must stay behind server feature flags that the client controls. Effort L, mostly ENG with DES economy design.
- **Real-phone testing:** never done. Needs a Redmi 14C run (Director or QA with the device), including touch targets and 20:9 layout.
- **Performance:** only software-rendered numbers exist; re-measure on device. First load is about 5.7 MB (6.7 s on 4G measured in a container).
- **Server stability:** staging goes offline when the ENG container stops; one live session per account; no load test beyond two accounts.

**Questions only the Director or client can answer:** (1) Real or simulated money: **simulated** (decided). (2) BE→PHP rate and legal review: **on hold** (decided). (3) PvP: deferred (decided). (4) Devices: browser + Android phone via PWA (decided); **review date: waiting on the client**. (5) Is Tamer Stage 2 worth the credits before review? (T2 NPCs are deferred.)

## 5. Not done
No schedule, no credit totals, no commitment by any department; item owners have not confirmed efforts.
