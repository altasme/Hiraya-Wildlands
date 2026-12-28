// DES AP-combo pricing sim (scratch, not committed to any live data). Real engine + real data, with a scratch patch for several cards per turn.
// Usage: node des_sim.ts   -> prints a table per scenario and regime.
import { join } from "node:path";
import { applyCommand, createBattle, legalActions, SIM } from "./server/packages/core/src/combat/engine.ts";
import { stateRng } from "./server/packages/core/src/combat/rng.ts";
import { chooseCommand } from "./server/packages/core/src/combat/ai.ts";
import { options } from "./server/packages/core/src/combat/ai.ts";
import { loadCombatData, defaultLoadout } from "./server/packages/data/src/index.ts";

const SIGS = new Set(["card_verdant_tempest", "card_seismic_ruin", "card_venomous_eclipse", "card_breaker_crest", "card_stormcoil", "card_bastion_protocol", "card_miasma_bloom", "card_starfall_sigil"]);
const base = loadCombatData(join(import.meta.dirname, "data"));
const clone = () => structuredClone(base);
// OLD curve DE (power x 1.2): 10.8 16.8 24 32.4 42 ; candidate convex curves scale power by newDE/oldDE per cost
const OLD = [0, 10.8, 16.8, 24, 32.4, 42];
const fix = (x: number) => x;
function convex(de: number[], sigMult = 1, sigCost = 0, cap = 0) {
  const d = clone();
  if (cap) for (const sp of Object.values(d.species) as any[]) sp.max_ap = cap;
  for (const c of Object.values(d.cards) as any[]) {
    if (!c.power || c.power <= 0 || !c.cost) continue;
    if (SIGS.has(c.id)) { if (sigCost) c.cost = sigCost; c.power = Math.max(1, Math.round(c.power * sigMult)); continue; }
    c.power = Math.max(1, Math.round(c.power * de[c.cost]! / OLD[c.cost]!));
  }
  return d;
}

type Regime = { name: string; multi: boolean; tax: boolean; ai: "orig" | "plan"; data: any };
const subsets = (arr: string[]) => arr.reduce((acc: string[][], x) => acc.concat(acc.map((y) => [...y, x])), [[]]);
const DEPTH = Number(process.env.DEPTH ?? 3);
// Saving AI: plans this turn and the next DEPTH-1 turns with static card values; each card once per turn; cooldowns and the 6-AP cap respected.
const planAI = (s: any, data: any, rng: any) => {
  const a = s.units[s.current];
  const legal = legalActions(s, data);
  const used: string[] = a.usedList ?? [];
  const opts = options(s, a, data, "aggressive", legal);
  const best = new Map<string, any>();
  for (const o of opts) { const id = (o.command as any).cardId; if (!best.has(id) || o.value > best.get(id).value) best.set(id, o); }
  const val = (id: string) => best.get(id)?.value ?? Math.max(1, data.cards[id].power * 1.2 * 0.8);
  const tax = SIM.tax;
  const cost = (sub: string[], already: number) => sub.reduce((x, id) => x + data.cards[id].cost, 0) + (tax ? Math.max(0, sub.length + already - 1) - Math.max(0, already - 1) : 0);
  const gamma = 0.9;
  const rec = (ap: number, cds: Record<string, number>, depth: number): number => {
    if (depth === 0) return 0;
    const avail = a.cards.filter((id: string) => (cds[id] ?? 0) === 0);
    let bestV = 0;
    for (const sub of subsets(avail)) {
      const c = cost(sub, 0); if (c > ap) continue;
      const nc: Record<string, number> = {};
      for (const id of a.cards) nc[id] = sub.includes(id) ? (data.cards[id].cooldown ?? 0) : Math.max(0, (cds[id] ?? 0) - 1);
      const v = sub.reduce((x, id) => x + val(id), 0) + gamma * rec(Math.min(a.maxAp, ap - c + 2), nc, depth - 1);
      if (v > bestV) bestV = v;
    }
    return bestV;
  };
  const cdNow: Record<string, number> = {}; for (const id of a.cards) cdNow[id] = a.cooldowns[id] ?? 0;
  const cand = [...best.keys()];
  let bestPlan: string[] = []; let bestV = -1e9;
  for (const sub of subsets(cand)) {
    const c = cost(sub, used.length); if (c > a.ap) continue;
    const nc: Record<string, number> = {};
    for (const id of a.cards) nc[id] = sub.includes(id) || used.includes(id) ? (data.cards[id].cooldown ?? 0) : Math.max(0, cdNow[id]! - 1);
    const tot = sub.reduce((x, id) => x + best.get(id).value, 0) + gamma * rec(Math.min(a.maxAp, a.ap - c + 2), nc, DEPTH - 1);
    if (tot > bestV + 1e-9) { bestV = tot; bestPlan = sub; }
  }
  const order = bestPlan.slice().sort((x, y) => (data.cards[y].effects?.some((e: any) => e.status === "status_empower") ? 1 : 0) - (data.cards[x].effects?.some((e: any) => e.status === "status_empower") ? 1 : 0) || best.get(y).value - best.get(x).value);
  if (order.length) return best.get(order[0]).command;
  return used.length ? { type: "end_turn", uid: a.uid, seq: s.seq } : { type: "wait", uid: a.uid, seq: s.seq };
};

