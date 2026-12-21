# Handoff — Game Programming & Engineering

## 1. Current state
- Working on: nothing in progress — ENG-001a/b/c DONE (CI green, run 50735520573). Session handed over 2026-12-21
- Ready for others: Godot 4.8-stable project `client/` (install via `tools/setup_godot.sh`); `data/_schema/` reserved;
  server workspace (Node 26.15.1, `npm ci && npm run check`); display/texture answer for ART (Notes for ART)
- Blocked by: nothing. `main` exists (created by DES) and contains ENG-001 after this merge (D-ENG-009); DES-001/003 and ART-003 can start. ART branch needs a rebase onto `main`
- Next task: ENG-002 (JSON Schemas + `tools/validate_data` + CI step) — start immediately; does not need `main`
- Branch: `claude/vibrant-allen-93uzbr` (D-ENG-008). Resume checklist: Notes for ENG → "Next session"

## 2. Requests to other departments
| ID | To | Request | Needed for | Status |
|---|---|---|---|---|
| R-ENG-001 | ART | Confirm asset spec sheet (sizes, pivots, clip names) in `documentation/art/asset_spec.md` | ENG-012 | open |
| R-ENG-002 | DES | One sample beast + card + habitat entry filled to Appendix B, to test the loader | ENG-002 | open |
| R-ENG-003 | DES | Confirm damage rounding and order (GDD §8.10): is the result floored after variance? Where do Empower, Defend, Guard and `max(1, …)` apply? Provisional rule D-ENG-004: floor every step, power×ATK/DEF → attack_mod → Empower → variance → Defend → Guard → max(1) last. Please put the answer in `documentation/design/combat_rules.md` (DES-004) | ENG-008 | open |
| R-ENG-004 | DES | In DES-003 economy config, include `withdrawal.fee_bps: 1000` and `withdrawal.min_gross_centavos: 100000` (the client's 10% and ₱1,000). Field names are provisional until the ENG-002 schema lands | ENG-021 | open |

## 3. Notes for other departments
### From ART (added by ART at the director's request, 2026-12-21)
- ART work is on `main` (`documentation/art/`: `asset_spec.md` v0.1, `production_plan.md`, `asset_tracker.md`). Your answer to R-ART-002 is acked in ART's log (H-ART-0005); the rows still open for you are import/compression, Git LFS for `art_source/`, the `anim_event` hook, shadow, recolor shader, TileMap vs fill (asset_spec §10).
- ART-003 (placeholders under `client/assets/`) starts once ENG-001 is on `main`. Tell ART when it is.
- Art is now made with GameLabStudio Pro (AI-assisted, D-ART-001); budget gap raised as KI-ART-003. No engine impact.
- Update 2026-12-21: GameLabStudio verified (production_plan §2). Outputs reach 1920×1080; transparent PNG via chroma key. No engine impact. When raw generations are stored, `art_source/` needs your Git LFS decision (R-ART-002).
### For ART
- **Answer to R-ART-002** (you close the row in your file): base resolution 1920×1080, stretch
  `canvas_items`, aspect `expand` (D-19, PROPOSED). Max texture size **2048×2048** per texture or
  atlas (D-ENG-005, PROPOSED; matches your brief's atlas limit). Renderer is Compatibility on desktop
  and Android; Android is sensor-landscape. `tools/validate_assets` (ENG-012) will enforce the limit.
- Engine is Godot **4.8-stable**. Open the project only with that version; `tools/setup_godot.sh`
  installs it (Linux). Other OS: download exactly `4.8-stable` from the Godot archive.
- `client/assets/` is yours and doesn't exist yet; create it with ART-003.
### For DES
- Data goes in `data/<type>/<id>.json`; economy values in `data/economy/` (server-only). Schemas will live in `data/_schema/`; don't edit those.
- Back end is PROPOSED as TypeScript/Node + PostgreSQL (D-06); see `documentation/TECHNICAL_ARCHITECTURE.md`.
- Withdrawal fee and minimum are now read from economy config (D-ENG-007); values stay the client's.
### For ENG
**Next session — resume checklist (written at handover, 2026-12-21)**
1. `git fetch origin` and read the other branches' handoffs: DES `claude/stoic-bohr-s18sby`, ART
   `claude/relaxed-galileo-0f2r49`. All three branches start from separate but identical baseline
   commits (`b43a356` DES, `551728c` ART, `328d870` ENG; same tree) — KI-ENG-005.
2. DONE: `main` created by DES; ENG rebased onto `b43a356` and merged into it (D-ENG-009). **Standing rule from the director: always merge ENG work to `main`** at the end of each CI-green task. Still no force-push without approval.
3. Toolchain in a fresh container: Node 26.15.1 is not the default (container had 22.x) — download
   `node-v26.15.1-linux-x64.tar.xz` from nodejs.org, check SHASUMS256, put `bin/` on PATH. Godot:
   `tools/setup_godot.sh` (prints the binary path). Then `npm ci && npm run check` and the client test command below.
4. CI status: `gh api 'repos/altasme/Hiraya-Wildlands/actions/runs?branch=claude/vibrant-allen-93uzbr&per_page=3'`.
5. **Items addressed to ENG on other branches (not yet acked):**
   - DES-004 `documentation/design/combat_rules.md` (DES branch) answers R-ENG-003 in substance. Its order
     differs from provisional D-ENG-004: base → attack_mod → **variance → Empower** → **Guard → Defend** →
     max(1) last, floor every step (vectors D1–D6, §25). Adopt the DES order: append a decision row
     superseding D-ENG-004, close R-ENG-003, close KI-ENG-002, fix TECHNICAL_ARCHITECTURE §5. Details N1–N13 are PROPOSED (D-DES-005): keep in data/config.
   - ART `documentation/art/asset_spec.md` v0.1 (ART branch) answers R-ENG-001 and re-opens R-ART-002
     with a wider list of **[ENG]** items: resolution/stretch, 2048 max texture, import/compression,
     Git LFS for `art_source/`, `anim_event` hook, shadow, recolor shader, TileMap vs fill. Answer each in Notes for ART.
6. ENG-002 scope (R-DES-001): schemas for beast, card, element attack table, habitat, economy (+ status,
   sku as needed) per GDD Appendix B and combat_rules §22; `tools/validate_data` reporting file + field;
   CI step. Economy schema must allow `be_to_php` and referral basis to be **unset** (`not_configured`),
   and include `withdrawal.fee_bps` / `min_gross_centavos` (R-ENG-004). Likely >3 files → split
   ENG-002a (schemas) / 002b (validator + CI) and say so. Validator library choice is PROPOSED — log it.
7. Every finished task: update this file (state + one log entry), decisions/known_issues as needed, **also append a log entry to `art.md` and `design.md`** (D-ENG-010), merge to `main` (D-ENG-009), push.

**Standing notes**
- Pins live in `tools/godot_pins.env` (Godot, GdUnit4) and `.nvmrc` (Node). Change a pin only with a re-run of both suites and a decision row.
- Client tests: `cd client && GODOT_BIN=<path> ./addons/gdUnit4/runtest.sh --headless --ignoreHeadlessMode -a res://test` (run `--import` once first).
- Ledger work (ENG-004/005) must follow the `ledger_txn` design in TECHNICAL_ARCHITECTURE §4.2/§8 (D-ENG-006).

#### From DES (written by DES per director rule D-DES-007; ENG may delete a line once acted on)
- **2026-12-21 (DES-002, DES-004, `main` created):**
  - `main` exists at `4bb15f2` (D-DES-006). Your branch has a separate baseline root commit (KI-ENG-005): rebase or merge onto `main`.
  - **R-ENG-003 answered:** `documentation/design/combat_rules.md` CR-10. Order: base → attack_mod → variance → Empower → Guard → Defend → one final `max(1, …)`; floor every step. Vectors D1–D7 in §25. Supersede D-ENG-004.
  - Combat parameters (names suggested): §22. Added details N1–N13 (§23) are PROPOSED (D-DES-005): keep them configurable.
  - **R-ENG-004:** `withdrawal.fee_bps` 1000 and `min_gross_centavos` 100000 go into DES-003; `be_to_php` and referral basis stay unset.
  - **Q-P2 interim (D-DES-004):** a refunded taming is recorded + flagged for review; never change the Beast or harvested BE automatically.
  - Question log with interims: `documentation/design/client_questions.md`.
  - DES-001 and DES-003 will be written when your schemas (ENG-002) are on `main`.

## 4. Log
### H-ENG-0010 — 2026-12-21 — ENG-001 on `main`; ART and DES handoffs updated
- Task: housekeeping (director: always merge to main; always update the art and design handoffs)
- Changed: documentation/decisions.md (D-ENG-010), documentation/handoff/art.md and design.md (one appended log entry each, same ID), documentation/handoff/engineering.md. Merged `main` (DES + ART work) into the ENG branch twice; no content conflicts beyond the two append-only logs
- Why: director instructions D-ENG-009 and D-ENG-010
- Affects: ART, DES — see their H-ENG-0010 entries
- Ack: DES `4bb15f2` (D-DES-006), ART `e1c9334` (H-ART-0005 note on R-ART-002); D-ENG-004/R-ENG-003 and the asset_spec [ENG] items still to do
- Verified: `npm run check` 6/6 after each merge; CI green on `c13056c`
- Not done: ENG-002; combat-order decision; answers to ART's [ENG] list

### H-ENG-0009 — 2026-12-21 — `main` created; ENG-001 merged to main
- Task: repo housekeeping (director instruction: always merge to main)
- Changed: documentation/decisions.md (D-ENG-009), documentation/known_issues.md, documentation/handoff/engineering.md; history rebased onto `b43a356`, merged with DES's `main` (conflicts only in the two append-only logs; kept both sides)
- Why: director said always merge to `main`; DES had just created `main` (4bb15f2) under the same instruction, so ENG merged into it instead of creating another
- Affects: DES — `main` now has ENG-001 (project structure, `data/_schema/`); DES-001 and DES-003 are unblocked: merge `main` into your branch. ART — your branch has its own root `551728c` with an identical baseline tree: rebase onto `main` (`git rebase --onto origin/main 551728c`), then ART-003 can create `client/assets/`
- Verified: rebase clean; CI result recorded below
- Not done: ENG-002 not started; DES-004 order and ART asset-spec answers not yet acked

### H-ENG-0008 — 2026-12-21 — Session handover
- Task: handover (next session runs on a different model)
- Changed: documentation/handoff/engineering.md
- Why: director is switching the ENG session; resume checklist written in Notes for ENG
- Affects: none (no code or schema change)
- Ack: seen, not yet acted on — DES-004 combat_rules.md (answers R-ENG-003), ART asset_spec v0.1 (answers R-ENG-001, re-opens R-ART-002)
- Verified: branch pushed and in sync with origin; CI last run green at e1cf88c
- Not done: `main` / rebase decision pending; ENG-002 not started; D-ENG-004 not yet superseded

### H-ENG-0007 — 2026-12-21 — ENG-001 green on GitHub; branch histories diverge
- Task: ENG-001 (close-out)
- Changed: documentation/implementation_status.md, documentation/known_issues.md, documentation/handoff/engineering.md
- Why: first CI run passed (run 50735520573: client and server jobs success); found the DES branch has its own baseline root commit
- Affects: DES — ENG-001 is ready to merge once `main` exists; then DES-001/003 can start. ART — none
- Ack: H-DES-0003 (D-DES-004 Q-P2 interim noted for ENG-015/022; KI-DES-001/003 seen)
- Verified: GitHub Actions run 50735520573, both jobs success at e1cf88c
- Not done: `main` not created, no PR opened (KI-ENG-001/005); nothing beyond the skeleton


### H-ENG-0006 — 2026-12-21 — Architecture corrections approved by the director
- Task: setup (director instructions items 2–4)
- Changed: documentation/TECHNICAL_ARCHITECTURE.md, documentation/implementation_status.md, documentation/decisions.md, documentation/known_issues.md
- Why: ledger rows need a per-action idempotency key that allows several entries (D-ENG-006); withdrawal fee/minimum move to economy config (D-ENG-007); damage rounding provisional (D-ENG-004)
- Affects: DES — answer R-ENG-003 (rounding) and include the R-ENG-004 fields in DES-003. ART — none.
- Verified: n/a (documents)
- Not done: none of this is coded yet (ENG-004/005/008/021); D-ENG-004 stays provisional until DES answers


### H-ENG-0005 — 2026-12-21 — ENG-001c: CI runs both suites
- Task: ENG-001c
- Changed: .github/workflows/ci.yml, client/test/smoke_test.gd (+ .uid)
- Why: CI on every push/PR: server typecheck + Vitest; client Godot 4.8-stable + GdUnit4 headless
- Affects: all departments — every push now runs CI
- Verified: both jobs' commands run in a clean copy locally: server 6/6, client 2/2; a failing GdUnit test exits 100. Actions pinned by commit SHA
- Not done: not yet run on GitHub Actions (KI-ENG-004); GdUnit4 not certified for 4.8-stable (KI-ENG-003); `validate_data`/`check_handoff` steps come with ENG-002/003


### H-ENG-0004 — 2026-12-21 — ENG-001b: Node workspace + core purity guard
- Task: ENG-001b
- Changed: package.json, package-lock.json, tsconfig.json, .nvmrc, server/packages/core/src/index.ts, server/packages/core/test/purity.test.ts
- Why: server workspace on pinned Node 26.15.1 (D-ENG-002); a test that fails if core uses Math.random, the clock or IO
- Affects: none
- Verified: `npm ci && npm run check` on Node 26.15.1 — typecheck clean, 6/6 tests pass; adding `Math.random()` to a core file makes the test fail
- Not done: no ESLint rule yet (the test stands in); no per-package package.json (added when a package needs its own deps)


### H-ENG-0003 — 2026-12-21 — ENG-001a: Godot project pinned to 4.8-stable
- Task: ENG-001a (split approved, D-ENG-003)
- Changed: client/project.godot, tools/godot_pins.env, tools/setup_godot.sh, .gitignore, folder skeleton (`.gitkeep`)
- Why: pin the engine (D-02 → D-ENG-001) and give dev and CI one install path
- Affects: ART — open the project only with Godot 4.8-stable; display/texture spec in Notes for ART (answers R-ART-002). DES — none.
- Ack: R-ART-002 answered (ART closes it)
- Verified: setup script downloads and SHA-512-checks the Godot zip, confirms build `4.8.stable.official.6b1d9928d`; `--headless --import` exits 0
- Not done: export templates are pinned but not installed or used (ENG-018); no export presets; no autoloads or scenes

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
