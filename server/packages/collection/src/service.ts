// Collection service (ENG-015): the Tamer's Beasts. Creates `captured` Beasts when a wild battle ends in a capture (GDD §5.5),
// and lists the collection and the starter choices for the client. Taming and the starter purchase are in packages/payments.
import type pg from "pg";
import type { BattleEnded } from "../../battle/src/index.ts";
import { statsAt, type CombatData } from "../../core/src/index.ts";
import type { SkuCatalog } from "../../data/src/index.ts";

export interface BeastView {
  id: string; speciesId: string; state: "captured" | "tamed" | "harvested"; level: number; exp: number; hp: number; maxHp: number;
  nickname: string | null; obtainedVia: string; equippedCards: string[];
  /** only for captured Beasts: what taming costs, from data/economy/taming.json (centavos) */
  tamingPriceCentavos: number | null;
}
export interface StarterView { speciesId: string; rarity: string; element: string; maxHp: number; apMax: number }

interface Row { id: string; species_id: string; state: BeastView["state"]; level: number; exp: number; hp: number; nickname: string | null; obtained_via: string; equipped_cards: string[] }

export class CollectionService {
  private readonly d: { pool: pg.Pool; combat: CombatData; skus: SkuCatalog };
  constructor(d: { pool: pg.Pool; combat: CombatData; skus: SkuCatalog }) { this.d = d; }

  /** Runs inside the transaction that ends a battle (BattleService.onEnd): a capture creates the `captured` Beast, healed to full (director, D-ENG-030). */
  async onBattleEnd(c: pg.PoolClient, e: BattleEnded): Promise<void> {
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

  /** The whole collection, oldest first. */
  async list(accountId: string): Promise<BeastView[]> {
    const r = await this.d.pool.query<Row>("SELECT id, species_id, state, level, exp, hp, nickname, obtained_via, equipped_cards FROM beasts WHERE account_id = $1 ORDER BY created_at, id", [accountId]);
    return r.rows.map((b) => {
      const sp = this.d.combat.species[b.species_id];
      return {
        id: b.id, speciesId: b.species_id, state: b.state, level: b.level, exp: b.exp, hp: b.hp,
        maxHp: sp ? statsAt(sp, b.level).hp : b.hp, nickname: b.nickname, obtainedVia: b.obtained_via, equippedCards: b.equipped_cards,
        tamingPriceCentavos: b.state === "captured" && sp ? this.d.skus.tamingPrice(sp.rarity) : null,
      };
    });
  }

  /** The species a new Tamer may buy as the initial Beast (D-23, PROPOSED: pick 1 of 3). */
  starters(): StarterView[] {
    return Object.values(this.d.combat.species).filter((s) => s.starter === true).sort((a, b) => a.id.localeCompare(b.id))
      .map((s) => ({ speciesId: s.id, rarity: s.rarity, element: s.element, maxHp: statsAt(s, 1).hp, apMax: s.max_ap }));
  }
}
