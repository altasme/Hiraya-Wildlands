// Collection service (ENG-015): the Tamer's Beasts. Creates `captured` Beasts when a wild battle ends in a capture (GDD §5.5),
// and lists the collection and the starter choices for the client. Taming and the starter purchase are in packages/payments.
import type pg from "pg";
import type { BattleEnded } from "../../battle/src/index.ts";
import { beastAfterBattle, checkEquip, statsAt, unlockedCards, type CombatData } from "../../core/src/index.ts";
import { grantStarterKit, type SkuCatalog, type StarterKit } from "../../data/src/index.ts";

export class CollectionError extends Error {
  readonly code: string;
  readonly status: number;
  constructor(code: string, status: number, message: string) {
    super(message);
    this.code = code;
    this.status = status;
  }
}
const UUID = /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i;

export interface BeastView {
  id: string; speciesId: string; state: "captured" | "tamed" | "harvested"; level: number; exp: number; hp: number; maxHp: number;
  nickname: string | null; obtainedVia: string; equippedCards: string[];
  /** cards unlocked at the Beast's level, in unlock order (GDD §6.2) */
  unlockedCards: string[];
  /** EXP needed for the next level (null at the cap) */
  expToNext: number | null;
  /** only for captured Beasts: what taming costs, from data/economy/taming.json (centavos) */
  tamingPriceCentavos: number | null;
  // Presentation data added for the Collection screen (additive; every value comes from data/ or the existing Beast row, nothing is invented).
  /** species display name from data/beasts (PH_ placeholder names until final) */
  name: string;
  element: string; rarity: string;
  atk: number; def: number; spd: number; apMax: number;
  /** a recovery is running for this Beast (same rule as the formation: it cannot be placed while recovering) */
  recovering: boolean;
  /** tamed, HP above 0 and not recovering: the exact rule the formation uses (`isReady`) */
  ready: boolean;
}
/** `priceCentavos` is the server's price for the initial Beast (data/skus, CLIENT-APPROVED ₱300); null if not configured. The client never sends or invents a price. */
export interface StarterView { speciesId: string; rarity: string; element: string; maxHp: number; apMax: number; priceCentavos: number | null }

interface Row { id: string; species_id: string; state: BeastView["state"]; level: number; exp: number; hp: number; nickname: string | null; obtained_via: string; equipped_cards: string[]; recovering?: boolean }

export class CollectionService {
  private readonly d: { pool: pg.Pool; combat: CombatData; skus: SkuCatalog; starterKit?: StarterKit | null; demoTaming?: boolean; testTools?: boolean };
  /** `demoTaming`: the server's demo-only taming switch (D-DES-080), resolved once at start-up by `resolveDemoTaming`; absent = off. */
  constructor(d: { pool: pg.Pool; combat: CombatData; skus: SkuCatalog; starterKit?: StarterKit | null; demoTaming?: boolean; testTools?: boolean }) { this.d = d; }

  /** Whether the test-only tools switch is on (D-DES-097: set-level tool; test builds only, fail-closed in production by `resolveTestTools`). */
  testToolsEnabled(): boolean { return this.d.testTools === true; }