function play(data: any, reg: Regime, a: string[], b: string[], level: number, seed: number) {
  SIM.multi = reg.multi; SIM.tax = reg.tax;
  const set = (ids: string[], p: string) => ids.map((sp, i) => ({ uid: `${p}${i}`, speciesId: sp, level, cards: defaultLoadout(data, sp, level) }));
  const fm = (n: number, p: string) => Object.fromEntries(["front", "mid", "back"].slice(0, n).map((r, i) => [r, `${p}${i}`]));
  let { state } = createBattle({ kind: "npc", seed, player: set(a, "a"), enemy: set(b, "b"), playerFormation: fm(a.length, "a"), enemyFormation: fm(b.length, "b") } as any, data);
  const rng = stateRng(state.rng);
  let ohko = 0, hpSum = 0, hpN = 0; let snap: Record<string, number> = {}; let specials = 0, turns = 0, multiTurns = 0, cardsThisTurn = 0, dmgThis = 0, maxTurn = 0; let cur = "";
  const close = () => { if (cur) { turns++; if (cardsThisTurn >= 2) multiTurns++; maxTurn = Math.max(maxTurn, dmgThis); } cardsThisTurn = 0; dmgThis = 0; };
  for (let guard = 0; guard < 100000 && !state.result; guard++) {
    if (state.round > 120) return { rounds: 121, winner: "draw", specials, turns, multiTurns, maxTurn, ohko, maxHp: hpN ? hpSum / hpN : 0, key: a.join("+") + " v " + b.join("+") };
    let cmd: any = reg.ai === "plan" ? planAI(state, data, rng) : chooseCommand(state, data, "aggressive", rng);
    if (cmd.type === "wait" && reg.multi && (state.units[state.current!]!.usedList?.length ?? 0) > 0) cmd = { type: "end_turn", uid: cmd.uid, seq: cmd.seq };
    if (!(state.units[state.current!] as any).usedList?.length) { snap = {}; for (const u of Object.values(state.units) as any[]) { snap[u.uid] = u.hp; if (u.hp === u.maxHp) { hpSum += u.maxHp; hpN++; } } }
    const r: any = applyCommand(state, cmd, data);
    for (const e of r.events) if (e.type === "faint" && snap[e.uid] !== undefined && snap[e.uid] === (state.units[e.uid] as any).maxHp) ohko++;
    if (!r.ok) throw new Error(`rejected ${cmd.type}: ${r.code} ${r.message}`);
    for (const e of r.events) {
      if (e.type === "turn_start") { close(); cur = e.uid; }
      if (e.type === "card_used") { cardsThisTurn++; if (SIGS.has(e.cardId)) specials++; }
      if (e.type === "damage" && e.source === cur) dmgThis += e.amount;
    }
    state = r.state;
  }
  close();
  return { rounds: state.round, winner: state.result!.outcome, specials, turns, multiTurns, maxTurn, ohko, maxHp: hpN ? hpSum / hpN : 0, key: a.join("+") + " v " + b.join("+") };
}

