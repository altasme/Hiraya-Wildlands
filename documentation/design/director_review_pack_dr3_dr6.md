# Director review pack: DR-3, DR-4, DR-5, DR-6 (exact proposed text and affected files)

Owner: DES. Date: 2026-12-22 (expanded for full review). Decisions 2026-12-22 (D-DES-045): **DR-3 partly approved** (all except `not_adjacent`, #4, HELD); **DR-4 partly approved** (N2–N9; **N1 HELD only as a living-fixture scenario**, to be reviewed independently; the guided first-fight feature stays approved under D-DES-041, not withdrawn, scope not expanded, D-DES-046); **DR-5 approved**; **DR-6 approved for items 1 and 3–9** (item 2, the Appendix B `battler` field, is outside the approval). Items marked HELD stay pending. Original status text follows. Status: **ALL PROPOSED. Pending director review; nothing here is approved, applied or requested of ENG/ART as a requirement.** Each part gives the exact text, the files it would change, who owns them, and what is NOT changed. Approving a part lets DES apply only the DES-owned edits listed; ENG/ART edits stay with their owners.

## DR-3: R-ENG-016 reason-code messages (25)
Affects: no DES file; ENG would apply the text to client strings after approval (`client/`, ENG-owned). Source: `reason_codes_r_eng_016.md`. Rules: plain English, class I, at most about 60 characters, no technical term on screen. `{t}` = remaining time ("2 h 5 min") when the server sends `retryAtMs`, otherwise the text ends "later". Meanings were read from the server source (`core/encounter/rules.ts`, `npc.ts`, `world/service.ts`, `battle/service.ts`, `core/combat/engine.ts`) on 2026-12-22; behaviour in a running game is not verified.
| # | Code | Exact message | Meaning / when it appears | Where shown |
|--:|---|---|---|---|
| 1 | `blocked` | You can't go that way. | step into a blocked rectangle | overworld toast |
| 2 | `occupied` | Someone is standing there. | another entity on the tile | toast |
| 3 | `out_of_bounds` | That is the edge of the map. | step outside the region | toast |
| 4 | `not_adjacent` | Move one step at a time. | step is not exactly one tile (client bug or lag) | toast |
| 5 | `gated` | This way is closed for now. | Cave Gate before `flag_ph_warden_defeated` | toast at the gate |
| 6 | `locked` | This Tamer isn't ready to battle you yet. | NPC `requires` flag missing | NPC prompt |
| 7 | `done` | You have already beaten this Tamer. | Warden rematch mode `once` | NPC prompt |
| 8 | `cooldown` | This Tamer will battle you again in {t}. | 24 h rematch not elapsed | NPC prompt |
| 9 | `in_battle` | Finish your current battle first. | items, shop or recovery used during a battle | toast |
| 10 | `too_far` | Move closer first. | NPC or discovery place not adjacent, or other region | toast |
| 11 | `no_tamer` | Create your Tamer first. | no Tamer on the account | toast |
| 12 | `no_beasts` | You need a healthy, tamed Beast first. | battle started with an empty or fully fainted party | pre-battle |
| 13 | `npc_unavailable` | This Tamer can't battle right now. | availability not ok and no more specific code was shown | NPC prompt |
| 14 | `poi_unavailable` | There is nothing to find here right now. | discovery place used up or not open | toast |
| 15 | `unknown_npc` | That Tamer isn't here. | NPC id not in data | toast |
| 16 | `unknown_poi` | There is nothing here. | POI id not in data | toast |
| 17 | `unknown_region` | This area isn't available. Try again later. | region has no data (server error 500) | full-screen notice |
| 18 | `battle_in_progress` | Finish your current battle or encounter first. | another battle or unresolved encounter exists | toast |
| 19 | `battle_not_started` | Confirm your formation to start the battle. | command sent before the formation is confirmed | battle screen |
| 20 | `battle_over` | This battle has ended. | command after the end | battle screen |
| 21 | `not_your_turn` | It's not your turn. | command during the foe's turn | battle screen |
| 22 | `invalid_battle` | This battle can't be started. Try again. | bad battle configuration | toast |
| 23 | `not_supported` | That isn't available in this test build. | PvP or disabled overworld feature | toast |
| 24 | `unknown_position` | That position can't be used. | client sent a position key outside Front/Mid/Back | formation screen |
| 25 | `beast_not_ready` fallback | That Beast can't be placed: it is fainted or resting. | species name unavailable (with a name the approved line stays: "{A} can't be placed: it is fainted or resting.") | formation screen |
Acceptance criteria (proposed): (1) an ENG test triggers every code and asserts the exact text, with no raw code and no "Beast Ph 04"; (2) `cooldown` shows a time when `retryAtMs` exists, otherwise "later"; (3) no text names a rule the player cannot see; (4) an unknown future code shows "That did not work. Try again." and is logged.
Not decided: Filipino wording; whether `not_adjacent` is ever player-visible. The 11 codes already applied (D-ENG-047) and `network` are not changed.

## DR-4: living VFX regression scenarios N1–N9
Affects: no DES file; ENG would build the fixture after approval (`client/test/`, ENG-owned). The frozen `client/test/fixtures/vfx_sequence.json` stays untouched as review evidence (D-ENG-048/049/050). Source: `vfx_fixture_scenarios.md`. Data under test: Sprigdeer 44/10/9/10, Leaf Dart cost 2 / power 14 (D-DES-041); everything else as in `data/`. Outcomes are rule-level and must hold for the recorded seed.
**Frozen scenarios and what happens to them:** Mudhorn vs Sprigdeer → kept as N2 (retuned data); capture fail then success → kept as N9a; foe faints → inside N1/N5; statuses (Guard, Poison, Slow, Stun) → N8; Empower and Slow → inside N8; **two-wild capture → retired from the living fixture** (the server creates single wild Beasts only, KI-DES-043; keep as historical evidence).
| ID | Scenario | Setup | Expected outcome and assertions | Rule protected | Validation requirement |
|---|---|---|---|---|---|
| N1 | Guided first fight, all three paths | starter L1 vs the fixed L2 guided wild Beast: Sprigdeer vs Mudhorn path, Mudhorn vs Hoodfang path, Hoodfang vs Sprigdeer path (`guided_first_battle_spec.md` G3–G5) | player wins (engine: 100 % of 100 runs, about 4.4 / 2.1 / 3.0 rounds); capture is offered and allowed; guided state becomes done on win or capture; foe faint plays once | D-DES-041 G1–G9 | assertions on winner, capture offered, state transition; one recording per path; also one loss/flee case that leaves the state pending (G5) |
| N2 | Retuned Sprigdeer duel | Sprigdeer vs Mudhorn, equal level | Leaf Dart costs 2 AP and uses power 14; AP display drops by 2; damage per `combat_rules.md` formula | D-DES-041 | numbers in log equal data; `card_fx.json` equals `data/` (generated-data check) |
| N3 | Formation lock | pre-battle: choose 3 of 6, confirm | order locked at confirmation; a same-position Switch accepted; a Reposition request refused (ENG names the server reason code; no new text is proposed here) | D-DES-035/036 | server test titles + client capture |
| N4 | Faint with reserve | active Beast faints, reserve exists | replacement enters the **same position**; player Beast stays visible, dimmed | D-DES-035, C7 (D-DES-036) | frame check: not alpha 0 |
| N5 | Tamer battle 3 v 3 | player party vs PH_Scout roster | no capture action, no flee action offered; winner by faint count | D-DES-016, CR-19 | UI action list has no Capture/Flee |
| N6 | Defeat | all player Beasts faint | defeat screen; no BC, EXP, item or Beast loss; return to the Tamer Center | CR-19 | ledgers unchanged |
| N7 | Card with cooldown | Ground Stomp, Bloom Haze, Shock Coil, Iron Guard or Rune Boon used | cooldown counter shown after use; card unusable until it ends | `cards.md` | counter value matches `data/cards/` |
| N8 | Status cues | Guard (Defend), Poison tick, Slow, Stun, Empower | each cue distinct; status chip with turns persists; `guarded`/`defending` flags set | D-ENG-036, D-DES-025/032 | flag assertions + screenshots |
| N9 | Capture and flee | (a) fail then success; (b) wild flee fail then success | one roll per attempt; chance within 5–95 %; capsule is activated, never thrown (no throw arc, no "threw" string); flee 75 % | CR-16/17, CA capsule rule | grep strings + recording |
Also proposed: Android capture for current device validation uses this living data (changes no rule); `vfx_demo` writes new outputs only to new directories with provenance and never over existing review evidence (ENG already implements, D-ENG-050).
Not decided: seeds per scenario; screenshot comparison tolerance; scenarios for harvest, shop and Tamer Center (outside the VFX fixture).

## DR-5: Beast personalities and "Must not resemble" wording
Affects (DES-owned, only after approval): `documentation/design/beast_briefs/beast_ph_01…08.md` (one new line each plus the template sentence) and the status line of `art_answers_r_art_005_008_009.md`. ART (not edited by DES): masters follow the personality at the master stage (their silhouettes are not changed). Personality is presentation only and changes no stat, card or rule. Source: `art_answers_r_art_005_008_009.md`, derived from each brief's existing personality text; ART may refine.
**Exact sentence for the "Must not resemble" field of every brief and of the Beast brief template:**
> "'Must not resemble' means: avoid generic mascot styling and copies of existing creatures. It does not mean the Beast must look realistic. Charming, expressive faces are wanted; appeal comes from expression and posture, never from oversized eyes or baby proportions."
(The template is `departments/DESIGN.md` §7, which DES does not own; until the director rules otherwise DES would use the sentence in the briefs and in `art_answers_r_art_005_008_009.md` only.)
**Exact new line for each brief:** `- **Combat personality (PROPOSED, DR-5):** <label>. <features>`
| Beast | Element / size / role (from data and briefs) | Label | Visible features (static battler plus shared effects) |
|---|---|---|---|
| 01 PH_Sprigdeer | Flora / S / Support | agile | alert ears forward, light balanced stance, leaf crest lifted |
| 02 PH_Mudhorn | Terra / M / Tank | territorial | head lowered, planted wide stance, mud-clumped shoulders |
| 03 PH_Hoodfang | Venom / M / Striker (damage over time) | aggressive | hood flared, coiled lunge posture, fangs bared with droplets |
| 04 PH_Sailback | Aqua / S / Striker (fast) | agile | forward lean, sail stiffened, ready to sprint |
| 05 PH_Sparkeel | Volt / M / Controller | cunning | coiled body, narrowed eyes, sparks gathering along the back |
| 06 PH_Scalewall | Mecha / M / Tank (defensive) | defensive | low braced stance, plates tightened, tail curled in |
| 07 PH_Glimmerbat | Arcane / L / Caster (bypass) | mysterious | held back, wings half open, crystal glint, calm focused eyes |
| 08 PH_Stinkbloom | Flora / L / Support (healer) | defensive | **faceless**: personality shows through petal posture (lifted and open when relaxed, clenched and lowered when guarding), thickness of the haze and vine tension; no face is required |
**Distinctions where a label repeats:** *agile* (Sprigdeer, Sailback): Sprigdeer is light and alert with a lifted leaf crest (Flora, size S, support); Sailback leans forward with a stiffened sail, ready to sprint (Aqua, size S, fast striker). *defensive* (Scalewall, Stinkbloom): Scalewall is a low braced armoured stance with tightened plates; Stinkbloom is faceless and shows guarding through petal posture, haze density and vine tension. The seven labels cover eight Beasts, so one repeat is unavoidable; two repeat here. Where a battler is static, personality is carried by the pose of the single master and by the shared effects (hit flash, shake, Guard cue), not by new clips (D-ART-015). Approved silhouettes do not change; for Mudhorn, Glimmerbat and Sailback the face is redirected at the master stage only (ART's note).

## DR-6: static-battler documentation changes
Basis: director decisions D-ART-014/015 (static battlers plus reusable effects; rigs kept as experiments). Rows 1–9 are **DES-owned** and would be applied only after approval; the last block lists ENG- and ART-owned items that DES will **not** edit.
### DES-owned edits (proposed)
| # | File | Exact before | Exact after |
|---|---|---|---|
| 1 | `documentation/gdd/HIRAYA_WILDLANDS_GDD_v2.md` §14.3 (heading `## 14.3 Beast art — CA`, the two-line `Production` sentence) | Production (P, D-18): painted cutout rig in Godot; clips idle, attack, cast, hit, faint, capture. | Production (P, D-18, revised by D-ART-015): static painted battlers with reusable effects (hit flash, shake, faint sink, status cues); attack and cast are shared effects selected by the card. Rigged cutouts were an experiment and are not required. (A change-log line is added to the GDD.) |
| 2 | GDD Appendix B beast example (`"art": { "rig": "beast_example__rig", ... }`) | unchanged for now | later and separate: `"battler": "beast_example__battler"` only after ENG's schema accepts a battler field (not part of this approval) |
| 3 | `documentation/design/world/vs1_art_counts.md` line 35 | `8 Beasts (rig, 6 clips, portrait, card) · 12 element VFX sets in production order of the roster elements` | `8 Beasts (static battler, portrait, card) · 12 element VFX sets in production order of the roster elements` |
| 4 | `documentation/design/world/vs1_art_counts.md` line 15 (Cosmetic accessories row, third cell) | `The `accessory` layer exists in the rig but is empty. Premium cosmetics are a CA monetization stream (GDD §11) to be added after VS-1` | `Cosmetic layers are not part of the static battler in VS-1. Premium cosmetics are a CA monetization stream (GDD §11) to be added after VS-1` |
| 5 | `documentation/design/vs1_roster.md` note above the table (lines 18–19) | `... "Preferred row" below and in the briefs is only a design/art hint (silhouette, default AI placement); it is **not a rule** and no test or balance value may assume it.` | `... The roster lists no preferred row; the briefs no longer carry one. No test or balance value may assume a row.` |
| 6 | `documentation/design/vs1_roster.md` table header | the header row with a "Preferred row" column (shown below) | the same header without that column (shown below); the separator row loses one column |
| 7 | `documentation/design/vs1_roster.md` the eight table rows | each row has a "Preferred row" cell (Mid, Front, Back, Front, Mid, Front, Back, Mid) | the same rows without that cell (listed below) |
| 8 | the eight briefs, role line | see "Role lines" below | role kept, "preferred row" removed |
| 9 | the eight briefs, field heading | ``- **Personality & motion (clips are exactly `idle`, `attack`, `cast`, `hit`, `faint`, `capture`):**`` | ``- **Personality & presentation cues (static battler; attack, cast, hit, faint and capture are shared effects, D-ART-015):**`` (the descriptive text after it stays as intent) |
**Item 6: the roster header, before and after (exact):**
Before: `| ID | Placeholder name | Element | Rarity | Habitat | Role | Preferred row | Size class | Notes |`
After: `| ID | Placeholder name | Element | Rarity | Habitat | Role | Size class | Notes |`

**Item 7: the eight roster rows after the edit** (before = the same rows with the "Preferred row" cell):
| `beast_ph_01` | PH_Sprigdeer | Flora | Common | Dense forest | Support | S | **Starter** |
| `beast_ph_02` | PH_Mudhorn | Terra | Common | Dense forest, Cave | Tank | M | **Starter** |
| `beast_ph_03` | PH_Hoodfang | Venom | Common | Dense forest | Striker (damage over time) | M | **Starter** |
| `beast_ph_04` | PH_Sailback | Aqua | Common | River/lake | Striker (fast) | S |  |
| `beast_ph_05` | PH_Sparkeel | Volt | Rare | River/lake | Controller | M | Habitat depends on **Q-W1** |
| `beast_ph_06` | PH_Scalewall | Mecha | Rare | Cave | Tank (defensive) | M |  |
| `beast_ph_07` | PH_Glimmerbat | Arcane | Epic | Cave (deep) + Discovery POI | Caster (bypass) | L | Habitat depends on **Q-W1** |
| `beast_ph_08` | PH_Stinkbloom | Flora | Rare | Dense forest | Support (healer) | L |  |
**Item 8: the eight brief role lines, before and after (exact):**
| File | Before | After |
|---|---|---|
| beast_ph_01.md | `- **Combat role and preferred row:** Support (ally Guard, small heals). Preferred row: **Mid**` | `- **Combat role:** Support (ally Guard, small heals).` |
| beast_ph_02.md | `- **Combat role and preferred row:** Tank (high HP and DEF, slow). Preferred row: **Front**` | `- **Combat role:** Tank (high HP and DEF, slow).` |
| beast_ph_03.md | `- **Combat role and preferred row:** Striker, damage over time (Poison). Preferred row: **Back**` | `- **Combat role:** Striker, damage over time (Poison).` |
| beast_ph_04.md | `- **Combat role and preferred row:** Striker, fast, low cost attacks. Preferred row: **Front**` | `- **Combat role:** Striker, fast, low cost attacks.` |
| beast_ph_05.md | `- **Combat role and preferred row:** Controller (Stun, Slow). Preferred row: **Mid**` | `- **Combat role:** Controller (Stun, Slow).` |
| beast_ph_06.md | `- **Combat role and preferred row:** Tank (very high DEF, low ATK). Preferred row: **Front**` | `- **Combat role:** Tank (very high DEF, low ATK).` |
| beast_ph_07.md | `- **Combat role and preferred row:** Caster (high ATK and SPD, fragile, formation bypass). Preferred row: **Back**` | `- **Combat role:** Caster (high ATK and SPD, fragile, formation bypass).` |
| beast_ph_08.md | `- **Combat role and preferred row:** Support (healer, high HP, slow). Preferred row: **Mid**` | `- **Combat role:** Support (healer, high HP, slow).` |
### ENG- and ART-owned (listed only; DES does not edit these)
| File | Owner | Issue | Needed from |
|---|---|---|---|
| `data/_schema/beast.schema.json` (requires `art.rig`, about line 154) | ENG | static battlers have no rig | ENG: accept a battler field, rig optional (R-ART-011); DES then edits `data/beasts/*.json` |
| `data/beasts/*.json` `art.rig` fields | DES data, blocked by schema | cannot change until the schema changes | ENG first |
| `tools/validate_assets` (`BEAST_FILES`, requires `rig.tscn`, `parts.png`) | ENG | 8 warnings | ENG |
| `documentation/departments/ART.md` (§3, §8 and lines 18, 28, 48, 64, 73) | ART | rig-based definition of done | ART |
| `documentation/departments/ENGINEERING.md` line 47, `documentation/TECHNICAL_ARCHITECTURE.md` line 101 | ENG | rig wording | ENG |
**Not changed by DR-6:** any rule, stat, card, price, silhouette or approved art; `data/`; the schema.

## Files DES would touch if all four are approved
GDD (1 section), `world/vs1_art_counts.md`, `vs1_roster.md`, 8 briefs; status lines in four source documents. No data, schema, client or server file.
