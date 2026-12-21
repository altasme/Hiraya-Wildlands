# Hiraya Wildlands — Technical Architecture

Owner: Engineering (ENG). Companion to GDD v2.1 §15. Labels as in GDD §0.1:
**CA** client-approved · **P** proposed · **TBD** · **TR** technical requirement.

---

## 1. System overview

```
 ┌─────────────────────┐   HTTPS (REST, JSON)    ┌──────────────────────┐
 │  Godot 4 client     │ ──────────────────────▶ │  API service         │──┐
 │  (Windows/Android)  │                         │  accounts, collection│  │
 │  presentation only  │   WebSocket (JSON msgs) │  shop, payments,     │  │   ┌────────────┐
 │                     │ ──────────────────────▶ │  withdrawals,referral│  ├──▶│ PostgreSQL │
 └─────────────────────┘                         ├──────────────────────┤  │   └────────────┘
                                                 │  Realtime service    │──┘
            Payment / payout providers ◀────────▶│  world zones, encoun-│
            (webhooks into API service)          │  ters, battles, PvP  │
                                                 └──────────────────────┘
                     both services import the same pure rules package: server/packages/core
```

| Decision | Choice | Status |
|---|---|---|
| Client | Godot **4.8-stable** (build `4.8.stable.official.6b1d9928d`), GDScript; tests GdUnit4 v6.2.3. Pins in `tools/godot_pins.env` (D-ENG-001) | CA engine / TR pin |
| Client role | Presentation and input only. No game rules, no balances computed locally | TR (follows CA §14.3 server authority) |
| Server language | TypeScript on Node.js LTS — pinned **26.15.1** in `.nvmrc` (D-ENG-002) | P (D-06) |
| Database | PostgreSQL | P |
| Transport | REST for request/response; WebSocket for world presence and battles | P |
| Rules | One implementation, server-side, in `server/packages/core` (pure, deterministic, integer math) | TR |
| Hosting | Vultr Singapore VPS, Docker Compose (api, realtime, postgres, reverse proxy with TLS) | CA (Vultr) / P (compose) |

**Why TypeScript server and not a Godot headless server (P, D-06):** the economy needs mature
PostgreSQL drivers, transactions, payment-provider SDKs and webhook handling, which Node has and
GDScript lacks. Putting the rules only on the server means there is one rules implementation; the
client renders events the server sends. Client approval of this choice is requested in D-06.

---

## 2. Repository layout

```
/client/                      Godot project root (project.godot)          ENG
  /src/autoload/              Session, Api, Realtime, DataDB, EventBus, Settings
  /src/net/                   ApiClient.gd, RealtimeClient.gd, message types
  /src/world/                 overworld controllers and components
  /src/battle/                battle presentation: event player, views, input
  /src/ui/                    screens and widgets
  /src/components/            reusable nodes (see §3.2)
  /scenes/                    .tscn for screens, regions, battle
  /assets/                    ALL art, rigs, VFX, UI skin                  ART
/server/
  /packages/core/             pure rules: combat, capture, encounter, progression, harvest, economy math
  /packages/data/             loads + validates /data JSON against schemas
  /packages/ledger/           ledger service (DB-backed), balance queries, reconciliation
  /packages/payments/         PaymentProvider/PayoutProvider interfaces + adapters + Sandbox
  /apps/api/                  REST service
  /apps/realtime/             WebSocket service
  /db/migrations/             numbered SQL migrations (0001..), forward-only, checksummed
  /db/migrate.ts              migration runner (advisory lock, one transaction per file); CLI uses DATABASE_URL
  /tests/                     integration tests (API + DB)
/data/                        content and economy JSON                    DES
/data/_schema/                JSON Schemas (draft 2020-12, validated with Ajv) + README   ENG
/tools/                       validate_data, validate_assets, balance_sim, check_handoff   ENG
  validate_data/              ENG-002: `npm run validate:data`; schema check + CLIENT-APPROVED value check (ca_values.ts) + cross-file rules; CI step
  godot_pins.env              pinned Godot/GdUnit4 versions + SHA-512s (one source for dev and CI)
  setup_godot.sh              installs the pins into /.tools/ (git-ignored); --templates adds export templates
/package.json, /tsconfig.json, /.nvmrc   npm workspaces (server/packages/*, server/apps/*), TS config, Node pin
/documentation/               specs, handoffs, decisions
/.github/workflows/           CI                                          ENG
```

