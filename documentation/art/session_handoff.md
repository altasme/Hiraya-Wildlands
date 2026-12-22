# ART Session Handoff — catch-up file (updated 2026-12-21, end of session 1)

> **OUTDATED (marked H-ART-0085).** Written at the end of session 1: sections about the rig pipeline, the API key problem (KI-ART-008, resolved: the proxy injects the key) and the early backlog no longer describe the project. Current state: `documentation/handoff/art.md` §1 and the log; the proposed replacement is the draft `documentation/handoff/art/status.md`. Kept as history; not edited further.

Read this first, then follow `CLAUDE.md` §7. Everything here is also in the repo; this file only points to it
and says what to do next. **Never print, store or commit the GameLabStudio API key.**

## 1. Who you are
You are the **Art & Animation (ART)** department of Hiraya Wildlands (parallel sessions: DES, ENG). Brief:
`documentation/departments/ART.md`. You write `client/assets/`, `documentation/art/`, `documentation/handoff/art.md`, plus append-only
rows in `decisions.md` / `known_issues.md`. Director standing rules (typed in chat 2026-12-21): **merge to `main` after every finished task**;
**after every finished task also add a short "From ART" note to the ENG and DES handoff files** (one block per file; D-DES-006/007; KI-ART-007).
Branch: `claude/relaxed-galileo-0f2r49` (D-ART-002). Push it and `main` together: `git push origin <branch>:main <branch>`; merge `origin/main` first.

## 2. Director direction (2026-12-21)
- **GameLabStudio Pro** is the production tool, **$20** subscription budget (D-ART-001). No other providers.
- Don't reduce quality, drop assets or change the **8-Beast** scope. Gaps become `[CLIENT]` items with options.
- "Tamer Center" in the direction = the CLIENT-APPROVED **Tamer Center** (D-16). Keep Tamer Center (KI-ART-005).
- No artificial `main` / no claimed PRs: `main` now exists (created by DES) and work is merged directly.

