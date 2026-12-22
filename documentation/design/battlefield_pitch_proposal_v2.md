# R-ENG-015 / R-ENG-020: revised DES proposal v2 (spacious, overlap-free battlefield)

Owner: DES. Date: 2026-12-22. Status: **PROPOSED, not approved, not implemented.** Supersedes the first proposal (`battlefield_pitch_proposal.md`, kept as a record) after the director's review: L-1 and L-3(a) were **not approved**, and the director asked to prioritise visual separation and readability over making the current layout fit. **R-ENG-015 stays open.** Evidence is a DES model checked by an independent mask test; there is no client screenshot, no Windows run and no device result. Coordination with ENG and ART is requested (section 6); no reply is on record yet.

## 1. Acceptance requirements (director, 2026-12-22) and how DES measures them
| # | Requirement | Measure used in the model (PROPOSED values, ART to review) |
|--:|---|---|
| 1 | No visible Beast-to-Beast overlap | every pair of silhouettes at least **24 canvas px** apart (alpha mask test, same side) |
| 2 | No overlap of artwork with labels, HP bars, status indicators, target markers | silhouette at least **12 px** from each Beast's label stack, first badge row and marker; the marker sits **directly above its own Beast's head** (so a Class L Beast never covers its own marker) |
| 3 | No clipping at screen edges | silhouettes and labels at least **12 px** inside the edge; Front silhouettes at least **20 px** from the centre line |
| 4 | Preserve approved assets and size classes | no file changed; classes S 360 / M 420 / L 480 keep their ratios within every row |
| 5 | Breathing room | the gaps above; Back stays the highest and furthest out |
| 6 | Responsive layout or scaling allowed | explored: per-party spacing, depth-ratio change, uniform stage scale (display only) |

## 2. What the exploration found
Checked on all **512** Back/Mid/Front species combinations (8 Beasts, duplicates allowed because no rule forbids two of one species) by placing the real alpha masks and testing them directly (`battlefield_pitch/verify_render_v2.py`). Per-party spacing from silhouettes is used in every row below.
| Lever | 1640×720 (canvas 2460, phone floor applies) | 1920×1080 |
|---|---|---|
| Current rows 0.80/0.64/0.52, k = 1 | **412 / 512** clean (284 of 336 distinct-species parties) | **150 / 512** (86 of 336) |
| Rows 0.64/0.58/0.52, k = 1 | 505 / 512; all 336 distinct-species parties | 252 / 512 at k = 1 (165 of 336) |
| Rows 0.56/0.54/0.52, k = 1 | **512 / 512** | 345 / 512 at k = 1 (241 of 336); **512 / 512 with per-party k from 0.75** (median 1.00) |
| Rows 0.64/0.58/0.52 + stage scale k per party (1.0 down to 0.5) | not allowed on the phone (below) | **512 / 512**, k from 0.70, median 0.95 |
Facts that drive this: the wide Beasts (Sailback 718 px, Glimmerbat 693, Scalewall 668, Sparkeel 509, Mudhorn 582) cannot sit within three rows at 0.8/0.64/0.52 without touching on screens this narrow; a different feet line changes little (0.97/0.88/0.79 is marginally best). A larger vertical stagger does not help because every Beast is taller than the step between rows.
**Phone constraint:** the Back row is at the hard floor of `battlefield_scale.md` A1 (Class S Back 1.2 cm; 187 canvas px at 0.52). So on a phone the **Back row and the stage scale cannot be reduced**; only Front and Mid can, and k stays 1.0. On a desktop there is no such floor (a 1920×1080 monitor shows the same Beast several times larger in centimetres), so a stage scale below 1.0 is available there.

## 3. Revised proposal (PROPOSED)
1. **Feet lines** (share of usable stage height): Front 0.97 · Mid 0.88 · Back 0.79.
2. **Per-party spacing:** the distance of each row from the centre line is computed at battle start from the silhouettes of the three actual Beasts (their ART `ground x` anchors and an extent table by height band, produced from the alpha at load or delivered by ART) so that the gaps in section 1 hold. No fixed column shares.
3. **Anchors:** ART `ground x` (Glimmerbat 0.60, hover 60 px at 1080p); label stack, badge row and marker centred on the feet. Label column width fixed to the text need (203 px at 1920, 262 px at 2460).
4. **Depth ratios (PROPOSED, needs a director decision):** two sets were verified.
   - **V2-a rows 0.64 / 0.58 / 0.52:** keeps some size depth. Phone: all 336 distinct-species parties clean; **7 parties with two or more Sailbacks (or three Glimmerbats) remain unfit** (04/04/04, 04/04/06, 04/06/04, 06/04/04, 06/04/06, 07/04/04, 07/07/07 as Back/Mid/Front); for them the achievable silhouette gap is 10, 2 or 0 px, and three Sailbacks cannot be separated at all.
   - **V2-b rows 0.56 / 0.54 / 0.52:** almost flat; depth is shown by the feet lines, draw order and a ground shadow. Phone: **512 / 512 clean**. Cost: Front Beasts are shown 30 % smaller than now on the phone (Class L Front 269 px against 384; about 1.75 cm on the Redmi 14C at the nominal density), Mid 16 % smaller.
