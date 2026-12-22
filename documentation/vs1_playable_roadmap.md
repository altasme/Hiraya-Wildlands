# VS-1 playable prototype: loop audit and roadmap (ENG, 2026-12-22, H-ENG-0069)

Status words: **Implemented** (code committed) · **Tested** (automated or live-server test) · **Integrated** (reachable in the running client) · **Device-verified** (Redmi 14C; none yet). Effort = ENG working sessions, an estimate not a promise.
Boundaries kept: `payments_enabled` never enabled outside throwaway test databases; no approved asset replaced; no rule or VFX change; handoff drafts uncommitted.

## 1. This session's integration results (priorities 1–3)
| Item | Result | Evidence |
|---|---|---|
| All eight approved battlers in the real battle scene | **Implemented, tested, integrated** (desktop render under xvfb). The sprite allow-list is now all eight; unknown species still draw a coloured box. Approved files untouched | `battler_roster_test.gd`; `documentation/review/art_review/compare_L*_*.jpg` |
| Batch 1 candidates, side by side | Imported to `client/assets/_candidates/` (24 PNG + `.import`, `_licenses.md` row, excluded from every export). `tools/art_review.sh` renders the same 3v3 layout with approved vs candidate art in the real `BattleScreen`; the game never loads candidates | 6 layouts × 2 resolutions (1640×720 phone emulation, 1920×1080) |
| Candidate compatibility | All 8 candidate battlers have the same silhouette-height class and the same 8 px bottom gap as the approved files, so the unchanged row scale applies; transparency and edges look clean on the dark stage. Widths differ (e.g. Sailback 533 vs 718 px), so the foot position moves because ENG anchors at the image's bottom centre (ART's measured `ground x` fractions, e.g. Sailback 0.68, Sparkeel 0.70, are NOT applied). Texture filter is the project default (linear, no mipmaps) although mipmaps are generated: slight shimmer risk at 0.52× | `batch1` checks, JPEGs |
| R-ENG-015 with all eight | **Still open, now measured.** Same-side sprite boxes cover another Beast's HP bar/label in about 20 of 24 Front→Mid and Mid→Back pairs per variant at both resolutions (box overlap, includes transparent margins; visible in the JPEGs, e.g. a Front bear hides the Mid label). Candidates behave the same. No spacing, scale or row factor changed | `overlap_summary_*.txt`, `review_*.log` |
| Large Beasts | Class L (480 px) at Front: 0.8 × 480 = 384 px vs the layout's 440 × 0.8 = 352 px slot, so the top of a Glimmerbat/Stinkbloom can reach above its slot | review logs |
| Windows build | Preset "Windows Desktop (debug)" added; headless export produces a valid PE32+ x86-64 exe (114 MB, `build/` is git-ignored). **Cannot be run in this Linux container: needs a Windows machine** | `file` output |
| Android | Debug APK path exists (earlier work); **physical Redmi 14C test cannot be arranged from here**: needs the phone and a person to install | `android_device_capture.md` |

Needs a director or DES/ART decision for R-ENG-015 (ENG proposes, does not apply): (a) widen the column pitch, (b) stagger the label/HP bar so it sits below the Beast in front of it, or (c) draw order plus a label background plate. All three touch approved spacing, so none is applied.

