# Answers to R-ART-005, R-ART-008 and R-ART-009 (DES)

Owner: DES. Date: 2026-12-22. Status: **R-ART-008 sentence and the R-ART-009 personalities are DIRECTOR-APPROVED (DR-5, D-DES-045), presentation only; no change to stats, cards, abilities, combat rules or gameplay. Applied to the eight briefs. The R-ART-005 world answers remain PROPOSED unless the director says otherwise.** Nothing here changes a rule, stat, price or CLIENT-APPROVED item. Culture: no real ethnic or indigenous group, sacred site or real-world creed appears; names are `PH_` placeholders; any real-culture reference needs a source in `data/_sources.md` and `[VERIFY]` (DESIGN.md §4).

## R-ART-005: world questions (ART `world_art_bible.md` §9, W-1…W-9)
| ART item | Answer | Authoritative source | Unresolved? |
|---|---|---|---|
| D-1 / W-1 region identity | One region "PH_Region One": a welcoming first region with three clearly different habitats and one gated cave. Final name and mood belong to the director/client | `world/vs1_region.md` §1 | name TBD |
| D-2 / W-2 encounter-zone look | Each zone reads at a glance and has an entry banner: forest = enclosed canopy, river/lake = open water edge with a footbridge, cave = dark and enclosed, behind the Cave Gate | `vs1_content_package.md` §5, `data/habitats/` | ART decides the look |
| D-3 / W-3 the 2 POIs | PH_Eel Pool (river side, tile (86, 40)) and PH_Glimmer Hollow (deep cave, tile (48, 3), needs the open gate); fixed wild encounters; once per account | `world/vs1_region.md` §3, `data/pois/` | names placeholders |
| D-4 / W-4 placement | Region 96×64 tiles, y = 0 at the north edge. Hub spawn (48, 51); forest west (rect x10–40, y24–64); river east (x60–88, y24–60); cave north (x33–63, y0–24); Cave Gate on y = 24 between x45–51; Scout (28, 51), Angler (70, 45), Prospector (52, 30), Warden (47, 26) (all from `data/`) | `data/regions/region_ph_01.json`, `data/npcs/`, `data/pois/` | tile-level paint layout N3 not done |
| D-5 settlement | One hub, PH_Hub, with the Tamer Center exterior and shop counter; no interiors; no other settlement | `world/vs1_region.md` §4, `world/vs1_art_counts.md` | none |
| D-6 / W-5 lore traces | **None in VS-1.** ART's assumption is confirmed; do not invent history, ruins or myths | this file | none |
| W-6 day/night/weather | TBD; not in VS-1 | | TBD |
| W-8 cultural references | Not allowed in VS-1 without a source and `[VERIFY]`; use generic tropical forest, river and cave | DESIGN.md §4 | needs research if the director wants references |
| W-9 bible approval | director | | director |
| habitat ids | `hab_dense_forest`, `hab_river_lake`, `hab_cave` | `data/habitats/` | none |

## R-ART-008: wording for the "Must not resemble" field
Add to the Beast brief template (`departments/DESIGN.md` §7 is not DES-owned, so DES uses this file until the director rules otherwise) and read it into all eight briefs:
> "'Must not resemble' means: avoid generic mascot styling and copies of existing creatures. It does not mean the Beast must look realistic. Charming, expressive faces are wanted; appeal comes from expression and posture, never from oversized eyes or baby proportions."

## R-ART-009: one combat personality per Beast, with visible features
Personality is presentation only: it changes no stat, card or rule. Labels: aggressive, defensive, agile, cunning, territorial, mysterious, powerful. Features come from each brief's existing idle/attack description; ART may refine.
| Beast | Personality | Visible combat features in a static battler plus shared effects |
|---|---|---|
| 01 PH_Sprigdeer | agile | alert ears forward, light balanced stance, leaf crest lifted |
| 02 PH_Mudhorn | territorial | head lowered, planted wide stance, mud-clumped shoulders |
| 03 PH_Hoodfang | aggressive | hood flared, coiled lunge posture, fangs bared with droplets |
| 04 PH_Sailback | agile | forward lean, sail stiffened, ready to sprint |
| 05 PH_Sparkeel | cunning | coiled body, narrowed eyes, sparks gathering along the back |
| 06 PH_Scalewall | defensive | low braced stance, plates tightened, tail curled in |
| 07 PH_Glimmerbat | mysterious | held back, wings half open, crystal glint, calm focused eyes |
| 08 PH_Stinkbloom | defensive | **faceless**: personality shows through petal posture (lifted and open when relaxed, clenched and lowered when guarding), thickness of the haze and vine tension; no face is required |
Where a battler is static, personality is carried by the pose of the single master and by the shared effects (hit flash, shake, the Guard cue), not by new animation clips (D-ART-015). The silhouettes already approved by the director do not change; the face and posture are redirected at the master stage only (ART's B-3 note for Mudhorn, Glimmerbat, Sailback).
## Briefs
The eight files `beast_briefs/beast_ph_01…08.md` still carry "preferred row" and rig/clip wording. Per D-ART-015 they should drop both and add this personality line; DES edits them after the director confirms DR-5/DR-6 (not done now, to avoid changing eight files before review).
