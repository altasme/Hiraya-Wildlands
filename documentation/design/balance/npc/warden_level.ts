// DES: Warden level vs player level on the REAL engine (read-only import of tools/balance_sim).
// Run: node documentation/design/balance/npc/warden_level.ts [runs]
// 13 player team sets x 6 formations (free formation), party cap 3, Warden 03/06/04 `elemental`, player AI elemental.
import { join } from "node:path";
import { loadCombatData } from "../../../../server/packages/data/src/index.ts";
import { simulate } from "../../../../tools/balance_sim/sim.ts";

const runs = Number(process.argv[2] ?? 10);
const data = loadCombatData(process.env.DATA_DIR ?? join(import.meta.dirname, "..", "..", "..", "..", "data"));
const id = (n: string) => `beast_ph_${n}`;
const perms = (a: string[]): string[][] => a.length < 2 ? [a] : a.flatMap((x, i) => perms([...a.slice(0, i), ...a.slice(i + 1)]).map((p) => [x, ...p]));
const starters = ["01", "02", "03"];
const sets: string[][] = [starters];
for (const r of ["04", "06", "08"]) for (let k = 0; k < 3; k++) sets.push(starters.map((s, i) => (i === k ? r : s)));
sets.push(["06", "02", "08"], ["04", "03", "05"], ["02", "01", "08"]);
console.log("| Warden L | player L | mean player win % | sets with a winning formation % | formations won % |\n|--:|--:|--:|--:|--:|");
for (const wl of [6, 7, 8]) for (let pl = 4; pl <= 10; pl++) {
  let tot = 0, n = 0, won = 0, setsWin = 0;
  for (const t of sets) {
    let best = 0;
    for (const o of perms(t)) {
      const r = simulate(data, { species: o.map(id), level: pl }, { species: ["03", "06", "04"].map(id), level: wl }, { runs, seed: 11, profileA: "elemental", profileB: "elemental" }).rateA;
      tot += r; n++; if (r >= 0.5) won++; best = Math.max(best, r);
    }
    if (best >= 0.55) setsWin++;
  }
  console.log(`| ${wl} | ${pl} | ${(100 * tot / n).toFixed(0)} | ${(100 * setsWin / sets.length).toFixed(0)} | ${(100 * won / n).toFixed(0)} |`);
}
