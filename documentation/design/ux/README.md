# VS-1 UX flows (DES-010): conventions

Owner: DES. Date: 2026-12-21. Scope: DES-010 (Tamer creation, capture, taming purchase, harvest confirmation, Trainer Center, Wallet balances) and DES-012 (purchase history, withdrawal, referral dashboard).
Status labels as in the GDD: **CA** CLIENT-APPROVED · **P** PROPOSED · **TBD** · **TR** TECHNICAL REQUIREMENT. A flow that is not CA is a PROPOSED interaction around CA requirements. Strings are placeholders (`ux.<screen>.<key>`), English first; ENG puts them in a string table so they can be translated (Filipino later, TBD).

## Files
| File | Screen | GDD |
|---|---|---|
| `tamer_creation.md` | Tamer creation, then starter Beast pick | §3.2, §4.6 |
| `capture.md` | Capsule capture in a wild battle | §5.5, CR-16 |
| `taming_purchase.md` | Tame a captured Beast (PHP) | §4.5, §10 |
| `harvest.md` | Harvest summary and confirmation | §6.3–6.5 |
| `trainer_center.md` | Recovery, Healing Potion, Beast Candy | §9 |
| `wallet.md` | BC and BE balances | §10.1–10.3 |
| `purchase_history.md` | Purchase history (DES-012) | §11 |
| `withdrawal.md` | BE withdrawal, closed and open modes (DES-012) | §10.5 |
| `referral_dashboard.md` | HIRAYA NETWORK dashboard (DES-012) | §12 |

(Nine files in one folder = one content group; split stated per CLAUDE.md §3.)

## Rules for every screen
1. **The server is the authority.** The client shows what the server returns. It never shows a price, reward or result it computed itself (GDD §15). Client hints (e.g. name length) only save a round trip; the server message wins.
2. **Every screen defines these states:** loading · empty · normal · busy (request sent, controls locked) · error (with a retry or a way out) · offline/reconnecting · success. A request that can be repeated carries an idempotency key; double taps never create two purchases.
3. **Money is always labelled.** ₱ is PHP, shown with thousands separators and no decimals when whole (₱1,500); BC and BE carry their names, never a bare number. BE shows up to 6 decimals, trailing zeros trimmed (1 BE, 0.5 BE). **No screen ever shows a BE-to-PHP conversion or a "worth" figure while `be_to_php` is unset (Q-E1).** Harvest PHP reference values are labelled "reference value, not a payout" (CA).
4. **Never colour alone** (element hints, status, errors): text or icon too (`elements.md` §5).
5. **Touch and mouse (P):** primary targets at least 48 dp; landscape; the most dangerous action (Harvest, Pay) is never the default focus. Destructive or paid actions use a second step.
6. **Feature flags:** `payments_enabled` and `withdrawals_enabled` can be off. The screen then shows the disabled state in this folder, not an error.
7. **Cultural care:** no screen text refers to a real ethnic or indigenous group; names and place text are generic placeholders (`PH_`).
8. **Accessibility (P):** every control reachable without hover; text at least 16 sp equivalent on a phone; colour-blind safe; no flashing faster than 3 Hz.

## Shared error vocabulary (server codes ENG already returns, D-ENG-019/020)
| Server code | Player text key | Text (P) | Retry? |
|---|---|---|---|
| `payments_disabled` | `ux.err.payments_off` | "Purchases are not available yet." | no |
| `not_configured` | `ux.err.not_ready` | "This isn't available yet." | no |
| `collection_full` | `ux.err.collection_full` | "Your collection is full (100 Beasts)." | no |
| `invalid_idem_key`, `invalid_json`, `invalid_message` | `ux.err.generic` | "Something went wrong. Try again." | yes |
| network / timeout | `ux.err.offline` | "Can't reach the game. Check your connection." | yes |
| session expired / `invalid_refresh_token` | `ux.err.session` | "Please sign in again." | goes to Login |
