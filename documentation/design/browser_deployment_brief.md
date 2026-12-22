# Browser deployment brief for ENG (DES, D-DES-065)

Owner: DES. 2026-12-22. Purpose: help deploy the existing build. This selects from `browser_ux_requirements.md` (BR-n); it adds no requirement. **Design freeze:** DD-1, DD-2, Warden and cave gate, starter kit, taming, NPC sprites, card layout, text revisions and the full acceptance set are untouched and unresolved; all records stay as they are. Nothing here is approved by the director; ENG decides feasibility.

## 1. Two milestones
| Milestone | Pass condition | Blocks publishing staging? |
|---|---|---|
| **Smoke test** | The hosted HTTPS URL loads, the login screen draws, an account can be entered, and what already exists (starter, world step, encounter, battle, Collection) behaves as it does locally | this is the gate |
| **Playability acceptance** (later) | Chrome on Windows and the Redmi 14C, a new tester finishes the first session unaided | **no**; stays a later requirement |

## 2. Browser-critical requirements (do these for the smoke test)
| Need | BR | Minimum meaning |
|---|---|---|
| Loading and entry | 30, 32, 33 | Progress bar or text while loading; if a file or WebGL 2/WebAssembly fails, show the plain message of BR-32; a valid session goes straight in, otherwise Login |
| Viewport and resize | 10, 12 | Canvas fills the window, no scrollbars or large bars, resizing re-lays out without reload or lost state |
| Keyboard | 20 (keys only), 22 (E or Enter), 24 (Enter and Esc on menus) | Arrow keys or WASD move one step per press; Interact as the build already does |
| Touch | 21 (existing on-screen pad only), 25 | Only what the build already has (on-screen pad and buttons); stop page zoom and pull-to-refresh so a swipe does not reload |
| Encounter and battle | 12, 23 (no hover-only information) | Existing encounter confirm and battle screens stay usable at 1920×1080, 1366×768 and a phone-sized window; nothing needs hover |
| Refresh and reconnection | 40, 41, 46, 47 | After refresh or a network drop the player returns to the same world position and the same encounter or battle from the server snapshot (server already resumes); a purchase is never duplicated |
| Error messages | 32, 40, 42, 43, 44, 48 | Plain texts for: load failure, connection lost, still offline, signed out, game open in another window; no raw codes or stack traces |
Texts (PROPOSED placeholders, ENG may use them or the existing ones): "Couldn't load the game. Check your connection and try again." · "Connection lost. Trying to reconnect…" · "Back online." · "You were signed out. Please log in again." · "This game is open in another window. Use that one, or reload this page to play here."

## 3. Existing behaviour to preserve (no change)
Server-authoritative play; one active session per account (an older connection is replaced); steps and encounters decided by the server (rate-limited, no reroll on cancel); pending encounter confirm, cancel and expiry; wild battle waits for the player up to the server idle limit (10 minutes), then "The Beast has moved on."; resume of world and battle after reconnect (server snapshot is truth, idempotency keys); free starter, no payments (`payments_disabled`, no waiver, no bypass); approved card, formation and battle rules; the 96×64 layout is conditionally approved but the build keeps its current placeholder region until ENG confirms.

## 4. Design questions answered (no blocker found)
- **Tap-to-walk (BQ-4):** not required for the smoke test and not for the current prototype. If the build has only keys and the on-screen pad, that is enough. Tap-to-walk is deferred; if ENG later adds it, DES will specify it then (only on request).
- **Interaction rules not inferable:** none identified. Interact works as the build does now.
- **R-ENG-026 (layout as data):** not a deployment blocker. The approved source document is `documentation/design/world/tilemap/` (PS-3 conditionally approved by the director). DES makes no data change during the freeze; ENG may keep its placeholder region for the first staging build.
- **Audio (B6):** none required; no sound list will be produced now.
- **Genuine design blockers for deployment: none.** Open design items that exist but do **not** block it: all those in the freeze list above.

## 5. Safely deferred
BR-01 secondary browsers and iOS (BQ-1), BR-02 second-tab polish beyond the plain message, BR-11 portrait/too-small screen if not yet built (show plain text only if cheap), BR-13 safe-area refinements, BR-14 DPR cap, BR-15 fullscreen button, BR-16, BR-26 sizing audit, BR-31 numeric size budget (measure and report only), BR-34, BR-45, BR-50 phone keyboard details (ENG B5 test), BR-51…56, M-B gate and X-0 acceptance, sandbox taming, starter kit file, battlefield composition, NPC sprites, tile art, any text approval.
ENG: if a requirement above cannot be met in the first build, list it as a known limitation in the handoff; DES will not argue it.
