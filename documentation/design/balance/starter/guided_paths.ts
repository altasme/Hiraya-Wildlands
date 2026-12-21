// DES (D-DES-041): verifies the three guided first-fight paths and the effect of a stronger wild PH_Sprigdeer on the other starters.
// Run: [DATA_DIR=dir] node documentation/design/balance/starter/guided_paths.ts [runs]
import { join } from "node:path";
import { loadCombatData } from "../../../../server/packages/data/src/index.ts";
import { simulate } from "../../../../tools/balance_sim/sim.ts";
const runs = Number(process.argv[2] ?? 100);
const data = loadCombatData(process.env.DATA_DIR ?? join(import.meta.dirname, "..", "..", "..", "..", "data"));
const sp = (n: string) => `beast_ph_${n}`;
const win = (a: string, al: number, b: string, bl: number) => simulate(data, { species: [sp(a)], level: al }, { species: [sp(b)], level: bl }, { runs, seed: 21, profileA: "elemental", profileB: "aggressive" });
console.log("### Guided first fight (path = chosen starter -> fixed wild Beast it beats; player L1, wild L2, no capture, KO win)\n| Path | win % | average rounds |\n|---|--:|--:|");
for (const [s, w, n] of [["01", "02", "PH_Sprigdeer -> PH_Mudhorn"], ["02", "03", "PH_Mudhorn -> PH_Hoodfang"], ["03", "01", "PH_Hoodfang -> PH_Sprigdeer"]] as const) {
  const r = win(s, 1, w, 2); console.log(`| ${n} | ${(100 * r.rateA).toFixed(0)} | ${r.avgRounds.toFixed(1)} |`);
}
console.log("\n### After the guided fight: starter at its post-win level vs the early-band wild Beasts (wild L2 and L3; all four forest species)\n| Starter (level) | vs L2 pool | vs L3 pool |\n|---|--:|--:|");
for (const s of ["01", "02", "03"]) for (const pl of [2, 3]) {
  const row = [2, 3].map((wl) => { let t = 0; for (const w of ["01", "02", "03", "08"]) t += win(s, pl, w, wl).rateA; return (100 * t / 4).toFixed(0); });
  console.log(`| ${sp(s)} (L${pl}) | ${row[0]} | ${row[1]} |`);
}
console.log("\n### Starter (solo) vs wild PH_Sprigdeer at equal level\n| Starter | L2 | L3 | L4 | L5 | L6 | L7 |\n|---|--:|--:|--:|--:|--:|--:|");
for (const s of ["02", "03"]) console.log(`| ${sp(s)} | ${[2, 3, 4, 5, 6, 7].map((l) => (100 * win(s, l, "01", l).rateA).toFixed(0)).join(" | ")} |`);
