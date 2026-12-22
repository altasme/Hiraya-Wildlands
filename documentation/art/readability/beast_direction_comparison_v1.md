# Beast direction study: controlled comparison (ART, H-ART-0086)

Status: **VISUAL DIRECTION STUDY ONLY. Not approved, nothing replaced, no production asset touched, 0 credits.** Approved = the eight production battlers in `client/assets/beasts/` (unchanged). Study = the director's exaggeration sheet, stored as the reference `concepts/beast_direction/beast_exaggeration_study_sheet_v1.png` (copied from the director's upload; ART did not make it). Method: `make_beast_direction_comparison.py` (same 64 px method as `beast_readability_check_v1.md`; study cells cut from row 1 of the sheet, background removed by flood fill). Outputs: `beast_direction_comparison_all8_v1.png` (all eight, colour, silhouette, greyscale, element chips, approved above study), `beast_direction_comparison_priorities_v1.png` (the six priorities, large), `beast_direction_comparison_v1.json`.

## 1. Limits of this comparison (read first)
1. **Not like-for-like.** The study exists only as eight near-square thumbnail tiles on one sheet; every study Beast is fitted into a square frame (width/height 0.87 to 1.04), while the approved battlers keep their real aspect (0.67 to 1.95, for example Sailback 1.95). Fill and overlap numbers therefore partly measure the tile composition, not the design. Proportion changes cannot be judged from the sheet.
2. The sheet crops some study Beasts at the tile edge (Scalewall's front, Sprigdeer's tail). Silhouettes there are slightly clipped.
3. Study images are small (about 200 px). Details such as sparks and gear teeth are judged from the colour tile; the masks come from a cut-out, not from clean alpha.
4. ART review only: not seen in Godot, on a backdrop or on a device, and not signed by DES. All 64 px values are image pixels.
**Needed to make it a controlled comparison (0 credits):** the eight study images individually at full size with transparent or plain background, from the director's source. Until then treat the numbers as indicative.

## 2. 64 px results (approved to study)
| Check | Approved | Study | Reading |
|---|---|---|---|
| Mean pairwise silhouette overlap (IoU, 28 pairs) | 0.35 | 0.58 | **study silhouettes are more alike**, partly tile-composition (limit 1) |
| Worst pair | Mudhorn and Scalewall 0.60 | Mudhorn and Sailback 0.73 | |
| Mudhorn and Scalewall | 0.60 | **0.70** | **separation gets worse**: both are domed, right-facing, rock/plate humps |
| Fill of the 64 px box | 0.25 to 0.48 | 0.45 to 0.72 | study reads bigger and heavier |
| Fragmented at 64 px (connected parts) | all 1 | Sparkeel **8**, Hoodfang 2, Glimmerbat 2 | lightning and tongue break into fragments; thin-detail loss Sparkeel 4.8 % (highest) |
| Greyscale | readable, flat | readable, **more internal contrast** (gears, hood trim, sail ribs, petals) | study better in greyscale |
| Body colour matches the element (hue within 40 degrees) | 3 of 8 | 4 of 8 (Mudhorn, Sailback, Sparkeel, Glimmerbat) | Sailback improves (teal sail); Sprigdeer's leaves stronger (31 to 43 % of coloured pixels near Flora green) |
| Colour that drifts from the element | | Sparkeel, Glimmerbat (violet to magenta), Scalewall (orange against a grey accent) | see §4 |

