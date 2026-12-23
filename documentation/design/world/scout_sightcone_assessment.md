# Scout sight cone: gameplay assessment (D-DES-099, H-DES-0107)

Owner: DES. 2026-12-23. **Assessment only: no rule, range, cover or map data changed.** Evidence: `tools/des_check/scout_sight.test.ts` (16 pass) and a BFS over `data/regions/region_ph_01.json` (layout v2). Automated rules-level evidence; no Godot view and no human play.

## 1. What the player can actually see from the Scout's tile
Scout `npc_ph_01` stands at (28,51) facing down, range 5. The geometric cone is 17 tiles; **10 are "seen" by the rule but only 7 are walkable**: (28,52) (28,53) (29,53) (28,54) (29,54) (28,55) (28,56). The 7 tiles hidden by cover (27,54 27,55 26,55 29,56 30,56 27,56 26,56) are all tree tiles, and 3 of the seen tiles (27,53, 29,55, 30,55) are trees too. **No walkable tile inside the cone is hidden**, so the "10 of 17" number is an artefact of trees, not a hole in the detection.
```
y\x  26 27 28 29 30
51    .  .  S  T  T
52    T  .  c  .  .      c = walkable and seen
53    T  t  c  c  .      t = tree inside cone
54    T  T  c  c  .
55    T  T  c  T  T
56    T  T  c  T  T
```
## 2. Is the encounter fair and understandable?
- The Scout stands at the bend where the town road (row 54) turns north toward the deep forest. The only walkable cone tiles are that bend and its approach, so a Tamer coming from town is first seen at **(29,54)**, three tiles from him, with the Scout sprite already on screen.
- Detection is consistent: the oracle matches ENG's rule for all distances and angles; occlusion and mirror symmetry hold. There is no tile where the same position triggers sometimes and not others.
- The trigger is a one-tile band (30,54) safe, (29,54) challenged. With no on-screen telegraph this can feel abrupt; it does not feel unfair because the Scout is visible and the road is narrow. Open question: the client shows no cone or alert before the pre-battle screen.
- Reach: of 440 reachable forest tiles, **98 are reachable without entering the cone** (nearest forest tile still 32 steps); the other 342 lie beyond the bend. So early grinding does not require the Scout, but the deep forest does until he is beaten.
- Spec mismatch to note: `vs1_region.md` calls the Scout "optional", while the data places him on the way to most of the forest. The objective line and the director's nine steps already treat him as a step before the Warden. Rematch is `cooldown` 86400 s in the data, so he challenges again after a day; the older note says regional challengers are "once". Flag, not changed.

## 3. Sight-cone behaviour or level layout?
**Level layout.** The cone rule works as written. The shape the player experiences comes from the corridor the layout creates around the Scout. No rule change is justified by this evidence.

## 4. Options (no change proposed unless reviewed)
| Option | Gain | Trade-off |
|---|---|---|
| A. Keep as is (recommended) | chokepoint is deliberate and teaches Tamer battles; nothing to re-test | abrupt trigger without telegraph |
| B. Client-only "!" alert and a 0.5 s pause before the pre-battle screen | makes the trigger readable; no data or rule change | client work in ENG's world scene; needs ENG coordination |
| C. Turn the Scout to face east along row 54 | cone covers the road (wider early warning) | map-data change (approved-values lock: needs decision ID and review), and a second pass of every Scout test |
| D. Make him interact-only | player chooses | removes the on-sight teaching moment; contradicts the approved sight design |

Recommendation: **A, with B as a polish item** if human playtest shows players are surprised. Decide the "optional" wording and the 24 h rematch separately.
