# Tamer Center recovery summary: integration handoff and defeat banner recommendation

Owner: DES. 2026-12-23. D-DES-099, H-DES-0107. Prototype only (`client/src/recovery/`); **not integrated**. ENG owns the production decision.
Recovery durations (30 s / 120 s) are **PROPOSED D-28, not approved, and not production values**; the screen reads them from the server and hard-codes none.

## 1. What the prototype adds over `tamer_center_screen.gd`
Two-column landscape layout (summary and one primary action left, party right), HP bar per Beast, counts (need / recovering / healthy), a single next action, "has recovered" toasts. Parity kept: Party button (signal `party_requested`), Potion button only for a damaged Beast when potions > 0, per-Beast Recover, Recover all, times line from the server, potion count, Beast Candy disabled line, offline / in-battle / generic error texts. Not in the prototype: the Loading state beyond a label, ENG's `starter_notice` flows.

## 2. Adoption options (ENG chooses; both are small)
| Option | Change | Cost |
|---|---|---|
| A. Reuse the logic only | call `RecoverySummary.build(center)` (pure, 40 lines) for headline, counts, next action; keep ENG's scene | lowest risk |
| B. Reuse the screen | instantiate `RecoverySummaryScreen` with `source = Session.api`; connect `closed` and `party_requested` as ENG does today | replaces `tamer_center_screen.gd`; its test (`tamer_center_screen_test.gd`) needs the new node names |

## 3. Service interface (unchanged server contract)
`source` is any object with `recovery_center()` -> `{ok, data:{center:{beasts[], items[], bc, times}}}`, `start_recovery(ids, all)` -> `{ok, data:{started[]}}`, `use_item(beastId, itemId)` -> `{ok, data:{used:{hpBefore,hpAfter}}}`. These are the existing ApiClient methods and server routes (GET /recovery, POST /recovery/start, item use). Error codes used: `network`, `in_battle`, anything else = generic. `RecoveryMock` implements the same three methods for tests; its potion heal (50 percent) is ENG's test-fixture value, not a DES rule. No server change is needed.

## 4. Behaviour
Primary button focus on open; R = Recover all, Esc = Close, Enter activates the focused button; the countdown is local and reloads from the server when a timer reaches zero; a Beast that goes recovering to healthy raises "<Beast> has recovered." Layout needs at least 64 px buttons (UiScale), safe-area insets respected.

## 5. Defeat return banner: recommendation (PROPOSED, needs director approval)
- **Wording:** keep the existing string `ui.tc.welcome_back` = "Welcome back." and add one line from the next-action model: "Your Beasts need recovery. Open the Tamer Center to heal them." (reuses the result panel's T_LOSS_HINT meaning; one new PROPOSED string `ui.tc.welcome_back_hint`).
- **Placement:** after the defeat result panel's Continue, a non-blocking banner at the top of the world view for about 5 seconds (same component family as `HintCard`: input-transparent, dismissible, max 2 lines), shown once per defeat. The Tamer stands on (45,50) with the objective line still showing the next step.
- **Do not** auto-open the Tamer Center screen: the spec makes Interact explicit (TC-F2), and forcing a menu after a loss reads as a punishment.
- **Why:** CR-19 and TC-F4 promise no penalty; a short banner confirms that and tells the player the single next action.
- **Open for ENG:** the banner needs the "returned after defeat" signal from the world snapshot (the server already moves the Tamer to (45,50)); DES will build the banner component after the director approves the text.

## 6. Missing decisions
Recovery durations (D-28); banner text and placement above; production screen choice (ENG).