  /**
   * Test-build-only set-level tool (D-DES-097). Sets the level of a Beast owned by the calling account (server-validated: switch on, payments not live, Beast not harvested,
   * no battle open, level 1..level_cap), restores it to full HP at that level and puts the PERMANENT `test_leveled` mark on it (never harvestable, never a BE/BC source;
   * migration 0023 also enforces it in the database). Every use is logged.
   */
  async testSetLevel(accountId: string, beastId: string, level: unknown): Promise<BeastView> {
    if (!this.d.testTools) throw new CollectionError("test_tools_disabled", 403, "test tools are not enabled on this server");
    if (!UUID.test(beastId)) throw new CollectionError("invalid_request", 400, "send a Beast id");
    const cap = this.d.combat.params.level_cap;
    if (typeof level !== "number" || !Number.isInteger(level) || level < 1 || level > cap) throw new CollectionError("invalid_level", 400, `level must be a whole number from 1 to ${cap}`);
    const c = await this.d.pool.connect();
    try {
      await c.query("BEGIN");
      const live = await c.query<{ enabled: boolean }>("SELECT enabled FROM feature_flags WHERE key = 'payments_enabled'");
      if (live.rows[0]?.enabled === true) throw new CollectionError("test_tools_disabled", 403, "test tools are never available while payments are live");
      const b = (await c.query<Row>("SELECT id, species_id, state, level, exp, hp, nickname, obtained_via, equipped_cards FROM beasts WHERE id = $1 AND account_id = $2 FOR UPDATE", [beastId, accountId])).rows[0];
      if (!b || b.state === "harvested") throw new CollectionError("not_found", 404, "no such Beast");
      if ((await c.query("SELECT 1 FROM battles WHERE account_id = $1 AND status IN ('setup', 'active')", [accountId])).rowCount) throw new CollectionError("in_battle", 409, "finish the battle first");
      const sp = this.d.combat.species[b.species_id];
      if (!sp) throw new CollectionError("not_configured", 503, "no data for this species");
      const hp = statsAt(sp, level).hp;
      await c.query("UPDATE beasts SET level = $2, exp = 0, hp = $3, test_leveled = true, version = version + 1 WHERE id = $1", [beastId, level, hp]);
      await c.query("COMMIT");
      console.warn(`collection: TEST TOOL set Beast ${beastId} (${b.species_id}) from level ${b.level} to ${level}; permanently marked test_leveled`);
      return this.view({ ...b, level, exp: 0, hp });
    } catch (e) { await c.query("ROLLBACK").catch(() => undefined); throw e; } finally { c.release(); }
  }

  /** Whether the demo taming switch is on (shown to the client so it can offer the button; the server enforces it on every call). */
  demoTamingEnabled(): boolean { return this.d.demoTaming === true; }

  /**
   * Demo-only taming (D-DES-080, Option B): an eligible CAPTURED Beast of this account becomes tamed without a purchase. Refused with no state change when the
   * switch is off, or when the database says payments are live (a production-like deployment, defence in depth). No purchase, no ledger entry, no inventory,
   * no commission and no reward: one guarded UPDATE. The Beast is labelled `capture_demo`, which is never harvestable (migration 0021). Idempotent by state:
   * a Beast that is already tamed is refused (409), so a retry cannot do anything twice.
   */
  async demoTame(accountId: string, beastId: string): Promise<BeastView> {
    if (!this.d.demoTaming) throw new CollectionError("demo_taming_disabled", 403, "demo taming is not enabled on this server");
    if (!UUID.test(beastId)) throw new CollectionError("invalid_request", 400, "send a Beast id");
    const c = await this.d.pool.connect();
    try {
      await c.query("BEGIN");
      const live = await c.query<{ enabled: boolean }>("SELECT enabled FROM feature_flags WHERE key = 'payments_enabled'");
      if (live.rows[0]?.enabled === true) throw new CollectionError("demo_taming_disabled", 403, "demo taming is never available while payments are live");
      const b = (await c.query<Row>("SELECT id, species_id, state, level, exp, hp, nickname, obtained_via, equipped_cards FROM beasts WHERE id = $1 AND account_id = $2 FOR UPDATE", [beastId, accountId])).rows[0];
      if (!b) throw new CollectionError("not_found", 404, "no such Beast");
      if (b.state !== "captured") throw new CollectionError("not_captured", 409, "only a captured Beast can be tamed");
      await c.query("UPDATE beasts SET state = 'tamed', obtained_via = 'capture_demo', version = version + 1 WHERE id = $1", [beastId]);
      await c.query("COMMIT");
      return this.view({ ...b, state: "tamed", obtained_via: "capture_demo" });
    } catch (e) { await c.query("ROLLBACK").catch(() => undefined); throw e; } finally { c.release(); }
  }

