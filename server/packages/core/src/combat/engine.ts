// Combat engine (ENG-008). Pure and deterministic: createBattle, legalActions, applyCommand. No IO, clock or Math.random.
// Rules: documentation/design/combat_rules.md (DES CR-01..CR-23), all PROPOSED (D-09). A battle replays exactly from
// seed + commands because the RNG stream positions live in the state (TECHNICAL_ARCHITECTURE §5).
import { elementMod, captureChance, damage, dotDamage, effectiveSpeed, expPerEnemy, expShares, healAmount, statsAt } from "./formulas.ts";
import { seedStreams, stateRng } from "./rng.ts";
import { comboData } from "./combo_p1.ts";
import {
  ROWS, type ApplyResult, type BattleConfig, type BattleEvent, type BattleState, type CardDef, type Command, type CombatData,
  type LegalAction, type Rng, type RowName, type Side, type Unit, type UnitSetup,
} from "./types.ts";

/** D-DES-016 (director-approved): the player brings at most 3 Beasts into NPC Tamer battles. */
export const NPC_PLAYER_PARTY_CAP = 3;

export interface EngineOptions { /** Replace the state-backed RNG (tests script draws with this). */ rng?: Rng }
type Fail = { ok: false; code: string; message: string };
const fail = (code: string, message: string): Fail => ({ ok: false, code, message });
const other = (s: Side): Side => (s === "player" ? "enemy" : "player");
/** VS-1 (D-DES-035): formations are fixed once combat begins; Reposition is refused with `formation_locked`. */
export const FORMATION_LOCKED_IN_COMBAT: boolean = true;
const ADJACENT: Record<RowName, RowName[]> = { front: ["mid"], mid: ["front", "back"], back: ["mid"] };

// ---- creation -----------------------------------------------------------------------------------------------------

function makeUnit(setup: UnitSetup, side: Side, data: CombatData): Unit {
  const sp = data.species[setup.speciesId];
  if (!sp) throw new Error(`unknown species ${setup.speciesId}`);
  const st = statsAt(sp, setup.level);
  if (setup.cards.length > data.params.card_slots) throw new Error(`${setup.uid}: more than ${data.params.card_slots} cards`);
  for (const id of setup.cards) {
    if (!data.cards[id]) throw new Error(`${setup.uid}: unknown card ${id}`);
    if (sp.cards) {
      const entry = sp.cards.find((c) => c.id === id);
      if (!entry || entry.unlock_level > setup.level) throw new Error(`${setup.uid}: card ${id} is not unlocked at level ${setup.level}`);
    }
  }
  const hp = Math.max(0, Math.min(st.hp, setup.hp ?? st.hp));
  return {
    uid: setup.uid, side, speciesId: sp.id, element: sp.element, level: setup.level,
    maxHp: st.hp, hp, atk: st.atk, def: st.def, spd: st.spd, maxAp: sp.max_ap,
    ap: Math.min(data.params.starting_ap, sp.max_ap), cards: [...setup.cards], cooldowns: {}, usedThisTurn: null,
    statuses: {}, defending: false, everActive: false, roundsOnField: 0, actions: 0, fainted: hp <= 0, expYield: sp.exp_yield, captureBase: sp.capture.base_percent,
    ref: setup.ref ?? null,
  };
}

