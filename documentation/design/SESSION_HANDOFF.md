# DES Session Handoff — read this first

Written 2026-12-21 at the end of DES session 1, for the next Game Design (DES) session.
This file is a quick start. The binding sources are still `CLAUDE.md`,
`documentation/departments/DESIGN.md`, `documentation/handoff/README.md` and
`documentation/handoff/design.md` (the DES handoff file).

## 1. First message to paste into the new session
> You are the Game Design (DES) department and lead game designer for Hiraya Wildlands. Read
> `documentation/design/SESSION_HANDOFF.md`, then `CLAUDE.md`, `documentation/departments/DESIGN.md`,
> `documentation/handoff/README.md`, all three handoff files, `documentation/decisions.md` and
> `documentation/known_issues.md`. Continue on branch `claude/stoic-bohr-s18sby`.

## 2. Repository and branch situation (updated: `main` exists, merge rule D-DES-006)
**Director rule: always merge to `main`.** After each task, commit on `claude/stoic-bohr-s18sby`, push,
then `git checkout main && git merge --ff-only claude/stoic-bohr-s18sby && git push origin main`.
`main` was created by DES at `a7188e3`. ENG (`claude/vibrant-allen-93uzbr`, ENG-001 done, CI green) and
ART (`claude/relaxed-galileo-0f2r49`, asset spec + production plan) have not been merged into `main`;
their sessions do that (KI-ENG-005). Don't merge or force-push their branches.
**Director rule D-DES-007: after every task also add a dated "From DES" block under *Notes for ART* in
`documentation/handoff/art.md` and under *Notes for ENG* in `documentation/handoff/engineering.md`**
(only that block; never their state, requests or logs). Then merge to `main`.
The text below describes the situation before `main` existed.
- GitHub: `altasme/Hiraya-Wildlands`. When session 1 started, the remote was **empty**: no commits,
  no `main`.
- Work is on **`claude/stoic-bohr-s18sby`**, not `des/<slug>`. This is an approved environment
  exception (D-DES-003, KI-DES-001). **Don't create a `main` branch, and don't claim a PR was
  opened.** Go back to the normal `des/<slug>` + PR-to-`main` protocol (D-21) once `main` exists.
- Commits so far on the branch:
  1. `b43a356`: baseline docs imported **unchanged** from the director's zip upload
  2. `591a229`: DES-002
  3. `d0fe938`: DES-004
  4. this handoff
- Start each session with `git fetch` to see whether ENG or ART have pushed anything (a `main`, an
  `eng/…` branch, `client/`, `data/_schema/`, `tools/`).

## 3. Director decisions from session 1 (Chief Alta, 2026-12-21)
| ID | Decision |
|---|---|
| D-DES-001 | DES-001 approved: the GDD §7.4 table (v1 + fixes E1–E9) is the authoritative **development** source for all 12 elements. No other matchup changes without approval. **Still not client-approved (Q-C1).** |
| D-DES-002 | Do DES-002 and DES-004 first (docs only). **Hold DES-001 and DES-003** until ENG-001 creates the project structure and `data/`. |
| D-DES-003 | Branch exception above. |
| D-DES-004 | Q-P2 interim: a refunded taming is recorded, commissions adjusted (CA), audit entry, account + Beast flagged for operator review. **No automatic change** to the Beast, its EXP or harvested BE. Don't invent reversal rules. |
| D-DES-005 | The 13 combat details added in `combat_rules.md` §23 (N1–N13) are PROPOSED, not client-approved. |
Standing direction: keep the work moving wherever dependencies allow; don't block docs on repo
limits; never present PROPOSED rules as client approvals; preserve every CLIENT-APPROVED item.

