// DES check of the NPC Tamer configurations on the REAL engine (tools/balance_sim, read-only import).
// Run: node documentation/design/balance/npc/engine_check.ts [runs]
// Player team = every ordering of 13 team sets (formation is free). Challenger formation = species order (front..back).
import { join } from "node:path";
import { loadCombatData } from "../../../../server/packages/data/src/index.ts";
import { simulate } from "../../../../tools/balance_sim/sim.ts";
import type { AiProfile } from "../../../../server/packages/core/src/index.ts";

const runs = Number(process.argv[2] ?? 6);
const data = loadCombatData(process.env.DATA_DIR ?? join(import.meta.dirname, "..", "..", "..", "..", "data"));
const id = (n: string) => `beast_ph_${n}`;
const perms = (a: string[]): string[][] => a.length < 2 ? [a] : a.flatMap((x, i) => perms([...a.slice(0, i), ...a.slice(i + 1)]).map((p) => [x, ...p]));
const starters = ["01", "02", "03"];
const sets: Record<string, string[]> = { starters };
for (const r of ["04", "06", "08"]) for (let k = 0; k < 3; k++) sets[`starters-${starters[k]}+${r}`] = starters.map((s, i) => (i === k ? r : s));
sets["tank 06/02/08"] = ["06", "02", "08"]; sets["striker 04/03/05"] = ["04", "03", "05"]; sets["support 02/01/08"] = ["02", "01", "08"];

function evalNpc(label: string, ch: string[], chLevel: number, plLevel: number, pp: AiProfile, cp: AiProfile) {
  let tot = 0, n = 0, setsWin = 0, won = 0;
  for (const t of Object.values(sets)) {
    let best = 0;
    for (const o of perms(t)) {
      const r = simulate(data, { species: o.map(id), level: plLevel }, { species: ch.map(id), level: chLevel }, { runs, seed: 7, profileA: pp, profileB: cp }).rateA;
      tot += r; n++; if (r >= 0.5) won++; best = Math.max(best, r);
    }
    if (best >= 0.55) setsWin++;
  }
  return `| ${label} | ${plLevel} | ${pp} | ${cp} | ${(100 * tot / n).toFixed(0)} | ${(100 * setsWin / Object.keys(sets).length).toFixed(0)} | ${(100 * won / n).toFixed(0)} |`;
}
const P: AiProfile[] = ["aggressive", "defensive", "elemental"];
console.log(`Engine runs per formation: ${runs}. Columns: NPC, player level, player AI, NPC AI, mean player win %, sets with a winning formation %, formations won %`);
console.log("| NPC | player L | player AI | NPC AI | A | sets | formations |\n|---|--:|---|---|--:|--:|--:|");
for (const cp of P) for (const pp of P) console.log(evalNpc("Warden 03/06/04 L7", ["03", "06", "04"], 7, 7, pp, cp));
for (const l of [6, 8]) console.log(evalNpc("Warden 03/06/04 L7", ["03", "06", "04"], 7, l, "elemental", "elemental"));
for (const cp of P) {
  console.log(evalNpc("Scout 08/02 L4", ["08", "02"], 4, 4, "elemental", cp));
  console.log(evalNpc("Angler 04/03/05 L6", ["04", "03", "05"], 6, 6, "elemental", cp));
  console.log(evalNpc("Prospector 04/02/06 L8", ["04", "02", "06"], 8, 8, "elemental", cp));
}