## 3. Priority review (qualitative, from the large sheet)
| # | Beast | What the study changes | Keeps identity? | ART reading (PROPOSED) |
|---|---|---|---|---|
| 1 | Scalewall (Mecha) | Becomes an unmistakable machine: riveted steel and brass plates, central gear, pistons at the legs, segmented tail, orange glow in the joints, snarling head | **Yes for the director's new requirement**; no longer a pangolin or turtle in a shell | **Adopt the mechanical construction as the primary identity.** Do not adopt the dome: its silhouette is the same lump as Mudhorn's (0.70). Give it Mecha-only shape cues: stepped or flat-topped plates, upright pistons or an exhaust stack, angular wedge head, the segmented scorpion tail already in the study |
| 2 | Mudhorn vs Scalewall | Mudhorn becomes a roaring bear with a rock-and-moss hump and **loses its small horns** | Weaker: "Mudhorn" has no horn, the face moves from calm bovine to bear | Keep the approved horns and the lowered, planted head (DES personality: territorial); take only the rock hump and heavier shoulders. Separate from Scalewall by body: Mudhorn furred and rounded, Scalewall angular and low-slung |
| 3 | Hoodfang | Larger flared hood with gold trim, open-mouth fangs, thicker coils | Yes | **Adopt** (matches DES "aggressive: hood flared, fangs bared"). Keep the approved grey-green hood hues to avoid a third purple Beast (§4) |
| 4 | Sparkeel | Turns the eel into a horned, finned, dragon-like head with violet body and blue lightning | **Risk**: reads as a dragon, not an eel | Keep the eel body and head; adopt only the finned crest and arcs gathering along the back (DES "cunning: sparks along the back"). Keep lightning as shared VFX, not painted into the silhouette (it fragments at 64 px) |
| 5 | Glimmerbat | Angular spiked wing struts, long limbs, dragon-like face, magenta | Partly | Adopt the angular wing struts (stronger silhouette). Keep the bat face, ears and the crystal crest, and the violet |
| 6 | Stinkbloom | Larger layered petals with spots, a thick bulb, root legs, still faceless | Yes | **Adopt** (faceless is DES-confirmed; petals remain the shader mask target, masks would be redone) |
| | Sprigdeer, Sailback | Fuller leaf crest; much larger sail on a heavier body | Yes | Not a priority; the Sailback study would change body width and the S size class. Hold |
Rule for any adoption: it changes the **master art**, the masks, the anchors, the file sizes and the readability result, so it is a re-do of that Beast, not a filter.

## 4. Conflicts the director or DES must settle (ART does not resolve them)
1. **Mecha accent colour.** The style guide and this comparison use grey `#8E98A3` for Mecha; the direction asks for **orange** Mecha energy accents. Orange already belongs to Stinkbloom's flower and sits next to Terra's brown. Either the Mecha element colour changes (a UI-wide colour decision, DES + director) or orange stays a Scalewall-only accent on a grey element chip. (R-ART-028)
2. **DES brief for Scalewall** (`beast_briefs/beast_ph_06.md`, DES-owned, PROPOSED) says: "brushed steel grey, bronze rivets, no bright glow" and **"Must not resemble: a robot or golem with a glowing visor"**, inspiration pangolin. The new direction asks for a robot, steampunk machine with orange glow. The brief needs the director's ruling and a DES edit; ART edits nothing. (R-ART-028)
3. **Purple crowding in the study:** Hoodfang (violet), Sparkeel (violet head), Glimmerbat (magenta) are three purple Beasts, against two in the approved set, which weakens colour separation and the element-colour read (R-ART-027 is still open with DES).
4. **Pending approvals that touch this:** DR-5 (Beast personalities and visual restrictions, DES `art_answers_r_art_005_008_009.md`) and the static-battler documentation changes are not approved; DES personalities (aggressive Hoodfang, territorial Mudhorn, defensive Scalewall) are consistent with the study except where noted.
5. **Scale and layout:** an adopted Beast with a different aspect or width changes its battler file size and the Back-row cm figures. No scale, spacing or positioning change is authorised.

## 5. Recommendation
1. Keep all eight approved assets in production use. Nothing is replaced.
2. Approve **Scalewall only** as a candidate for a controlled redesign (the director's clarified requirement), with the Mudhorn separation as its acceptance test, after the colour (R-ART-028) and the brief conflict are ruled. Then one master, compared in this same sheet before it counts.
3. For Hoodfang, Glimmerbat, Stinkbloom: adopt individual features (hood and fangs, angular wing struts, layered petals) only if the director approves per Beast. Sparkeel and Mudhorn: take the limited features in §3 only.
4. Provide the individual study images at full size so the next comparison is like-for-like.
5. Credits: a redesign needs credits; nothing is spent. Cost line in `vs1_credit_estimate_v2.md` §4 (assumption, outside P0).
## 6. Not done
No new art, no recolour, no replacement, no integration, no device view, no DES sign-off, no ENG import check of the study.