5. **Desktop stage scale k:** per battle, the largest k from 1.0 down in steps of 0.05 that satisfies the gaps (display only, art untouched); never below 0.5; on the phone k is 1.0 by the A1 floor. On 1920×1080 the minimum is 0.70 (about three wide Beasts) and the median 0.95. At k = 0.70 a Class L Front shows 215 px high (0.64 rows) against 384 now.
6. **What does not change:** formation, targeting, rows, combat rules, the asset files, the class sizes.

## 4. Before-and-after models (worst-case parties; DES model, not client screenshots)
Folders: `battlefield_pitch/mockups_v2/` (rows V2-a, both resolutions) and `battlefield_pitch/mockups_v2b/` (rows V2-b, phone). Each JPEG shows the **current layout above and the proposal below**, player and foe side. Parties (Back/Mid/Front): A Sailback/Stinkbloom/Glimmerbat (Class L in Front and Mid), B Sailback/Scalewall/Glimmerbat (hardest distinct-species party), C Mudhorn/Scalewall/Sailback (widest), D three Sailbacks (duplicate extreme; V2-a on the phone is drawn as the residual, V2-b resolves it).
| Party | 1920×1080 (V2-a) | 1640×720 (V2-a) | 1640×720 (V2-b) |
|---|---|---|---|
| A | k 0.85, clean | k 1.0, clean | clean |
| B | k 0.75, clean | k 1.0, clean | clean |
| C | k 0.75, clean | k 1.0, clean | clean |
| D | k 0.70, clean | **does not fit** (residual) | clean |
What the images still cannot show: motion (hover bob, attacks, recoil), the real fonts, the real stage art.

## 5. Costs and risks (stated plainly)
- Beasts are shown **smaller**: Front on the phone 20 % (V2-a) or 30 % (V2-b), on a desktop up to 30 % for wide parties. ART should judge whether the Beasts still read as "immediately recognizable" and whether depth survives without a large size step.
- A flatter depth cue makes the three rows read as one line; the feet-line step is 0.09–0.10 of the stage height.
- Per-party spacing makes Beasts shift between battles; consistent only within a battle.
- Large unused space above the Beasts on desktop remains (the stage height is not used); a different composition (for example the foe formation higher on the screen) is **not** modelled and would be a larger design change for the director.
- All gap values are DES proposals with no human test.

## 6. Coordination requested (no replies yet)
- **ENG:** can the client compute spacing and k from silhouette extents at battle start (alpha profile at load or a data table per Beast)? Does the stage scale k interact with `UiScale`, tap areas and the card dock? Which text widths and label heights does the real client produce on the device? Can the existing overlap script test requirement 1 (silhouette gap) as well as zones? Effort estimate and files touched.
- **ART:** review the visual spacing (24 / 12 / 12 / 20 px), the proposed depth ratios and whether the Beasts stay recognizable at them, the ground anchors (my alpha measure differs from the published table by up to 0.05, e.g. Sprigdeer 0.65 against 0.63), a footprint/extent table or per-Beast ground shadow if useful, and the Glimmerbat hover.
Entries were written in `handoff/engineering.md` and `handoff/art.md` ("From DES", D-DES-007).

## 7. Decisions needed from the director
| # | Decision | DES recommendation |
|---|---|---|
| M-1 | Depth-ratio set for the phone: V2-a (0.64/0.58/0.52, 7 duplicate-heavy parties left) or V2-b (0.56/0.54/0.52, all clean), or another | V2-b if "no overlap, ever" is binding; V2-a if depth matters more and the 7 parties may be handled separately |
| M-2 | Accept desktop stage scale k from 0.70 to 1.0 per party (smaller Beasts for wide parties) | accept; it is the only lever that keeps every party clean without cropping |
| M-3 | If V2-a: rule for the 7 residual parties (relax the 24 px gap down to what fits, or the flat rows only for those parties) | V2-b makes this moot |
| M-4 | Confirm that same-species duplicates in one party are possible (DES found no rule forbidding it) and must be supported | treat as possible |
| M-5 | Whether to explore a different stage composition (outside this proposal) to use the empty height on desktop | optional, later |

## 8. How to reproduce, limits, not done
`battlefield_pitch/pitch_v2.py` (extent model), `verify_render_v2.py` (independent mask test and the images), results in `pitch_results_v2.txt` and `pitch_results_v2b_phone.txt`. Limits: half-resolution masks, alpha > 8, canvas sizes from ENG's review logs, labels modelled as rectangles, no animation, a 2 px rounding allowance, DES gap values unvalidated.
Not done: any client change, real screenshots, Windows or Android runs, ENG/ART replies, director decisions M-1…M-5, closing R-ENG-015.
