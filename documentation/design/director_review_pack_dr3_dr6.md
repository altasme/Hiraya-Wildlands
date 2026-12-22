# Director review pack: DR-3, DR-4, DR-5, DR-6 (exact proposed text and affected files)

Owner: DES. Date: 2026-12-22. Status: **ALL PROPOSED. Pending director review; nothing here is approved, applied or requested of ENG/ART as a requirement.** Each part gives the exact text, the files it would change, who owns them, and what is NOT changed. Approving a part lets DES apply only the DES-owned edits listed; ENG/ART edits stay with their owners.

## DR-3: R-ENG-016 reason-code messages (25)
Affects: no DES file; ENG would apply the text to client strings after approval (`client/`, ENG-owned). Source with context and acceptance: `reason_codes_r_eng_016.md`. Rules: plain English, class I; `{t}` = remaining time ("2 h 5 min") when the server sends it, otherwise "later".
| # | Code | Exact message |
|--:|---|---|
| 1 | `blocked` | You can't go that way. |
| 2 | `occupied` | Someone is standing there. |
| 3 | `out_of_bounds` | That is the edge of the map. |
| 4 | `not_adjacent` | Move one step at a time. |
| 5 | `gated` | This way is closed for now. |
| 6 | `locked` | This Tamer isn't ready to battle you yet. |
| 7 | `done` | You have already beaten this Tamer. |
| 8 | `cooldown` | This Tamer will battle you again in {t}. |
| 9 | `in_battle` | Finish your current battle first. |
| 10 | `too_far` | Move closer first. |
| 11 | `no_tamer` | Create your Tamer first. |
| 12 | `no_beasts` | You need a healthy, tamed Beast first. |
| 13 | `npc_unavailable` | This Tamer can't battle right now. |
| 14 | `poi_unavailable` | There is nothing to find here right now. |
| 15 | `unknown_npc` | That Tamer isn't here. |
| 16 | `unknown_poi` | There is nothing here. |
| 17 | `unknown_region` | This area isn't available. Try again later. |
| 18 | `battle_in_progress` | Finish your current battle or encounter first. |
| 19 | `battle_not_started` | Confirm your formation to start the battle. |
| 20 | `battle_over` | This battle has ended. |
| 21 | `not_your_turn` | It's not your turn. |
| 22 | `invalid_battle` | This battle can't be started. Try again. |
| 23 | `not_supported` | That isn't available in this test build. |
| 24 | `unknown_position` | That position can't be used. |
| 25 | `beast_not_ready` fallback | That Beast can't be placed: it is fainted or resting. |
Not decided: Filipino wording; whether `not_adjacent` is ever player-visible.

## DR-4: living VFX regression scenarios N1–N9
Affects: no DES file; ENG builds the fixture after approval (`client/test/`, ENG-owned). The frozen `vfx_sequence.json` is untouched. Full table with setup and rule: `vfx_fixture_scenarios.md`. Two-wild capture is retired from the living set (KI-DES-043).
| ID | Scenario | Expected outcome | Validation |
|---|---|---|---|
| N1 | Guided first fight, all three paths | player wins (engine: 100 % of 100 runs, about 4.4 / 2.1 / 3.0 rounds); capture is offered and allowed; guided state becomes done on win or capture; foe faint plays once | assertions on winner, capture offered, state transition; one recording per path; also one loss/flee case that leaves the state pending (G5) |
| N2 | Retuned Sprigdeer duel | Leaf Dart costs 2 AP and uses power 14; AP display drops by 2; damage per `combat_rules.md` formula | numbers in log equal data; `card_fx.json` equals `data/` (generated-data check) |
| N3 | Formation lock | order locked at confirmation; a same-position Switch accepted; a Reposition request refused with the proposed `battle`-group text | server test titles + client capture |
| N4 | Faint with reserve | replacement enters the **same position**; player Beast stays visible, dimmed | frame check: not alpha 0 |
| N5 | Tamer battle 3 v 3 | no capture action, no flee action offered; winner by faint count | UI action list has no Capture/Flee |
| N6 | Defeat | defeat screen; no BC, EXP, item or Beast loss; return to the Tamer Center | ledgers unchanged |
| N7 | Card with cooldown | cooldown counter shown after use; card unusable until it ends | counter value matches `data/cards/` |
| N8 | Status cues | each cue distinct; status chip with turns persists; `guarded`/`defending` flags set | flag assertions + screenshots |
| N9 | Capture and flee | one roll per attempt; chance within 5–95 %; capsule is activated, never thrown (no throw arc, no "threw" string); flee 75 % | grep strings + recording |

