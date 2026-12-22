# What I learned from the director's 3/4 top-down walk/run reference (ART, 2026-12-22, H-ART-0131)

Reference: a third-party pixel-art tutorial sheet ("Walk/Run animation, 3/4 top down character", by an artist credited on the sheet as Slynyrd; the sheet points to their Patreon), given by the director for study. **Principles only.** The image is not committed (copyright), nothing is copied, and Hiraya stays painted, not pixel art (no pixel art per project rules). The reference character's design is not used.

## Observations (what the sheet shows)
- **Walk = 4 key poses per direction, run = 8.** Poses 1 and 3 are the neutral "passing" pose (feet together), 2 and 4 are the step poses (one foot out, mirrored). The walk reads from only four silhouettes.
- **Front and back views are drawn with almost no sideways motion.** The step shows as one foot lower and forward (toward the camera) while the other is higher and tucked; legs stay short and straight; the body drops about one pixel on the step poses; the head stays; arms hang and the hands move slightly up and down opposite the legs.
- **Side view carries the stride:** legs scissor, the arm opposite the forward leg swings, the lifted foot is clearly higher than the planted one in the pass pose.
- **Chibi proportions:** head is about one third of the figure and the legs are short, so a 1 px change reads strongly at small size. Hands, feet and head are chunky and readable.
- **Run** adds a forward lean, a longer airborne pose (pose 7: both feet off the ground) and bigger arm swing.

## What I applied now (0 credits)
- Front/back views: legs straight (already, H-ART-0130), plus **end-on arm swing**: the hand moves down or up the body and the forearm shortens as the arm swings opposite its same-side leg, instead of the near-static arms before. Foot positions did not change, so foot drift stays 0.0 px in all four views.
- New sheet is in the game (`world_ph__tamer_sheet.png`); layout, frame count and speed rule unchanged.

## Proposed, not done (needs your decision or more work)
1. **Proportions (PROPOSED, design gate):** the reference works because the head is large and the legs short. Our placeholder is about 1 : 4.5 head to body, and the art director review suggested 1 : 3.5 to 1 : 4 for 112 px readability. A larger head and shorter legs would also make the walk read better at the small on-screen size. I will not change the Tamer's proportions without your approval.
2. **Pose-to-pose keys:** hand-set the contact and pass key poses (frames 0, 2, 4, 6 of 8) and let the rest follow, instead of purely mathematical curves.
3. **Run cycle** with lean and an airborne pose, only if the game gets running (GDD check needed; not in VS-1 as far as I know).
4. **Painted, not pixel:** the same four key poses become the key frames for the painted Tamer.

## Not done
No pixel art, no designed Tamer, no browser or device test, no foot roll. Credits 0 spent, 153 left.