export function createBattle(config: BattleConfig, data0: CombatData, opts: EngineOptions = {}): { state: BattleState; events: BattleEvent[] } {
  const data = config.rules === "combo_p1" ? comboData(data0) : data0;   // opt-in test rules: DES P1 values, AP cap 4 (units keep the cap in their state)
  if (config.kind === "npc" && config.player.length > NPC_PLAYER_PARTY_CAP) throw new Error(`NPC battles allow at most ${NPC_PLAYER_PARTY_CAP} player Beasts (D-DES-016)`);
  const units: Record<string, Unit> = {};
  const party: Record<Side, string[]> = { player: [], enemy: [] };
  for (const [side, list] of [["player", config.player], ["enemy", config.enemy]] as const) {
    if (list.length < 1 || list.length > data.params.party_size) throw new Error(`${side}: party must have 1..${data.params.party_size} Beasts`);
    for (const s of list) {
      if (units[s.uid]) throw new Error(`duplicate uid ${s.uid}`);
      units[s.uid] = makeUnit(s, side, data);
      party[side].push(s.uid);
    }
  }
  const state: BattleState = {
    version: 1, kind: config.kind, seq: 0, round: 0, units,
    rows: { player: { front: null, mid: null, back: null }, enemy: { front: null, mid: null, back: null } },
    party, vacated: { player: [], enemy: [] }, order: [], orderIndex: 0, current: null, capsules: config.capsules ?? 0, collectionFull: config.collectionFull ?? false,
    rng: seedStreams(config.seed), result: null,
    ...(config.rules ? { rules: config.rules } : {}),
  };
  for (const [side, formation] of [["player", config.playerFormation], ["enemy", config.enemyFormation]] as const) {
    for (const row of ROWS) {
      const uid = formation[row];
      if (uid === undefined) continue;
      const u = units[uid];
      if (!u || u.side !== side) throw new Error(`formation ${side}/${row}: ${uid} is not a ${side} Beast`);
      if (!u.fainted && !isPlaced(state, uid)) place(state, side, row, uid);
      else state.vacated[side].push(row);   // CR-01.3: an assigned Beast that cannot fight leaves its row to be filled from reserve
    }
  }
  const events: BattleEvent[] = [];
  for (const side of ["player", "enemy"] as const) fillRows(state, side, null);
  if (!occupied(state, "player").length) throw new Error("player has no battle-ready Beast (CR-01.3)");
  if (!occupied(state, "enemy").length) throw new Error("enemy has no battle-ready Beast");
  advance(state, data, opts.rng ?? stateRng(state.rng), events);
  return { state, events };
}

// ---- queries ------------------------------------------------------------------------------------------------------

const isPlaced = (s: BattleState, uid: string): boolean => ROWS.some((r) => s.rows.player[r] === uid || s.rows.enemy[r] === uid);
const rowOf = (s: BattleState, u: Unit): RowName | null => ROWS.find((r) => s.rows[u.side][r] === u.uid) ?? null;
function occupied(s: BattleState, side: Side): string[] {
  return ROWS.flatMap((r) => { const uid = s.rows[side][r]; return uid && !s.units[uid]!.fainted ? [uid] : []; });
}
export function reserveOf(s: BattleState, side: Side): string[] {
  return s.party[side].filter((uid) => !isPlaced(s, uid));
}
const battleReady = (u: Unit): boolean => !u.fainted && u.hp > 0;

function place(s: BattleState, side: Side, row: RowName, uid: string): void {
  s.rows[side][row] = uid;
  s.units[uid]!.everActive = true;
}
/**
 * CR-01.3 / CR-15.2: rows vacated by fainting are filled Front -> Mid -> Back from the first battle-ready reserve in party
 * order. A row the formation left empty on purpose stays empty (CR-01 example), as does a row nobody can fill.
 */
function fillRows(s: BattleState, side: Side, events: BattleEvent[] | null): void {
  for (const row of ROWS) {
    if (!s.vacated[side].includes(row)) continue;
    if (s.rows[side][row] !== null) { s.vacated[side] = s.vacated[side].filter((r) => r !== row); continue; }
    const next = reserveOf(s, side).find((uid) => battleReady(s.units[uid]!));
    if (!next) break;
    place(s, side, row, next);
    s.vacated[side] = s.vacated[side].filter((r) => r !== row);
    events?.push({ type: "replacement", uid: next, side, row });
  }
}

/** The data a battle plays by: the normal data, or the P1 overlay when the battle was created with the opt-in combo rules. */
export const dataFor = (s: BattleState, data: CombatData): CombatData => (s.rules === "combo_p1" ? comboData(data) : data);

