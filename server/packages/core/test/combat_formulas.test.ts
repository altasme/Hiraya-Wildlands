// Test vectors from documentation/design/combat_rules.md §25 (DES-004), plus RNG properties.
import { describe, expect, it } from "vitest";
import {
  awardExp, captureChance, damage, dotDamage, effectiveSpeed, elementMod, expPerEnemy, expToNext, healAmount, seedStreams, stateRng, statAt,
  type DamageInput, type SpeciesDef,
} from "../src/index.ts";
import { DATA_FIXTURE } from "./combat_helpers.ts";

const P = DATA_FIXTURE.params;
const base: DamageInput = { power: 0, atk: 0, def: 0, elementMod: 100, variance: 100, dealt: [], taken: [], defending: null };

describe("T-DMG damage (CR-10)", () => {
  it("D1: Flora power 12, ATK 13 vs Aqua DEF 10, variance 97 -> 17", () => {
    expect(damage({ ...base, power: 12, atk: 13, def: 10, elementMod: 125, variance: 97 })).toBe(17);
  });
  it("D2: same card vs Pyro DEF 10, variance 110 -> 13", () => {
    expect(damage({ ...base, power: 12, atk: 13, def: 10, elementMod: 80, variance: 110 })).toBe(13);
  });
  it("D3: Basic Attack power 6, variance 90 -> 6", () => {
    expect(damage({ ...base, power: 6, atk: 13, def: 10, elementMod: 100, variance: 90 })).toBe(6);
  });
  it("D4: never below 1 (power 4, ATK 5, DEF 30)", () => {
    expect(damage({ ...base, power: 4, atk: 5, def: 30 })).toBe(1);
  });
  it("D5: Empower, then Guard, then Defend -> 20 / 14 / 7", () => {
    const d1 = { ...base, power: 12, atk: 13, def: 10, elementMod: 125, variance: 97 };
    expect(damage({ ...d1, dealt: [120] })).toBe(20);
    expect(damage({ ...d1, dealt: [120], taken: [70] })).toBe(14);
    expect(damage({ ...d1, dealt: [120], taken: [70], defending: 50 })).toBe(7);
  });
  it("D6: Umbra power 10, ATK 14 vs Lux DEF 14 -> 12", () => {
    expect(damage({ ...base, power: 10, atk: 14, def: 14, elementMod: 125 })).toBe(12);
  });
  it("D7: Defend cannot reduce a hit below 1 (power 4, ATK 10, DEF 30, variance 90)", () => {
    expect(damage({ ...base, power: 4, atk: 10, def: 30, variance: 90, defending: 50 })).toBe(1);
  });
  it("treats DEF 0 as 1", () => {
    expect(damage({ ...base, power: 10, atk: 10, def: 0 })).toBe(100);
  });
});

describe("T-ELM-1 element modifiers (CR-09, data/elements/attack_table.json)", () => {
  const t = DATA_FIXTURE.attackTable;
  it.each([
    ["elem_flora", "elem_aqua", 125], ["elem_flora", "elem_pyro", 80], ["elem_aqua", "elem_terra", 125], ["elem_terra", "elem_aqua", 80],
    ["elem_pyro", "elem_aqua", 80], ["elem_volt", "elem_terra", 80], ["elem_volt", "elem_pyro", 100],
    ["elem_umbra", "elem_lux", 125], ["elem_lux", "elem_umbra", 125], ["none", "elem_pyro", 100],
  ])("%s -> %s = %i", (a, d, want) => { expect(elementMod(t, a, d)).toBe(want); });
  it("only 125, 80 and 100 occur in the whole table (CA values)", () => {
    for (const row of Object.values(t)) for (const v of Object.values(row)) expect([125, 80, 100]).toContain(v);
  });
});

describe("T-STS statuses and speed (CR-03, CR-11)", () => {
  it("T-STS-1: Burn 6% and Poison 8% of max HP 52, Burn on max HP 10", () => {
    expect(dotDamage(52, 6)).toBe(3);
    expect(dotDamage(52, 8)).toBe(4);
    expect(dotDamage(10, 6)).toBe(1);
  });
  it("T-ORD-2: Slowed Y with SPD 15 has effective SPD 10", () => {
    expect(effectiveSpeed(15, [70])).toBe(10);
    expect(effectiveSpeed(15, [])).toBe(15);
  });
});

describe("T-CAP capture chance (CR-16)", () => {
  it.each([[35, 13, 52, 61], [35, 52, 52, 35], [60, 1, 50, 95], [3, 40, 40, 5]])("base %i, %i/%i -> %i%%", (b, hp, max, want) => {
    expect(captureChance(b, hp, max, P)).toBe(want);
  });
});

