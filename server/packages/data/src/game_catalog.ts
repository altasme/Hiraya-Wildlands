// The real species catalogue for payments (ENG-015): what the payments code needs to know about Beast content,
// built from the same CombatData the battle engine uses, so a purchased starter has exactly the HP the engine computes.
import { statsAt, type CombatData } from "../../core/src/index.ts";

export interface GameCatalogShape {
  speciesInfo(speciesId: string): { rarity: string; hp: number; apMax: number } | null;
  starterSpecies(): readonly string[];
}

export function createGameCatalog(data: CombatData): GameCatalogShape {
  const starters = Object.values(data.species).filter((s) => s.starter === true).map((s) => s.id).sort();
  return {
    speciesInfo(id) {
      const sp = data.species[id];
      return sp ? { rarity: sp.rarity, hp: statsAt(sp, 1).hp, apMax: sp.max_ap } : null;
    },
    starterSpecies: () => starters,
  };
}