---

## 3. Godot client

### 3.1 Autoloads
| Autoload | Responsibility |
|---|---|
| `Session` | Auth token, account and Tamer summary, feature flags from server |
| `Api` | REST calls with retries, idempotency keys, error mapping |
| `Realtime` | WebSocket connect/reconnect, message dispatch by type |
| `DataDB` | Loads `/data` display data (names, cards, element table) for UI; never used to decide outcomes |
| `EventBus` | Signals between screens (e.g. `wallet_changed`, `beast_updated`) |
| `SceneRouter` | Screen/scene transitions with the standard transition |

### 3.2 Scenes and reusable components
| Scene / component | Purpose |
|---|---|
| `Boot.tscn` | Version check, load data, route to login |
| `Login.tscn`, `Register.tscn` | Account; referral code field on registration (from link or typed) |
| `TamerCreation.tscn` | Paper-doll preview + options; submits to server |
| `Region_<id>.tscn` | One per region: TileMapLayers, painted decor, components below |
| `HabitatZone` (Area2D) | `hab_id`; reports enter/exit; client shows ambient FX only |
| `PointOfInterest` (Area2D) | `poi_id`; interact prompt → API |
| `NpcTamer` (CharacterBody2D) | `npc_id`, patrol `Path2D`, sight cone (server confirms) |
| `TamerAvatar` | Paper-doll layers, 4-dir animation, local + remote variants |
| `TrainerCenter` | Interact → recovery screen |
| `EncounterCue` | Plays habitat cue from `assets/vfx/cue_<hab_id>` |
| `Battle.tscn` | `BattleField` with 3 `RowSlot`s per side, `BeastView` (loads rig by beast ID), `CardBar`, `ApMeter`, `TurnOrderBar`, `TargetSelector`, `StatusIcons`, `CapturePanel`, `ResultPanel` |
| `BattleEventPlayer` | Plays server battle events in order (move, card, damage, status, faint, capture) |
| UI screens | Collection, BeastDetail, Taming, Harvest, TrainerCenter, Shop, Wallet (BC/BE), PurchaseHistory, Withdrawal, ReferralDashboard, QuestLog, Settings |

### 3.3 Display and textures (D-19, D-ENG-005)
| Setting | Value | Status |
|---|---|---|
| Base resolution | 1920×1080 | P (D-19) |
| Stretch mode / aspect | `canvas_items` / `expand` | P (D-19) |
| Renderer (desktop and mobile) | Compatibility (`gl_compatibility`), widest Android support for 2D | P (D-ENG-005) |
| Android orientation | sensor landscape | P (D-ENG-005; platforms are P, D-03) |
| Max texture size | 2048×2048 per texture or atlas; enforced by `tools/validate_assets` (ENG-012) | P (D-ENG-005) |

Rule (TR): screens send commands (`Api` or `Realtime`) and render server responses. No screen
changes a balance, a Beast state or a battle state on its own.

---

## 4. Data models

### 4.1 Static content (from `/data`, DES owns values)
`BeastSpecies`, `CardDef`, `ElementTable`, `StatusDef`, `HabitatDef` (+ encounter table entries),
`PoiDef`, `NpcTamerDef`, `RegionDef`, `QuestDef`, `ItemDef`, `SkuDef` (purchasable things and their
server price), `EconomyConfig` (taming prices, harvest rewards, referral rates, withdrawal fee and
minimum, `be_to_php` — TBD and disabled until set).

### 4.2 Player data (PostgreSQL)
Money columns are integers: BC units, BE micro-units (1 BE = 1,000,000), PHP centavos (TR).

