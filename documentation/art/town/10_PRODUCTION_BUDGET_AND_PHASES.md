# 10 Production budget and phases

Owner: ART. 2026-12-22. **PROPOSED.** Zero credits, no generation. The reference supplies composition and arrangement only; rendering is HIRAYA's Beast-matched painted direction. Originality and cultural rules (DESIGN.md section 4) apply; emblem names use the `PH_` prefix until brand approval.

**Credits remaining: about 116** (153 started, 37 spent). Method (as in earlier plans): expected = ceil(1.3 x base); contingency = max(1, ceil(0.2 x base)); hard cap = expected + contingency; 1 credit per job; about $0.08 per credit. All numbers are **ESTIMATES**; none have been validated by a production run of this scope. Nothing is generated until you approve a phase and its cap.

## 1. Phases

| Phase | Content | Base | Expected | Contingency | Hard cap | Assets | Sprites | Raw MB @128 | PNG low/mid/high MB |
|---|---|---|---|---|---|---|---|---|---|
| A | Tamer Center hero (style gate) | 5 | 7 | 1 | 8 | 2 | 8 | 17.3 | 4.3 / 6.1 / 7.8 |
| B | Buildings and shared building modules | 14 | 19 | 3 | 22 | 13 | 52 | 23.6 | 5.9 / 8.3 / 10.6 |
| C | Landmarks, medallion, waterfalls | 6 | 8 | 2 | 10 | 6 | 16 | 15.8 | 4.0 / 5.5 / 7.1 |
| D | Water, shoreline, bridge, dock | 9 | 12 | 2 | 14 | 7 | 127 | 13.4 | 3.4 / 4.7 / 6.0 |
| E | Terrain kits | 8 | 11 | 2 | 13 | 6 | 166 | 14.8 | 3.7 / 5.2 / 6.7 |
| F | Vegetation, rocks, flowers | 8 | 11 | 2 | 13 | 6 | 48 | 23.0 | 5.8 / 8.0 / 10.3 |
| G | Street furniture and set dressing | 8 | 11 | 2 | 13 | 7 | 62 | 11.4 | 2.9 / 4.0 / 5.1 |
| H | Ambient characters (optional) | 9 | 12 | 2 | 14 | 1 | 36 | 6.8 | 1.7 / 2.4 / 3.1 |
| **Total** |  | 67 | 91 | 16 | 107 | 48 | 515 | 126.1 | 31.7 / 44.2 / 56.7 |

Expected about $7.28, cap about $8.56. After the full cap about 9 credits remain; without optional Phase H the cap is 93 (about 23 remain). **The earlier 36 and 85 credit estimates are superseded**; the town is larger because every element is now accounted for.

## 2. Unique versus reusable

Unique: 13 buildings, 4 landmarks, 2 waterfalls, bridge, dock. Reusable kits: terrain, water, vegetation, furniture, modules. Unique items drive cost (one job each plus retries); kit sheets amortise.

## 3. Processing and integration (no credits)

Background removal and cleanup, base/overhead split, shadow baking, autotile and animation scripts, atlas packing, manifest and validators, ENG integration (08). QC and revisions: the expected column already includes a 30% retry factor; the contingency pays for rejected styles inside the phase; extra rounds after a rejected gate need a new approval.

## 4. Gates

A: Tamer Center painted hero accepted by you in a Godot screenshot with collision overlay (style gate). B only after A. C-G in any order after B's first two buildings pass. H only after DES assigns roles and you approve the NPC approach. Each gate ends with the 09 review.

## 5. Recommended first phase: A, Tamer Center hero

5 base, 7 expected, **hard cap 8 credits (about $0.64)**. Delivers one painted Tamer Center (13.7 x 9.2 tiles, about 1750 x 1180 px at 128 px/tile) split into base and overhead, the leaf-hex emblem plaque and banner set, placed on the real plaza in the Godot proof with the collision overlay (ENG G3, G4 needed; if ENG cannot, a mock screenshot is the fallback and is labelled as such). Risk: the style may not transfer to buildings at all (no building has ever been accepted); phase A exists to find that out for at most 8 credits.

## 6. What I need from you

1. Approve the revised blueprint and package as the basis for DES adaptation (nothing goes to DES until you say so).
2. Authorise phase A only, cap 8 credits.
3. Later: decisions on the cave, pacing limit, texel density and NPC roles.
