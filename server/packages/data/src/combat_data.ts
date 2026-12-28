// Loads the combat content (DES files in /data) into the plain CombatData the core engine uses (ENG-009b).
// core does no IO, so this loader lives here. It checks references (every Beast card and status exists) and fails loudly.
import { readdirSync, readFileSync } from "node:fs";
import { join } from "node:path";
import type { CardDef, CombatData, CombatParams, SpeciesDef, StatusDef } from "../../core/src/index.ts";

const readJson = (path: string): unknown => JSON.parse(readFileSync(path, "utf8"));
function readAll<T extends { id: string }>(dir: string): Record<string, T> {
  const out: Record<string, T> = {};
  for (const f of readdirSync(dir).filter((n) => n.endsWith(".json")).sort()) {
    const j = readJson(join(dir, f)) as T;
    if (out[j.id]) throw new Error(`${dir}: duplicate id ${j.id}`);
    out[j.id] = j;
  }
  return out;
}


export function loadCombatData(dataDir: string): CombatData {
  const params = readJson(join(dataDir, "combat", "params.json")) as CombatParams;
  const cards = readAll<CardDef>(join(dataDir, "cards"));
  const statuses = readAll<StatusDef>(join(dataDir, "statuses"));
  const species = readAll<SpeciesDef>(join(dataDir, "beasts"));
  const attackTable = (readJson(join(dataDir, "elements", "attack_table.json")) as { matrix: CombatData["attackTable"] }).matrix;
  for (const c of Object.values(cards)) {
    for (const e of c.effects ?? []) if (e.type === "status" && !statuses[e.status]) throw new Error(`${c.id}: unknown status ${e.status}`);
    if (!attackTable[c.element] && c.element !== "none") throw new Error(`${c.id}: unknown element ${c.element}`);
  }
  for (const s of Object.values(species)) {
    if (!attackTable[s.element]) throw new Error(`${s.id}: unknown element ${s.element}`);
    for (const c of s.cards ?? []) if (!cards[c.id]) throw new Error(`${s.id}: unknown card ${c.id}`);
  }
  return { params, cards, statuses, species, attackTable };
}

/** The cards a Beast of `level` can equip: unlocked ones, in unlock order, at most `card_slots` (GDD §6.2). */
export function defaultLoadout(data: CombatData, speciesId: string, level: number): string[] {
  const sp = data.species[speciesId];
  if (!sp) throw new Error(`unknown species ${speciesId}`);
  return (sp.cards ?? []).filter((c) => c.unlock_level <= level).sort((a, b) => a.unlock_level - b.unlock_level).slice(0, data.params.card_slots).map((c) => c.id);
}

/**
 * The cards a Beast carries into a battle. A Beast with no stored loadout gets the default one. A Beast with a stored loadout keeps it, and (D-DES-097) its species' signature move
 * (type "special") is added into a free slot once the Beast is at its unlock level, so Beasts that were already past level 10 when the move arrived get it without any migration.
 */
export function battleLoadout(data: CombatData, speciesId: string, level: number, equipped: readonly string[]): string[] {
  if (equipped.length === 0) return defaultLoadout(data, speciesId, level);
  const out = [...equipped];
  for (const c of data.species[speciesId]?.cards ?? []) {
    const def = data.cards[c.id];
    if (def?.type === "special" && c.unlock_level <= level && !out.includes(c.id) && out.length < data.params.card_slots) out.push(c.id);
  }
  return out;
}