export function legalActions(s: BattleState, data0: CombatData): LegalAction[] {
  if (s.result || !s.current) return [];
  const data = dataFor(s, data0), combo = s.rules === "combo_p1";
  const u = s.units[s.current]!;
  const out: LegalAction[] = [];
  for (const id of u.cards) {
    const c = data.cards[id]!;
    if ((u.cooldowns[id] ?? 0) > 0) continue;
    if (combo && u.usedList?.includes(id)) continue;   // each card once per turn
    if (u.ap < c.cost) continue;
    const t = targetChoices(s, u, c);
    if (t === null) continue;
    out.push({ type: "card", cardId: id, targets: t });
  }
  if (combo && (u.usedList?.length ?? 0) > 0) { out.push({ type: "end_turn" }); return out; }   // after a card: more cards or End Turn; Capsule, Switch, Flee, Wait only as the first action
  out.push({ type: "wait" });   // D-DES-097: always legal on the Beast's own turn
  const reserve = reserveOf(s, u.side).filter((uid) => battleReady(s.units[uid]!));
  if (u.ap >= data.params.switch_ap_cost && reserve.length) out.push({ type: "switch", reserve });
  // Reposition (CR-14) is not offered: formations are locked once combat begins (D-DES-035, FORMATION_LOCKED_IN_COMBAT).
  if (s.kind === "wild" && u.side === "player") {
    if (s.capsules > 0 && !s.collectionFull && occupied(s, "enemy").length) out.push({ type: "capsule", targets: occupied(s, "enemy") });
    out.push({ type: "flee" });
  }
  return out;
}

/** "auto" = the target follows from the card (no choice); a list = the player must pick one; null = no legal target. */
function targetChoices(s: BattleState, u: Unit, c: CardDef): string[] | "auto" | null {
  switch (c.target) {
    case "any": { const t = occupied(s, other(u.side)); return t.length ? t : null; }
    case "ally": { const t = occupied(s, u.side); return t.length ? t : null; }
    default: return resolveTargets(s, u, c, undefined) === null ? null : "auto";
  }
}

function resolveTargets(s: BattleState, u: Unit, c: CardDef, chosen: string | undefined): string[] | null | "bad" {
  const foes = occupied(s, other(u.side));
  const friends = occupied(s, u.side);
  switch (c.target) {
    case "priority": return foes.length ? [foes[0]!] : null;
    case "row_back": return foes.length ? [foes[foes.length - 1]!] : null;
    case "all_enemies": return foes.length ? foes : null;
    case "self": return [u.uid];
    case "all_allies": return friends.length ? friends : null;
    case "any": if (chosen === undefined) return "bad"; return foes.includes(chosen) ? [chosen] : "bad";
    case "ally": if (chosen === undefined) return "bad"; return friends.includes(chosen) ? [chosen] : "bad";
  }
}

// ---- command handling ---------------------------------------------------------------------------------------------

export function applyCommand(prev: BattleState, cmd: Command, data0: CombatData, opts: EngineOptions = {}): ApplyResult {
  const data = dataFor(prev, data0), combo = prev.rules === "combo_p1";
  if (prev.result) return fail("battle_over", "the battle has ended");
  if (cmd.seq !== prev.seq) return fail("stale_command", `expected seq ${prev.seq}, got ${cmd.seq}`);
  if (!prev.current || cmd.uid !== prev.current) return fail("not_your_turn", "it is not that Beast's turn");
  const state = structuredClone(prev);
  const rng = opts.rng ?? stateRng(state.rng);
  const events: BattleEvent[] = [];
  const actor = state.units[cmd.uid]!;
  const err = perform(state, actor, cmd, data, rng, events);
  if (err) return err;
  state.seq += 1;
  if (combo && cmd.type === "card" && !state.result && !actor.fainted && legalActions(state, data0).some((x) => x.type === "card")) {
    checkEnd(state, data, events);   // more cards are possible: the Beast keeps the turn
    if (!state.result) return { ok: true, state, events };
  }
  finishTurn(state, actor, data, events);
  advance(state, data, rng, events);
  return { ok: true, state, events };
}

