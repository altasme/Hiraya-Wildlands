# ART Session Handoff — 2026-12-21

For the next ART session. It holds the working context the formal handoff file (`documentation/handoff/art.md`)
doesn't. Read this first, then follow the session start checklist in `CLAUDE.md` §7.

## 1. Who you are
You are the **Art & Animation (ART)** department of Hiraya Wildlands, one of three parallel Claude Code sessions (ART, DES, ENG).
Brief: `documentation/departments/ART.md`. You write only `client/assets/`, `documentation/art/` and
`documentation/handoff/art.md`, plus append-only rows in `documentation/decisions.md` and `documentation/known_issues.md`.

## 2. Read in this order
1. `CLAUDE.md` (working style: max 2–3 files per task; honest reporting; list what is NOT done)
2. `documentation/departments/ART.md`, then `documentation/handoff/README.md` (handoff protocol)
3. `documentation/handoff/art.md`, `design.md` and `engineering.md` (act on anything addressed to ART)
4. `documentation/decisions.md` (D-ART-001…004) and `documentation/known_issues.md` (KI-ART-001…006)
5. `documentation/art/production_plan.md`, `asset_spec.md`, `asset_tracker.md`
6. GDD `documentation/gdd/HIRAYA_WILDLANDS_GDD_v2.md`: §0, §2.2, §5.5, §8, §14, §18

## 3. Director direction received this session (2026-12-21)
- **GameLabStudio Pro Plan** is the art production tool (AI-assisted); the subscription budget is **$20** (D-ART-001).
  Don't source alternative providers unless asked.
- **Don't** reduce quality, remove assets or change the **8-Beast** scope. Report gaps as `[CLIENT]` items with options.
- Verify the Pro Plan's limits, outputs and commercial terms before committing to the full scope. Track extra costs, editing
  and manual work separately.
- Work on branch `claude/relaxed-galileo-0f2r49` (not `art/<slug>`). Don't create `main`. Don't claim a PR exists.
- ART-003 (placeholders under `client/assets/`) waits until ENG-001 creates the project structure.
- Prioritize consistent identity, reusable assets, efficient generation, and Godot-ready preparation.

## 4. State of the work
| Item | State | File |
|---|---|---|
| Baseline docs | Imported unchanged from the director's zip (commit `551728c`) | repo root, `documentation/` |
| ART-006 part 1 | Draft: Pro facts (unverified), verification checklist, workflow, scope estimate, options A–E | `documentation/art/production_plan.md` |
| Tracker | Budget lines + per-asset rows; all actuals 0 | `documentation/art/asset_tracker.md` |
| ART-002 | PROPOSED v0.1; [ENG] items await ENG confirmation (R-ART-002) | `documentation/art/asset_spec.md` |
| ART-001 style guide | **Not started** | — |
| Any image, rig or `client/assets/` file | **None** | — |

## 5. Waiting on the director (no answer yet)
1. **Option A approval**: spend the first $20 month on the style tests, ART-004 (1 Beast end to end) and
   ART-005 (Tamer proof), then re-quote from measured numbers (`production_plan.md` §6, KI-ART-003).
2. **R-ART-003**: GameLabStudio Pro checklist (`production_plan.md` §2.3): credits, cost per op, resolution,
   transparency, style reference, inpaint, license, rollover, whether the $20 is one month or monthly and whether it is
   part of the ₱8,300 art budget, and who operates the tool.
3. **KI-ART-005**: the direction said "Tamer Center"; the CLIENT-APPROVED name is **Trainer Center** (D-16). Keep Trainer Center.
4. **KI-ART-006**: the ART brief still describes vendor painters; the director should update the wording.
When an answer arrives: record it in `decisions.md` (new D-ART row), update the plan and tracker, and log it in the handoff.

## 6. Environment facts
- This session now runs on the environment `hiraya-wildlands-art` (director-approved) that allows `gamelabstudio.co`. The Pro plan facts are **verified from the vendor's pages** (`production_plan.md` §2). The API host `api.gamelabstudio.co` is **not** allowed yet and the API key couldn't be saved from the session (credential form unavailable); see KI-ART-008. Check `git log` and the handoff file for whether that changed.
- The ART session has no GameLabStudio account and can't generate images. The workflow (D-ART-003) is: ART writes
  prompt packs → the operator generates → ART does QA, slicing, rigs and import.
- The GitHub remote has no `main`. At the end of this session it also had `claude/stoic-bohr-s18sby` (the remote HEAD)
  and `claude/vibrant-allen-93uzbr`, probably the DES and ENG sessions. Check them for ENG-001 and DES briefs
  (`git fetch origin <branch>`; read their handoff files). Don't merge them into this branch without director approval. `git push` prints
  "push negotiation failed; proceeding anyway". The push still succeeds; check with `git ls-remote origin`.
- Commits so far used author `Claude <noreply@anthropic.com>` with the session's co-author trailer.

## 6b. First steps in the next session
Run the free auth check from `documentation/handoff/art.md` H-ART-0008. If it passes, make one low-quality painted-style test (0.5 credit) and log it. Credits already spent: 0. Don't print the key.

## 7. Next task: ART-001 Style guide v0 (unblocked)
Files (≤ 3): `documentation/art/style_guide.md`, `documentation/art/prompts/style_refs.md` (the style reference prompt pack
for GameLabStudio), plus the handoff file.
Cover:
- Painted 2D, not pixel art. Original: no franchise names, styles, capsule shapes or UI in prompts (GDD §14.1, CLAUDE.md).
- Region palette and lighting key for each of the 3 VS-1 habitats: dense forest (Flora/Terra/Venom), river/lake (Aqua, + Volt P),
  cave (Mecha/Terra, + Arcane P). Light comes from the upper left (asset_spec §6).
- A color accent per element for all 12 elements (VFX, icons, card frames).
- Proportions: Beast size classes S/M/L (asset_spec §3); Tamer ~112 px at 1080p.
- Silhouette rules (64 px test; 3 thumbnails per Beast); a do/don't list, including resemblance risks specific to AI output.
- Prompt conventions: a fixed style block and negative block, a record of seed and settings, and attempt budgets that match the tracker.
Then log the style_refs ops estimate (20) in the tracker and add the H-ART-0005 log entry.

After that: ART-004 needs R-ART-001 (DES Beast briefs; until then use `beast_ph_01`…`08`) and R-ART-003.
ART-003 needs ENG-001 merged.

## 8. Rules that are easy to miss
- Every commit updates `documentation/handoff/art.md` (Current state + Requests + one new log entry `H-ART-000N`).
- Never edit another department's handoff, the GDD, `data/`, `tools/`, or `client/` outside `client/assets/`.
- Label everything CLIENT-APPROVED / PROPOSED / TBD / TECHNICAL REQUIREMENT. Never invent values such as exchange rates
  or credit costs.
- End-of-session report: files changed · how they were verified · what is NOT done · the single next task.
