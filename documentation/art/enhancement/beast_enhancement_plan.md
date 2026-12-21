# Beast enhancement (client feedback) — representative probe and plan (H-ART-0061, PROPOSED)

Client request: make existing Beasts more premium (anatomy, texture, lighting, face, materials, colour, collectible polish) **without redesigning** them. Representative Beast: **Mudhorn (beast_ph_02)**, because it has the most material variety (fur, mud, stone, horn, hoof) and the earth accents. **0 credits spent (55/250 used, 195 left); no vendor cost authorised.**

## 1. What was done (zero credits, non-generative)
`enhance_local_probe.py` -> `probe_mudhorn_compare.png` (before/after) and `probe_mudhorn_local_v1.png` (2x upscale of the approved battler, 590x872). It applies: relighting from the upper left, local contrast, fur grain, warm rim light, cool shadows, small saturation lift. The approved battler file is **not modified**.

## 2. Honest assessment
- Visible gain: warmer rim light along the back and horns, stronger form shading, slightly richer fur and shadows.
- **Not achievable with local processing:** anatomy and proportion refinement, a more expressive face, new texture detail, species-specific detail, material definition (mud vs stone vs horn stay as painted). The face and silhouette are identical by construction.
- The source is only 436 px tall (master is 1024x768), so any finer detail has to be painted by a generator or an artist; upscaling adds none. Result: **this probe is a lighting pass, not the premium upgrade the client asked for.** Also the rim is a slightly harsh yellow edge; it needs softening.
- Not tested: in Godot, on the battlefield, on Android, at battle size (the lighting gain is small when the Beast is 160-240 px).

## 3. Proposed route to real enhancement (needs approval; costs NOT approved)
| Step | Method | Credits (estimate, unverified) |
|---|---|---|
| A | Image-to-image / reference-guided regeneration of the approved master M1 at 1536x1152, prompt locks identity, element, silhouette and palette; richer fur, stone and horn materials, refined eyes | 3 (1 + 2 retries) for Mudhorn |
| B | Director reviews before/after; identity check against M1 (horn shape, shoulder mud mound, pale chest, ear, tail tuft) | 0 |
| C | Local cleanup: background removal, battler/portrait/card rebuild at the same filenames (card RGBA 512x720, portrait 512x512) | 0 |
| D | Roll-out to the other 7 only after approval, ~3 credits each = ~21 | 21 |
Risk: the generator may drift from the approved identity (it did on earlier re-rolls for Scalewall and Stinkbloom). That is why the first test is one Beast with a hard cap. I have not verified that the API supports image-conditioned generation; the first job would verify that, and if it does not, the route changes (alternative: director-supplied paint-over or an outside illustrator, cost TBD).
**Request: approve up to 3 credits for the Mudhorn probe only.**

## 4. Preserved / constraints
Identity, element (earth), silhouette, painted 2D (no pixel art), size class and anchors (battler_anchor_spec) stay. Any new file replaces the old one only after director approval; the existing approved assets stay untouched until then. Cultural/originality rules unchanged.

## 7. Result of the approved Mudhorn probe (H-ART-0062)
Director approved up to 3 credits; **1 used (job f720cc72-af26-41bc-9fc3-d19e239f05f1, 1536x1152, reference = approved master M1), 2 unused. Total 56 of 250 used, 194 left.** Image-conditioned generation works at 1536x1152 for 1 credit (verified). Files in `documentation/art/enhancement/mudhorn/`: `J1.png` (raw, magenta background), `mudhorn_enh_j1_cutout.png` (1433x1044, local chroma key), `cmp_J1_clean.png` (approved vs enhanced), `cmp_J1.png`; script `prompts/enh01_mudhorn_gen.py`.
- **Improved:** individually rendered fur and a clearer chest ruff, defined shoulder/foreleg/hock structure, chipped stones and ridged horn materials, hooves with split and texture, tail tuft, warm rim light, a more detailed brow and eye.
- **Preserved:** earth element, mud-and-stone mound, pale chest, ear, brown palette, side view facing right.
- **Drift to review (identity risk):** horns are longer, thinner and curve up (the approved horns are short and blunt, which is a distinguishing feature); legs are longer and slimmer; the body is a little more upright; the rendering is more detailed than the storybook style in the approved style guide (this is what the client asked for, but the style guide would need a change proposal if adopted for the roster).
- **Technical flaws:** a faint magenta fringe remains on thin fur edges and in the rear-leg gap; the cutout needs a cleanup; it is 1433x1044 so the size class (battler height) must be rebuilt; no portrait/card/battler rebuilt; nothing tested in Godot.
- **Not replaced:** the approved battler, portrait and card are unchanged.
- Decision needed: (a) accept this as the enhancement direction, (b) accept it but with the horns and legs restored to the approved shape (one retry, 1 credit, prompt tweak), or (c) reject.

