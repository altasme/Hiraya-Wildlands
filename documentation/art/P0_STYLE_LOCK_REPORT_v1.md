# P0 Style Lock — Report v1 (ART, 2026-12-22, H-ART-0148)

Director authorisation: P0 only, max 5 credits, three samples (home, vegetation, street props), same camera/scale/light/palette, shown at gameplay scale with a player reference. No P1/P2/P3, no full map, no footprint assumed approved. **Stopped for review.**
**Spend: 4 credits (cap 5). 1 credit left unused in the P0 cap. Credits remaining about 132.** Ledger: `documentation/art/source/p0_style_lock/ledger.json` (4 jobs, each debited 1).
Status vocabulary: produced / keyed and cut / composited for review. **Not imported into Godot, not integrated, not visually validated by the director.**

## 1. Camera specification (corrected per director; supersedes my §3 "camera")
Stardew-inspired **three-quarter top-down** gameplay perspective (same spatial readability), rendered as smooth premium painted 2D. Not pixel art, not Stardew's exact style. Tops and fronts visible, no vanishing-point convergence. Recorded as D-ART-081 (DIRECTOR direction).

## 2. What was generated
| Job | Content | Result |
|---|---|---|
| P0_HOME | modern box home | **Rejected: came back as an isometric corner view** (two walls at 30 degrees). Wrong camera for this game. Kept on disk as evidence, not used. |
| P0_HOME_R1 | same home, prompt corrected to front-facing | **Accepted as the sample.** |
| P0_VEG | tree (3x4.5 units), flowering shrub, berry bush, grass clump, wildflowers | usable, one sheet |
| P0_PROPS | lamp post with teal leaf banner, bench, flower planter, notice board | usable, one sheet |
Prompts are in `gen_p0.py` (no franchise names; shared STYLE/CAMERA/LIGHT/PALETTE block). Raw sheets, keyed cut sprites (`cut/`), and scripts are under `documentation/art/source/p0_style_lock/`.

## 3. Review images (`documentation/art/overworld/p0_style_lock/`)
- `p0_gameplay_scale_1920x1080.png` — the samples in a 17x9-tile gameplay view (1920x1080), with **two placeholder Tamer frames (96x144) for scale**. Ground = Stage A stand-in grass and road, not new art.
- `p0_scale_lineup.png` — every sample at **1:1 logical scale** (1 tick = 1 tile = 64 px) with the placeholder Tamer.
- `p0_metrics.json` — sizes.

## 4. My honest assessment (director's eye decides)
**Works:** the family reads as one set: same warm top-left light, rich saturated greens, warm gold windows, teal accent, painterly texture; the home reads clearly modern box-style; props and planting give the busy, welcoming character of the reference; flowers at the base ground the building.
**Problems I see:**
1. **Camera mismatch inside the set.** The props, tree and shrubs are seen from about 40 to 50 degrees (you see the bench seat, the planter top). The home is nearly **front-on** (roof plane shows as a thin band; the retry fixed the corner view but overcorrected). Next to the props the home reads as a flatter elevation. This is the main P0 finding; it needs a prompt or processing answer (a stronger roof plane) before P1.
2. **Rendering reads smooth-digital/glossy, partly like a 3D render** (home glass, solar panels) rather than hand-painted. It is polished, but may be too "clean/vector-glossy" compared with painted brush texture. Your call whether this is the premium painted target.
3. **Scale:** with the reference's proportions (home height 2.7x the Tamer frame), the door comes out about 0.6x Tamer height, so the Tamer looks too tall for the door. The `home_alt` in the line-up (home 3.45x Tamer) makes the door equal Tamer height. I need a decision (doors are in your reference smaller than characters; players usually want door >= character).
4. **The placeholder Tamer is a different style** (flat grey, outlined), so the "belongs in the same game" judgement is partly blocked until a painted Tamer exists. This is the known character-art mismatch, not a P0 failure.
5. Ground in the composite is the old Stage A stand-in (clover-heavy), busier than the new style would want.
6. Unmeasured: variation (only one home design), repeatability of the style across sheets, and whether front-facing is reproducible for the Tamer Center (large).
7. Retry cost: 1 of 4 jobs was a rejection (retry factor 4/3 = 1.33 on this tiny sample; not enough to measure the factor).