function perform(s: BattleState, a: Unit, cmd: Command, data: CombatData, rng: Rng, ev: BattleEvent[]): Fail | null {
  if (cmd.type === "end_turn") {
    if (s.rules !== "combo_p1") return fail("unknown_command", "End Turn exists only in the combo test rules");
    if (!(a.usedList?.length)) return fail("no_card_played", "End Turn is only available after a card");
    ev.push({ type: "end_turn", uid: a.uid, ap: a.ap });
    return null;
  }
  if (s.rules === "combo_p1" && (a.usedList?.length ?? 0) > 0 && cmd.type !== "card") return fail("first_action_only", "after a card only more cards or End Turn are allowed");
  switch (cmd.type) {
    case "card": {
      const cardId = cmd.cardId;
      const card = data.cards[cardId];
      if (!card) return fail("unknown_card", `no card ${cardId}`);
      if (!a.cards.includes(cardId)) return fail("card_not_equipped", "that card is not equipped");
      if ((a.cooldowns[cardId] ?? 0) > 0) return fail("card_on_cooldown", "that card is on cooldown");
      if (s.rules === "combo_p1" && a.usedList?.includes(cardId)) return fail("card_used_this_turn", "each card can be played once per turn");
      if (a.ap < card.cost) return fail("not_enough_ap", `needs ${card.cost} AP, has ${a.ap}`);
      const targets = resolveTargets(s, a, card, cmd.target);
      if (targets === null) return fail("no_target", "no legal target");
      if (targets === "bad") return fail("invalid_target", "that target is not allowed for this card");
      useCard(s, a, card, targets, data, rng, ev);
      return null;
    }
    case "wait":
      a.actions = (a.actions ?? 0) + 1;   // counts as acting for the EXP rule (D-DES-095)
      ev.push({ type: "wait", uid: a.uid, ap: a.ap });
      return null;
    case "switch": {
      const cost = data.params.switch_ap_cost;
      const incoming = s.units[cmd.reserveUid];
      if (a.ap < cost) return fail("not_enough_ap", "Switch costs AP");
      if (!incoming || incoming.side !== a.side || isPlaced(s, incoming.uid)) return fail("invalid_target", "pick a Beast from your reserve");
      if (!battleReady(incoming)) return fail("invalid_target", "that Beast has fainted");
      const row = rowOf(s, a)!;
      a.ap -= cost;
      a.defending = false;
      s.rows[a.side][row] = null;
      place(s, a.side, row, incoming.uid);
      ev.push({ type: "switch", out: a.uid, in: incoming.uid, row });
      return null;
    }
    case "reposition": {
      // VS-1 (director, D-DES-035): positions are chosen before combat and locked once it begins. The command still parses (older clients)
      // but is always refused, before any AP is spent. Re-enabling it for a later stage is a separate, approved change.
      if (FORMATION_LOCKED_IN_COMBAT) return fail("formation_locked", "positions are locked once combat begins");
      const from = rowOf(s, a)!;
      if (!ADJACENT[from].includes(cmd.toRow)) return fail("invalid_target", "that row is not adjacent");
      if (a.ap < data.params.reposition_ap_cost) return fail("not_enough_ap", "Reposition costs AP");
      a.ap -= data.params.reposition_ap_cost;
      const mate = s.rows[a.side][cmd.toRow];
      s.rows[a.side][cmd.toRow] = a.uid;
      s.rows[a.side][from] = mate;
      ev.push({ type: "reposition", uid: a.uid, from, to: cmd.toRow, swappedWith: mate });
      return null;
    }
    case "capsule": {
      if (s.kind !== "wild" || a.side !== "player") return fail("illegal_action", "capsules work only in wild battles");
      if (s.capsules < 1) return fail("no_capsule", "no Essence Capsule left");
      if (s.collectionFull) return fail("collection_full", "the collection is full");
      const t = s.units[cmd.target];
      if (!t || t.side !== "enemy" || !occupied(s, "enemy").includes(t.uid)) return fail("invalid_target", "no such wild Beast on the field");
      s.capsules -= 1;
      const chance = captureChance(t.captureBase, t.hp, t.maxHp, data.params);
      const roll = rng.roll("capture", 100);
      const success = roll < chance;
      ev.push({ type: "capture_attempt", uid: a.uid, target: t.uid, chance, roll, success });
      if (success) end(s, data, ev, "captured", t.uid);
      return null;
    }
    case "flee": {
      if (s.kind !== "wild" || a.side !== "player") return fail("illegal_action", "you can flee only from wild battles");
      const roll = rng.roll("combat", 100);
      const success = roll < data.params.flee_percent;
      ev.push({ type: "flee_attempt", uid: a.uid, roll, success });
      if (success) end(s, data, ev, "fled", null);
      return null;
    }
    default:
      return fail("unknown_command", `no such command ${String((cmd as { type?: unknown }).type)}`);   // basic_attack and defend were retired by D-DES-097
  }
}

