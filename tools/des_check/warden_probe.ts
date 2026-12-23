// DES Warden probe (D-DES-095): win rate of a team against the Warden (data/npcs/npc_ph_04.json) in every formation and every player AI profile,
// on the real combat engine via tools/balance_sim. SIMULATION ONLY, read-only; it changes no data. Compare with ENG's bot trace when it arrives.
// Usage: node tools/des_check/warden_probe.ts 03,08,01 7 [runs=60]     (species ids without prefix, team level, runs per cell)
import { join } from "node:path";
import { readFileSync } from "node:fs";
import { loadCombatData } from "../../server/packages/data/src/index.ts";
import { simulate } from "../balance_sim/sim.ts";
const dataDir = join(import.meta.dirname, "..", "..", "data");
const data = loadCombatData(dataDir);
const warden = JSON.parse(readFileSync(join(dataDir, "npcs/npc_ph_04.json"), "utf8")).roster as { beast: string; level: number }[];
const team = (process.argv[2] ?? "01,02,03").split(",").map((s) => `beast_ph_${s}`); const level = Number(process.argv[3] ?? 7); const runs = Number(process.argv[4] ?? 60);
const perms = (a: string[]): string[][] => a.length < 2 ? [a] : a.flatMap((x, i) => perms([...a.slice(0, i), ...a.slice(i + 1)]).map((p) => [x, ...p]));
console.log(`Warden probe (simulation): team ${team.join("+")} at L${level} vs Warden ${warden.map((r) => r.beast.slice(-2) + ":L" + r.level).join(" ")} (AI elemental), ${runs} runs per cell`);
console.log("formation front/mid/back | player AI aggressive | defensive | elemental");
for (const o of perms(team)) {
  const cell = (p: "aggressive" | "defensive" | "elemental") => (100 * simulate(data, { species: o, level }, { species: warden.map((r) => r.beast), level: warden[0]!.level }, { runs, seed: 3, roundCap: 80, profileA: p, profileB: "elemental" }).rateA).toFixed(0).padStart(3) + " %";
  console.log(`${o.map((b) => b.slice(-2)).join("/")}                 | ${cell("aggressive")} | ${cell("defensive")} | ${cell("elemental")}`);
}
