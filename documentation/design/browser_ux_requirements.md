# VS-1 browser build: UX and behaviour requirements (DES, D-DES-064)

Owner: DES (behaviour and text). ENG owns the implementation, the export settings and every technical choice; ART owns visuals. Director decision 2026-12-22: **the first playable delivery target is a browser-based VS-1 build.** Windows and the Redmi 14C physical-device validation remain required for final VS-1 acceptance (the director's completion rule is unchanged); the browser build is the **first platform milestone**. Status of every requirement below: **PROPOSED** (ENG feasibility needed) unless it restates an approved rule. Nothing here changes a game rule. IDs `BR-n`. Existing facts used: the client already exports to Web (Godot 4.8, `Web Preview` preset, `documentation/review/web_preview/`), uses canvas stretch with aspect expand at 1920×1080, bundles a symbol font with ₱, and talks to the server by HTTPS and a WebSocket battle gateway with session resume.
Terms: **CSS px** = browser layout pixels; **dp rules** from the Redmi 14C A1 work apply in CSS px × density (tap area at least 48 dp, text em at least 1.9 mm physical where the device density is known, icons at least 3.8 mm).

## 1. Supported environments (PROPOSED)
| ID | Requirement | Acceptance |
|---|---|---|
| BR-01 | **Primary:** current Chrome on Windows (desktop) and current Chrome on Android (Redmi 14C class phone, landscape). **Secondary:** current Edge, Firefox, Safari on desktop. **iOS Safari: not a VS-1 requirement** (TBD, director) | each primary browser completes the first-session loop once; secondary browsers load and reach the world scene |
| BR-02 | One browser tab per account at a time (server replaces the older connection, D-ENG-010 rule) | opening a second tab shows BR-33 in the older tab |
| BR-03 | Landscape only. Portrait is not designed | BR-11 applies |

## 2. Viewport and layout
| ID | Requirement | Acceptance |
|---|---|---|
| BR-10 | The game fills the whole browser viewport; the page has no scrollbars, no margins and no visible page chrome. The layout reference sizes are the two already used by ENG: **1920×1080** and **1640×720** (and any aspect between 4:3 and 21:9). The canvas stretches (expand), never letterboxes with unused bars wider than 5 % of the shorter side | screenshots at 1920×1080, 1640×720, 1366×768, 2560×1080, 1280×720, 1024×768: no clipped controls, no overlap with the safe area, bars absent or under 5 % |
| BR-11 | In portrait, or below **640 × 320 CSS px**, show a full-screen message and pause input (the world and any battle keep their server state; the server's wild-battle idle rule is unchanged): "Turn your device sideways to play." / below the minimum: "This window is too small. Make it larger." | rotating or resizing shows and hides the message without losing state |
| BR-12 | Resize and orientation change re-lay-out in place within one second, **without reload or reconnect**; an open formation, confirmation or dialogue stays open; the card dock never covers HP bars, row labels, status chips or default-target markers (DES-1…6 rules, D-DES-062 §4) | resize while a battle runs: no exception, no lost state |
| BR-13 | Use the **dynamic viewport** (the visible area excluding the mobile address bar and on-screen keyboard); no HUD element sits under the browser's own bars or the phone's camera cutout and rounded corners (safe area) | on Android Chrome with the address bar shown and hidden, nothing is cut off |
| BR-14 | Pixel density: render at the device pixel ratio, capped at **2.0** (battery and speed) | ENG sets the cap; DES reviews screenshots at ratio 2 |
| BR-15 | Optional **Fullscreen** button on desktop and Android (not required to play; hidden where unsupported). Leaving fullscreen never reloads | button toggles and state persists |
| BR-16 | The page title shows the game name (placeholder) and, while a battle needs the player's turn and the tab is hidden, nothing else (no notifications in VS-1) | title text visible in the tab |

## 3. Controls
| ID | Requirement | Acceptance |
|---|---|---|
| BR-20 | **Desktop movement:** arrow keys or WASD, one step per press and held-key repeat at the server's step-rate limit (4 steps per second, existing data); **click on a walkable tile** to walk there (path along walkable tiles, stops at a challenge or encounter) | key and click both move the Tamer; spamming is rate-limited by the server without error text |
| BR-21 | **Touch movement:** an on-screen **directional pad** (left-hand zone, at least 48 dp keys, appears only on touch devices) **and** tap-to-walk on a walkable tile. No gesture is required that a keyboard lacks | on Android Chrome the pad appears; on desktop it does not |
| BR-22 | **Interact** uses the Interact prompt when something is in range: key **E** or **Enter** on desktop, an on-screen **Interact** button on touch, or a tap/click on the object (key text: `ui.prompt.interact`) | each of the three paths opens the same dialogue |
| BR-23 | Battle uses the approved card-dock rules (D-DES-062 §4): **tap or click selects**; **long-press (touch) or right-click / hold (mouse) inspects**; an always-visible **info control** gives the same details so no function depends on a hidden gesture. No hover-only information anywhere (touch has no hover) | every card detail reachable without hover or right-click |
| BR-24 | **Keyboard accessibility (desktop):** Tab cycles the actions on a menu screen, Enter confirms, Esc cancels or closes the topmost panel; Esc never abandons a battle or a purchase | keyboard-only completion of the starter pick and one battle |
| BR-25 | Block browser behaviours that break play: page pinch-zoom, double-tap zoom, **pull-to-refresh**, the long-press text selection or context menu on the canvas, and accidental back-navigation losing the session (on back or refresh, show BR-30 and resume). Text fields keep normal editing | on Android Chrome, swiping down in the world does not reload |
| BR-26 | Tap areas at least 48 × 48 dp; spacing between destructive and ordinary buttons at least 8 dp; the harvest confirmation and any payment confirmation are never reachable by a single accidental tap (existing confirmation rules) | measured on a phone |

## 4. Loading
| ID | Requirement | Acceptance |
|---|---|---|
| BR-30 | **Loading screen** with the game name, a progress bar that reflects real bytes loaded, and text from a fixed set (PROPOSED): "Loading the game…" / "Connecting…" / "Almost ready…". No spinner without progress for more than 3 s | recorded load on a throttled connection shows moving progress |
| BR-31 | **Size budget (ENG to confirm):** first interactive load under **30 MB** transferred and under **10 s** on a typical home broadband connection, under **20 s** on a mid-range phone on 4G; heavier assets (all eight Beast battlers, VFX) may load after the world appears but **before** the first battle starts, with a visible "Preparing the battle…" state of at most 5 s; assets are cached by the browser for repeat visits | measured and reported by ENG; DES checks the texts |
| BR-32 | **Load failure:** a file fails or times out → "Couldn't load the game. Check your connection and try again." with a **Try again** button that retries without a full page reload where possible. A browser that lacks a required feature (WebGL 2 or WebAssembly) shows "This browser can't run the game. Use a recent version of Chrome, Edge, Firefox or Safari." | forced failures show the messages |
| BR-33 | **Session start:** a returning player with a valid session goes straight to the world (or the starter screen if no starter); otherwise the login screen. Passwords are never stored by the page. The "Test build" banner (A-7) is shown at login | refresh while logged in does not ask for a password until the session expires |
| BR-34 | **Audio:** none required (DD-6 undecided). If any sound exists later it starts only after the first player tap or key (browser autoplay rules) with a visible mute control | not applicable now |

## 5. Connection, reconnection and tab behaviour
The server rules are unchanged: sessions resume, a wild battle idles out after 10 minutes without the player, the server snapshot is the truth.
| ID | Requirement | Text (PROPOSED, class I) | Acceptance |
|---|---|---|---|
| BR-40 | Connection lost: keep the screen, block new commands, show a non-blocking banner and retry with growing waits (1, 2, 4, 8, 15 s, then every 15 s) | "Connection lost. Trying to reconnect…" | unplug the network: banner appears within 3 s, play resumes on reconnect without reloading |
| BR-41 | Reconnected: resume the same world position and the same battle from the server snapshot; the client never replays a command the server already applied (idempotency keys, existing) | "Back online." (2 s) | battle resumes at the same turn |
| BR-42 | Offline longer than 60 s: show a full-screen state with **Try again** and **Log out**; a running wild battle waits for the player until the idle rule ends it | "Still offline. Your game is safe on the server." | confirmed in a throttled test |
| BR-43 | Session expired or login elsewhere: return to Login with a message; nothing is lost on the server | "You were signed out. Please log in again." | token expiry test |
| BR-44 | **Second tab or device** takes over: the older tab shows a blocking message and stops sending commands | "This game is open in another window. Use that one, or reload this page to play here." | two tabs: only one plays |
| BR-45 | **Tab hidden or phone locked:** the client sends nothing and keeps no timers that change game state; on return it re-syncs from the server within 2 s. A battle waiting for the player is still there | switch tabs 5 minutes mid-battle and come back |
| BR-46 | **Refresh or accidental close during a battle:** reopening resumes the battle (no loss, no forfeit) while the server still holds it (10-minute rule for wild battles); after expiry the existing "The Beast has moved on." text is shown | refresh in a battle resumes it |
| BR-47 | **Pending confirmation or purchase** is never duplicated by a refresh (idempotency, D-ENG-041); a purchase left waiting shows its state again after refresh | refresh during "Waiting for payment" shows the same purchase |
| BR-48 | **Never show raw codes, stack traces or URLs** to the player; every error maps to a text in `design/text/` or `decision_report_2026_12_22.md` §5 | grep of rendered errors |

## 6. Mobile-browser usability
| ID | Requirement | Acceptance |
|---|---|---|
| BR-50 | **Text entry** (Tamer name, login) uses the native field: the on-screen keyboard must not hide the field being edited and the Create/Next button remains reachable (scroll or move the form); dismissing the keyboard restores the layout | create a Tamer on Android Chrome without leaving the screen |
| BR-51 | All touch controls reachable with two thumbs in landscape: movement pad left, Interact and menu right; **no required control in the top centre**. Controls avoid the camera cutout and gesture-bar zones | reach check on a phone |
| BR-52 | No hover-only affordances, no double-click, no drag-and-drop for any required action (formation uses tap-to-select then tap-to-place; the approved formation flow already allows it) | formation completed by taps only |
| BR-53 | Frame rate and responsiveness targets are ENG's (device performance checklist); DES asks for a visible notice if the device is far too slow: below 15 frames per second for 10 s, show once "The game is running slowly. Close other tabs or apps." | simulated throttle shows the notice once |
| BR-54 | Battery and data: no continuous full-rate rendering in the hub when idle for more than 60 s (reduce to a low rate; resume at once on input) | idle test |
| BR-55 | Fonts: bundled; ₱ and ▲ ▼ glyphs render (KI-ENG-039, ENG fixed); no layout depends on system fonts | screenshot check in Chrome on Windows and Android |
| BR-56 | Privacy and banners: the "Test build, payments are simulated" banner (A-7), the consent and data-retention text (A-8, KI-DES-024, director) appear before account creation; no analytics or tracking beyond the playtest telemetry events (`vs1_playtest_plan.md` §6) | review |

## 7. Acceptance for the browser milestone (the first platform gate)
The browser build counts as **playable** (not VS-1 complete) when: BR-10, BR-11, BR-12, BR-13, BR-20…BR-23, BR-25, BR-26, BR-30…BR-33, BR-40…BR-47 and BR-50 pass on Chrome for Windows **and** Chrome for Android on the Redmi 14C, a new tester finishes S-1 (create, starter, first fight, first capture, Tamer Center, one Tamer) without staff help in the browser, and the evidence is recorded (recording plus commit). This milestone does **not** replace the Windows export run, the physical-device validation of the Android build, or the human playtest required for VS-1 acceptance.
## 8. Open questions (director or ENG)
| ID | Question | Owner |
|---|---|---|
| BQ-1 | Is iOS Safari in scope for VS-1 | director |
| BQ-2 | Is a single-thread web export acceptable (no threads, no special server headers), and what hosting serves it | ENG |
| BQ-3 | Which size budget (BR-31) is achievable with the eight Beast sets | ENG, ART |
| BQ-4 | Tap-to-walk path rules (stop at doors, NPC, gate) | ENG |
| BQ-5 | Hosting URL, staging access and who may test | director |
## Change log
| Date | Change |
|---|---|
| 2026-12-22 | Created (D-DES-064), PROPOSED |