```sql
accounts(id uuid pk, email citext unique, password_hash, status, verification_status, created_at)
sessions(id, account_id fk, token_hash, expires_at, revoked_at, created_at)
tamers(id pk, account_id fk unique, name unique, appearance jsonb, region_id, pos_x, pos_y, last_trainer_center, created_at)
beasts(id uuid pk, account_id fk, species_id, state CHECK (state IN ('captured','tamed','harvested')),
       level int, exp int, hp int, ap_max int, equipped_cards text[], nickname, obtained_via, created_at, version int)
party_slots(account_id, slot 1..6, beast_id) ; formation(account_id, row front|mid|back, beast_id)
inventory(account_id, item_id, qty CHECK (qty >= 0), pk(account_id, item_id))
quest_progress(account_id, quest_id, step, flags jsonb)
world_flags(account_id, key, value)                -- npc defeated, poi used, cooldowns
recovery_jobs(id, account_id, beast_id, ready_at, status)
capture_log(id, account_id, battle_id, species_id, chance, roll, success, created_at)
harvests(id, account_id, beast_id unique, tier 10|30, rarity, be_micro, created_at)

-- ledgers (append-only; UPDATE/DELETE revoked for the app role). Idempotency: D-ENG-006, §8.
ledger_txn(id uuid pk, account_id, action text, idem_key uuid, request_hash bytea, result jsonb, created_at,
           UNIQUE (account_id, idem_key))                  -- one row per business action
ledger_bc(id bigserial, txn_id fk ledger_txn, entry_no smallint, account_id, amount bigint, reason, source_type, source_id, created_at,
          UNIQUE (txn_id, entry_no))
ledger_be(id bigserial, txn_id fk ledger_txn, entry_no smallint, account_id, amount_micro bigint, kind CHECK (kind IN ('available','hold')), reason, source_type, source_id, created_at,
          UNIQUE (txn_id, entry_no))
balances(account_id pk, bc bigint, be_available_micro bigint, be_hold_micro bigint, version int)  -- cache, reconciled

purchases(id uuid, account_id, sku_id, target_id, price_centavos, status CHECK (status IN ('created','pending','paid','fulfilled','failed','expired','refunded','reversed')),
          provider, provider_ref unique, idem_key unique, created_at, paid_at)
payment_events(id, provider, provider_ref, raw jsonb, signature_ok bool, received_at)  -- every webhook stored
withdrawals(id uuid, account_id, be_micro, gross_centavos, fee_centavos, net_centavos, status, provider, provider_ref, created_at, updated_at)

referral_codes(account_id pk, code unique)
referral_edges(child_id pk, sponsor_id, created_at)                 -- one permanent sponsor
referral_ancestry(descendant_id, ancestor_id, depth 1..6, pk(descendant_id, depth))
ledger_commission(id, txn_id fk ledger_txn, entry_no, beneficiary_id, buyer_id, purchase_id, level, rate_bps, amount_centavos, status CHECK (status IN ('pending','available','paid','reversed')), created_at)

battles(id uuid, account_id, kind wild|npc|pvp, seed bigint, state jsonb, seq int, status, created_at, updated_at)
audit_log(id, actor, action, target, details jsonb, created_at)      -- admin actions
feature_flags(key pk, enabled bool)  -- payments_enabled, withdrawals_enabled, referral_enabled, pvp_enabled
```

---

## 5. Combat engine (`server/packages/core/combat`)
- Pure functions over plain objects: `createBattle(config, seed)`, `legalActions(state, beastId)`,
  `applyCommand(state, command) → { state, events[] }`. No IO, no clock, no `Math.random` (lint rule).
- RNG: seeded PRNG (P: PCG32 or xoshiro128**) with named streams `combat`, `capture`, `encounter`,
  `ai`, `loot`, each derived from the battle seed. State includes stream positions, so a battle replays
  exactly from seed + commands (TR).
- Integer math only (TR). Percentages as integers (125 = ×1.25).
- **Damage order (DES `combat_rules.md` CR-10, PROPOSED, adopted by D-ENG-011):** floor after every
  multiply/divide, in this order: `power×ATK/max(1,DEF)` → element `attack_mod` → variance
  (90–110, `combat` stream) → Empower → Guard → Defend → one final `max(1, …)`. Test vectors D1–D7
  (`combat_rules.md` §25) are the ENG-008 acceptance tests. Order and rounding live in one function so a
  later change is one place plus its tests.