  /** Runs inside the transaction that ends a battle (BattleService.onEnd): a capture creates the `captured` Beast, healed to full (director, D-ENG-030). */
  async onBattleEnd(c: pg.PoolClient, e: BattleEnded): Promise<void> {
    await this.applyBattle(c, e);
    await this.spendCapsules(c, e);
    const cap = e.result.captured;
    if (e.result.outcome !== "captured" || !cap) return;
    const sp = this.d.combat.species[cap.speciesId];
    if (!sp) throw new Error(`captured unknown species ${cap.speciesId}`);
    // ON CONFLICT: a battle creates at most one Beast, however often this is retried.
    await c.query(
      `INSERT INTO beasts (account_id, species_id, state, level, hp, ap_max, obtained_via, source_battle_id)
       VALUES ($1, $2, 'captured', $3, $4, $5, 'capture', $6) ON CONFLICT (source_battle_id) DO NOTHING`,
      [e.accountId, cap.speciesId, cap.level, statsAt(sp, cap.level).hp, sp.max_ap, e.battleId]);
  }

  /**
   * Essence Capsules are consumed one per attempt, whether it works or not (data/items/item_essence_capsule.json). The battle starts with min(owned, 99) and the
   * engine counts them down; when it ends, the same number leaves the inventory. Found by the D1 run (KI-ENG-079): before this, thrown capsules were never deducted.
   */
  private async spendCapsules(c: pg.PoolClient, e: BattleEnded): Promise<void> {
    if (e.kind !== "wild") return;
    const row = (await c.query<{ qty: string }>("SELECT qty FROM inventory WHERE account_id = $1 AND item_id = 'item_essence_capsule' FOR UPDATE", [e.accountId])).rows[0];
    if (!row) return;
    const started = Math.min(Number(row.qty), 99);
    const used = Math.max(0, started - Math.max(0, e.state.capsules));
    if (used > 0) await c.query("UPDATE inventory SET qty = qty - $3 WHERE account_id = $1 AND item_id = $2 AND qty >= $3", [e.accountId, 'item_essence_capsule', used]);
  }

  /**
   * What a battle does to the Tamer's Beasts (GDD §6.2, CR-18): every tamed Beast that fought keeps the HP it ended with, and the
   * Beasts the engine named as reward recipients (D-DES-095: by rounds on the field, fainted ones included) share the EXP and may level up. Same transaction as the
   * result, so it happens once. A fled battle changes HP only; a lost one leaves fainted Beasts at 0 HP.
   */
  private async applyBattle(c: pg.PoolClient, e: BattleEnded): Promise<void> {
    if (e.kind === "pvp") return;
    const fought = Object.values(e.state.units).filter((u) => u.side === "player" && UUID.test(u.uid));
    if (fought.length === 0) return;
    const rows = (await c.query<{ id: string; species_id: string; level: number; exp: number; hp: number }>(
      "SELECT id, species_id, level, exp, hp FROM beasts WHERE account_id = $1 AND state = 'tamed' AND id = ANY($2::uuid[]) ORDER BY id FOR UPDATE",
      [e.accountId, fought.map((u) => u.uid)])).rows;
    const share = new Set(e.result.rewards?.recipients ?? []);
    const each = e.result.rewards?.expEach ?? 0;
    const exact = new Map((e.result.rewards?.shares ?? []).map((x) => [x.uid, x.exp] as const));   // D-DES-095: the engine's exact per-Beast shares; results stored before it carry only expEach
    for (const b of rows) {
      const sp = this.d.combat.species[b.species_id];
      const unit = e.state.units[b.id];
      if (!sp || !unit) continue;
      const next = beastAfterBattle(sp, { level: b.level, exp: b.exp, hp: b.hp }, unit.hp, share.has(b.id) ? (exact.size ? exact.get(b.id) ?? 0 : each) : 0, this.d.combat.params);
      if (next.level === b.level && next.exp === b.exp && next.hp === b.hp) continue;
      await c.query("UPDATE beasts SET level = $2, exp = $3, hp = $4, version = version + 1 WHERE id = $1", [b.id, next.level, next.exp, next.hp]);
    }
  }

