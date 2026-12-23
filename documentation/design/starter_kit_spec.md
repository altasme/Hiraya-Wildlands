# Starter grant: complete specification (PROPOSED; D-DES-040, DD-1 on HOLD)

Owner: DES. Date: 2026-12-22. Status: **DIRECTOR-APPROVED (2026-12-22, D-DES-044) for the starter grant only: the quantities, the one-time grant after fulfilment, atomic server-authoritative transaction, unique grant key, existing stacks receive the items, append-only grant record. NOT approved: the wider BC economy, item prices, any change to DD-1. NOT built: ENG must not implement until it acknowledges the contract in section 0.** Sections 7 to 9 (text, tests) are PROPOSED detail. This is the full specification so that the director can approve or reject it as one unit and ENG can plan. Values: 3 Essence Capsules + 1 Healing Potion (P, DD-1). Starting BC 0 (P). Item data: `data/items/item_essence_capsule.json`, `item_healing_potion.json`. Related: `bc_economy_vs1.md` §1.1, ENG request R-ENG-018. The capsule is **activated, never thrown** in every string (CA, GDD §5.5).

## 0. Contract for ENG acknowledgment (approved scope)
| # | Clause |
|--:|---|
| C1 | Grant = 3 × `item_essence_capsule` + 1 × `item_healing_potion`; quantities and ids come from data, not code |
| C2 | Triggered only by successful fulfilment of the starter purchase (`sku_starter_beast`); never at registration, login or Tamer creation |
| C3 | One transaction, server-authoritative: starter Beast row, grant record, inventory change and purchase status all commit together or none do; the client sends nothing and never sees a price or quantity decision |
| C4 | Append-only grant record, one row per item, with a **unique key** `(account_id, grant_id, item_id)`, `grant_id = starter_kit_v1`; rows are never updated or deleted |
| C5 | Inventory is changed by adding the quantity (`qty = qty + n`) only when the grant row was newly inserted; existing stacks receive the items and are never replaced, capped or reset |
| C6 | A duplicate request, a repeated callback or a reconciliation retry cannot add the kit twice (the unique key rejects it; the retry returns the first result) |
| C7 | No ledger entry: BC, BE and PHP ledgers are not touched; items have no PHP value |
| C8 | Nothing is clawed back if the starter is later refunded or removed in VS-1 (log for staff review) |
| C9 | The schema shape (table and column names) is ENG's decision; DES asks only that C3 to C6 hold |
**ENG is asked to acknowledge C1–C9 (accept, amend with a reason, or name a blocker) in its handoff before any implementation.** Acknowledgment is not approval of anything else.