## DR-5: Beast personalities and "Must not resemble" wording
Affects (DES-owned, only after approval): `documentation/design/beast_briefs/beast_ph_01…08.md` (one new line each plus the template sentence) and the status line of `art_answers_r_art_005_008_009.md`. ART (not edited by DES): masters follow the personality at the master stage. Personality is presentation only and changes no stat, card or rule.
**Exact sentence for the "Must not resemble" field of every brief and of the template:**
> "'Must not resemble' means: avoid generic mascot styling and copies of existing creatures. It does not mean the Beast must look realistic. Charming, expressive faces are wanted; appeal comes from expression and posture, never from oversized eyes or baby proportions."

**Exact new line for each brief** (`- **Combat personality (PROPOSED, DR-5):** <label>. <features>`):
| Beast | Label | Visible features |
|---|---|---|
| 01 PH_Sprigdeer | agile | alert ears forward, light balanced stance, leaf crest lifted |
| 02 PH_Mudhorn | territorial | head lowered, planted wide stance, mud-clumped shoulders |
| 03 PH_Hoodfang | aggressive | hood flared, coiled lunge posture, fangs bared with droplets |
| 04 PH_Sailback | agile | forward lean, sail stiffened, ready to sprint |
| 05 PH_Sparkeel | cunning | coiled body, narrowed eyes, sparks gathering along the back |
| 06 PH_Scalewall | defensive | low braced stance, plates tightened, tail curled in |
| 07 PH_Glimmerbat | mysterious | held back, wings half open, crystal glint, calm focused eyes |
| 08 PH_Stinkbloom | defensive | **faceless**: personality shows through petal posture (lifted and open when relaxed, clenched and lowered when guarding), thickness of the haze and vine tension; no face is required |
Labels come from ART's list (aggressive, defensive, agile, cunning, territorial, mysterious, powerful). Approved silhouettes do not change.

## DR-6: static-battler documentation changes
Director decisions D-ART-014/015 (static battlers + reusable effects); rigs stay as experiments. **DES-owned edits proposed:**
| # | File | Exact before | Exact after |
|---|---|---|---|
| 1 | `gdd/HIRAYA_WILDLANDS_GDD_v2.md` §14.3 | `Production (P, D-18): painted cutout rig in Godot; clips idle, attack, cast, hit, faint, capture.` | `Production (P, D-18, revised by D-ART-015): static painted battlers with reusable effects (hit flash, shake, faint sink, status cues); attack and cast are shared effects selected by the card. Rigged cutouts were an experiment and are not required.` |
| 2 | GDD Appendix B beast example | `"rig": "beast_example__rig"` | unchanged until ENG's schema accepts a battler field; then `"battler": "beast_example__battler"` (second small edit) |
| 3 | `design/world/vs1_art_counts.md` (line 35) | `8 Beasts (rig, 6 clips, portrait, card)` | `8 Beasts (static battler, portrait, card)` |
| 4 | `design/world/vs1_art_counts.md` (line 15) | `The accessory layer exists in the rig but is empty.` | `Cosmetic layers are not part of the static battler in VS-1.` |
| 5 | 8 briefs, role line | table below | role kept, "preferred row" removed |
| 6 | 8 briefs, heading `Personality & motion (clips are exactly ...)` | `Personality & motion (clips are exactly idle, attack, cast, hit, faint, capture):` | `Personality & presentation cues (static battler; attack, cast, hit, faint and capture are shared effects, D-ART-015):` (descriptive text after it stays as intent) |
| 7 | `design/vs1_roster.md` "Preferred row" column | column present | removed (the note above it already says it is not a rule) |
**Role lines (item 5):**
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
**Not DES-owned, listed only:** `data/_schema/beast.schema.json` requires `art.rig` and `data/beasts/*.json` carry it (ENG schema first, R-ART-011; DES edits the data afterwards); `departments/ART.md`, `departments/ENGINEERING.md`, `TECHNICAL_ARCHITECTURE.md`, `tools/validate_assets`.
**Not changed by DR-6:** any rule, stat, card, price, silhouette or approved art.

## Files DES would touch if all four are approved
GDD (1 section), `world/vs1_art_counts.md`, `vs1_roster.md`, 8 briefs; status lines in four source documents. No data, schema, client or server file.