function useCard(s: BattleState, a: Unit, card: CardDef, targets: string[], data: CombatData, rng: Rng, ev: BattleEvent[]): void {
  a.ap -= card.cost;
  a.usedThisTurn = card.id; a.actions = (a.actions ?? 0) + 1;
  if (s.rules === "combo_p1") (a.usedList ??= []).push(card.id);
  if ((card.cooldown ?? 0) > 0) a.cooldowns[card.id] = card.cooldown!;
  ev.push({ type: "card_used", uid: a.uid, cardId: card.id, cost: card.cost });
  const dealt = percents(a, "damage_dealt", data);
  for (const tid of targets) {
    const t = s.units[tid]!;
    if (t.fainted) continue;
    if (card.power > 0) {
      const mod = elementMod(data.attackTable, card.element, t.element);
      const variance = data.params.variance_min + rng.roll("combat", data.params.variance_max - data.params.variance_min + 1);
      const taken = percents(t, "damage_taken", data);
      const amount = damage({
        power: card.power, atk: a.atk, def: t.def, elementMod: mod, variance, dealt,
        taken, defending: t.defending ? data.params.defend_percent : null,
      });
      t.hp = Math.max(0, t.hp - amount);
      // `guarded`: a damage-reducing status (percent below 100) applied to this hit; a future vulnerability status (above 100) does not set it.
      // `defending`: the separate Defend flag. Both let the client NAME the reduction (DES C4, D-DES-032). Information only; `amount` is unchanged.
      ev.push({ type: "damage", uid: t.uid, source: a.uid, amount, hp: t.hp, elementMod: mod, variance, guarded: taken.some((pct) => pct < 100), defending: t.defending });
      if (t.hp === 0) faint(s, t, ev);
    }
    if (t.fainted) continue;
    for (const e of card.effects ?? []) {
      if ((e.apply_to ?? "target") !== "target") continue;     // self / allies effects follow the damage step, below
      if (e.type === "heal") healUnit(t, e.heal_percent, ev);
      else applyStatus(s, t, e.status, data, ev);
    }
  }
  // D-DES-097: effects aimed at the actor or at its allies, in the card's listed order, after the damage step. A fainted Beast is skipped; heal caps at max HP (CR-23).
  for (const e of card.effects ?? []) {
    const side = e.apply_to ?? "target";
    if (side === "target") continue;
    const who = side === "self" ? [a] : alliesOf(s, a);
    for (const u of who) { if (u.fainted) continue; if (e.type === "heal") healUnit(u, e.heal_percent, ev); else applyStatus(s, u, e.status, data, ev); }
  }
  checkEnd(s, data, ev);
}

function healUnit(u: Unit, percent: number, ev: BattleEvent[]): void {
  const amount = healAmount(u.maxHp, u.hp, percent);
  u.hp += amount;
  ev.push({ type: "heal", uid: u.uid, amount, hp: u.hp });
}

/** Every non-fainted Beast of the actor's side that is on the field (the actor included), in row order Front, Mid, Back. */
function alliesOf(s: BattleState, a: Unit): Unit[] {
  return ROWS.flatMap((r) => { const uid = s.rows[a.side][r]; const u = uid ? s.units[uid] : undefined; return u && !u.fainted ? [u] : []; });
}