## 2. Loop audit (priority 4)
| # | Step | Implemented | Tested | Integrated | Device | Open items (IDs) |
|--:|---|:-:|:-:|:-:|:-:|---|
| 1 | New account, Tamer creation, starter selection | yes | server + GdUnit4 + live server | yes (Boot) | no | texts partly ENG placeholders (KI-ENG-052) |
| 2 | Starter purchase / fulfilment | yes (sandbox provider) | live server, throwaway DB | yes | no | real provider (Q-P1) and `payments_enabled` are the client's; with payments off the player can only "continue without a Beast" |
| 3 | Starter kit (3 capsules + 1 potion) | yes (D-ENG-053) | 8 server tests + live | **inactive**: `data/economy/starter_kit.json` missing | no | **R-ENG-019 (DES file)**; until then **capture is blocked for a new account** |
| 4 | Enter world, walk the region | placeholder only (grid, letters, no terrain art) | GdUnit4 + live | yes (`WorldScene`) | no | KI-ENG-040; terrain/NPC art and real world view are not started; DES region content validated by data only |
| 5 | Encounter and battle | yes | server, GdUnit4, live wild/NPC/POI | yes | no | R-ENG-015 layout; two-Beast fixtures only on the server side; Beasts 03–08 battle art now shown |
| 6 | Capture and taming | capture in battle yes; taming purchase server yes | server tests | **taming screen missing** (journey step 3) | no | DES `taming_purchase.md` ready; needs a client screen, payments off means taming is also unavailable |
| 7 | Collection list + Beast details | yes (D-ENG-054) | GdUnit4 + live | yes (button in placeholder world) | no | no art/element names in data |
| 8 | Party management, battle result + progression, Tamer Center, harvest/wallet | formation editor exists; result panel basic; Tamer Center, harvest and wallet **screens not integrated** (HarvestScreen/WalletScreen exist, never shown) | server endpoints tested | no | no | not authorised yet as steps 2, 4, 5, 6; DES specs exist (`trainer_center.md`, `harvest.md`, `wallet.md`) |
| 9 | Persistence, restart, reconnect | yes (U1 persistence, resume) | server + e2e | yes | no | real phone lifecycle (background/kill) untested |
Remaining VS-1 content gate (1 region, 3 habitats, 8 Beasts, 24 cards, 3–4 NPC Tamers incl. Warden, 2 discovery places, 1 Tamer Center): Beasts and data exist; world visuals, NPC/POI presentation and the Tamer Center screen do not.

## 3. Playable now / built but not integrated / blockers
- **Playable now (desktop, local server):** register, Tamer, starter pick (with payments off you continue without a Beast), world walk, wild/NPC/POI encounters with a Beast you already own, formation, full battle with all eight Beasts' art, collection list and details.
- **Built, not integrated:** starter kit grant (inactive), Harvest and Wallet screens, taming purchase API, recovery API, Beast cards equip API.
- **Blockers:** R-ENG-019 (DES `starter_kit.json`); R-ENG-015 (layout decision); payments flag (client-owned) means no starter purchase in a shared build; Redmi 14C and Windows run (need hardware); Beast art candidates not approved (ART/director).
- **Can proceed without new art:** taming screen, party management, battle result and progression, Tamer Center, harvest/wallet entry points, world scene polish with placeholder tiles, Windows export hardening, Android measurement tooling.

## 4. Roadmap to the first complete VS-1 playable prototype
| Milestone | Content | Depends on | Effort |
|---|---|---|---|
| M1 done | all eight Beasts in battle, candidate review tool, Windows preset, loop audit | none | done |
| M2 first full loop (desktop) | taming screen, party/add to party, battle result + EXP/level display; first-capture path with the kit | **DES `starter_kit.json`**, director go-ahead per step | 4–6 |
| M3 Tamer Center | recovery screen with DES badges, healing item use, harvest + wallet entry points (feature-flag aware) | DES specs exist; director approval | 3–4 |
| M4 R-ENG-015 fix and layout sign-off | chosen option applied, re-measured at 1640×720 and 1920×1080 | **director/DES/ART decision** | 1–2 |
| M5 world presentation | placeholder terrain, NPC/POI markers, Cave Gate, region polish | ART tiles (not required for a placeholder) | 3–5 |
| M6 devices | Windows run, Redmi 14C APK capture, measurements (1.2 cm Back row, frame times) | **phone + person**, APK delivery decision | 1–2 plus device time |
| M7 content gate review | 24 cards, 3–4 NPCs, 2 POIs verified in play | DES content, ART | 2–3 |
Rough total to a complete, device-tested VS-1 prototype: about 14–22 ENG sessions, dominated by M2/M3/M5 and by waiting on the items marked bold.

## 5. Next concrete deliverable
M2 step 1: the taming screen plus "Add to party" on the Collection details (needs a go-ahead for steps 2 and 3), or, without any decision, a Windows desktop smoke test once someone can run the exe.
