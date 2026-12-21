# Battler anchor rule (ART, v0.1, PROPOSED; H-ART-0054)

Answers `documentation/review/vfx_prototype/README.md` "Remaining integration requirements" items 5 and 6 for the art side. All coordinates are **fractions of the `__battler.png` image** (x from left, y from top), so they hold at any scale. Measured on the delivered PNGs; the 8 px transparent padding is included. Nothing here changes a rule or data file; ENG may carry the values into data later (request R-ART-012).

## 1. Two anchors per Beast
| Anchor | Meaning | Used for |
|---|---|---|
| `ground` | where the Beast touches the ground (walkers) or the point straight below its body (fliers) | position in the row, ground shadow, ground ring, dust, defeat dust, spore/dust at the feet |
| `body` | visual centre of the torso | hit flash centre, impact burst, damage number origin, status auras, heal sparkles, guard shield centre, capture convergence |
| `cast` | head or crest, where an effect starts | windup glow, projectile/cast origin (Leaf Dart, bolts) |

Rule: **`ground` is the position ENG places in the battle row** (so row order and depth stay identical for walkers and fliers); everything else is an offset from it.

## 2. Walkers (Sprigdeer, Mudhorn, Hoodfang, Sailback, Sparkeel, Scalewall, Stinkbloom)
- `ground` = (foot centroid x, bottom of the opaque pixels). ENG's current "bottom centre of the image" is acceptable for Sprigdeer, Hoodfang, Sparkeel; for long or lopsided Beasts use the foot x below so shadows and rings sit under the feet, not under the empty tail.
- `body` = centroid of the opaque pixels.

| Beast | Image px (W×H) | ground x | ground y | body x | body y |
|---|---|---|---|---|---|
| 01 Sprigdeer | 369×376 | 0.63 | 0.979 | 0.55 | 0.43 |
| 02 Mudhorn | 582×436 | 0.52 | 0.982 | 0.51 | 0.53 |
| 03 Hoodfang | 321×436 | 0.57 | 0.982 | 0.55 | 0.52 |
| 04 Sailback | 718×376 | 0.68 | 0.979 | 0.54 | 0.50 |
| 05 Sparkeel | 509×436 | 0.70 | 0.982 | 0.45 | 0.40 |
| 06 Scalewall | 668×436 | 0.66 | 0.982 | 0.49 | 0.51 |
| 08 Stinkbloom | 337×496 | 0.40 | 0.984 | 0.51 | 0.45 |

**Re-measured 2026-12-21 (H-ART-0069) on the enhanced battlers** (computed from the alpha channel by script: ground x = mean x of the lowest 3 % of the opaque rows; body = centroid of opaque pixels). The values above replace the pre-enhancement table (old pixel sizes 295×376, 622×436, 274×436, 774×376, 537×436, 707×436, 326×496 are obsolete). Sparkeel's `ground` is the tail tip (0.70), not under the body: for a floating arch use `body` x for the shadow/ring and ENG's "bottom centre" is no longer acceptable. Walkers with the Beast flipped for the enemy side must mirror x (1 − x).

`cast` for walkers: the head (Sprigdeer about 0.17, 0.17: antler leaves; Mudhorn about 0.93, 0.35: muzzle/horns). Other Beasts: ENG may use `body` until ART measures them.

## 3. Glimmerbat (flier) — the rule ENG asked for
Image **693×496** (enhanced, H-ART-0066; was 639×496), faces **right**. Re-measured visually on the grid of the new `beast_ph_07__battler.png` (estimates, not scripted):

| Anchor | x | y | Notes |
|---|---|---|---|
| `body` | 0.60 | 0.62 | torso/chest; **not** the bounding-box centre (0.50, 0.50), which sits in empty wing membrane |
| `cast` | 0.65 | 0.28 | crystal crest above the head: windup glow, Arcane cast, any projectile origin |
| `ground` | 0.60 | (hover, see below) | point straight below `body` |
| `wing_l_tip` / `wing_r_tip` | 0.03, 0.27 / 0.98, 0.38 | | wing crystals; optional sparkle points (Arcane/Aero) |
| `thumb_hook` | 0.42 | 0.13 | hooked thumb on the near wing: optional small accent only |

- **Hover:** a flier is drawn raised. PROPOSED hover offset = **60 px at 1080p** (about 12 % of its 480 px height) between the sprite's lowest opaque pixel and the ground line, scaling with the row scale. The ground shadow is drawn at the ground line, **centred under `ground` x**, **0.45 × image width wide, 35 % opacity** (smaller and softer than a walker's, because it is airborne). Ground ring and dust spawn at the ground line, not at the sprite.
- **Bob:** a 6 px (1080p) vertical bob on a 2.4 s loop is allowed; effects that start at `body`/`cast` follow it, ground effects do not. Wing flap is not animated (static battler, D-ART-015).
- **Hit flash, impact, damage number:** at `body`, **not** at the image centre.
- **Flier and ground effects:** Terra effects (stomp, ring) that target a Glimmerbat should show the ring at the ground line with the Beast hovering above it, so the player reads "it was not touched by the ground" only when the rules say so; the effect itself follows the card data and the server's `elementMod`, never ART's guess.
- **Size/scale:** Glimmerbat is built at 480 px (L). Its wings make the image wide (639 px); row scaling uses the **height**, as for every Beast.

## 4. Open points
- Hover offset, shadow size and bob are PROPOSED values for ENG to try; ART will adjust after seeing them in the prototype.
- Mudhorn/Sprigdeer `cast` points above are approximate; the other five are not measured because no effect needs them yet.
- Sailback (S, 360 px) and Stinkbloom (L, 480 px) were rebuilt to their data size classes (director "Rebuild both", H-ART-0055); fractions above are the new values.
