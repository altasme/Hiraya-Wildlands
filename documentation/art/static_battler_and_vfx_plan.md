# Static battlers and reusable combat effects — ART plan (PROPOSED, director confirmation required)

Source: director direction "VS-1 combat visual direction: static Beast battlers + reusable visual effects" (2026-12-21). Status: **PROPOSED**.
Beast designs and approved masters are unchanged. The Mudhorn rig is kept as a technical experiment and is NOT extended to other Beasts.
No generation credits are spent on rigging or animation. ENG owns the Godot prototype; ART supplies inputs and effect designs.

## 1. Static battler asset spec (PROPOSED; extends `asset_spec.md` §3, which stays unchanged)
- File: `client/assets/beasts/<beast_id>/<beast_id>__battler.png`, transparent RGBA, one image per Beast, cleaned edge (see `masters/`).
- Source: the **approved painted master**, cropped to its alpha bounding box and scaled so the creature height is the size-class height
  (S 360, M 420, L 480 px at 1080p) with 8 px transparent padding. Creature faces **right**; ENG flips for the enemy side.
- Anchor: bottom centre of the creature (feet on the ground line) for walkers; ENG sets the draw offset. Flying Beasts (Glimmerbat) anchor at the body centre.
- Width is whatever the silhouette needs (not forced to a fixed square), so scale and visual weight stay true to the design.
- Ground shadow, hit flash and tint are applied by ENG (shader or modulate), not baked in.
- Allowed "subtle presentation" (engine tweens, no art): 1-2 % breathing scale about the anchor, 2-3 px vertical bob, a short forward nudge on attack.
- Portrait 512x512 and card 512x720 are unchanged (`__portrait.png`, `__card.png`).
- Delivered now as inputs for the first validation: `beast_ph_01__battler.png` (Sprigdeer, 360 px) and `beast_ph_02__battler.png` (Mudhorn, 420 px), cropped
  from the approved masters, 0 credits.

## 2. What drives an effect (must match the combat rules, no invented effects)
The effect shown is chosen only from data the combat engine already produces: the card's `category` (standard, elemental, bypass, defensive, support, other),
`element` (12 values or `none`), `target`, `power` and `effects[]` (status, heal), and the resolved events (hit, effectiveness 125/80/100, damage, status
applied/expired, defeat, capture). A card with element `none` (Basic Attack) shows the **physical** effect. Effectiveness changes only intensity (125 = larger,
80 = smaller, plus the UI wording from `elements.md`), never the element. Nothing in this plan changes damage, AP or status rules.

## 3. Reusable effect catalog (design for ENG to build from; names are proposals)
Each effect is one parametrised scene or particle preset, tinted by an element accent from `style_guide.md` §3, so one preset serves many cards.
| Effect id | Layers | Triggers on | Parameters |
|---|---|---|---|
| `fx_phys_impact` | short radial burst, 3-5 debris specks, brief streak toward the target | `standard` card, element `none` | size from power band, dust colour from ground |
| `fx_phys_slash` | one or two painted arc swipes | physical cards with a slash concept | angle, count |
| `fx_elem_proj` | windup glow at `fx_cast`, projectile or wave travelling to the target, impact burst | `elemental` cards, one preset per element (12) built from 4 shapes: bolt, wave, burst, swirl | element accent, travel time |
| `fx_elem_area` | ground ring or field spreading under all targets | `target = all_enemies` or `all_allies` | element accent, radius |
| `fx_buff_guard` | shield-shaped sheen over the Beast | status Guard, Defend | duration |
| `fx_buff_empower` | rising glow motes | status Empower | duration |
| `fx_status_<name>` | persistent aura or icon: Burn embers, Poison bubbles, Stun stars, Slow drips | statuses from `data/statuses/` | tick pulse on damage-over-time |
| `fx_heal` | soft green-white sparkles rising | heal effects | amount band |
| `fx_hit_flash` | 80-120 ms white-to-tint flash shader on the target | any damage | strength from effectiveness |
| `fx_screen_shake` | small camera shake | damage; larger on 125 and on defeat | magnitude, 120-200 ms |
| `fx_damage_number` | rising number, colour by effectiveness (UI task, ENG/DES wording) | damage dealt | value, effectiveness |
| `fx_defeat` | tint to grey, sink 20-30 px, fade; optional dust of the Beast's own colour | defeat event | 0.6-1.0 s |
| `fx_capture` | light motes gather from the Beast and spiral into the capture device, Beast shrinks and fades | capture event | success/fail variant (a failed capture is a hit-style shake plus a "break" burst) |
Reuse rule: effects are not forced onto every Beast. A Beast may add one signature tint or particle (Mudhorn dust rings, Stinkbloom spores, Glimmerbat crystal
glints) by overriding parameters, never by changing the shared scenes.

## 4. VS-1 mapping examples (from `data/cards/`, for the first validation)
| Card (data) | category / element / target | Effects, in order |
|---|---|---|
| Basic Attack | standard / none / priority | `fx_phys_impact`, `fx_hit_flash`, `fx_screen_shake` (small), `fx_damage_number` |
| Ground Stomp (Mudhorn) | elemental / elem_terra / all_enemies | `fx_elem_area` (terra accent, dust) at the attacker's `fx_cast`, then per target `fx_hit_flash`, `fx_damage_number` |
| a Flora attack on a Terra target | elemental / elem_flora / priority | `fx_elem_proj` (leaf swirl), 80 % resisted intensity per `elements.md` |
| Mud Guard | defensive / none / self | `fx_buff_guard` |

## 5. Open points and risks
1. The capture device shape is not defined by ART or the GDD here; `fx_capture` must not use a ball or capsule shape (GDD §14.1 originality). Needs DES/director.
2. Static battlers lose the animation-based identity of Beasts (e.g. Stinkbloom's petals, Glimmerbat's wings). The director's earlier Stinkbloom direction
   (petal movement, pulsing core) is not met by a static battler; ART proposes per-Beast optional "subtle presentation" tweens (petal-region scale or core glow
   via shader) only if the director confirms it, and records the tension rather than assuming.
3. The Sprigdeer and Mudhorn proof rigs stay in `client/assets/beasts/` as is; they are not part of this system. ENG decides whether to keep or archive them.
4. Frames per second, particle counts and shader cost for Android are ENG's to prototype and measure; ART makes no performance claim.
5. Effect art (textures and sprites) is produced only after the director confirms this plan; procedural or hand-built where possible, with any generation credits
   requested separately.