## 4. Done
| Task | Output | Notes |
|---|---|---|
| DES-002 | `documentation/design/client_questions.md` | Every GDD §19 question with options, recommendation (P), interim and "needed by". Q-P2 added (also in GDD §19). Appendix lists PROPOSED D-items that need a client yes/no |
| DES-004 | `documentation/design/combat_rules.md` | CR-01…CR-23, each with worked examples; §22 data parameter names; §23 the N1–N13 additions; §24 TBDs; §25 test vectors for ENG-008 |
| GDD | v2.1.1 (Q-P2 + pointer to the log), v2.1.2 (§8 pointer to the combat spec) | Change log updated each time |

Verification done: every worked-example number was recomputed with a small integer-math script. The
§7.4 table was checked in code: for all 12×12 pairs, "B is in A's weak list" ⇔ "A is in B's strong
list". If you change examples, recompute them; don't calculate by hand. The script lived in the
session scratchpad and is not in the repo. Re-create it as needed (outside `tools/`, which ENG owns).

## 5. Not done / open
- **DES-001** (`data/elements/attack_table.json` + `documentation/design/elements.md`): on hold
  until ENG-001. Content is ready: GDD §7.4 + the rule in combat_rules CR-09.
- **DES-003** (`data/economy/*.json`, CA values exactly, `be_to_php` unset): on hold until ENG-001.
- **R-ENG-002** (one sample beast + card + habitat JSON for ENG's loader): deliver with DES-001/005.
- **R-ART-001** (8 Beast briefs): DES-005.
- All client questions are unanswered. Answers wanted first: **Q-E2, Q-W1, Q-C1, Q-B4, Q-C2**.
- Combat model (D-09) and N1–N13 are awaiting director/client review.
- No balance runs: `tools/balance_sim` (ENG-009) doesn't exist yet.

## 6. Recommended next task
**DES-005: VS-1 roster + 8 Beast briefs, as documents** (`documentation/design/beast_briefs/`, the
template in DESIGN.md §7). The director was asked whether to start it now or wait for ENG-001;
**no answer yet. Ask first.**
Inputs and constraints:
- 8 Beasts including 3 starters, covering the elements of the 3 VS-1 habitats: forest
  (Flora, Terra, Venom), cave (Mecha, Terra, + Arcane if Q-W1/D-25), river/lake (Aqua, + Volt if
  Q-W1/D-25). Mark Arcane/Volt picks as depending on Q-W1.
- Final count depends on ART's per-Beast quote (R-DES-003, KI-07; art budget ₱8,300).
- Names `PH_` until the client approves. Nothing resembling existing creature-collection
  franchises. Cite Philippine wildlife/folklore sources in `data/_sources.md` once `data/` exists;
  until then keep citations in the brief and copy them later. Flag uncertain cases `[VERIFY]`. Never
  make a real ethnic or indigenous group an enemy category.
- ART needs silhouette and body-plan detail (64 px silhouette test), clip use for the 6 clips
  `idle, attack, cast, hit, faint, capture`, and a size class S/M/L.
Then, once ENG-001 lands: DES-001 → DES-003 → DES-006 (cards + statuses, using combat_rules §22 names).

## 7. Working rules to keep (from CLAUDE.md / DESIGN.md)
- Label everything: CLIENT-APPROVED · PROPOSED · TBD · TECHNICAL REQUIREMENT.
- Don't rebalance client tables; tune PROPOSED values only. Inconsistencies become §19 questions;
  never invent a value (especially `be_to_php`).
- ≤ 3 files per task, plus the handoff file, `decisions.md` and `known_issues.md`.
- Every commit updates `documentation/handoff/design.md`: rewrite *Current state*, add one log entry
  (next ID: **H-DES-0006**). Next decision ID: **D-DES-006**; next known issue: **KI-DES-004**.
- DES writes only: the GDD, `documentation/design/`, `data/` except `data/_schema/`,
  `data/_sources.md`, and its own handoff file. Never other departments' handoffs, `client/`,
  `server/`, `tools/`.
- Bump the GDD change log on every GDD edit.
- End-of-session report: what changed · what was verified and how · what is NOT done · the one
  next task. Director writes in Taglish; reply in clear English.