const species = Object.keys(base.species).sort();
function scenario(name: string, level: number, fights: Array<[string[], string[], number]>, regs: Regime[]) {
  console.log(`\n== ${name} (${fights.length} battles per regime) ==`);
  console.log("regime".padEnd(46), "med rds", "40+ %", "spec/fight", "spec/100 turns", "2+card turns %", "turn dmg p95/max", "1-turn KO %", "avg maxHP");
  for (const reg of regs) {
    const res = fights.map(([a, b, seed]) => play(reg.data, reg, a, b, level, seed));
    const rounds = res.map((r) => r.rounds).sort((x, y) => x - y);
    const med = rounds[Math.floor(rounds.length / 2)]!;
    const long = res.filter((r) => r.rounds >= 40).length / res.length * 100;
    const sp = res.reduce((x, r) => x + r.specials, 0) / res.length;
    const spt = res.reduce((x, r) => x + r.specials, 0) / Math.max(1, res.reduce((x, r) => x + r.turns, 0)) * 100;
    const mt = res.reduce((x, r) => x + r.multiTurns, 0) / Math.max(1, res.reduce((x, r) => x + r.turns, 0)) * 100;
    const mx = res.map((r) => r.maxTurn).sort((x, y) => x - y);
    console.log(reg.name.padEnd(46), String(med).padStart(7), long.toFixed(1).padStart(5), sp.toFixed(2).padStart(10), spt.toFixed(0).padStart(14), mt.toFixed(0).padStart(14), `${mx[Math.floor(mx.length * 0.95)]} / ${mx[mx.length - 1]}`.padStart(16), (res.filter((r: any) => r.ohko > 0).length / res.length * 100).toFixed(0).padStart(10), (res.reduce((x: number, r: any) => x + r.maxHp, 0) / res.length).toFixed(0).padStart(9));
    if (process.env.STALL) { const c: Record<string, number> = {}; for (const r of res) if (r.rounds >= 40) { const k = r.key.split(" v ").map((x: string) => x.replace(/beast_ph_/g, "")).sort().join("v"); c[k] = (c[k] ?? 0) + 1; } console.log("   40+ round pairings:", Object.entries(c).sort((x, y) => y[1] - x[1]).slice(0, 8).map(([k, v]) => `${k}:${v}`).join(" ")); }
  }
}

const CURVES: Record<string, number[]> = { A: [0, 8, 18, 30, 46, 65], A2: [0, 8, 17, 27, 40, 55], A3: [0, 9, 17, 26, 38, 52], A4: [0, 9, 18, 29, 42, 58], F: [0, 9.5, 19, 28.5, 38, 47.5], A5: [0, 7, 16, 27, 40, 56], A6: [0, 7, 15, 25, 36, 50], N: [0, 10.8, 16.8, 24, 32.4, 42], G: [0, 9, 17, 25, 34, 44], H: [0, 8, 15, 22, 30, 39], H2: [0, 8, 14, 21, 28, 36], H3: [0, 8, 16, 24, 32, 40] };
const which = (process.argv[2] ?? "A").split(",");
const regs: Regime[] = [
  { name: "R0 today: 1 card/turn, current prices", multi: false, tax: false, ai: "orig", data: base },
  { name: "R2 combos, current prices, saving AI", multi: true, tax: false, ai: "plan", data: base },
  ...(process.env.TAXREG ? [{ name: "R4 B: +1 AP per extra card, current prices", multi: true, tax: true, ai: "plan" as const, data: base }] : []),
  ...which.map((w) => { const [cn, m, sc, cp] = w.split("/"); return { name: `R3 curve ${cn} ${JSON.stringify(CURVES[cn!]!.slice(1))} sig x${m ?? 1} cost ${sc ?? 4} cap ${cp ?? 6}`, multi: true, tax: false, ai: "plan" as const, data: convex(CURVES[cn!]!, Number(m ?? 1), Number(sc ?? 0), Number(cp ?? 0)) }; }),
];
const pairs: Array<[string[], string[], number]> = [];
for (const x of species) for (const y of species) if (x !== y) for (let k = 0; k < 12; k++) pairs.push([[x], [y], 1000 + k]);
scenario("1v1 L12, all 56 pairings x 12 seeds", 12, pairs, regs);
scenario("1v1 L5, all 56 pairings x 12 seeds", 5, pairs, regs);
scenario("1v1 L20, all 56 pairings x 12 seeds", 20, pairs, regs);
let seed = 7; const rnd = () => (seed = (Math.imul(seed, 1103515245) + 12345) >>> 0) / 2 ** 32;
const team = () => { const t: string[] = []; while (t.length < 3) { const s = species[Math.floor(rnd() * species.length)]!; if (!t.includes(s)) t.push(s); } return t; };
const teams: Array<[string[], string[], number]> = Array.from({ length: 80 }, (_, i) => [team(), team(), 5000 + i] as [string[], string[], number]);
scenario("3v3 L12, 80 random team pairs", 12, teams, regs);
