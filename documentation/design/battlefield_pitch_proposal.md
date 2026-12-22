# R-ENG-015 / R-ENG-020: DES layout proposal for the wider battlefield pitch (Option 1)

Owner: DES. Date: 2026-12-22. Status: **SUPERSEDED as the DES proposal by `battlefield_pitch_proposal_v2.md` on 2026-12-22 (the director did not approve L-1 or L-3(a) and asked for no overlap, no clipping and more breathing room); kept unchanged as a record; do not implement.** Original status: **director decision recorded (Option 1, D-DES-051); this layout is a DES PROPOSAL for director review and is not approved**. ENG implements and tests; **R-ENG-015 stays open until the director has reviewed the result.** Evidence below is a **DES model** computed from the approved battler PNGs and ENG's measured review logs. It is **not** a client screenshot, **not** a Windows run and **not** a device result. Android physical-device verification remains outstanding.
Boundaries kept: no Beast asset shrunk, row scales 0.8 / 0.64 / 0.52 and Class sizes S 360 / M 420 / L 480 unchanged, Front/Mid/Back rows and every formation and combat rule unchanged, no other formation change.

## 1. What the model shows (read this first)
| Stage (canvas) | Result of Option 1 (pitch only, no shrink) |
|---|---|
| **1640×720 phone aspect (canvas 2460 px wide)** | **Works.** One fixed pitch keeps every label, HP bar, info line, first badge row and target marker clear for **all 512** species combinations (8 Beasts in each of Back/Mid/Front, duplicates allowed). Cost: the outer tail of the widest Back Beast can be cut by the screen edge by up to **93 px** (Sailback; 9 of 512 combinations stay cut even with a per-party pitch) |
| **1920×1080 desktop (canvas 1920 px wide)** | **Cannot be fully met by pitch alone.** The worst case needs the Back label at 1000 px from the centre line; only 858 px exist. With a per-party pitch **424 of 512** combinations are fully clear (344 with the Back sprite uncut). The rest (mostly Glimmerbat or Scalewall in Front, with Mudhorn/Sailback/Scalewall behind) cannot be cleared without shrinking Beasts or changing the rule for where the label sits, both outside this approval |
Why: the wide Beasts reach far toward the next row once ART's ground-x anchors put the feet at the label (Sailback 0.72, Sparkeel 0.71). Largest reach over the next row's label zone: Scalewall 313 px, Glimmerbat 292–298, Sailback 243–283, Sparkeel 76–248, Mudhorn 215–247 (`battlefield_pitch/pitch_results_v1.txt`).

