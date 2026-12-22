# P1a Finish Calibration — Report v1 (ART, 2026-12-22, H-ART-0153)
Authorised: P1a only, 3 prompt variants of the R2 / Option B home, expected 3 credits, hard cap 5; stop and report. **Spent 3 credits (cap 5; 2 unused). Credits remaining about 128.** P1b, P1c and P1d not started. No filter was applied to any variant. Status: produced, keyed and cut, composited for review; **not** imported, integrated or director-validated.
Ledger: `documentation/art/source/p1a_finish_calibration/ledger.json` (3 jobs, 1 credit each). Prompts: `gen_p1a.py`. Raw sheets, cut sprites: same folder.

## 1. What was generated (same brief, three painting-medium wordings)
All three share: front-facing facade, no side walls, flat roof surface visible with parapet, low box home of one and a half storeys, door about 38% of building height, timber upper box, white stucco ground floor, warm gold windows, planter boxes and flowers, upper-left light, no "polished/professional/clean" vocabulary.
| Variant | Medium wording | Look at 100% |
|---|---|---|
| V1 | opaque gouache, directional brush strokes, dry-brush edges, paper grain | clean, readable, brush texture subtle; timber and stucco show faint strokes; most "illustration-like" |
| V2 | thick oil painting, bristle strokes, palette-knife and impasto ridges, canvas weave | **most visibly hand-painted**: ridged stucco, streaked timber, painterly foliage; some white blotches on the stucco read as dirt or patches; glass glow is painted not glossy (specular 0.4%) |
| V3 | storybook gouache with coloured-pencil hatching on textured paper | between V1 and V2; soft hatching; a little more glass shine (2.1%) |

## 2. Review images (`documentation/art/overworld/p1a_finish_calibration/`)
- `p1a_detail_100pct_vs_R2.png` — door, window and wall of R2, V1, V2, V3 at 100% of the gameplay-scale view (same scale).
- `p1a_V{1,2,3}_door_gameplay_scale_1920x1080.png` — each home in the 17x9-tile view at **door-rule scale** (door 1.1 x Tamer), with the existing tree and lamp and the placeholder Tamer.
- `p1a_V{1,2,3}_w6_gameplay_scale_1920x1080.png` — each at the ordered 6-tile width (shows that the door is then too small).
- `p1a_metrics.json`. Script `source/p1a_finish_calibration/compose_p1a.py`.
Ground, tree and lamp are existing stand-ins (not part of the test); the Tamer is the grey placeholder.

## 3. Findings (honest)
1. **Finish:** all three are visibly less smooth than R2, and V2 reads clearly as paint (stucco ridges, timber streaks). None is fully hand-painted: window glow, foliage and metal frames still show digital smoothness. Proxy numbers (mid-frequency texture energy): R2 13.7; V1 16.0; V2 16.7; V3 16.6, i.e. only about +17 to +22%. The proxy is crude and your eye decides.
2. **Readability:** V1 is the clearest at gameplay scale; V2 stays readable (door, windows, roof) but its heavy stucco texture and white blotches could be tiring when repeated across several homes and could fight with ground textures.
3. **Camera:** 3 of 3 came back front-facing with a visible roof surface, no corner views (the strict wording works).
4. **Aspect/scale — needs correction:** Option B asks for about 6 wide x 5.5 tall. The three results are about **1.5:1 wide**. At door-rule scale (door 1.1 x Tamer) they are **5.5 tiles tall, which matches**, but **8.4 to 8.9 tiles wide, not 6**. Forced to 6 wide, they are only about 3.8 tiles tall and the door is only about 0.77 x Tamer. A prompt that asks for a nearly square facade (about 1.1:1, narrower massing) would need another generation (not authorised).
5. **Repeatability:** the three variants share one architectural language (timber upper box, white stucco, teal pots, window boxes), which is promising; only one brief was tested.
6. Retry factor for buildings on this brief: 1.0 (3 of 3 usable as camera and architecture; finish is the open question).
7. Door-to-Tamer values in the metrics file are an estimate (door fraction about 0.375 of height measured by eye).

## 4. Recommendation (for your decision)
- Preferred finish direction for the next gate: **V2 (oil)**, with the impasto blotches and heavy stucco texture toned down in the prompt, and V1's readability as the fallback; combine "oil brush strokes" with "calm flat wall areas" wording. This is a recommendation, not an approval.
- Fix the aspect with a prompt that fixes the facade ratio and names the door size; this is part of P1b if you authorise it.
- If none of these is hand-painted enough, a 2-credit remainder of the P1a cap could test one further variant of the winning wording (needs your explicit authorisation); otherwise I stop here.

## 5. Not done
P1b, P1c, P1d; no DES footprint or map assumption; no ENG work; no integration. The zero-credit filter was not used. The handoff drafts remain uncommitted.
