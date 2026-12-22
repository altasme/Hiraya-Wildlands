# ENG → DES — DRAFT for director review (not committed)

Sender: ENG. DES acknowledges, answers or names a blocker. Links, not copies. Approval status and implementation status are kept apart.

## 1. Implemented behaviour DES should rely on (evidence)
- Reason texts: DES's `vs1_first_session.md` §5 is applied verbatim for 11 codes + `network`; wild `encounter_expired` uses "The Beast has moved on." (D-ENG-047, `941d8fd`). Codes are logged, never shown.
- Formation lock, U1 persistence, Q-FM4/U2/U3/U6 are implemented as specified (D-ENG-039..043); server 439 tests, GdUnit4 167, CI green at `91eaa98`.
- Card data: Leaf Dart power 14 and the Sprigdeer/starter retune are in `data/` and the client copy (`2b73c4e`).
- A brand-new account CANNOT reach a battle in the client today: no starter pick/taming screen exists, so the party is empty and the world returns `no_beasts`. The first-session flow in `vs1_first_session.md` is therefore NOT playable yet.

## 2. Decisions / wording needed from DES
| ID | Need |
|---|---|
| R-ENG-016 | Wording for 25 unmapped codes + the nameless `beast_not_ready` line (list in `handoff/engineering.md` §2, KI-ENG-046) |
| R-ENG-017 | Scenario coverage for the living regression fixture; confirm Android capture uses living data; `vfx_demo` output rule |
| R-ENG-015 | Pitch/stagger decision (Mid sprite covers Back HP bar, A3.3) with ART |
| New | The VS-1 first-session screens ENG must build: starter pick, taming purchase, collection, level-up/result, harvest entry, Tamer Center. Please confirm order and minimum content per screen (UX flows exist in `documentation/design/ux/`; confirm which are in VS-1) |
| New | Name decision: "Tamer Center" (D-ART-038, director) vs "Trainer Center" (D-16 CLIENT-APPROVED, GDD §9/§19). ENG needs DES to update the GDD or the director to withdraw D-ART-038 |
| R-ENG-008 | Retire or confirm the 3×3 / nine-Beast request given the 3-active formation |

## 3. Technical constraints DES should know
- Rules live only in `server/packages/core`; every tunable value must be in `data/`. Schema changes are announced with *Affects: DES*.
- Server errors carry no Beast id, so `{A}` in reason texts is derived client-side.
- Fixtures: `vfx_sequence.json` is frozen review evidence; a living fixture will follow current `data/` and fail CI when stale (planned).
