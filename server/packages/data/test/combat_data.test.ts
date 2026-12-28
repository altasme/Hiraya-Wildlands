import { cpSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { describe, expect, it } from "vitest";
import { applyCommand, createBattle, type BattleState, type Command } from "../../core/src/index.ts";
import { battleLoadout, defaultLoadout, loadCombatData } from "../src/index.ts";

const DATA = join(import.meta.dirname, "..", "..", "..", "..", "data");

describe("loadCombatData", () => {
  const data = loadCombatData(DATA);
  it("loads the VS-1 content", () => {
    expect(Object.keys(data.species)).toHaveLength(8);
    expect(data.cards["card_basic_attack"]).toBeUndefined();   // retired by D-DES-097 (Wait)
    expect(Object.keys(data.statuses).sort()).toEqual(["status_burn", "status_guard", "status_empower", "status_poison", "status_slow", "status_stun"].sort());
    expect(data.params.card_slots).toBe(4);
    expect(data.attackTable["elem_flora"]).toBeDefined();
  });
  it("gives each Beast its unlocked cards in order, capped by the card slots", () => {
    expect(defaultLoadout(data, "beast_ph_01", 1)).toEqual(["card_leaf_dart"]);
    expect(defaultLoadout(data, "beast_ph_01", 9)).toEqual(["card_leaf_dart", "card_sprout_guard"]);
    expect(defaultLoadout(data, "beast_ph_01", 10)).toEqual(["card_leaf_dart", "card_sprout_guard", "card_verdant_tempest"]);   // the signature unlocks at level 10 (D-DES-097)
    expect(defaultLoadout(data, "beast_ph_01", 12)).toEqual(["card_leaf_dart", "card_sprout_guard", "card_verdant_tempest", "card_soft_bloom"]);   // the level-12 card stays the 4th slot
    expect(() => defaultLoadout(data, "nope", 1)).toThrow();
  });
  it("builds a battle the engine accepts for every species", () => {
    for (const id of Object.keys(data.species)) {
      const cards = defaultLoadout(data, id, 10);
      const { state } = createBattle({ kind: "npc", seed: 1, player: [{ uid: "a", speciesId: id, level: 10, cards }], enemy: [{ uid: "x", speciesId: id, level: 10, cards }], playerFormation: { front: "a" }, enemyFormation: { front: "x" } }, data);
      expect(state.current).not.toBeNull();
    }
  });
  it("fails loudly on a broken reference", () => {
    const dir = mkdtempSync(join(tmpdir(), "hw-data-"));
    try {
      cpSync(DATA, dir, { recursive: true });
      const f = join(dir, "beasts", "beast_ph_01.json");
      const j = JSON.parse(readFileSync(f, "utf8"));
      j.cards[0].id = "card_does_not_exist";
      writeFileSync(f, JSON.stringify(j));
      expect(() => loadCombatData(dir)).toThrow(/unknown card/);
    } finally { rmSync(dir, { recursive: true, force: true }); }
  });
});

describe("signature moves and the 1 AP physical attacks (D-DES-097, steps 1-3)", () => {
  const data = loadCombatData(DATA);
  const SIG: Record<string, string> = { beast_ph_01: "card_verdant_tempest", beast_ph_02: "card_seismic_ruin", beast_ph_03: "card_venomous_eclipse", beast_ph_04: "card_breaker_crest", beast_ph_05: "card_stormcoil", beast_ph_06: "card_bastion_protocol", beast_ph_07: "card_starfall_sigil", beast_ph_08: "card_miasma_bloom" };
  it("every species has exactly one signature: type special, cost 4, cooldown 2, unlock level 10, listed on its species", () => {
    for (const [sp, id] of Object.entries(SIG)) {
      const c = data.cards[id]!;
      expect([c.type, c.cost, c.cooldown, c.unlock_level, c.species_id]).toEqual(["special", 4, 2, 10, sp]);
      expect(data.species[sp]!.cards!.filter((x) => data.cards[x.id]?.type === "special")).toEqual([{ id, unlock_level: 10 }]);
    }
  });
  it("every species keeps at least one equipped card with cost <= 1 and no cooldown (the loadout check)", () => {
    for (const sp of Object.keys(data.species)) expect(defaultLoadout(data, sp, 1).some((id) => data.cards[id]!.cost <= 1 && !(data.cards[id]!.cooldown ?? 0))).toBe(true);
  });
  it("the five former 2 AP attacks now cost 1 AP at the proposed power", () => {
    const got = ["leaf_dart", "horn_ram", "plate_bash", "star_mote", "venom_spit"].map((k) => [data.cards["card_" + k]!.cost, data.cards["card_" + k]!.power]);
    expect(got).toEqual([[1, 9], [1, 9], [1, 9], [1, 9], [1, 8]]);
  });
  it("a Beast with a stored loadout gets its signature into a free slot once unlocked; a full loadout is left alone", () => {
    expect(battleLoadout(data, "beast_ph_02", 14, ["card_horn_ram", "card_mud_guard"])).toEqual(["card_horn_ram", "card_mud_guard", "card_seismic_ruin"]);
    expect(battleLoadout(data, "beast_ph_02", 9, ["card_horn_ram", "card_mud_guard"])).toEqual(["card_horn_ram", "card_mud_guard"]);
    const full = ["card_horn_ram", "card_mud_guard", "card_ground_stomp", "card_seismic_ruin"];
    expect(battleLoadout(data, "beast_ph_02", 20, full)).toEqual(full);
    expect(battleLoadout(data, "beast_ph_02", 20, ["card_horn_ram", "card_mud_guard", "card_ground_stomp", "card_horn_ram"].slice(0, 3))).toEqual(["card_horn_ram", "card_mud_guard", "card_ground_stomp", "card_seismic_ruin"]);
    expect(battleLoadout(data, "beast_ph_02", 20, [])).toEqual(defaultLoadout(data, "beast_ph_02", 20));
  });
  it("each signature is castable (4 AP, then cooldown 2) and applies its effects in the real engine", () => {
    const expectEvents: Record<string, (ev: Array<{ type: string; uid?: string; status?: string }>) => void> = {
      card_verdant_tempest: (ev) => expect(ev.filter((e) => e.type === "heal").map((e) => e.uid)).toEqual(["a", "b"]),
      card_seismic_ruin: (ev) => expect(ev.filter((e) => e.type === "status_applied").map((e) => [e.uid, e.status])).toEqual([["a", "status_guard"]]),
      card_venomous_eclipse: (ev) => expect(ev.filter((e) => e.type === "status_applied").map((e) => e.status)).toEqual(["status_poison"]),
      card_breaker_crest: (ev) => expect(ev.filter((e) => e.type === "status_applied").map((e) => e.status)).toEqual(["status_slow", "status_slow"]),
      card_stormcoil: (ev) => expect(ev.filter((e) => e.type === "status_applied").map((e) => e.status)).toEqual(["status_stun"]),
      card_bastion_protocol: (ev) => expect(ev.filter((e) => e.type === "status_applied").map((e) => [e.uid, e.status])).toEqual([["a", "status_guard"], ["b", "status_guard"], ["a", "status_empower"]]),
      card_miasma_bloom: (ev) => { expect(ev.filter((e) => e.type === "status_applied").map((e) => e.status)).toEqual(["status_poison", "status_poison"]); expect(ev.filter((e) => e.type === "heal").map((e) => e.uid)).toEqual(["a"]); },
      card_starfall_sigil: (ev) => expect(ev.filter((e) => e.type === "status_applied").map((e) => [e.uid, e.status])).toEqual([["a", "status_empower"], ["b", "status_empower"]]),
    };
    const sig: Record<string, string> = { beast_ph_01: "card_verdant_tempest", beast_ph_02: "card_seismic_ruin", beast_ph_03: "card_venomous_eclipse", beast_ph_04: "card_breaker_crest", beast_ph_05: "card_stormcoil", beast_ph_06: "card_bastion_protocol", beast_ph_07: "card_starfall_sigil", beast_ph_08: "card_miasma_bloom" };
    for (const [sp, id] of Object.entries(sig)) {
      const cards = defaultLoadout(data, sp, 10);
      expect(cards).toContain(id);
      const { state } = createBattle({ kind: "npc", seed: 3, player: [{ uid: "a", speciesId: sp, level: 10, cards, hp: 1 }, { uid: "b", speciesId: "beast_ph_02", level: 10, cards: [], hp: 1 }], enemy: [{ uid: "x", speciesId: "beast_ph_02", level: 10, cards: [] }, { uid: "y", speciesId: "beast_ph_02", level: 10, cards: [] }], playerFormation: { front: "a", mid: "b" }, enemyFormation: { front: "x", mid: "y" } }, data, {});
      let s: BattleState = state;
      for (let i = 0; i < 20 && s.current !== "a"; i++) { const r = applyCommand(s, { type: "wait", uid: s.current!, seq: s.seq } as Command, data, {}); if (!r.ok) throw new Error(r.code); s = r.state; }
      expect(s.current).toBe("a");
      s = { ...s, units: { ...s.units, a: { ...s.units.a!, ap: 6 } } };
      const card = data.cards[id]!;
      const target = card.target === "any" ? "x" : undefined;
      const r = applyCommand(s, { type: "card", uid: "a", cardId: id, seq: s.seq, ...(target ? { target } : {}) } as Command, data, {});
      if (!r.ok) throw new Error(`${id}: ${r.code} ${r.message}`);
      expect(r.state.units.a!.ap).toBe(2);                       // 4 AP spent
      expect(r.state.units.a!.cooldowns[id]).toBe(2);
      expectEvents[id]!(r.events as never);
    }
  });
});