## 5. Decisions needed from the director
- Approve or reject this look as the style lock; or ask a P0 retry (1 credit remains in the cap; any further spend needs your authorisation).
- Camera: accept home front-on plus props at 45 degrees, or require a stronger roof angle on buildings.
- Door versus Tamer scale ratio.
- Whether the glossier "polished" rendering is acceptable or you want a more textured painted finish.

## 6. Not done
No P1/P2/P3. No footprint assumed or requested. Nothing imported to Godot, no JSON, no map, no DES or ENG changes. Checker retarget and palette lock not done (they wait for style approval). The generated files are not yet in `_licenses.md` (they are source/review files, not shipped assets).

---
# Addendum A (H-ART-0149): camera clarification and building retry R2 (the last P0 credit)
Director clarified: buildings stay **front-facing** (entrance, windows, balcony and roof seen directly), no isometric corner view, no prominent side walls; roof and ground surfaces still show three-quarter depth; one camera convention for every asset; keep modern box homes; reduce glossy 3D-render look; believable player-to-building proportions, no arbitrary door/home scale changes; the grey placeholder Tamer is not the quality benchmark. P0 is **not** approved as the final style lock.
**Convention I applied (PROPOSED, to confirm):** vertical objects are drawn front-on; their top surfaces are visible at the three-quarter angle (roof band about one quarter of building height; bench seat, planter top, tree canopy from above). Ground is orthogonal top-down.
**Job P0_HOME_R2** (1 credit, ledger now **5 of 5, cap reached; credits remaining about 131**): prompt added the strict front-facing rule, a visible flat roof surface with parapet, and a matte gouache/watercolour finish with no gloss. Result vs R1: no side walls; a clearly visible roof surface and parapet (about 25% of height); matte painted stucco and timber, painted window glow instead of glossy glass; window boxes and richer planting. Files: `cut/p0_home.png` (R2), `cut/p0_home_r1_previous.png`.
**Review images (regenerated):** `p0_gameplay_scale_1920x1080.png` (R2 home with the existing tree and props, two placeholder Tamer frames) and `p0_scale_lineup.png` (R1, R2 at the door rule, R2 at the reference ratio, tree, props, Tamer, 1:1).
**Scale rule used (derived, not arbitrary):** door height = 1.05 x the Tamer figure's visible height (the door-to-Tamer relation is what a player judges). Consequence: the home is about 505x494 logical px (about 7.9 x 7.7 tiles), much larger than the 5x3 footprint ask and larger than the reference ratio (the reference home is about 2.7x a person, but my generated door is only about 25% of facade height, so the door rule forces a tall home). The line-up also shows R2 at the reference ratio, where the door is about 0.7x the Tamer.
**Honest assessment:** improved: front-facing, roof depth, matte painted feel. Still: (1) finish remains smooth-digital rather than visibly brush-painted (less glossy, but not hand-painted); balcony glass and solar panels are still slightly glossy; (2) at believable door scale the home dominates a 9-tile-tall view (roof clipped at the 1080 top before I shifted the composite down 175 px), so real homes need **larger doors and fewer visible storeys in the prompt** (door about 35% of height) to be about 5 to 6 tiles; (3) tree and props are now small next to the home and would need a scale pass in P1; (4) tree, shrubs and props are unchanged and still at a slightly steeper angle than the home; (5) placeholder Tamer is not a benchmark. One home design only, repeatability untested.
**Next (not started, awaiting you):** approve or reject R2 as the building treatment. P1 not authorised. No credits remain in the P0 authorisation.