export function percents(u: Unit, kind: string, data: CombatData): number[] {
  return Object.keys(u.statuses).sort().flatMap((id) => { const d = data.statuses[id]; return d && d.kind === kind ? [d.percent ?? 100] : []; });
}

function applyStatus(s: BattleState, u: Unit, id: string, data: CombatData, ev: BattleEvent[]): void {
  const def = data.statuses[id];
  if (!def) throw new Error(`unknown status ${id}`);
  // CR-11.1: a status applied during the holder's own turn does not count down at the end of that turn. CR-11.2: reapplying refreshes.
  u.statuses[id] = { remaining: def.duration_turns, fresh: s.current === u.uid };
  ev.push({ type: "status_applied", uid: u.uid, status: id, remaining: def.duration_turns });
}

function faint(s: BattleState, u: Unit, ev: BattleEvent[]): void {
  u.hp = 0;
  u.fainted = true;
  u.defending = false;
  u.statuses = {};
  for (const r of ROWS) if (s.rows[u.side][r] === u.uid) { s.rows[u.side][r] = null; s.vacated[u.side].push(r); }
  ev.push({ type: "faint", uid: u.uid });
}

// ---- turn flow ----------------------------------------------------------------------------------------------------

/** Targets of a card that needs no player choice (priority, row_back, all_*, self); null when there is none. */
export function autoTargets(s: BattleState, u: Unit, c: CardDef): string[] | null {
  const t = resolveTargets(s, u, c, undefined);
  return t === null || t === "bad" ? null : t;
}

/** CR-04.3: durations and cooldowns go down at the end of the Beast's turn, except those started this turn. */
function finishTurn(s: BattleState, a: Unit, data: CombatData, ev: BattleEvent[]): void {
  if (!s.result && !a.fainted && rowOf(s, a)) {
    for (const [id, st] of Object.entries(a.statuses)) {
      if (st.fresh) { st.fresh = false; continue; }
      st.remaining -= 1;
      if (st.remaining <= 0) { delete a.statuses[id]; ev.push({ type: "status_expired", uid: a.uid, status: id }); }
    }
    for (const id of Object.keys(a.cooldowns)) {
      if (id === a.usedThisTurn || a.usedList?.includes(id)) continue;   // cooldowns started this turn do not count down at its end
      a.cooldowns[id] = Math.max(0, a.cooldowns[id]! - 1);
      if (a.cooldowns[id] === 0) delete a.cooldowns[id];
    }
  }
  a.usedThisTurn = null;
  if (a.usedList) a.usedList = [];
  s.current = null;
  checkEnd(s, data, ev);
}

function advance(s: BattleState, data: CombatData, rng: Rng, ev: BattleEvent[]): void {
  for (let guard = 0; guard < 10_000 && !s.result && s.current === null; guard++) {
    if (s.orderIndex >= s.order.length) {
      // D-DES-087 F4 / R-ENG-033: a WILD battle that has finished round `wild_round_cap` without a winner ends in a draw. Warden, NPC, POI-guard and PvP battles have no cap.
      if (s.kind === "wild" && s.round >= data.params.wild_round_cap) { end(s, data, ev, "draw", null); break; }
      startRound(s, data, rng, ev); continue;
    }
    const u = s.units[s.order[s.orderIndex++]!]!;
    if (u.fainted || !rowOf(s, u)) continue;           // fainted, or switched out: loses the turn (CR-03.4)
    s.current = u.uid;
    ev.push({ type: "turn_start", uid: u.uid });
    u.defending = false;                                // CR-12: Defend ends at the start of the Beast's next turn
    u.ap = Math.min(u.maxAp, u.ap + data.params.ap_regen);
    ev.push({ type: "ap_regen", uid: u.uid, ap: u.ap });
    const dots = Object.keys(u.statuses).map((id) => data.statuses[id]!).filter((d) => d.kind === "dot")
      .sort((x, y) => (x.tick_order ?? 0) - (y.tick_order ?? 0) || x.id.localeCompare(y.id));
    for (const d of dots) {
      const amount = dotDamage(u.maxHp, d.percent ?? 0);
      u.hp = Math.max(0, u.hp - amount);
      ev.push({ type: "dot", uid: u.uid, status: d.id, damage: amount, hp: u.hp });
      if (u.hp === 0) { faint(s, u, ev); break; }
    }
    if (u.fainted) { s.current = null; checkEnd(s, data, ev); continue; }
    const skip = Object.keys(u.statuses).find((id) => data.statuses[id]!.kind === "skip_turn");
    if (skip) { ev.push({ type: "turn_skipped", uid: u.uid, status: skip }); finishTurn(s, u, data, ev); continue; }
    return;
  }
  if (!s.result && s.current === null) throw new Error("combat advance did not settle (engine bug)");
}

