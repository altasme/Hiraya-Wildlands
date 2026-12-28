import { describe, expect, it } from "vitest";
import { join } from "node:path";
import { loadCombatData } from "../../data/src/index.ts";
import { beastAfterBattle, checkEquip, harvestTier, nextHarvestTier, statsAt, unlockedCards } from "../src/index.ts";

const data = loadCombatData(join(import.meta.dirname, "..", "..", "..", "..", "data"));
const sp = data.species["beast_ph_01"]!;
const p = data.params;

describe("after a battle", () => {
  it("keeps the HP the Beast ended with and adds EXP without a level-up", () => {
    const max = statsAt(sp, 5).hp;
    expect(beastAfterBattle(sp, { level: 5, exp: 0, hp: max }, 7, 10, p)).toEqual({ level: 5, exp: 10, hp: 7 });
  });
  it("levels up through the EXP curve and raises HP by the max-HP gain, never reviving a fainted Beast", () => {
    const need = p.exp_to_next.base + p.exp_to_next.per_level_squared * 25;
    const alive = beastAfterBattle(sp, { level: 5, exp: 0, hp: 10 }, 10, need + 3, p);
    expect(alive.level).toBe(6);
    expect(alive.exp).toBe(3);
    expect(alive.hp).toBe(10 + statsAt(sp, 6).hp - statsAt(sp, 5).hp);
    expect(beastAfterBattle(sp, { level: 5, exp: 0, hp: 0 }, 0, need, p).hp).toBe(0);
  });
  it("stops at the level cap and stores no EXP there (KI-ENG-014 default)", () => {
    const r = beastAfterBattle(sp, { level: p.level_cap - 1, exp: 0, hp: 50 }, 50, 10 ** 6, p);
    expect(r.level).toBe(p.level_cap);
    expect(r.exp).toBe(0);
    expect(beastAfterBattle(sp, { level: p.level_cap, exp: 0, hp: 50 }, 50, 999, p).level).toBe(p.level_cap);
  });
  it("clamps an impossible final HP into 0..max", () => {
    expect(beastAfterBattle(sp, { level: 1, exp: 0, hp: 1 }, 99999, 0, p).hp).toBe(statsAt(sp, 1).hp);
  });
});

describe("cards", () => {
  it("unlocks cards at the species levels", () => {
    expect(unlockedCards(sp, 1)).toEqual(["card_leaf_dart"]);
    expect(unlockedCards(sp, 5)).toHaveLength(2);
    expect(unlockedCards(sp, 10)).toHaveLength(3);   // the signature (D-DES-097)
    expect(unlockedCards(sp, 12)).toHaveLength(4);
  });
  it("accepts only unlocked, distinct cards within the slot limit", () => {
    const [a, b] = unlockedCards(sp, 12);
    expect(checkEquip(sp, 12, [a!, b!], p.card_slots)).toBeNull();
    expect(checkEquip(sp, 12, [], p.card_slots)).toBeNull();
    expect(checkEquip(sp, 1, [b!], p.card_slots)).toBe("card_locked");
    expect(checkEquip(sp, 12, [a!, a!], p.card_slots)).toBe("duplicate_card");
    expect(checkEquip(sp, 12, [a!, b!], 1)).toBe("too_many_cards");
    expect(checkEquip(sp, 12, ["card_not_there"], p.card_slots)).toBe("card_locked");
  });
});

describe("harvest tier", () => {
  const tiers = p.harvest_levels;
  it("is none below 10, tier 10 from 10 to 29 and tier 30 at 30 (GDD §6.3)", () => {
    expect(tiers).toEqual([10, 30]);
    expect([1, 9].map((l) => harvestTier(l, tiers))).toEqual([null, null]);
    expect([10, 11, 29].map((l) => harvestTier(l, tiers))).toEqual([10, 10, 10]);
    expect(harvestTier(30, tiers)).toBe(30);
  });
  it("tells the confirmation screen the next tier and the levels left", () => {
    expect(nextHarvestTier(10, tiers)).toEqual({ tier: 30, levelsRemaining: 20 });
    expect(nextHarvestTier(25, tiers)).toEqual({ tier: 30, levelsRemaining: 5 });
    expect(nextHarvestTier(5, tiers)).toEqual({ tier: 10, levelsRemaining: 5 });
    expect(nextHarvestTier(30, tiers)).toBeNull();
  });
});