## 1. What the player receives
| Item | Quantity | Id |
|---|--:|---|
| Essence Capsule | 3 | `item_essence_capsule` |
| Healing Potion | 1 | `item_healing_potion` |
No BC, no Beast other than the starter the player buys, no cosmetics. The kit holds no tradeable value; it cannot be sold, sent or withdrawn (items have no PHP value).
**Why these numbers (SIM):** a Common needs about 2.2 capsules at full HP and 1.5 at half HP (CR-16); three capsules give a new player a fair first capture and a second try; the potion teaches the item once (restores up to 30 % of one Beast's max HP; cannot revive; 500 BC to rebuy).

## 2. When it is granted
At **fulfilment of the starter Beast purchase** (`sku_starter_beast`, sandbox ₱300): in the same database transaction that creates the starter Beast row and marks the purchase fulfilled. It is not granted at account creation, at Tamer creation, or at the first login: a player without a starter has no use for it and the purchase is the one event the server already protects as once per account (`purchases_one_starter_idx`). Before the guided first fight (G3) the player therefore already holds capsules (hint H5 needs a capsule).

## 3. One-time account grant
Yes. One grant per account, identified by the id `starter_kit_v1`. A second starter purchase is impossible (`starter_already_purchased`). Refund, reversal or deletion of the starter does **not** remove the kit and does not allow a second one (no clawback in VS-1; log it for staff review).

## 4. Duplicate requests and retries
| Situation | Required behaviour |
|---|---|
| double tap / repeated purchase request with the same key | one purchase, one starter, one kit; the second request returns the first result |
| payment callback delivered twice | fulfilment runs once (status check inside the transaction) |
| fulfilment fails half-way (reconciliation retries a `paid` purchase) | the transaction rolls back as a whole: no Beast without a kit and no kit without a Beast; the retry runs the whole step again |
| client retries after a network error | same idempotency key, same result |
| two grants with the same grant id | the second insert is rejected by a unique constraint and ignored, never added to the inventory |

## 5. Recording and duplication protection (implementation contract, for ENG to confirm)
1. A grant record **append-only**, one row per item per grant: `(account_id, grant_id, item_id, qty, source = purchase id, created_at)`, with a **unique key on `(account_id, grant_id, item_id)`**. DES does not own schemas; the shape is a proposal.
2. Inventory (`inventory(account_id, item_id, qty)`) is changed in the same transaction by adding the quantity (`qty = qty + n`), only if the grant row was newly inserted.
3. Item counts are integers; never negative; never set to a value (always added).
4. Items are not money: no BC, BE or PHP ledger entry is made, and the BC ledger is untouched (separate ledgers rule).
5. Reconciliation check (ENG test): for every account with a fulfilled starter purchase, grant rows exist exactly once and `inventory` of the kit items is at least the granted quantities minus consumed (use and consumption logged elsewhere).
6. The kit config (item ids and quantities, grant id) lives in data, never in code; a change of values creates a new grant id (`starter_kit_v2`) and never re-grants the old one.

## 6. If the player already owns items
Always **add**: the kit never replaces, caps or resets existing stacks. (In the intended flow a new account has none, because BC starts at 0; this covers staff-seeded and test accounts.) There is no item stack limit in VS-1 (TBD for later).

## 7. Player-facing text (PROPOSED, class I)
| Where | Text |
|---|---|
| Starter purchase result screen | "Your starter Beast is ready. Starter kit: 3 Essence Capsules and 1 Healing Potion." |
| Capsule line (inventory/help) | "Essence Capsule: activate it during a wild battle to try to capture the Beast." |
| Potion line | "Healing Potion: restores some health to one Beast. It cannot revive a fainted Beast." |
| Error: kit failed (never shown to the player normally; the purchase rolls back and shows the general purchase error) | the existing purchase error text |
Hint H5 (first weakened wild Beast, player owns a capsule) and H8 (shop) already exist in `vs1_first_session.md`.

## 8. Acceptance tests (for ENG when approved)
1. New account buys the starter: inventory shows exactly 3 capsules and 1 potion, one grant row each.
2. Repeat the purchase request with the same key and with a new key: still 3 and 1 (second purchase refused).
3. Deliver the payment callback twice; run reconciliation: still 3 and 1.
4. Force a failure after the Beast insert: no Beast, no kit; retry produces both once.
5. Pre-seed 2 capsules: after the grant 5.
6. The capsule count falls by exactly one per capture attempt (successful or not).
7. BC ledger and balances unchanged by the grant.

## 9. Open questions (not decided here)
1. **Decided 2026-12-22 (D-DES-044):** VS-1 grants this kit. DD-1 (the wider BC economy: BC amounts, capsule price 100 BC, shop, rewards) **stays on hold**; the kit approval does not change it.
2. Does the client want a free first capsule even if payments are live later (Q-FM6 area)? Open.
3. Whether a captured-then-tamed second Beast gets any kit: no (one grant per account).

## 9. VS-1 staging/demo kit (director D-DES-087, 2026-12-23; implementation by ENG, reviewed D-DES-088)
- The VS-1 staging/demo kit is **5 Essence Capsules + 1 Healing Potion**.
- **Scope: staging/demo only.** ENG implemented it as a separate file, `data/economy/starter_kit_demo.json` (grant id `starter_kit_demo_v1`), read only while the demo switch is on (refused in production); the shipped `data/economy/starter_kit.json` stays at the approved 3 + 1 (`starter_kit_v1`). This keeps the production economy untouched, which is how the director's condition is met. DES's earlier idea of editing `starter_kit.json` to v2 was dropped (the DES branch copy was restored to v1).
- The eventual production kit is not decided; it must be re-decided before any production launch (open item).
- Evidence (server bot, ENG 18 runs, `review/d1_server_evidence_2026_12_23`): step 4 is blocked in 1 of 9 runs with the 5-capsule kit and 2 of 9 with the 3-capsule kit. Five capsules help but do not remove capture luck (the bot throws at 55 % then 40 % HP and at rares with base 30 %).
