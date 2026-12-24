// Every REAL card in /data (24 species cards + the basic attack) is played in the real engine and its declared effect is checked in the events:
// damage for power > 0, the heal amount, the status it applies and to whom, the AP cost, and the cooldown refusal. Hand-made fixtures elsewhere do not cover the shipped numbers.
import { join } from "node:path";
import { describe, expect, it } from "vitest";
import { applyCommand, createBattle, type BattleEvent, type BattleState, type Command } from "../../core/src/index.ts";
import { loadCombatData } from "../src/index.ts";

const DATA = join(import.meta.dirname, "..", "..", "..", "..", "data");
const data = loadCombatData(DATA);
const owners: Record<string, string> = {}; for (const [id, sp] of Object.entries(data.species)) for (const c of sp.cards ?? []) owners[c.id] = id;
const cardIds = Object.keys(data.cards).filter((c) => c !== "card_basic_attack").sort();

function step(s: BattleState, cmd: Omit<Command, "seq">): { state: BattleState; events: BattleEvent[] } {
  const r = applyCommand(s, { ...cmd, seq: s.seq } as Command, data); if (!r.ok) throw new Error(`rejected ${JSON.stringify(cmd)}: ${r.code}`); return { state: r.state, events: r.events };
}
/** Plays defend for everybody else (and for A when it cannot afford the card) until it is A's turn with enough AP. */
function toTurn(s: BattleState, uid: string, cost: number): BattleState {
  for (let i = 0; i < 40; i++) { const cur = s.current; if (cur === uid && s.units[uid]!.ap >= cost) return s; if (!cur) throw new Error("battle ended while waiting"); s = step(s, { type: "defend", uid: cur } as never).state; }
  throw new Error("never reached the turn");
}
function setup(cardId: string, hurtAlly: boolean) {
  const owner = cardId === "card_basic_attack" ? "beast_ph_01" : owners[cardId]!; const ally = owner === "beast_ph_03" ? "beast_ph_01" : "beast_ph_03";
  const cards = cardId === "card_basic_attack" ? [] : [cardId];
  const b = createBattle({ kind: "npc", seed: 7, player: [{ uid: "a", speciesId: owner, level: 40, cards }, { uid: "b", speciesId: ally, level: 40, cards: [], ...(hurtAlly ? { hp: 30 } : {}) }],
    enemy: [{ uid: "x1", speciesId: "beast_ph_02", level: 40, cards: [] }, { uid: "x2", speciesId: "beast_ph_06", level: 40, cards: [] }],
    playerFormation: { front: "a", mid: "b" }, enemyFormation: { front: "x1", mid: "x2" } }, data);
  return b.state;
}

describe("the basic attack", () => {
  it("costs its AP and damages the target", () => {
    let s = setup("card_basic_attack", false); const cost = data.cards["card_basic_attack"]!.cost; s = toTurn(s, "a", cost);
    const ap0 = s.units["a"]!.ap; const r = step(s, { type: "basic_attack", uid: "a", target: "x1" } as never);
    expect(r.events.some((e) => e.type === "damage" && e.uid === "x1" && e.amount > 0)).toBe(true); expect(r.state.units["a"]!.ap).toBe(ap0 - cost);
  });
});

describe("every shipped card works as its data says", () => {
  it("has 24 species cards, each owned by exactly one Beast, plus the basic attack", () => { expect(cardIds).toHaveLength(24); for (const c of cardIds) expect(owners[c], c).toBeDefined(); });
  for (const id of cardIds) {
    it(id, () => {
      const card = data.cards[id]!; const heals = (card.effects ?? []).filter((e) => e.type === "heal"); const statuses = (card.effects ?? []).filter((e) => e.type === "status") as Array<{ status: string; apply_to?: string }>;
      let s = setup(id, heals.length > 0); s = toTurn(s, "a", card.cost); const ap0 = s.units["a"]!.ap; const hpAlly0 = s.units["b"]!.hp;
      const target = card.target === "ally" ? "b" : card.target === "any" || card.target === "priority" || card.target === "row_back" ? (card.target === "any" ? "x1" : undefined) : undefined;
      const r = step(s, { type: "card", uid: "a", cardId: id, ...(target ? { target } : {}) } as never); const ev = r.events;
      const used = ev.find((e) => e.type === "card_used"); expect(used && used.type === "card_used" && used.cost, "card_used cost").toBe(card.cost); expect(r.state.units["a"]!.ap, "AP spent").toBe(ap0 - card.cost);
      if (card.power > 0) expect(ev.some((e) => e.type === "damage" && e.uid.startsWith("x") && e.amount > 0), "damage dealt to an enemy").toBe(true);
      else expect(ev.some((e) => e.type === "damage" && e.uid.startsWith("x")), "a power-0 card deals no damage").toBe(false);
      if (heals.length) { const h = ev.filter((e) => e.type === "heal"); expect(h.length, "heal events").toBeGreaterThan(0); expect(h.some((e) => e.type === "heal" && e.amount > 0), "heals something").toBe(true); if (card.target === "ally") expect(r.state.units["b"]!.hp).toBeGreaterThan(hpAlly0); }
      for (const st of statuses) {
        const applied = ev.filter((e) => e.type === "status_applied" && e.status === st.status);
        expect(applied.length, `${st.status} applied`).toBeGreaterThan(0);
        if (st.apply_to === "self") expect(applied.some((e) => e.type === "status_applied" && e.uid === "a"), "status on the user").toBe(true);
        else if (card.target === "ally" || card.target === "all_allies") expect(applied.some((e) => e.type === "status_applied" && (e.uid === "a" || e.uid === "b")), "status on an ally").toBe(true);
        else expect(applied.some((e) => e.type === "status_applied" && e.uid.startsWith("x")), "status on an enemy").toBe(true);
      }
      if ((card.cooldown ?? 0) > 0) { const again = applyCommand(r.state, { type: "card", seq: r.state.seq, uid: "a", cardId: id, ...(target ? { target } : {}) } as Command, data); expect(again.ok, "cooldown refuses an immediate repeat").toBe(false); }
    });
  }
});