- Commands: `UseCard`, `Defend`, `Switch`, `Reposition`, `UseCapsule`, `Flee`.
- Pipeline per command: validate (turn owner, AP, target legality, card equipped and off cooldown)
  → pay AP → resolve effects → damage formula (GDD §8.10) → statuses → faint checks → win/lose →
  advance turn order → start-of-turn effects (AP regen, DoT) for the next Beast.
- Events (sent to client in order): `turn_start`, `ap_change`, `card_used`, `damage`, `heal`,
  `status_applied`, `status_expired`, `switch`, `reposition`, `capture_attempt`, `capture_result`,
  `faint`, `battle_end`.
- AI (`ai` stream): profiles `aggressive`, `defensive`, `elemental` choose among `legalActions`.
- The realtime service stores the state snapshot and `seq` after every command (TR, GDD §8.11).
- Balance simulator (`tools/balance_sim`) runs the same package headless: N seeded AI-vs-AI battles.

> **Implemented in ENG-008 (2026-12-21):** `server/packages/core/src/combat/{types,rng,formulas,engine}.ts`. API: `createBattle(config, data)`, `legalActions(state, data)`, `applyCommand(state, command, data)`; each returns a new state and an event list, the input is never changed. `BattleState` is plain JSON (RNG stream positions included), so a battle can be stored, resumed and replayed from seed + commands. Decisions: D-ENG-021. Open: KI-ENG-014…016.

> **Implemented in ENG-010 (2026-12-21):** `server/packages/battle` (BattleService, migration 0006 `battles` + `battle_log`) and `server/apps/realtime/src/{gateway,protocol,main}.ts` (WebSocket `/ws`; messages are listed at the top of `protocol.ts`: `auth`, `battle_resume`, `battle_command`; replies `auth_ok`, `battle_none`, `battle_state`, `battle_events`, `error`). Decisions: D-ENG-024. Open: KI-ENG-017/018.

## 6. Encounter manager (`core/encounter` + realtime service)
- Client sends `move_step {x, y}` per tile. Server validates adjacency and max step rate (anti
  speed-hack), updates position, and if inside a habitat runs the check (GDD §5.1) on the player's
  `encounter` stream (persisted per account).
- On trigger: rolls rarity → species → level from `HabitatDef`; creates `battles` row; sends
  `encounter_start {battle_id, cue}`.
- Discovery: `POST /poi/{id}/interact` → conditions → outcome. NPC sight: client reports sight
  enter; server checks geometry and the NPC's `world_flags` before starting.

> **Implemented in ENG-013 (2026-12-21):** pure rules in `server/packages/core/src/encounter` (`checkStep`, `takeStep`, `encounterCheck`, `rollWild`), `server/packages/world` (`WorldService.step`), migration 0007 (`tamer_world`: persisted `encounter` stream, pity, quiet-period steps; `world_flags`), data `data/regions/*.json`. Realtime messages `world_resume`, `move_step`, replies `world_state`, `move_ok`, `move_reject`, `encounter_start` are listed at the top of `protocol.ts`. POIs and NPC sight are ENG-014. Decisions: D-ENG-027. Open: KI-ENG-021…023.

> **Implemented in ENG-014 (2026-12-21):** `core/encounter/npc.ts` (sight cone, patrol place, availability), `WorldService.{interactNpc,interactPoi,snapshot,onBattleEnd}`, migration 0008 (`battles.context`, `npc_state`, `poi_state`), `data/npcs`, `data/pois`. Messages `npc_interact`, `poi_interact`; `encounter_start` now carries `source` (`habitat`, `npc_sight`, `npc`, `poi`); `world_state` lists NPCs and POIs with positions and availability. The discovery route is the WebSocket message `poi_interact` (not `POST /poi/{id}/interact`). Decisions: D-ENG-028. Open: KI-ENG-024.