## 8. Direction-reference pass (H-ART-0063)
Director supplied a direction image (`enhancement/mudhorn/direction_ref.png`) and said: follow it, keep the horns and the bulk. One job, 2 reference images (approved master + direction), 1536x1152: **job e0730746-f9a2-4a74-b937-9e96cb9ff2c2, 1 credit. Credits: 57 of 250 used, 193 left; the 3-credit approval is 2 of 3 used, 1 unused.** Files: `J2.png` (raw), `mudhorn_enh_j2_cutout.png` (1477x1096, local key incl. enclosed pockets, no magenta visible at 50% view), `cmp_J2.png` (approved vs J2); script `prompts/enh01_mudhorn_gen2.py`.
- **Kept (fixes the J1 drift):** short blunt horns, heavy bulk and thick short legs, mound with stones, pale chest, ear, brown palette, side view.
- **Added from the direction (PROPOSED new identity details, need approval):** moss and vines with leaves on the shoulder mound (earth/nature accent; the approved design had bare mud), diamond fur markings on flanks and legs, layered flowing fur, orange-gold rim light, rocky ridged hooves. Face is more detailed with a stern eye, similar to the approved expression.
- **Checks still open:** this is more detailed than the approved storybook style (needs a style-guide change proposal if adopted); fur silhouette is more ragged, so battle-size readability at 160-240 px and Android needs a test; cutout edges only viewed on ivory, not on the battle background; size class and anchors (rebuild battler/portrait/card) not done; nothing in Godot.
- Approved assets still unchanged.

## 9. Roster pass: Beasts 01, 03-08 (H-ART-0065) — CANDIDATES, not yet applied
Director: "Improve the others as well." One generation per Beast, no retries, 1536x1152, references = approved master + Mudhorn v2 as a rendering-quality example only (script `prompts/enh02_roster_gen.py`). **7 credits: 64 of 250 used, 186 left.** Candidates in `enhancement/roster/` (`enh_<id>.png` keyed cutouts, `raw_<id>.png`, `cmp_all.png` approved vs enhanced, `jobs_<id>.json`). **The approved battler/portrait/card files of these seven Beasts are NOT replaced**; Mudhorn is the only one applied.
| Beast | Identity kept | Drift / risk | Verdict (ART, unverified) |
|---|---|---|---|
| 01 Sprigdeer | deer, leaf crest, leaf-fan tail, tan coat, cream chest | leaves larger and fuller; legs a bit sturdier | good candidate |
| 03 Hoodfang | hood, purple/green edges, coil, slate body | hood slightly narrower, coil heavier | good candidate |
| 04 Sailback | teal striped sail, olive mottled body, tail | sail taller, tail tip finned, stance slightly different | good candidate, check size class |
| 05 Sparkeel | slate body, gold and white-blue accents, open arch | arch is more open and larger, body thicker | acceptable; silhouette changed, needs review |
| 06 Scalewall | copper/grey plates, curled tail, stubby legs | plate layout simplified a little | good candidate |
| 07 Glimmerbat | purple wings, cyan crystals, crest, ears | wings wider and more tattered, feet changed | acceptable, check wing size |
| 08 Stinkbloom | flower, leafy body | **pose changed** (hunched body, head turned, a leaf tail added) and the flower sits differently; core/petal masks would no longer fit | **identity drift: recommend rejecting or one retry (1 credit, needs approval)** |
Open for all: battle-size and Android readability, battle-background check, size class/anchor rebuild (battler/portrait/card per Beast), Stinkbloom masks, Godot import, style-guide change proposal for the richer rendering.

## 10. Stinkbloom retry (H-ART-0067) — candidate, not applied
Retry of Beast 08 with a pose-locked prompt (flower IS the head; no animal head, no tail, upright stalk, root legs): job 020150ce-27eb-4c67-80cb-238d2fd875e6, 1 credit (**65 of 250 used, 185 left**; the roster approval is closed). Script `prompts/enh02_stinkbloom_retry.py`; files `roster/raw_08b.png`, `enh_08b.png` (753x1126 cutout), `cmp_08b.png` (approved vs retry).
- Identity kept: five-petal orange-red flower head with cream spots and core, same tilt, stalk neck with leaf collar, raised vine arm with leaf bud, root legs, upright stance. The pose drift of the first attempt is fixed.
- Improved: petal veins and glow, fuzzy stalk, bark-textured roots, veined leaves, rim light. Slight change: legs a little wider-stanced and more textured; vine arm a touch thicker.
- To do if approved: rebuild battler/portrait/card (size class L, 480 px, as for the approved asset) and **regenerate the core and petal masks** (`make_stinkbloom_masks.py`, CORE_XY must be re-measured for the new image) before any shader use. No face: portrait is the flower head.