describe("T-EXP and T-LVL (CR-18)", () => {
  it("T-EXP-1..3", () => {
    expect(Math.floor(expPerEnemy(6, 50, 5) / 2)).toBe(30);
    expect(Math.floor(expPerEnemy(7, 45, 5) / 2)).toBe(31);
    expect(Math.floor((expPerEnemy(6, 50, 5) + expPerEnemy(7, 45, 5)) / 3)).toBe(41);
  });
  it("exp_to_next(L) = 20 + 6 L^2", () => {
    expect(expToNext(1, P)).toBe(26);
    expect(expToNext(2, P)).toBe(44);
  });
  const sp: SpeciesDef = { id: "s", element: "elem_flora", rarity: "common", base: { hp: 40, atk: 10, def: 8, spd: 9 }, growth_tenths: { hp: 30, atk: 8, def: 7, spd: 6 }, max_ap: 6, exp_yield: 50, capture: { base_percent: 35 } };
  it("T-LVL-1: L1 with 20 EXP gaining 41 -> L2 with 35 EXP", () => {
    const r = awardExp(sp, { level: 1, exp: 20, hp: 40, maxHp: 40 }, 41, P);
    expect(r).toMatchObject({ level: 2, exp: 35 });
  });
  it("N12: level-up raises current HP by the max-HP gain; a fainted Beast stays at 0; several levels in one award", () => {
    const up = awardExp(sp, { level: 1, exp: 0, hp: 30, maxHp: 40 }, 26, P);
    expect(up.maxHp).toBe(statAt(40, 30, 2));
    expect(up.hp).toBe(30 + (up.maxHp - 40));
    expect(awardExp(sp, { level: 1, exp: 0, hp: 0, maxHp: 40 }, 26, P).hp).toBe(0);
    expect(awardExp(sp, { level: 1, exp: 0, hp: 40, maxHp: 40 }, 26 + 44 + 78, P).level).toBe(4);
  });
  it("stops at the level cap", () => {
    const r = awardExp(sp, { level: 29, exp: 0, hp: 100, maxHp: 100 }, 1_000_000, P);
    expect(r.level).toBe(P.level_cap);
    expect(r.exp).toBe(0);
  });
});

describe("T-HEAL-1 healing (CR-23)", () => {
  it("25% heal on 40/52 reaches 52 (capped)", () => { expect(healAmount(52, 40, 25)).toBe(12); });
  it("heals the full percentage when there is room", () => { expect(healAmount(52, 10, 25)).toBe(13); });
});

describe("stats (GDD §4.3)", () => {
  it("HP 40 + floor(30 x 4 / 10) = 52 at level 5", () => { expect(statAt(40, 30, 5)).toBe(52); });
  it("level 1 is the base value", () => { expect(statAt(44, 14, 1)).toBe(44); });
});

describe("seeded RNG streams", () => {
  it("is reproducible from the seed and independent per stream", () => {
    const a = stateRng(seedStreams(42));
    const b = stateRng(seedStreams(42));
    const seqA = Array.from({ length: 20 }, () => a.roll("combat", 1000));
    const seqB = Array.from({ length: 20 }, () => b.roll("combat", 1000));
    expect(seqA).toEqual(seqB);
    const c = stateRng(seedStreams(43));
    expect(Array.from({ length: 20 }, () => c.roll("combat", 1000))).not.toEqual(seqA);
    // drawing from another stream does not move the combat stream
    const d = stateRng(seedStreams(42));
    d.roll("capture", 100); d.roll("ai", 100);
    expect(Array.from({ length: 20 }, () => d.roll("combat", 1000))).toEqual(seqA);
  });
  it("stays in range and is roughly uniform", () => {
    const r = stateRng(seedStreams(7));
    const counts = new Array<number>(21).fill(0);
    for (let i = 0; i < 21000; i++) { const v = r.roll("combat", 21); expect(v).toBeGreaterThanOrEqual(0); expect(v).toBeLessThan(21); counts[v]!++; }
    for (const c of counts) { expect(c).toBeGreaterThan(800); expect(c).toBeLessThan(1200); }
  });
  it("keeps its position inside the state object, so a stored battle resumes exactly", () => {
    const st = seedStreams(9);
    const r = stateRng(st);
    r.roll("combat", 100);
    const saved = structuredClone(st);
    const next = r.roll("combat", 100);
    expect(stateRng(saved).roll("combat", 100)).toBe(next);
  });
  it("rejects bad ranges and unknown streams", () => {
    const r = stateRng(seedStreams(1));
    expect(() => r.roll("combat", 0)).toThrow();
    expect(() => r.roll("nope", 5)).toThrow();
  });
});
