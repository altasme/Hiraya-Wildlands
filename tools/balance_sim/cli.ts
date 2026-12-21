// Usage: node tools/balance_sim/cli.ts <mode> [args] [--level N] [--runs N] [--seed N] [--cap N] [--data DIR]
//   duel A B            1v1 (species ids, e.g. beast_ph_01 beast_ph_02)
//   team A,B,C D,E,F    3v3 (comma lists, first three are fielded, rest are reserve)
//   mirror A,B,C        the same team on both sides (should be near 50 %)
//   roster              1v1 win-rate matrix and averages
import { join } from "node:path";
import { loadCombatData } from "../../server/packages/data/src/index.ts";
import { roster, simulate } from "./sim.ts";

const args = process.argv.slice(2);
const flag = (name: string, def: number): number => {
  const i = args.indexOf(`--${name}`);
  if (i < 0) return def;
  const v = Number(args[i + 1]);
  if (!Number.isInteger(v) || v < 0) throw new Error(`--${name} needs a whole number`);
  args.splice(i, 2);
  return v;
};
const level = flag("level", 10), runs = flag("runs", 500), seed = flag("seed", 1), roundCap = flag("cap", 60);
const di = args.indexOf("--data");
const dataDir = di >= 0 ? args.splice(di, 2)[1]! : join(import.meta.dirname, "..", "..", "data");
const [mode, ...rest] = args;
const data = loadCombatData(dataDir);
const opts = { runs, seed, roundCap };
const list = (s: string | undefined) => (s ?? "").split(",").filter(Boolean).map((x) => (data.species[x] ? x : `beast_ph_${x.padStart(2, "0")}`));
const pct = (x: number) => `${(x * 100).toFixed(1)} %`;
const line = (name: string, r: ReturnType<typeof simulate>) =>
  `${name} L${level}: side A wins ${pct(r.winsA / r.runs)}, B ${pct(r.winsB / r.runs)}, draws (cap ${roundCap}) ${pct(r.draws / r.runs)}, avg rounds ${r.avgRounds.toFixed(1)}  [${runs} runs, seed ${seed}]`;

if (mode === "duel") console.log(line(`duel ${rest[0]} vs ${rest[1]}`, simulate(data, { species: list(rest[0]), level }, { species: list(rest[1]), level }, opts)));
else if (mode === "team") console.log(line(`team ${rest[0]} vs ${rest[1]}`, simulate(data, { species: list(rest[0]), level }, { species: list(rest[1]), level }, opts)));
else if (mode === "mirror") console.log(line(`mirror ${rest[0]}`, simulate(data, { species: list(rest[0]), level }, { species: list(rest[0]), level }, opts)));
else if (mode === "roster") {
  const { ids, rate } = roster(data, level, opts);
  console.log(`1v1 at L${level}: row Beast win rate vs column Beast (draws count half), ${runs} runs, seed ${seed}`);
  console.log(["".padEnd(12), ...ids.map((i) => i.slice(-2).padStart(5))].join(" "));
  for (const x of ids) console.log([x.padEnd(12), ...ids.map((y) => (x === y ? "    -" : (rate[x]![y]! * 100).toFixed(0).padStart(5)))].join(" "));
  console.log("average:", ids.map((x) => `${x.slice(-2)}=${pct(ids.filter((y) => y !== x).reduce((s, y) => s + rate[x]![y]!, 0) / (ids.length - 1))}`).join("  "));
} else {
  console.error("usage: node tools/balance_sim/cli.ts duel|team|mirror|roster ... (see file header)");
  process.exit(2);
}