function startRound(s: BattleState, data: CombatData, rng: Rng, ev: BattleEvent[]): void {
  s.round += 1;
  for (const side of ["player", "enemy"] as const) fillRows(s, side, s.round > 1 ? ev : null);
  for (const side of ["player", "enemy"] as const) for (const uid of occupied(s, side)) { const u = s.units[uid]!; u.roundsOnField = (u.roundsOnField ?? 0) + 1; }   // D-DES-095: on the field at round start
  const active = (["player", "enemy"] as const).flatMap((side) => occupied(s, side));   // fixed order: player F/M/B, enemy F/M/B
  const spd = new Map(active.map((uid) => {
    const u = s.units[uid]!;
    return [uid, effectiveSpeed(u.spd, percents(u, "speed", data))] as const;
  }));
  const tied = new Set(active.filter((uid) => active.some((o) => o !== uid && spd.get(o) === spd.get(uid))));
  const draw = new Map<string, number>();
  for (const uid of active) if (tied.has(uid)) draw.set(uid, rng.roll("combat", 1_000_000));   // CR-03.2: only when a tie exists
  s.order = [...active].sort((x, y) => spd.get(y)! - spd.get(x)! || (draw.get(y) ?? 0) - (draw.get(x) ?? 0) || active.indexOf(x) - active.indexOf(y));
  s.orderIndex = 0;
  ev.push({ type: "round_start", round: s.round, order: [...s.order] });
}

// ---- end of battle ------------------------------------------------------------------------------------------------

function checkEnd(s: BattleState, data: CombatData, ev: BattleEvent[]): void {
  if (s.result) return;
  const alive = (side: Side) => s.party[side].some((uid) => !s.units[uid]!.fainted);
  if (!alive("enemy")) end(s, data, ev, "victory", null);
  else if (!alive("player")) end(s, data, ev, "defeat", null);
}

function end(s: BattleState, data: CombatData, ev: BattleEvent[], outcome: "victory" | "defeat" | "fled" | "captured" | "draw", capturedUid: string | null): void {
  let rewards = null;
  let captured = null;
  if ((outcome === "victory" || outcome === "captured") && s.kind !== "pvp") {   // CR-18 X9: no EXP in PvP
    // CR-18: every defeated enemy (and the captured one, N11) counts; wild Beasts that flee after a capture give nothing.
    const defeated = s.party.enemy.filter((uid) => s.units[uid]!.fainted || uid === capturedUid).map((uid) => s.units[uid]!);
    const totalExp = defeated.reduce((sum, u) => sum + expPerEnemy(u.level, u.expYield, data.params.exp_divisor), 0);
    const shares = expShares(s.party.player.map((uid) => s.units[uid]!), totalExp, s.round);   // D-DES-095
    const recipients = shares.map((x) => x.uid);
    rewards = { totalExp, expEach: recipients.length ? Math.floor(totalExp / recipients.length) : 0, recipients, shares };
  }
  if (capturedUid) { const c = s.units[capturedUid]!; captured = { uid: c.uid, speciesId: c.speciesId, level: c.level, hp: c.hp }; }
  s.result = { outcome, rewards, captured };
  s.current = null;
  ev.push({ type: "battle_end", result: s.result });
}
