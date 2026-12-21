# World scene + pre-battle flow — integration evidence (KI-ENG-040, D-ENG-043)

Produced by `tools/world_e2e.sh`: a throwaway PostgreSQL DB, the **real** API and realtime gateway
(formation setup flag ON), and the **real** Godot `WorldScene` driven by `client/src/world/world_e2e.gd`
(logs in, presses the real buttons). Container software rendering at 1920×1080 desktop. These are NOT
device captures; Android/Redmi 14C is not approved by this pack. All art is PLACEHOLDER (flat grid, letters).

`e2e.log` = the pass/fail checks. Re-run: `tools/world_e2e.sh` (`SCENARIOS="wild npc poi"`).

| File | Shows |
|---|---|
| wild_01_world | Placeholder world grid: T = Tamer, N = NPC, P = POI, step buttons |
| wild_02_confirm_wild | Walking started a wild encounter; confirmation opened from Pending (formation, opponent = species + level only, no stats/skills/HP) |
| wild_03_pending_after_cancel | "Not now": back on the world with "Resume encounter" (the encounter waits, Pending) |
| wild_04_reopened_same_encounter | Resume: the same encounter (same id, same Beast, same level), no reroll |
| wild_05_battle_started | Fight: battle screen owns the display (existing BattleScreen layout, not changed here) |
| npc_01..03 | NPC sight opens confirmation (NPC identity, no wild line); cancel leaves no waiting encounter; challengeable again |
| poi_01..03 | POI listed; interact opens confirmation; cancel; still available |
