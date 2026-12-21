# Style Refs Run 1 — SR-01…SR-07 (results)

Run: 2026-12-21, GameLabStudio API, director go-ahead "Run SR-01 to 07". Prompts = subject line from `style_refs.md` §3 + STYLE BLOCK (S) + AVOID BLOCK (A) (+ B for scenes). One job per image, no retries.
Contact sheet (downscaled preview): `style_refs_contact_sheet.jpg` (SR-07 shown keyed on light and dark). **Raw outputs were kept only in the ephemeral session scratchpad**; they are not in the repo because the storage decision (R-ART-002, `art_source/` / LFS) is pending. The vendor says artifact URLs may be temporary, so the job ids below may stop working.

## 1. Cost
| Item | Credits |
|---|---:|
| 7 jobs × 1 credit (`credits_debited` read from every response) | 7 |
| Earlier T-001 | 1 |
| **Spent in total** | **8 of 250** (242 left) |
The 20-op set is not finished: SR-08…SR-20 are not run.

## 2. Per-image log and verdict
| ID | Job id | Requested | Received | Verdict | Reason |
|---|---|---|---|---|---|
| SR-01 forest | 5b988c91-64fc-466f-bfc6-4130f06dde53 | 1024×576 | **1088×624** RGB | **Accept as palette/mood reference** | Layered canopy in 3 planes, warm shafts from upper left, palette close to the guide, no text. Reads painterly but quite detailed and semi-realistic |
| SR-02 river | 66447090-fdb8-4c87-bbee-331444cfbd8d | 1024×576 | 1088×624 | **Accept as reference** | Teal shallows, reeds, stones, sand, simple streak highlights. Light direction less clearly upper-left; sky takes more space |
| SR-03 cave | eb156383-344a-409c-9eec-06318a174fec | 1024×576 | 1088×624 | **Accept as reference** | Torch at upper left, cyan crystals, readable mid-values, lower floor calm. Strong and on-palette |
| SR-04 forest floor | 2b43a296-40c1-4348-9553-9716414864f8 | 512×512 | **816×816** | **Reject as production ground; retry** | Not seamless; too busy (see §3) |
| SR-05 shore | 672c5ac5-ce36-450b-8108-c9e7179b51b6 | 512×512 | 816×816 | **Reject; retry with a new prompt** | Reads as an underwater seabed with shells and kelp, not a walkable shore; very bright and busy; worst seams |
| SR-06 cave floor | 96462f60-d30f-4f92-8b84-dcd79dcacb10 | 512×512 | 816×816 | **Reject as production ground; retry** | Not seamless; strong rocks and crystals, high contrast |
| SR-07 tree cutout | e5aa085a-e24c-4cc9-a4e0-289d4ee12982 | 512×512 transparent | 512×512 | **Accept with cleanup** | Good silhouette, original, no text. See §4 |

## 3. Measurements (ART's own script; numbers are mean absolute pixel differences, 0–255)
| ID | Left/right edge diff (inner column for comparison) | Top/bottom edge diff (inner) | Luminance std (busyness) | Mean luminance |
|---|---|---|---:|---:|
| SR-04 | 26.1 (7.5) | 14.9 (8.8) | 26 | 57 |
| SR-05 | 72.5 (7.6) | 49.7 (10.2) | 41 | 121 |
| SR-06 | 34.1 (6.4) | 20.6 (6.2) | 25 | 51 |
A seamless tile should have an edge difference close to the inner value; these are 2–10× higher. A 2×2 tiling of SR-04 shows a visible vertical seam and an obvious repeating pattern. **None of the three is tileable.**

## 4. Transparent output (SR-07)
- The file downloaded from the job's primary artifact is the **chroma-key version**: 512×512 RGB, no alpha, magenta `#FF00FF` background (about 146,000 magenta pixels). The vendor also exposes a separate background-removed download; I did not use it this time, so its halo (seen in T-001) was not re-tested.
- My own key removal (soft key + despill, scratch script): the subject is clean on a light background. On a dark background there is a **faint pink/magenta fringe** on leaf edges and vine tips. So the remaining halo problem is despill tuning, not the generator. Not yet production-ready; the despill step needs tuning and a repeatable script.
- The tree is drawn front-on with a 3/4 hint, not true top-down; acceptable under standards §2 ("front and top") but should be judged in Godot.

## 4b. Findings that matter for the plan
1. **The API doesn't return the exact size asked for** on opaque images (1088×624 for 1024×576, 816×816 for 512×512). Pipeline must resize and record the delivered size. Transparent output was exact.
2. **Tileable ground can't be requested through the API** (no texture preset parameter; the Studio "Texture" preset can't combine with top-down projection, production_plan §2). Prompt words alone did not give seams. Ground textures therefore need either operator work in Studio, our own seam-blend (offset + blend, 0 credits), or a different method.
3. **The tool's ground output is much busier and higher in contrast than the standards allow** (environment_art_standards §3: ground must be the quietest value on screen). Retry prompts must ask for muted, low-contrast, sparse detail and a mid value.
4. **Rendering style:** the three scenes agree with each other (same warm light, painterly finish, same level of detail), which is good for cohesion. They lean toward detailed, semi-realistic painting rather than a softer hand-painted stylisation. This is an art-direction question for the director: keep, or push the prompts toward a simpler, more stylised look before the Beast and environment work.
5. **Avoid block:** no text, runes, logos, gore or franchise resemblance appeared in 7 outputs. That is weak evidence the written avoid sentences work (S-3), not proof.
6. **Palette check** was visual only; hex values were not measured numerically yet.

## 5. Effect on ART-013 and the budget
- Ground textures: first-pass estimate of 3 ops (2 textures + 1 path band) is **optimistic**: expect retries plus a seam-blend step. Planning figure now ~6–9 credits for ground, which raises the 20-op first pass to roughly **23–26**; the 45-credit ceiling and 36-credit review stop are unchanged. This is an unmeasured estimate.
- ART-013 prerequisites: kit ✔, SR-01…07 ✔. Still waiting: **ART-004 order decision** (recommended before ART-013), the director's call on rendering style (finding 4), and ENG E-1…E-4.

## 6. Open
| ID | Item | Owner |
|---|---|---|
| S-1 | Director approval of palettes and element accents (the results support the habitat palettes visually; not approved) | DIR |
| S-2 | SR-08…SR-20 (13 ops) not run | DIR go-ahead |
| S-3 | Do written avoid sentences work? 0 violations in 7 images | ART |
| S-5 | Despill tuning and a repeatable cleanup script | ART |
| S-7 | Rendering style: detailed semi-realistic painting vs simpler stylised | DIR |
| S-8 | Raw output storage (`art_source/`, LFS) | ENG R-ART-002 |