## 2. Answers to the joint request
**1. Proposed spacing and vertical positioning (PROPOSED)**
| Item | Value |
|---|---|
| Foot (ART `ground x`) distance from the centre line, **canvas px, not a share of width** | Front **222** · Mid **671** · Back **1059** (valid for canvas ≥ 2380 px wide; 1640×720 gives 2460). Scales with sprites, not with the screen |
| Feet lines (share of usable stage height) | Front **0.97** · Mid **0.90** · Back **0.83** (today 0.97 / 0.86 / 0.76). A smaller step than today **clears more combinations** (the model: 22 more at 1920); Back stays higher and drawn behind, so depth is still shown by position, scale and draw order |
| Anchor | each Beast's **ground x** from `documentation/art/battler_anchor_spec.md` (Glimmerbat 0.60 with the 60 px hover at 1080p). The label stack, HP bar, info line, badge row and target marker are centred on **the feet anchor** (today on the image centre) |
| Label column width | fixed to the text need (current: 203 px at 1920, 262 px at 2460), **not** derived from the pitch (ENG's `min(380, gap − 8)` would widen the protected zone) |
| Scale `k` | stays 1.0 on both test resolutions (model; ENG confirms in the client) |
Optional second step (still Option 1, data-driven): compute the pitch **per party** from each Beast's silhouette reach (alpha profile) with the same clearance rule; on 1640×720 this keeps the Back sprite uncut in 503/512 combinations. DES supports it if the fixed pitch's 93 px tail cut is judged unacceptable.

**2. How information stays unobstructed (requirements for ENG to meet and test)**
- R1 A nearer Beast's sprite **never contains an opaque pixel** inside the protected zone of a farther Beast: label, HP bar, info line, first status-badge row (`Strip`), target marker band (tolerance: 1 % of the zone area for alpha fringe).
- R2 The target marker band sits **above the tallest art of the row, computed from Class L (480 px) plus the 8 px image padding**, so no Beast covers its own marker. Today the art area is sized from 440 (KI-ENG-054) and the model shows an own-marker overlap of up to 17–23 % in 192–384 of 1536 placements.
- R3 Draw order stays Front over Mid over Back; labels belong to their slot (no change to targeting order).
- R4 At most 25 % of the smaller Beast's silhouette hidden by a nearer Beast (battlefield_scale A3.1): model worst case with the proposed phone layout **10 %**.
- R5 Head and element/identity feature stay on screen; **sprites may not cross the centre line** (model: no crossings).
- R6 Hit areas: each Beast keeps its whole-rig inspection button and a tap area of at least 48 dp not covered by a nearer Beast (A3.5); target selection and every interaction work unchanged.
- R7 Motion (hover bob 6 px, attack nudge, recoil) is not modelled; ENG checks the clearance at the extremes of those movements.

**3. Size classes preserved.** Yes. No asset or scale change: Class L Glimmerbat and Stinkbloom stay at 480 px at row scale, S Sprigdeer/Sailback 360, M the rest. The proposal changes only column distances, feet lines, anchor point and the art-area/marker sizing.

**4. Screenshots.** DES model renderings (not client screenshots) with representative and worst-case Beasts in all three rows, current layout against proposed, on both resolutions: `documentation/design/battlefield_pitch/mockups/` (six JPEGs: triples A Sailback/Stinkbloom/Glimmerbat = Class L in Front and Mid, B Stinkbloom/Scalewall/Glimmerbat = the hardest, C Mudhorn/Scalewall/Sailback = the widest). In the 1920 images the proposal is drawn with the per-party pitch limited by the screen, so the **residual overlap is visible, not hidden**. ENG must supply the real client before/after screenshots.

**5. Windows and Android.** Nothing from DES beyond the model. Windows exe has never been run; Redmi 14C not tested. ENG reports implementation and test results separately; physical-device verification stays outstanding.

## 3. Test matrix ENG should use (director item 6: not only Sprigdeer and Mudhorn)
At **1640×720 and 1920×1080**, before and after, player and foe side, Back/Mid/Front:
- the eight rotations (every Beast in every row once): 01/04/06 · 02/05/07 · 03/06/08 · 04/07/01 · 05/08/02 · 06/01/03 · 07/02/04 · 08/03/05 (Front/Mid/Back = first/second/third)
- plus the three named triples: **A** Glimmerbat/Stinkbloom/Sailback, **B** Glimmerbat/Scalewall/Stinkbloom, **C** Sailback/Scalewall/Mudhorn
- pass rule: R1 measured with ENG's existing overlap script (zero covered label/HP/badge/marker area in the proposed layout on 1640×720); report every case that does not pass, with its percentage, on 1920×1080.

## 4. Decisions needed from the director
| # | Decision | DES recommendation |
|---|---|---|
| L-1 | Confirm the layout in section 2 for the **phone aspect** (fixed pitch 222/671/1059 px, feet lines .97/.90/.83, ground-x anchors, Class L marker band) | confirm; Redmi 14C and the Windows 1640×720 window are the real targets |
| L-2 | The Back sprite's outer tail may be cut by the screen edge by up to 93 px in the worst phone case (9 of 512 combinations remain cut per party) | accept for VS-1 now; per-party pitch later if the device test shows it matters |
| L-3 | **1920×1080 residual** (about 17 % of the 512 combinations not fully clear, 33 % with the Back uncut). Options: (a) accept on desktop (desktop is a test/dev surface, the phone is the target) and mark it a known issue; (b) draw the **label stack of the covered Beast above the sprites** for the residual cases only (this is Option (c) of R-ENG-020, **not** authorized by the Option 1 approval); (c) a wider desktop stage (only ultra-wide windows) | (a) for VS-1, (b) if desktop must meet A3.3 fully; DES applies nothing |
| L-4 | The model's anchors differ from ART's published fractions by up to 0.05 (e.g. Sprigdeer 0.65 against 0.63); ENG should use ART's table, and ART should re-confirm it against the approved files | ENG/ART to settle; the effect on the numbers is small |

## 5. How this was produced, and limits
Scripts (read only on the client, run with `python3 -I`): `battlefield_pitch/pitch_model.py` (raster check of 512 combinations: nearer sprite pixels inside protected zones, hidden share, edge cut, centre crossing), `pitch_requirements.py` (reach table, fixed envelope, per-party spacing; output `pitch_results_v1.txt`), `render_mockups.py`. Assumptions: ENG's slot structure from its review logs (`documentation/review/art_review/review_*.log`: stage 1920 px wide with usable height about 776, canvas 2460×1080 for 1640×720 with usable height about 742), label/HP/info stack heights from those logs, half-resolution raster with alpha > 8, 6 px margin, the marker band position is an estimate, duplicates of one species allowed, the foe side is the mirror of the player side, no animation. These are model values until ENG's client run confirms them.

## 6. Not done
Client change (ENG), real screenshots (ENG), Windows or Android runs, the per-party pitch implementation, any change to ART's anchor table, closing R-ENG-015 (director), Glimmerbat hover and bob verification.
