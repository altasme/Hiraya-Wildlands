# Decision Register — Hiraya Wildlands

Append only. New entries: `D-<DEPT>-###` (ART, ENG, DES) or `D-CLI-###` for client decisions.
Status labels (client direction 2026-12-21):
**CLIENT-APPROVED** · **PROPOSED** (dev suggestion, needs approval; build prototypes to it) ·
**TBD** (undecided, question in GDD §19) · **TECHNICAL REQUIREMENT** (doesn't change mechanics).
Developer assumptions are never CLIENT-APPROVED. To approve or change an item, append a new row
referencing it; never edit an old row.

| ID | Decision | Status | Owner | Source |
|---|---|---|---|---|
| D-01 | Title "Hiraya Wildlands"; MMORPG; Godot client; Web2; painted 2D top-down | CLIENT-APPROVED | Client | GDD v1 |
| D-02 | Pin the latest Godot 4.x stable at M0; record exact version here | TECHNICAL REQUIREMENT | ENG | — |
| D-03 | Platforms: Windows + Android landscape | PROPOSED | Client | not in v1 |
| D-04 | Build sequence M0–M5 (GDD §18); VS-1 contents per client direction | CLIENT-APPROVED (contents) / PROPOSED (sequence, counts) | Client | Direction 2026-12-21 §4 |
| D-05 | Client is presentation only; all rules server-side in `server/packages/core` | TECHNICAL REQUIREMENT | ENG | GDD v1 §14.3 |
| D-06 | Server in TypeScript/Node.js LTS + PostgreSQL; REST + WebSocket | PROPOSED | ENG | TECHNICAL_ARCHITECTURE §1 |
| D-07 | Element table read as one attack table; "weak against" = defensive view; −20% when defender is strong vs attacker | PROPOSED | DES | GDD §7.2 |
| D-07a | Fixes E1–E9: add missing reciprocals, remove nothing (GDD §7.3) | PROPOSED — awaiting client (Q-C1) | DES | GDD §7.3 |
| D-08 | +25% / −20% / neutral modifiers | CLIENT-APPROVED | Client | GDD v1 §6.3 |
| D-09 | Combat, stats, EXP, AP, cards, turn order, status values (GDD §4.3, §6.2, §8) | PROPOSED | DES | GDD §8 |
| D-10 | Capture as in-battle Essence Capsule action; capsules are BC consumables; HP-scaled chance 5–95% | PROPOSED | DES | GDD §5.5 |
| D-11 | Harvest: L10–29 → L10 reward, L30 → L30 reward; cap 30; highest tier only | PROPOSED — Q-B4 | DES | GDD §6.3 |
| D-12 | PHP taming prices, ₱300 initial Beast, Beast Candy ₱350, harvest rewards, withdrawal (10% fee, ₱1,000 min), six-level referral 5/1/1/1/0.5/0.5 | CLIENT-APPROVED | Client | GDD v1, Direction 2026-12-21 |
| D-13 | Epic L30 reward kept as written (12 BE, ₱3,750) pending Q-E2 | TBD | Client | GDD §6.4 |
| D-14 | ~~Legal Gate LG-1~~ removed as a development blocker per client direction. Production activation of payments, withdrawals and referral is controlled by server feature flags set by the client | CLIENT-APPROVED | Client | Direction 2026-12-21 §1 |
| D-15 | Content data: one JSON file per entry under `data/<type>/`; schemas in `data/_schema/`; economy values in `data/economy/` (server only) | TECHNICAL REQUIREMENT | ENG | GDD App. B |
| D-16 | Recovery location keeps the v1 name "Trainer Center" (v2 rename withdrawn) | CLIENT-APPROVED | Client | GDD v1 §8 |
| D-17 | Overworld 3/4 top-down; battle side view; Beasts appear only in battle/UI | PROPOSED | ART | GDD §14.2 |
| D-18 | Beasts as painted cutout rigs; clips `idle`, `attack`, `cast`, `hit`, `faint`, `capture` | PROPOSED | ART | GDD §14.3 |
| D-19 | Base resolution 1920×1080, stretch `canvas_items`, aspect `expand` | PROPOSED | ENG | ART brief |
| D-20 | Three departments, folder ownership, handoff protocol | PROPOSED | Director | handoff/README.md |
| D-21 | Each dept pushes its own branch and opens PRs to `main`; never pushes to `main` | PROPOSED | Director | CLAUDE.md §3 |
| D-22 | Rarity base-stat lift +0/5/10/15/20%; encounter weights per habitat | PROPOSED | DES | GDD §4.4 |
| D-23 | Initial Beast: pick 1 of 3 starters, pay ₱300, created `tamed` at L1 | PROPOSED — Q-B1 | DES | GDD §4.6 |
| D-24 | Collection capacity 100 in VS-1 | PROPOSED — Q-B2 | DES | GDD §4.7 |
| D-25 | Habitat additions for Volt, Aero, Umbra, Lux, Arcane | PROPOSED — Q-W1 | DES | GDD §5.2 |
| D-26 | Harvest confirmation: summary screen + 1.5 s press-and-hold | PROPOSED | DES | GDD §6.5 |
| D-27 | PvP sync: server-authoritative, 30 s timer, 60 s reconnect, sequence numbers | PROPOSED | ENG | GDD §8.12 |
| D-28 | Trainer Center: 2 min per fainted Beast, 30 s per damaged Beast | PROPOSED | DES | GDD §9 |
| D-29 | Referral commission rounding: floor per recipient in centavos | PROPOSED — Q-R7 | ENG | GDD §12 |
| D-30 | Money storage: BC integer, BE micro-units (1 BE = 1,000,000), PHP centavos | TECHNICAL REQUIREMENT | ENG | GDD §10.4 |
| D-31 | Development and VS-1 use a sandbox payment adapter; no live money until a provider is chosen (Q-P1) | TECHNICAL REQUIREMENT | ENG | GDD §16 |
| D-32 | BE→PHP conversion is not assumed; `be_to_php` is config and withdrawals return `not_configured` until the client sets it | TECHNICAL REQUIREMENT | ENG | GDD §10.5, Q-E1 |
| D-ENG-001 | Godot pinned to **4.8-stable** (build `4.8.stable.official.6b1d9928d`, released 2026-12-10), with matching export templates `Godot_v4.8-stable_export_templates.tpz`; SHA-512s in `tools/godot_pins.env`. Client tests: GdUnit4 **v6.2.3** (commit `f2e4f86`). Dev and CI install only via `tools/setup_godot.sh`; no "latest" references. Fulfils D-02 | TECHNICAL REQUIREMENT | ENG | Director instruction 2026-12-21; ENG-001a |
| D-ENG-002 | Node.js pinned to **26.15.1** (Active LTS "Lithium") in `.nvmrc` and `package.json` engines; TypeScript 7.1.2, Vitest 5.1.2 exact versions. Applies only while D-06 stands | TECHNICAL REQUIREMENT | ENG | ENG-001b |
| D-ENG-003 | ENG-001 split into ENG-001a (Godot project + pinned toolchain), ENG-001b (Node workspace + core purity test), ENG-001c (CI running both suites). Exception to the 3-file rule approved by the director because the skeleton needs several config files; `.gitkeep` folder placeholders are not counted | CLIENT-APPROVED (director) | Director | Director instruction 2026-12-21 |
| D-ENG-004 | **PROVISIONAL, pending DES (R-ENG-003):** damage rounds down after every step, order power×ATK/DEF → attack_mod → Empower → variance → Defend → Guard → max(1, …) last. Implementation rule only; not a game-design decision; replaced by DES's answer | PROPOSED — awaiting DES | ENG | Director instruction 2026-12-21; GDD §8.10 |
| D-ENG-005 | Display per D-19 (1920×1080, `canvas_items`, `expand` — D-19 itself is PROPOSED). Added: max texture 2048×2048 per texture/atlas (matches ART brief §5 atlas size); Compatibility renderer on desktop and mobile; Android sensor-landscape. Answers R-ART-002 | PROPOSED | ENG | ENG-001a |
| D-ENG-006 | Ledger idempotency: one `ledger_txn` row per business action, `UNIQUE (account_id, idem_key)` plus `request_hash`; entries carry `txn_id` + `entry_no` with `UNIQUE (txn_id, entry_no)`. Retries return the stored result; a reused key with different parameters is rejected (TECHNICAL_ARCHITECTURE §4.2, §8) | TECHNICAL REQUIREMENT | ENG | Director instruction 2026-12-21 |
| D-ENG-007 | Withdrawal fee and minimum read from `EconomyConfig.withdrawal.fee_bps` / `min_gross_centavos`; configured values stay the client's 10% (1000 bps) and ₱1,000 (100000 centavos). Technical change only; withdrawal policy (D-12) unchanged | TECHNICAL REQUIREMENT | ENG | Director instruction 2026-12-21 |
| D-ENG-008 | ENG work is pushed to `claude/vibrant-allen-93uzbr` (the branch this session may push to) instead of `eng/<slug>`; `main` does not exist on GitHub yet, so no PR can be opened until the director creates it | TECHNICAL REQUIREMENT | ENG | Session constraint 2026-12-21 |
| D-ENG-009 | Director instruction 2026-12-21: **always merge ENG work to `main`**. Overrides the "never push to main / open a PR" part of D-21 and CLAUDE.md §3 for ENG. `main` was created by the DES session (same instruction) at `4bb15f2`; ENG commits were rebased onto the shared root `b43a356` and merged with `main`. ENG pushes finished, CI-green work to `main` at the end of each task; the working branch `claude/vibrant-allen-93uzbr` is kept in sync. Other departments are unaffected until the director says so | CLIENT-APPROVED (director) | Director | Director instruction 2026-12-21 |
| D-DES-001 | Director approves DES-001: the GDD §7.4 table (v1 content + fixes E1–E9) is the authoritative development source for all 12 elements; no other matchup changes without approval. Client approval still pending | PROPOSED — director-approved for development; awaiting client (Q-C1) | Director / DES | Director direction 2026-12-21 |
| D-DES-002 | Sequencing: DES-002 and DES-004 (documentation only) first; DES-001 and DES-003 held until ENG-001 creates the project structure and `data/` | PROPOSED (director-approved process) | Director | Director direction 2026-12-21 |
| D-DES-003 | Environment exception: this DES session commits to `claude/stoic-bohr-s18sby`, not `des/<slug>`; the remote has no `main`, so no PR is opened. Normal protocol (D-21) resumes once the repository supports it. Baseline docs imported unchanged from the director's upload as the first commit | PROPOSED (director-approved process) | Director | Director direction 2026-12-21 |
| D-DES-004 | Q-P2 interim: on a refunded/charged-back taming, the server records the refund, applies the CA commission adjustment, writes an audit entry and flags the account and Beast for operator review; it does NOT change the Beast's state, level, EXP or harvested BE automatically | TECHNICAL REQUIREMENT (interim until Q-P2 is answered) | DES | `documentation/design/client_questions.md` Q-P2 |
| D-DES-005 | Combat details added in `documentation/design/combat_rules.md` §23 (N1–N13: battle-start fill, no encounters without a battle-ready Beast, stun timing, damage modifier order with one final min 1, status timing and DoT min 1, faint replacement at round start, capture gives EXP, level-up HP, items not usable in battle, etc.) | PROPOSED — not client-approved (part of D-09 approval) | DES | DES-004 |
| D-ART-001 | Art production tool: GameLabStudio **Pro Plan** (AI-assisted art and asset production); available subscription budget **$20**; 8-Beast scope and quality unchanged; gaps are reported as `[CLIENT]` decisions, never silent cuts. Plan limits and terms to be verified (R-ART-003) | CLIENT-APPROVED | Client | Client direction to ART 2026-12-21 |
| D-ART-002 | This ART session commits and pushes on `claude/relaxed-galileo-0f2r49` instead of `art/<slug>`; no artificial `main`; no PR is claimed until one exists (KI-ART-001) | CLIENT-APPROVED (director direction) | Director | Client direction to ART 2026-12-21 §3 |
| D-ART-003 | GameLabStudio workflow: ART writes prompt packs and does QA, slicing, rigs and import; a named operator (director or delegate) runs the generations, because the ART session has no account and can't reach the site (`documentation/art/production_plan.md` §3) | PROPOSED | ART | production_plan.md |
| D-ART-004 | Asset spec v0.1 (`documentation/art/asset_spec.md`): sizes, naming, rig contract, clip event keys, import settings | PROPOSED — ENG to confirm [ENG] items (R-ART-002) | ART | ART-002 |
| D-DES-006 | Director standing rule (2026-12-21): "always merge to main". DES merges its finished work into `main` after every task. `main` was created at `a7188e3` (baseline `b43a356` + DES-002, DES-004, DES handoff). Supersedes the "never push to main" line in CLAUDE.md §3 for DES. The ENG and ART branches were not touched; they still hold separate baseline commits (KI-ENG-005) and must be rebased or merged onto `main` by their own sessions | CLIENT-APPROVED (director direction) | Director | Director instruction 2026-12-21 |
| D-ENG-010 | Director instruction 2026-12-21: after each finished task ENG also appends a log entry to `documentation/handoff/art.md` and `documentation/handoff/design.md`, marked "[posted by ENG at the director's request]". Overrides handoff README §1 rule 2 for ENG's append-only log entries; ENG never edits ART's or DES's current state, requests or older entries | CLIENT-APPROVED (director) | Director | Director instruction 2026-12-21 |
| D-DES-007 | Director standing rule (2026-12-21): after every finished task DES also updates the ART and ENG handoff files, in a block headed "From DES" under *Notes for ART/ENG* (exception to handoff README rule 2, "write only your own handoff file"). DES writes nothing else in those files; their requests, state and logs stay theirs | CLIENT-APPROVED (director direction) | Director | Director instruction 2026-12-21 |
<<<<<<< HEAD
| D-ENG-011 | Supersedes D-ENG-004: engine uses DES's damage order from `combat_rules.md` CR-10 (floor every step; base → attack_mod → variance → Empower → Guard → Defend → one final max(1)). Still PROPOSED (D-09, D-DES-005); closes R-ENG-003 and KI-ENG-002 | PROPOSED (DES, D-09) | ENG | `documentation/design/combat_rules.md` CR-10 |
| D-ENG-012 | Data validation: JSON Schema draft 2020-12 validated with Ajv 8.20.0 (strict mode); `tools/validate_data` run by `npm run validate:data` and in CI. Data layout (PROPOSED): `data/elements/attack_table.json`, `data/economy/{taming,harvest,withdrawal,conversion,referral}.json`; entry types in plural folders `data/<type>s/<id>.json` (ENG-002c). Money fields are integers (centavos, micro-BE, bps). CLIENT-APPROVED values are checked as errors in `ca_values.ts`; unset TBD values (`be_to_php`, referral basis/currency/settlement/threshold) are `null` or absent and only warn (D-32) | TECHNICAL REQUIREMENT (layout PROPOSED) | ENG | ENG-002a/b; R-DES-001 |
=======
| D-ART-005 | GameLabStudio is used through its REST API (`api.gamelabstudio.co`, header `X-API-Key`) by the ART session once the director stores the key as an environment network secret (never in chat or the repo); generative-fill and Image Editor steps are done by an operator in Studio. Spend rules: low quality (0.5 credit) to explore, standard (1 credit) for finals, director-set per-session cap, every job's credits logged in the tracker. Verified plan facts: `documentation/art/production_plan.md` §2 | PROPOSED | ART | production_plan.md §3 |
>>>>>>> origin/main