> **Implemented in ENG-015 (2026-12-21):** `server/packages/collection` (`CollectionService`: capture → `captured` Beast in the battle-ending transaction, `list`, `starters`), `createGameCatalog` in `packages/data` (payments now knows the real species), migration 0009 (`beasts.source_battle_id`), API `GET /beasts`, `GET /starters`. Decisions: D-ENG-029. Open: KI-ENG-025.

## 7. Beast progression (`core/progression`)
`awardExp(beast, amount) → {beast, levelUps[], unlockedCards[]}`, stat recompute from species data,
harvest eligibility `harvestTier(beast) → null | 10 | 30` (GDD §6.3). Applied server-side at battle end.

## 8. Inventory and currency (`packages/ledger`)
Every money-like change is one DB transaction (idempotency design: D-ENG-006, TR):
1. Begin; insert `ledger_txn (account_id, action, idem_key, request_hash)` with
   `ON CONFLICT (account_id, idem_key) DO NOTHING`. `idem_key` is a client-generated UUID per user
   action (server-generated for webhooks/jobs, e.g. derived from `provider_ref`); `request_hash` is a
   hash of the action and its server-resolved parameters.
2. If the row already existed: same `request_hash` → return its stored `result` (retry is a no-op);
   different hash → reject `idempotency_key_reused`. Nothing else is written.
3. `SELECT … FROM balances WHERE account_id = $1 FOR UPDATE`; check sufficiency (e.g. BC ≥ price).
4. Insert all ledger entries of the action under that `txn_id`, numbered `entry_no` 1..n (unique per ledger table within the action)
   (e.g. withdrawal hold = BE `available −x` entry 1 + BE `hold +x` entry 2; a purchase fulfilment
   can write BC, BE and commission entries in one txn). `UNIQUE (txn_id, entry_no)` stops duplicates
   inside the action; `UNIQUE (account_id, idem_key)` stops duplicate actions.
5. Update `balances` cache and `version`; apply the item/Beast change; store `result` on the txn row.
6. Commit; emit `wallet_changed` to the client.
Concurrent retries: the second insert in step 1 blocks on the unique index until the first commits,
then takes step 2.
Database guarantees (migrations 0003/0004, tested in `server/tests/ledger.test.ts`): triggers reject UPDATE, DELETE
and TRUNCATE on `ledger_bc` / `ledger_be` for every role including the owner; `ledger_txn` rejects DELETE and any
UPDATE except setting `result` once (NULL → value); the app role `hiraya_app` has SELECT/INSERT only on the ledgers;
`balances` can never go negative; every account gets a `balances` row at insert.
Implementation (ENG-005): `server/packages/ledger/src` — `runLedgerAction(pool, {accountId, action, idemKey, request, lock?}, body)`;
`body` gets a `LedgerTx` (`bc()`, `be()`, `balance()`, `client`) and returns a JSON object that becomes the replay result. Accounts an action
writes entries for must be listed in `lock` (locked in sorted order, so opposite-order fan-outs cannot deadlock); entries for other accounts
are refused. Insufficient funds (the `balances` CHECK) rolls back the whole action, idempotency row included, so the same key can be retried.
Nightly reconciliation: `reconcile()` / `node server/packages/ledger/src/reconcile_cli.ts` (`DATABASE_URL`; exit 0 ok, 1 mismatch, 2 could not run) checks
`SUM(ledger) == balances` per account and gap-free `entry_no` in one read-only snapshot. Writing mismatches to `audit_log` and alerting are NOT built (no `audit_log` table yet).
Issuance report: BE issued per day by rarity/tier, BE withdrawn, BE outstanding (GDD §10.6).

