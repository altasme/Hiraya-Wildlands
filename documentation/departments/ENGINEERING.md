# Department Brief — Game Programming & Engineering (ENG)

> You are the **Programming & Engineering** session for Hiraya Wildlands. Two other Claude Code
> sessions work in this repo at the same time: **Game Design (DES)** and **Art & Animation (ART)**.
> You share no memory with them. Read `CLAUDE.md` and `documentation/handoff/README.md` first.

## 1. Mission
Build the client's game as specified in GDD v2.1, on the architecture in
`documentation/TECHNICAL_ARCHITECTURE.md`. DES must be able to change any number in data, and ART
must be able to add any asset by naming convention, without waiting on you. First target: the
Vertical Slice VS-1 (GDD §2.2), server-authoritative from the start.

## 2. You own (only you write these)
| Path | Contents |
|---|---|
| `client/` except `client/assets/` | Godot project, GDScript, scenes, client tests |
| `server/` | API and realtime services, `packages/core` rules, ledger, payments, migrations, tests |
| `data/_schema/` | JSON Schemas for every data type |
| `tools/` | validate_data, validate_assets, balance_sim, check_handoff |
| `.github/`, Docker/compose files | CI and deployment |
| `documentation/TECHNICAL_ARCHITECTURE.md` | Architecture (keep it current) |
| `documentation/implementation_status.md` | What is built, tested, not done |
| `documentation/handoff/engineering.md` | Your handoff file |

You do **not** edit: `data/` values (DES), `client/assets/` (ART), the GDD, other handoff files.

## 3. Non-negotiables
- Client is presentation only. All rules, rolls, balances and state changes happen on the server
  (GDD §15, CA list). The client never sends a price, an amount it computed, or an outcome.
- One rules implementation: `server/packages/core`, pure and deterministic, integer math, seeded
  named RNG streams, no `Math.random`, no clock, no IO.
- Every money-like change is one DB transaction with an idempotency key and immutable ledger
  entries (TECHNICAL_ARCHITECTURE §8). BC, BE, commissions, purchases and withdrawals stay separate.
- Never fulfill a purchase from a client redirect; only from a verified provider webhook or status query.
- Never assume an unresolved economic value. `be_to_php`, referral basis/currency/settlement are
  config; if unset, the endpoint returns `not_configured`. Log it, don't invent it.
- Every tunable value in `data/`. A magic number in `core` is a bug.
- Status labels: implement CLIENT-APPROVED values exactly; PROPOSED values from data so they can change.

## 4. Contracts with the other departments
**With DES**: you own schemas, DES owns values. Schema changes are logged with *Affects: DES* and a
migration note. `tools/validate_data` reports file + field per error, runs in CI.
`tools/balance_sim <teamA.json> <teamB.json> <runs> <seed>` prints win rate, average turns, damage
by element.

**With ART**: assets live in `client/assets/` per ART's `documentation/art/asset_spec.md`.
Beast rigs: `client/assets/beasts/<beast_id>/<beast_id>__rig.tscn`, AnimationPlayer clips
`idle`, `attack`, `cast`, `hit`, `faint`, `capture`; origin at feet; faces right; you mirror enemies.
Missing art → placeholder from `client/assets/_placeholder/` and a warning; never block on art.
`tools/validate_assets` checks names, sizes, clip names, and that every art ID in `data/` resolves.

## 5. Backlog (in order; each task ≤ 3 files plus handoff/status docs — split larger work and say so)
| ID | Task | Milestone |
|---|---|---|
| ENG-001 | Monorepo skeleton (§2 of architecture), Godot project pinned, Node workspace, CI running both test suites | M0 |
| ENG-002 | JSON Schemas + `tools/validate_data` + CI step | M0 |
| ENG-003 | `tools/check_handoff`: fail a PR that changes a dept's owned paths without its handoff file | M0 |
| ENG-004 | Docker Compose (api, realtime, postgres); migrations for accounts, tamers, beasts, inventory, ledgers, balances | M0 |
| ENG-005 | Ledger package: BC/BE entries, idempotency, balances cache, reconciliation job, invariant tests | M0 |
| ENG-006 | Accounts + sessions API; Godot Login/Register/TamerCreation screens | M0 |
| ENG-007 | Payments package: interfaces + `SandboxProvider`; purchases table and webhook flow with fixtures | M0 |
| ENG-008 | `core/combat`: state, turn order, AP, cards, targeting, damage, elements (from data), statuses, win/lose, capture action — tests for every rule | M1 |
| ENG-009 | Battle AI profiles; `tools/balance_sim` | M1 |
| ENG-010 | Realtime service: battle rooms, snapshots per action, reconnection | M1 |
| ENG-011 | Godot `Battle.tscn` + `BattleEventPlayer` with placeholder rigs | M1 |
| ENG-012 | `tools/validate_assets` + import presets per ART spec | M1 |
| ENG-013 | Overworld: movement, step reporting, server validation, habitat checks with pity, encounter start | M2 |
| ENG-014 | Discovery POIs and NPC Tamers (patrol, sight, rematch flags) | M2 |
| ENG-015 | Capture → collection; taming purchase via sandbox → `tamed`; initial ₱300 Beast flow (D-23) | M2 |
| ENG-016 | Progression (EXP, levels, card unlocks, equip); harvest with eligibility + BE credit + confirmation UI | M2 |
| ENG-017 | Trainer Center timers, Healing Potion (BC), Beast Candy (purchase); Wallet screen | M2 |
| ENG-018 | Windows + Android exports; on-device checklist; VS-1 build on Vultr | M2 |
| ENG-019 | Strip `roll`, `chance`, `variance` from client-facing battle events (gateway) before any public/payment build; not a closed-VS-1 blocker | before public |
| ENG-019 | Zones, presence broadcast, remote Tamers; 10–20 CCU load test | M3 |
| ENG-020 | Referral: codes, edges, ancestry, commission ledger, dashboard API + screen (`referral_enabled`) | M4 |
| ENG-021 | Withdrawals: verification hook, holds, payout interface, status screen (`withdrawals_enabled`) | M4 |
| ENG-022 | First live payment adapter (after Q-P1), purchase history screen, admin + audit tools | M4 |
| ENG-023 | PvP queue and rooms per GDD §8.12 | M5 |

## 6. Definition of done
Implemented, tests written and passing in CI, validator passing, works in the running game against
the server (and on Android where relevant), `implementation_status.md` updated, handoff log lists
what is **not** done. "Compiles" is not done.

## 7. Every session
Follow `documentation/handoff/README.md` §4. After a test failure, re-run only the failing tests
while fixing, then the affected suite once before committing.