  /** Sets the cards a tamed Beast carries into battle (GDD §6.2: at most card_slots, only unlocked cards). */
  async equip(accountId: string, beastId: string, cards: readonly string[]): Promise<BeastView> {
    if (!UUID.test(beastId) || !Array.isArray(cards) || cards.some((x) => typeof x !== "string")) throw new CollectionError("invalid_request", 400, "send a Beast id and a list of card ids");
    const c = await this.d.pool.connect();
    try {
      await c.query("BEGIN");
      const b = (await c.query<Row>("SELECT id, species_id, state, level, exp, hp, nickname, obtained_via, equipped_cards, EXISTS (SELECT 1 FROM recoveries r WHERE r.beast_id = beasts.id AND r.status = 'running') AS recovering FROM beasts WHERE id = $1 AND account_id = $2 FOR UPDATE", [beastId, accountId])).rows[0];
      if (!b) throw new CollectionError("not_found", 404, "no such Beast");
      if (b.state !== "tamed") throw new CollectionError("not_tamed", 409, "only a tamed Beast carries cards");
      if ((await c.query("SELECT 1 FROM battles WHERE account_id = $1 AND status IN ('setup', 'active')", [accountId])).rowCount) throw new CollectionError("in_battle", 409, "finish the battle first");
      const sp = this.d.combat.species[b.species_id];
      if (!sp) throw new CollectionError("not_configured", 503, "no data for this species");
      const bad = checkEquip(sp, b.level, cards, this.d.combat.params.card_slots);
      if (bad) throw new CollectionError(bad, 400, bad === "card_locked" ? "that card is not unlocked for this Beast" : bad === "duplicate_card" ? "a card can be equipped once" : "too many cards");
      await c.query("UPDATE beasts SET equipped_cards = $2, version = version + 1 WHERE id = $1", [beastId, [...cards]]);
      await c.query("COMMIT");
      return this.view({ ...b, equipped_cards: [...cards] });
    } catch (e) { await c.query("ROLLBACK").catch(() => undefined); throw e; } finally { c.release(); }
  }

  private view(b: Row): BeastView {
    const sp = this.d.combat.species[b.species_id];
    const p = this.d.combat.params;
    return {
      id: b.id, speciesId: b.species_id, state: b.state, level: b.level, exp: b.exp, hp: b.hp,
      maxHp: sp ? statsAt(sp, b.level).hp : b.hp, nickname: b.nickname, obtainedVia: b.obtained_via, equippedCards: b.equipped_cards,
      unlockedCards: sp ? unlockedCards(sp, b.level) : [],
      expToNext: b.level >= p.level_cap ? null : p.exp_to_next.base + p.exp_to_next.per_level_squared * b.level * b.level,
      tamingPriceCentavos: b.state === "captured" && sp ? this.d.skus.tamingPrice(sp.rarity) : null,
      name: sp?.name ?? b.species_id, element: sp?.element ?? "", rarity: sp?.rarity ?? "",
      atk: sp ? statsAt(sp, b.level).atk : 0, def: sp ? statsAt(sp, b.level).def : 0, spd: sp ? statsAt(sp, b.level).spd : 0, apMax: sp?.max_ap ?? 0,
      recovering: b.recovering === true,
      ready: b.state === "tamed" && b.hp > 0 && b.recovering !== true,
    };
  }

  /** The collection, oldest first. Harvested Beasts are gone from it (GDD §6.5). */
  async list(accountId: string): Promise<BeastView[]> {
    await this.d.pool.query("SELECT complete_due_recoveries($1)", [accountId]);   // every reader settles finished recoveries first (migration 0011)
    const r = await this.d.pool.query<Row>("SELECT id, species_id, state, level, exp, hp, nickname, obtained_via, equipped_cards, EXISTS (SELECT 1 FROM recoveries r WHERE r.beast_id = beasts.id AND r.status = 'running') AS recovering FROM beasts WHERE account_id = $1 AND state <> 'harvested' ORDER BY created_at, id", [accountId]);
    return r.rows.map((b) => this.view(b));
  }