## 9. Purchases and payment integration (`packages/payments`)
```ts
interface PaymentProvider {
  id: string;
  createCheckout(p: Purchase): Promise<{ providerRef: string; checkoutUrl: string; expiresAt: Date }>;
  verifyWebhook(headers: Record<string,string>, rawBody: Buffer): WebhookEvent | null; // null = bad signature
  getStatus(providerRef: string): Promise<'pending'|'paid'|'failed'|'expired'|'refunded'>;
  refund(providerRef: string, amountCentavos: number): Promise<RefundResult>;
}
```
Flow (TR):
1. Client `POST /purchases {sku_id, target_id, idem_key}` (e.g. `sku_tame` + captured beast ID).
2. Server looks up the price from `EconomyConfig` (never from the client), creates `purchases` row
   (`created` → `pending`), calls `createCheckout`, returns `checkoutUrl`.
3. Player pays in the provider's page/app.
4. Provider webhook → `payment_events` stored raw → `verifyWebhook` → idempotent on `provider_ref`
   → `paid` → **fulfill in one transaction** (tame Beast / create starter / grant Candy heal /
   cosmetic) → `fulfilled` → enqueue referral processing (§11).
5. Client is notified via WebSocket; a redirect back from the provider is never treated as payment proof.
6. Reconciliation job polls `getStatus` for `pending` older than 15 min; expires stale purchases.
7. Refund/chargeback → `refunded`/`reversed` + compensating entries (Beast taming reversal policy is
   TBD, Q-P2) + commission reversals.
Adapters: `SandboxProvider` (M0, VS-1), then the client's chosen provider (M4, Q-P1).
Implementation (ENG-007, D-ENG-020): `server/packages/payments` (`PaymentsService`, `SandboxProvider`, `GameCatalog` interface) and `server/packages/data/src/skus.ts` (prices read from `data/skus` and `data/economy/taming.json`); migration 0005 (`purchases`, append-only `purchase_log` and `payment_events`, `feature_flags`). Routes (no `/api` prefix): `POST /purchases {skuId, targetId, idemKey}`, `GET /purchases/:id`, `POST /webhooks/:provider` (raw body, no login, signature only), dev-only `POST /sandbox/pay` (`SANDBOX_PAYMENTS=1`). Fulfilment runs as a ledger action keyed by the purchase id, so it happens exactly once; a failed fulfilment leaves the purchase `paid` and `reconcilePending()` retries it. A paid webhook whose amount differs from the price is stored and flagged, never fulfilled. A refund is recorded for review; nothing is taken back automatically (Q-P2). The referral hook (§11) is not wired (ENG-020).
`payments_enabled` flag controls live providers.

## 10. Withdrawals
```ts
interface PayoutProvider {
  id: string;
  createPayout(w: Withdrawal, destination: PayoutDestination): Promise<{ providerRef: string }>;
  verifyWebhook(headers: Record<string,string>, rawBody: Buffer): PayoutEvent | null;
  getStatus(providerRef: string): Promise<'processing'|'paid'|'failed'>;
}
```
Flow (TR; GDD §10.5): `POST /withdrawals {be_amount, idem_key}` → checks: `withdrawals_enabled`,
account `verification_status = verified` (method TBD, Q-A1), available BE, `be_to_php` configured
(TBD Q-E1 — endpoint returns `not_configured` until it is) → `gross = be_to_php(be)`; reject if
gross < `EconomyConfig.withdrawal.min_gross_centavos` (CA value ₱1,000 = 100000) →
`fee = floor(gross × EconomyConfig.withdrawal.fee_bps / 10000)` (CA value 10% = 1000 bps; D-ENG-007 moves
it to config, the policy is unchanged) → `net = gross − fee` → BE moved
`available → hold` → `createPayout` → webhook `paid`: hold debited (final) · `failed`: hold
released → player sees status. All steps in `withdrawals` + `ledger_be` with references.

## 11. Referral tracking
- Code generated at registration (8 chars, unambiguous alphabet). Link `…/r/<code>`.
- Registration with a code: sponsor must exist, must not be the same person (device/email/payment
  fingerprint checks, TBD depth) → insert `referral_edges` (immutable) → insert `referral_ancestry`
  rows for depth 1..6 by copying the sponsor's ancestry + 1. Loops are impossible because a new
  account cannot already be an ancestor; a DB check rejects it anyway (TR).
