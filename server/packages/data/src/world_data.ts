// Loads the overworld content (regions and habitats, DES files in /data) into the plain WorldData the core encounter rules use (ENG-013a).
// core does no IO, so this loader lives here. It checks references and fails loudly (validate:data checks the same files in CI).
import { existsSync, readdirSync, readFileSync } from "node:fs";
import { join } from "node:path";
import type { HabitatDef, NpcDef, OnboardingDef, PoiDef, RegionDef, WorldData } from "../../core/src/index.ts";

function readAll<T extends { id: string }>(dir: string): Record<string, T> {
  const out: Record<string, T> = {};
  for (const f of readdirSync(dir).filter((n) => n.endsWith(".json")).sort()) {
    const j = JSON.parse(readFileSync(join(dir, f), "utf8")) as T;
    if (out[j.id]) throw new Error(`${dir}: duplicate id ${j.id}`);
    out[j.id] = j;
  }
  return out;
}

export function loadWorldData(dataDir: string): WorldData {
  const regions = readAll<RegionDef>(join(dataDir, "regions"));
  const habitats = readAll<HabitatDef>(join(dataDir, "habitats"));
  const npcs = readAll<NpcDef>(join(dataDir, "npcs"));
  const pois = readAll<PoiDef>(join(dataDir, "pois"));
  const speciesRarity: Record<string, string> = {};
  for (const [id, b] of Object.entries(readAll<{ id: string; rarity: string }>(join(dataDir, "beasts")))) speciesRarity[id] = b.rarity;
  for (const r of Object.values(regions)) {
    for (const z of r.habitat_zones) if (!habitats[z.habitat]) throw new Error(`${r.id}: unknown habitat ${z.habitat}`);
  }
  for (const n of Object.values(npcs)) {
    if (!regions[n.region]) throw new Error(`${n.id}: unknown region ${n.region}`);
    for (const r of n.roster) if (!speciesRarity[r.beast]) throw new Error(`${n.id}: unknown beast ${r.beast}`);
  }
  for (const p of Object.values(pois)) {
    if (!regions[p.region]) throw new Error(`${p.id}: unknown region ${p.region}`);
    if (!speciesRarity[p.outcome.beast]) throw new Error(`${p.id}: unknown beast ${p.outcome.beast}`);
  }
  for (const h of Object.values(habitats)) {
    for (const s of h.species) if (!speciesRarity[s.beast]) throw new Error(`${h.id}: unknown beast ${s.beast}`);
  }
  const file = join(dataDir, "onboarding", "onboarding_vs1.json");
  if (existsSync(file)) {
    const onboarding = JSON.parse(readFileSync(file, "utf8")) as OnboardingDef;
    if (!habitats[onboarding.guided_fight.habitat]) throw new Error(`onboarding_vs1: unknown habitat ${onboarding.guided_fight.habitat}`);
    for (const [s, w] of Object.entries(onboarding.guided_fight.by_starter)) if (!speciesRarity[s] || !speciesRarity[w]) throw new Error(`onboarding_vs1: unknown beast in ${s} -> ${w}`);
    return { regions, npcs, pois, habitats, speciesRarity, onboarding };
  }
  return { regions, npcs, pois, habitats, speciesRarity };
}