  /**
   * The free starter (director decision 2026-12-22): the player picks exactly ONE of the starter species and receives it free of charge, already tamed and
   * battle-ready (level 1, full HP). Server-authoritative and idempotent: one starter per account (the same species again returns the existing Beast with
   * `granted: false`; another species is refused with `starter_already_chosen`; a starter purchase that is live or fulfilled also counts). It is marked
   * `obtained_via = 'starter'`, which makes it PERMANENTLY unharvestable (HarvestService and a database trigger, migration 0017); Beasts acquired later
   * (capture + taming) are not marked and keep the normal harvest rules. No payment, ledger entry or loaner is involved. The starter kit (D-DES-044, data/economy/
   * starter_kit.json) is granted in the same transaction, once per account (D-ENG-068).
   */
  async claimStarter(accountId: string, speciesId: unknown): Promise<{ beast: BeastView; granted: boolean; kit: { itemId: string; qty: number }[] }> {
    const c = await this.d.pool.connect();
    try {
      await c.query("BEGIN");
      await c.query("SELECT id FROM accounts WHERE id = $1 FOR UPDATE", [accountId]);
      const ok = typeof speciesId === "string" ? this.starters().find((x) => x.speciesId === speciesId) : undefined;
      if (!ok) throw new CollectionError("invalid_target", 400, "pick one of the starter Beasts");
      const have = await c.query<{ id: string; species_id: string }>("SELECT id, species_id FROM beasts WHERE account_id = $1 AND obtained_via = 'starter' ORDER BY created_at LIMIT 1", [accountId]);
      let granted = false;
      let beastId: string;
      if (have.rows[0]) {
        if (have.rows[0].species_id !== ok.speciesId) throw new CollectionError("starter_already_chosen", 409, "this account already has its starter Beast");
        beastId = have.rows[0].id;
      } else {
        const live = await c.query("SELECT 1 FROM purchases WHERE account_id = $1 AND sku_kind = 'starter_beast' AND status IN ('created', 'pending', 'paid', 'fulfilled')", [accountId]);
        if (live.rowCount! > 0) throw new CollectionError("starter_already_purchased", 409, "this account already has a starter Beast purchase");
        const sp = this.d.combat.species[ok.speciesId]!;
        const ins = await c.query<{ id: string }>(
          `INSERT INTO beasts (account_id, species_id, state, level, hp, ap_max, obtained_via) VALUES ($1, $2, 'tamed', 1, $3, $4, 'starter') RETURNING id`,
          [accountId, ok.speciesId, statsAt(sp, 1).hp, sp.max_ap]);
        beastId = ins.rows[0]!.id;
        await grantStarterKit(c, accountId, this.d.starterKit, { beastId });   // same transaction as the Beast: both or neither (D-ENG-068)
        granted = true;
      }
      await c.query("COMMIT");
      const beast = (await this.list(accountId)).find((b) => b.id === beastId)!;
      return { beast, granted, kit: granted && this.d.starterKit ? this.d.starterKit.items.map((i) => ({ itemId: i.itemId, qty: i.qty })) : [] };   // what THIS call granted, for the client to tell the player (PT-05)
    } catch (e) {
      await c.query("ROLLBACK").catch(() => undefined);
      throw e;
    } finally { c.release(); }
  }

  /** The species a new Tamer may buy as the initial Beast (D-23, PROPOSED: pick 1 of 3). */
  starters(): StarterView[] {
    return Object.values(this.d.combat.species).filter((s) => s.starter === true).sort((a, b) => a.id.localeCompare(b.id))
      .map((s) => ({ speciesId: s.id, rarity: s.rarity, element: s.element, maxHp: statsAt(s, 1).hp, apMax: s.max_ap, priceCentavos: this.d.skus.sku("sku_starter_beast")?.fixedCentavos ?? null }));
  }
}
