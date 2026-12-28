import { cpSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { describe, expect, it } from "vitest";
import { createBattle } from "../../core/src/index.ts";
import { defaultLoadout, loadCombatData } from "../src/index.ts";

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
    expect(defaultLoadout(data, "beast_ph_01", 12)).toEqual(["card_leaf_dart", "card_sprout_guard", "card_soft_bloom"]);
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
