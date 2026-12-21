// DES (D-DES-041, KI-DES-044): Tamer battle with LOANER Beasts filling the empty party slots (proposal L).
// Owned: 1 starter at level P. Loaners: the two starter species the player did NOT pick, at P - offset. Best of all 6 formations.
// NPC rosters and AI profiles come from data/npcs. Player AI elemental. Engine = server core (read-only import).
// Run: [DATA_DIR=dir] node documentation/design/balance/npc/gate_loaner.ts [runs]
import { join } from "node:path";
import { readFileSync } from "node:fs";
import { applyCommand, chooseCommand, createBattle, stateRng, type RowName, type UnitSetup } from "../../../../server/packages/core/src/index.ts";
import { defaultLoadout, loadCombatData } from "../../../../server/packages/data/src/index.ts";
const runs = Number(process.argv[2] ?? 8);
const dir = process.env.DATA_DIR ?? join(import.meta.dirname, "..", "..", "..", "..", "data");
const data = loadCombatData(dir);
const npcs = [1, 2, 3, 4].map((n) => JSON.parse(readFileSync(join(dir, "npcs", `npc_ph_0${n}.json`), "utf8")));
const ST = ["beast_ph_01", "beast_ph_02", "beast_ph_03"];
const ROWS: RowName[] = ["front", "mid", "back"];
const perms = (a: number[]): number[][] => a.length < 2 ? [a] : a.flatMap((x, i) => perms([...a.slice(0, i), ...a.slice(i + 1)]).map((p) => [x, ...p]));
type U = { sp: string; lv: number };
const setup = (u: U[], p: string): UnitSetup[] => u.map((x, i) => ({ uid: `${p}${i}`, speciesId: x.sp, level: x.lv, cards: defaultLoadout(data, x.sp, x.lv) }));
const form = (n: number, p: string) => Object.fromEntries(ROWS.slice(0, n).map((r, i) => [r, `${p}${i}`]));
function play(a: U[], b: U[], profB: string, seed: number): number {
  const { state: s0 } = createBattle({ kind: "npc", seed, player: setup(a, "a"), enemy: setup(b, "b"), playerFormation: form(a.length, "a"), enemyFormation: form(b.length, "b") }, data);
  let state = s0; const rng = stateRng(state.rng);
  while (!state.result) {
    if (state.round > 60) return 0.5;
    const side = state.units[state.current!]!.side;
    const r = applyCommand(state, chooseCommand(state, data, side === "player" ? "elemental" : (profB as never), rng), data);
    if (!r.ok) throw new Error(r.code);
    state = r.state;
  }
  return state.result.outcome === "victory" ? 1 : 0;
}
console.log("| NPC | player level P | loaner level | win % (mean over the 3 starter picks; best formation) |\n|---|--:|---|---|");
for (const n of npcs) {
  const enemy: U[] = n.roster.map((r: { beast: string; level: number }) => ({ sp: r.beast, lv: r.level }));
  const L = n.roster[0].level;
  const row: string[] = [];
  for (const P of [L - 1, L, L + 1, L + 2]) for (const off of [0, 1, 2]) {
    let tot = 0;
    for (const own of ST) {
      const team: U[] = [{ sp: own, lv: P }, ...ST.filter((s) => s !== own).map((s) => ({ sp: s, lv: Math.max(1, P - off) }))];
      let best = 0;
      for (const o of perms([0, 1, 2])) { let w = 0; for (let i = 0; i < runs; i++) w += play(o.map((k) => team[k]!), enemy, n.ai_profile, 1000 + i); best = Math.max(best, w / runs); }
      tot += best;
    }
    row.push(`P${P}/loan −${off}: ${(100 * tot / 3).toFixed(0)}`);
  }
  console.log(`| ${n.name} (L${L}) | | | ${row.join(" · ")} |`);
}
