# VS-1 shared dependency register (ENG-maintained, 2026-12-22; every department may add rows in its own column)

Purpose: one place for blockers and cross-department dependencies, so independent work continues and nobody fills a gap by assumption. Directors' decisions are marked **DIRECTOR**. ENG never edits another department's files to resolve a row; ENG posts a request (handoff Requests table) and records the row here.
Definition of done for VS-1 (director completion directive): an integrated playable build, validated on Windows and the physical Redmi 14C. Documentation, mock-ups, placeholders, emulation or green tests alone do not count.

| ID | Item | Needed for | Owner of the answer | Request | ENG can proceed meanwhile with | Status |
|---|---|---|---|---|---|---|
| DR-01 | Tile-level region layout adoption (hub rect, roads, Tamer Center position, signposts), habitat pools, NPC and discovery positions | world scene, habitat access | DES (PS-3), DIRECTOR to adopt | R-ENG-022, R-ENG-025 | server data loaders and tests (done); client world scene shell with placeholders tracked below | open |
| DR-02 | Tamer Center functional specification (services, prices, flows) | Tamer Center screens and services | DES | R-ENG-025 | recovery, items and wallet services already built (ENG-017); no screens until the spec | open |
| DR-03 | Taming currency and flow: BC or PHP, payment-off behaviour (OPEN-5), player message | Taming screen, party-building by play | DES + DIRECTOR (X-3) | R-ENG-023 | tests only (D-ENG-061); the client Taming sheet stays parked | open (DIRECTOR) |
| DR-04 | Starter kit values (`starter_kit.json`) and whether a free starter gets it | capsules, capture from the first fight | DES + DIRECTOR (R-ENG-019, DD-1 BC hold) | R-ENG-019 | capture works when capsules exist (tested with a fixture) | open |
| DR-05 | NPC and discovery rewards (BC rewards are out of the prototype, PS-4) and shop/BC economy | "earn and spend the correct resources" | DES + DIRECTOR (DD-1 BC on HOLD, PS-4) | R-ENG-022 | none: no BC reward or shop values are invented | open (DIRECTOR) |
| DR-06 | BE conversion value | any BE to PHP display | DIRECTOR / client (Q-E1) | existing | harvest pays BE in micro-units already; no conversion shown | open |
| DR-07 | Guided-fight data confirmation, hint H3b wording, player-facing error and onboarding strings (56 PROPOSED strings, D-DES-061) | first-session onboarding | DES | R-ENG-024 | string loader and validator (next ENG task, independent) | open |
| DR-08 | R-ENG-015 battlefield layout decision and card-layout dependencies | final battle presentation | DES + ART + DIRECTOR (D-DES-059: study paused) | R-ENG-021 | Option 1 pitch is in the build and labelled not approved | open (DIRECTOR) |
| DR-09 | World, NPC and Tamer Center art (concept stage only; no production assets, no credits approved) | final presentation, "no placeholder in required scope" | ART + DIRECTOR (plan and budget) | R-ART-036/037 | placeholder tiles and sprites, tracked in the placeholder list below | open (DIRECTOR) |
| DR-10 | Candidate Beast anchors and the eight-Beast approved art coverage | battlers | ART | existing | the eight approved Beasts render in the real battle scene (done) | partly open |
| DR-11 | Windows run, Android build delivery decision and Redmi 14C measurements (resolution, density, safe area, physical size, touch, performance) | platform validation | DIRECTOR with the devices (needs a Windows machine, the phone and a person) | KI-ENG-050 | debug Windows export builds in CI-less container; Android preset exists | open (DIRECTOR/devices) |
| DR-14 | Browser hosting: where the build lives, HTTPS/WSS endpoints, same-origin proxy or CORS, any deploy automation (CI change) | URL for testers | DIRECTOR (host choice, CI change, credentials only via the secure form) | web_prototype_plan B1/B2 | local proxy and package recipe (T9) | open (DIRECTOR) |
| DR-15 | ART: asset import, texture sizes, loading and memory limits for a browser build (Beast sheets, world art), sound list/assets | browser memory, audio | ART (audio also DES) | R-ENG-027 | measure the existing 24 MB asset set; no audio exists | open |
| DR-16 | Phone-browser validation on the Redmi 14C (touch, keyboard, safe area, performance) | item 8 | DIRECTOR with the device and a person | web_prototype_plan B11 | desktop browser first; phone-size emulation labelled as emulation | open (DIRECTOR/devices) |
| DR-12 | Handoff migration (four ENG drafts) | housekeeping | DIRECTOR | none | stays unmerged | on hold (DIRECTOR) |
| DR-13 | `validate:assets` CI step | CI | DIRECTOR (CI change) | proposed | run locally | open (DIRECTOR) |

## Placeholders that must be replaced before VS-1 acceptance (ENG list; ART/DES add theirs)
- Region geometry is an ENG placeholder (KI-ENG-021); client world scene is a placeholder box world; no hub props, roads or Tamer Center building.
- NPC and player Tamer sprites; world terrain; Tamer Center art (ART concepts only).
- All 56 PROPOSED UI strings (not final wording).
- Battlefield layout (Option 1 pitch, not approved).
- Taming, Add to party and Tamer Center client screens: absent or parked.
- Starter kit: absent.

## What ENG is doing now, independent of every open row
1. Audit and the connected server loop (done: `vs1_loop.test.ts`, `onboarding.test.ts`).
2. Next without waiting: string loader plus validator for the D-6 keys; client Add-to-party control in Collection details is NOT started because DR-03 is a design question; client wiring of the world step to the existing placeholder scene; end-to-end live-server driver for the free-starter-to-first-battle path (payments off only).

> 2026-12-22 DR-04 update (ENG, D-ENG-068): `data/economy/starter_kit.json` written with the approved quantities and wired to the free starter; DES confirmation of ruling 9 still wanted.
