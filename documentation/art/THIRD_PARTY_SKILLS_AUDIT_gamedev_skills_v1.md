# Audit: gamedev-skills/awesome-gamedev-agent-skills (ART, 2026-12-22, H-ART-0143)

Status: PROPOSED. Read-only review of commit `2edd54a` (shallow clone outside the project, `/home/user/gamedev-skills/`). Nothing was installed, executed or copied into the repo. 0 credits.

## What it is
Apache-2.0 collection (author: a single individual maintainer) of 82 Agent Skills (Markdown + a few helper scripts) plus a `router` skill. Covers Godot, Unity, Unreal, web engines and others; also "Game Loop" (idea-to-playable workflow). 355 files, mostly docs, site assets and skill text.

## Security review (static)
- No shell scripts or binaries. Python helpers use only `argparse`, `json`, `pathlib`, Pillow (`create-game-assets/scripts/asset_report.py`, `build_preview_sheet.py`); the repo-level scripts (`validate-skills`, `generate-site`, `run-trigger-evals`, `package-game-loop`) only run `subprocess` for local git or agent evals.
- Network: only CI downloads of Godot and LOVE releases from github.com, and generated site URLs. No credential handling beyond documenting `BUTLER_API_KEY` for itch.io CI.
- Grep for injection phrasing ("ignore previous", "don't tell the user", secrets exfiltration) found none. `sudo` and `npx` appear only as documented user commands.
- The install path it advertises (`npx skills add ... -y` plus a line added to CLAUDE.md telling the agent to always load its `router` first) would change how every session behaves. **Not recommended for this repo** without director approval (CLAUDE.md is shared by three departments).
- Residual risk: skills are instructions to the agent; a future commit could change them. Pin a commit if ever adopted. Limits of this audit: static grep and sampling, not a line-by-line read of all 82 skills.

## Fit to Hiraya Wildlands
| Item | Value to us | Note |
|---|---|---|
| `create-game-assets` | **Medium, ART** | Its workflow matches what ART already does (art-direction brief, asset manifest with source/licence/approval, deterministic normalising, "judge at game scale", provenance record, Steam AI disclosure). Useful ideas to adopt as checklists: provenance fields (tool, version, prompt id, licence terms saved) in `_licenses.md`, and an alpha/seam QA report. We already do most of it. |
| `godot-tilemap`, `godot-export`, `godot-gdscript-headless-testing` | Low, ENG | Our world uses a custom `WorldArt` renderer, not `TileMapLayer`; ENG already has pinned export and GdUnit runbooks and a local godot skills set. |
| `level-design`, `performance-optimization`, `save-systems` etc. | Low | Generic; our rules are in the GDD and server-authoritative architecture. |
| Router / Game Loop | None | Built to generate a new game; conflicts with "preserve the client's game" and department ownership. |

## Gaps it does not cover
Server-authoritative rules, ledger economy, MMO concerns, painted-world style, our originality and cultural rules. It does not replace any of our docs.

## Recommendation
1. Do not install the plugin or edit CLAUDE.md for it.
2. ART may borrow the provenance checklist for `_licenses.md` (already partly done; one open item: record the generation tool's commercial-use terms, `[VERIFY]` in the Stage A row).
3. ENG may skim `godot-export` for web-export notes when preparing the local build (R-ART-049); treat as untrusted reference.