## 3. What exists (all on `main`)
| Item | State | File |
|---|---|---|
| Production plan, verified Pro facts, options A–E | v2, needs director decision | `documentation/art/production_plan.md` |
| Asset tracker (budget, per-asset ops/credits/hours) | planning numbers; actuals 0 | `documentation/art/asset_tracker.md` |
| Asset spec v0.1 | PROPOSED; some [ENG] items still open | `documentation/art/asset_spec.md` |
| ART-001 style guide | **not started** (next task) | — |
| Any image, rig, or `client/assets/` file | **none** | — |
Verified GameLabStudio facts (read from the vendor's pages): Pro $20/mo = 250 credits, never expire; artwork 0.5 (low) / 1 (standard) credit; up to
1920×1080 at the same cost; transparent output, references, tileable textures, orientation controls; API + MCP included; commercial use OK, no
resale of raw outputs as packs, no non-infringement warranty. Estimated full VS-1 scope ≈ 460–610 credits ≈ $37–49 (planning case).
Unknown: generative-fill cost (Studio only; the REST API has no edit endpoint), high-quality price, bundle prices, training use of uploads.
Style risk: the tool leans pixel art; Hiraya is painted 2D (KI-ART-009).

## 4. What changed in other departments (read, then ack in your log)
- **DES delivered R-ART-001 and R-ART-004:** `documentation/design/vs1_roster.md`, `documentation/design/beast_briefs/beast_ph_01.md … 08.md`,
  `documentation/design/world/vs1_art_counts.md` (2 bodies, 3 hairs, 2 outfits, 6 skin tones and 6 hair colors by recolor, portrait for the
  challenger only, Tamer Center exterior only). Roster: 01 Sprigdeer (Flora, S, starter) · 02 Mudhorn (Terra, M, starter) · 03 Hoodfang (Venom, M, starter) ·
  04 Sailback (Aqua, S) · 05 Sparkeel (Volt, M) · 06 Scalewall (Mecha, M) · 07 Glimmerbat (Arcane, L) · 08 Stinkbloom (Flora, L). Names are `PH_`. Briefs say
  to start ART-004 from `beast_ph_01` or the director's pick. Update the tracker to the real counts (e.g. Tamer options 2/3/2, challenger portrait only).
- **R-DES-004 (open, to ART and ENG):** confirm Defend has no clip and is shown as a guard VFX over `idle` (no 7th clip). ART's position: agree (asset_spec §3.2).
- **ENG:** ENG-001/002/003 done on `main` (Godot 4.8-stable project in `client/`, schemas in `data/_schema/`, `tools/check_handoff` in CI).
  `client/assets/` doesn't exist yet, so **ART-003 is unblocked**. ENG answered R-ART-002 in part (1920×1080, `canvas_items`/`expand`, 2048² max texture, Compatibility renderer).
  Still unanswered: import/compression, Git LFS for `art_source/`, `anim_event` hook, shadow, recolor shader, TileMap vs fill.
  Check the CI check_handoff rules before touching ENG/DES handoff files.

## 5. API key and environment — where it stands
- Environment: `hiraya-wildlands-art` (personal, created with the director's approval). The director later set its network to **unrestricted** (wider than asked; may narrow to limited, because a saved network secret allows its own host).
- The director saved a network secret: host `api.gamelabstudio.co`, header `X-API-Key`, no prefix (verified with `get_environment`; value not visible).
- **Auth check still fails:** `GET https://api.gamelabstudio.co/v1/jobs/00000000-0000-0000-0000-000000000000` with a placeholder `X-API-Key` header returns **401 "Invalid API key"**
  (the host is reachable; no credits used). Possible causes: this session never picked the secret up (new session needed), a wrong or stale value, or the key isn't active.
  The first key was shared as a chat upload, so the director was told to rotate it.
- In a **new session**: re-run that one `curl` (placeholder header; the proxy injects the real key). 404/422 = key works. 401 = tell the director to re-enter the key value or check the API Keys page.
  `request_credential` was refused in session 1 ("do not call again"); the director enters secrets in the environment settings.
  Don't ask for the key in chat; don't write it anywhere.

## 6. Next steps (in order)
1. Auth check (§5). If it passes: one low-quality painted-style test image (0.5 credit), record job ID, prompt, credits and the result in the tracker.
2. **ART-001** style guide: `documentation/art/style_guide.md` + `documentation/art/prompts/style_refs.md` (prompt pack: fixed style block, negative block, seed/settings log,
   attempt budgets). Cover painted-not-pixel, region palettes and lighting for forest/river-lake/cave, 12 element accents, proportions, silhouette rules, do/don't, and resemblance risks.
3. Ack R-ART-001/R-ART-004 in the handoff, answer R-DES-004, update the tracker counts and R-DES-003 quote (≈ 33 ops ≈ 17–33 credits ≈ $1.3–2.6 per Beast before editing; ₱ after ART-004).
4. ART-003 placeholders under `client/assets/_placeholder/` (spec: asset_spec §9) once style is settled; then ART-004 with `beast_ph_01`.
5. Decisions still waiting on the director: **Option A** (spend the first Pro month on style test + 1 Beast + Tamer proof, then buy the rest), whether $20 is one month or monthly and inside the ₱8,300, generative-fill price, who operates Studio edits.

## 6b. Parked references (director: "use those repos for later", 2026-12-21). Not installed; nothing copied
| Repo | License | Use later |
|---|---|---|
| https://github.com/gamedev-skills/awesome-gamedev-agent-skills | Apache-2.0 | Candidates to copy as reference, after reading in full: `create-game-assets`, `godot-animation`, `godot-shaders` (also `godot-ui-control`, `game-ui-ux`). Don't run its install command: it adds 82 skills and edits `CLAUDE.md` (director-owned) |
| https://github.com/WU-HAOTIAN34/2dimg2motion | MIT | Ideas only: identity-lock prompts, frame-count check, base-image standardizing. It redraws whole frames, not cutout rigs |
| https://github.com/asaeed/sprite-animation-skill | **no repo license found** (examples have their own notices) | Read-only guidance: segmented-rig limits, sheet audit, staged acceptance. Don't copy text; don't run `install.sh` |
Idea to test in ART-004 (PROPOSED, not decided): compare a cutout rig with GameLabStudio image → video → spritesheet for the same Beast. Credits ≈ 2 per clip (low) to 5 (standard); risks are the 2048² atlas limit, phone memory and frame-to-frame drift.

## 7. Rules that are easy to miss
- Every commit updates `documentation/handoff/art.md` (Current state, Requests, one new log entry `H-ART-0010` next) and the ENG/DES "From ART" notes; merge to `main`.
- Don't edit the GDD, `data/`, `tools/`, or `client/` outside `client/assets/`. Label everything CLIENT-APPROVED / PROPOSED / TBD / TECHNICAL REQUIREMENT. Never invent values.
- Spend rules (D-ART-005): low quality to explore, standard for finals, director-set cap per session, every job's credits logged.
- Report: files changed · how verified · what is NOT done · the single next task.