- On `fulfilled` purchase with a qualifying SKU (server list, GDD §12): for each ancestor row
  depth 1..6, `amount = floor(basis_centavos × rate_bps / 10000)` with rates 500/100/100/100/50/50,
  insert `ledger_commission` as `pending`. Basis is TBD (Q-R1); until set, basis = price paid.
- Pending → available after the settlement window (TBD Q-R4). Refund/reversal → `reversed` entries.
- Dashboard endpoint returns code, link, counts by level (from `referral_ancestry`), pending,
  available, total, history.
- `referral_enabled` flag controls whether commissions are created in production.

## 12. Multiplayer
- **Zones** (P): each region is split into zones; each zone instance holds up to 50 Tamers (P).
  The realtime service runs zone instances in-process at first; one process for 10–20 CCU (CA target).
- **Presence:** clients send movement steps (§6); server broadcasts position snapshots for the zone
  at 10 Hz (P) to clients in the same zone; clients interpolate other Tamers.
- **Battles** are per-player instances (others see a "battling" icon over the Tamer).
- **PvP:** queue → match → both clients join a battle room; GDD §8.12 rules (timer, sequence numbers,
  reconnection).
- **Boss raids, chat, marketplace:** designed in M5 (TBD Q-M1–M3); the zone/room model is the base.
- **Scaling path** (P): split realtime service by region onto separate processes; sticky routing by zone.

## 13. Accounts and security
- Email + password (argon2id) for VS-1 (P); verification for withdrawals via a provider TBD (Q-A1).
- Short-lived access token + refresh token; rate limits on auth, purchase and withdrawal endpoints.
- Implemented (ENG-006a, D-ENG-019): `server/packages/accounts` (argon2id via `node:crypto`, HMAC access tokens 15 min, refresh tokens 30 days stored as SHA-256 and rotated on use; a reused refresh token revokes every session of the account; the access token is also checked against its live session so logout is immediate) and `server/apps/api/src/app.ts` (routes below, without the `/api` prefix that Caddy strips): `POST /auth/register|login|refresh|logout`, `GET /me`, `GET /tamer/name-available?name=`, `POST /tamer {name, appearance}`, `GET /health`. Errors are `{"error":{"code","message","field?"}}`. In-memory rate limits (login per email and per address, register, refresh, Tamer creation) are correct for one API process only (KI-ENG-010).
- TLS everywhere; secrets in server env only; webhook signatures verified; admin actions audited.
- Anti-cheat: movement validation, server-only rules, idempotency, anomaly reports (impossible EXP
  rates, harvest bursts, linked accounts in referral trees).
- Personal data minimized and encrypted at rest for verification documents (TR).

## 14. Testing and CI
- `server`: Vitest unit tests for `core` (every rule), integration tests against Postgres 16 (`TEST_DATABASE_URL` = superuser URL; each test file gets its own throwaway database; CI sets `REQUIRE_DB=1` so they cannot be skipped)
  (ledger transactions, idempotency, webhooks with recorded fixtures, referral ancestry, withdrawal states).
- `client`: GdUnit4 headless for UI logic and the battle event player.
- `tools/validate_data`, `tools/validate_assets`, `tools/check_handoff` in CI on every push and PR (`validate_data` and `check_handoff` exist; `validate_assets` is ENG-012). `check_handoff` compares the pushed range with its base and fails if a department's owned paths changed without its handoff file (ownership table in `tools/check_handoff/check.ts`).
- Ledger invariant tests: random command sequences must keep `SUM(ledger) == balances`.

**ENG-016 note.** `collection/harvest.ts` runs harvest as one ledger action: lock Beast row, insert `harvests` row (append-only, `beast_id` unique), set state `harvested`, credit BE. A retry with the same idempotency key replays the stored result. The client sends `expectedBeMicro` and `confirm: true`; a changed reward gives `reward_changed`.

**ENG-017 note.** Recovery timers live in `recoveries` (one running row per Beast); `complete_due_recoveries(account)` (migration 0011) applies due ones and is called by the Trainer Center read, item use, and party selection. The Healing Potion purchase is the ledger action `buy_healing_potion` (BC debit + inventory in one transaction).
