# Combat visual effects — specification v0.1 (PROPOSED values; direction CONFIRMED by the director, D-ART-015)

Audience: ENG (Godot prototype) and DES. Companion to `static_battler_and_vfx_plan.md`. All timings, sizes and counts are PROPOSED starting values to tune in the
first validation (Mudhorn attacks Sprigdeer); the director reviews the actual gameplay sequence before expansion. Nothing here changes combat calculations:
an effect is chosen only from the card data (`category`, `element`, `target`, `effects[]`) and the resolved combat events.

## 1. Textures (delivered, procedural, 0 credits)
`client/assets/vfx/textures/` (white + alpha, tint with the element accent from `style_guide.md` §5; script `client/assets/_pipeline/make_vfx_textures.py`).
| File | Size | Use |
|---|---|---|
| `vfx_glow.png` | 256² | windup glow, mote, aura, core pulse |
| `vfx_ring.png` | 256² | shockwave ring, area spread, release pulse |
| `vfx_burst.png` | 256² | radial impact burst |
| `vfx_spark.png` | 256² | four-point glint (Volt, Lux, Arcane, Mecha) |
| `vfx_slash.png` | 256x128 | crescent swipe (physical slash) |
| `vfx_streak.png` | 256x64 | motion streak toward the target |
| `vfx_speck.png` | 64² | debris chip (Terra, Mecha, physical) |
| `vfx_leaf.png` | 96x48 | leaf (Flora, Aero leaves) |
| `vfx_dust.png` | 192² | dust puff (Terra, ground contact, faint) |
| `vfx_shield.png` | 192x224 | Guard sheen (an arch outline, not a ball or capsule) |
These are procedural placeholders in flat shapes; they are the first pass, not the final painted look. Use additive blend for glow, spark, burst and ring and normal
(alpha) blend for dust, speck, leaf and slash. A painted upgrade is optional later and would need credits (not requested).

## 2. Event specs (starting values; 1080p reference; durations in seconds)
| Event | Layers and textures | Timing | Notes |
|---|---|---|---|
| Idle presentation | the static battler; 1-2 % scale breathing about the feet, 2-3 px bob, 2.8 s loop | loop | tweens, no art; do not move the root position |
| Attacker windup | `vfx_glow` at the attacker's `fx_cast` point (elemental only), tinted | 0.25 | physical cards skip the glow |
| Physical attack | attacker nudges 24-40 px toward the target and back; `vfx_streak` along the path; `vfx_slash` at the target if the card concept is a slash | 0.30 out, 0.25 back | Basic Attack and `standard`/`bypass` with element none |
| Physical impact | `vfx_burst` (white-cream, 0.5-1.0 x target width), 3-5 `vfx_speck`, `vfx_dust` puff at the feet for heavy cards | 0.20 | size by power band (low/mid/high), not by exact numbers |
| Elemental attack | per element recipe in §3: windup glow, projectile or wave travelling to the target, impact | 0.35 travel, 0.25 impact | `elemental` category; tint from the element accent |
| Area attack | `vfx_ring` spreading under all targets plus the element recipe's impact on each target, staggered 0.06 | 0.5 | `target = all_enemies` or `all_allies` |
| Hit reaction | white-to-tint flash shader on the target (strength by effectiveness), 6-10 px recoil away from the attacker and back | 0.10 flash, 0.18 recoil | applied on the `hit`/damage event |
| Screen shake | camera offset, 120 ms (normal), 180 ms (effectiveness 125 or faint); amplitude 4-6 px, 8-10 px | 0.12-0.18 | one cap on simultaneous shakes; option to disable (accessibility, ENG/DES) |
| Damage feedback | damage number rises 40 px and fades; colour/size by effectiveness: neutral cream, 125 larger gold-white, 80 smaller grey; wording from `elements.md` | 0.7 | numbers are ENG/DES UI; art supplies the colour tokens only |
| Guard | `vfx_shield` sheen over the Beast, element none, soft cream-gold, fades after 0.8 s; the persistent status icon is UI | 0.8 | status Guard and Defend |
| Empower | 4-6 rising `vfx_glow` motes | 0.8 | status Empower |
| Status aura | one looping low-key aura per status: Burn embers (`vfx_glow` orange), Poison bubbles (`vfx_glow` green/purple), Stun stars (`vfx_spark` circling the head), Slow drips | loop while held | keep below 12 particles per Beast |
| Heal | 6-8 `vfx_spark` or `vfx_glow` rising in soft green-white | 0.8 | |
| Faint | desaturate and tint grey, sink 20-30 px, fade to 0; `vfx_dust` puff in the Beast's body colour | 0.8 | battler stays static; no rig |
| Capture (success) | motes (`vfx_glow`, `vfx_spark`) gather from the Beast and converge on one point; the battler shrinks to about 0.4 and fades to 0 | 1.0 | **capture-device visual is TBD: draw no ball, capsule or device; the convergence point is empty** until DES/director define it |
| Capture (fail) | battler shakes 3x (8 px) and a `vfx_ring` "break" pulse; returns to idle | 0.6 | uses the hit-style shake plus ring, as `asset_spec.md` §3.2 suggests for a failed capture |
Layering order, back to front: ground dust, target battler, hit flash, elemental impact, attacker, damage numbers, screen UI.

## 3. Element recipes (accents from `style_guide.md` §5; recipes are PROPOSED)
Four reusable shapes: **bolt** (fast line), **wave** (spreading arc), **burst** (radial), **swirl** (orbiting). Each element = shape + textures + accent. Original looks only: no franchise-recognisable effects.
| Element | Shape | Textures | Accent | Signature touch |
|---|---|---|---|---|
| Pyro | burst | glow + spark, rising embers | `#E4572E` | heat shimmer ring |
| Aqua | wave | ring + glow, droplets (small `speck` tinted) | `#2FA3B8` | wet sheen |
| Terra | burst | speck + dust + burst | `#9A6B3F` | ground puff; the Mudhorn stomp uses `ring` + dust |
| Volt | bolt | spark + streak, thin forked line (ENG line renderer) | `#8FC8FF` / `#F2D77A` | brief white flash |
| Aero | swirl | streak + leaf | `#BFE3E8` | curved streaks |
| Cryo | burst | spark + speck (icy) | `#A8D8F0` | frost edge fade |
| Umbra | wave | dust (dark) + glow | `#4A2A5E` | smoke trail |
| Lux | burst | glow + spark | `#F6DC8A` | warm motes |
| Arcane | swirl | spark + glow, no runes or text | `#6A4FD0` / `#6FD6E6` | star-cluster glints |
| Venom | wave | glow bubbles + dust | `#8BC34A` / `#5A2D82` | drips, no skull or gore |
| Flora | swirl | leaf + glow | `#5FA83A` | pollen motes |
| Mecha | bolt | spark + speck | `#8E98A3` / `#A8743A` | rivet sparks, no glowing visor |
Element `none` uses the physical set. Effectiveness changes scale and flash strength only (125: about +20 % scale, +flash; 80: about -20 %).

## 4. First validation sequence (Mudhorn attacks Sprigdeer) — suggested script for ENG
1. Both static battlers idle (`beast_ph_02__battler.png` facing right on the left, `beast_ph_01__battler.png` mirrored on the right).
2. Basic Attack: physical set (nudge, streak, impact, hit flash, small shake, damage number).
3. Ground Stomp (`card_ground_stomp`, Terra, `all_enemies`): Terra recipe with ring and dust, hit reaction on Sprigdeer; Terra vs Flora is 80 (resisted), so the smaller version (data check in `data/elements/attack_table.json`).
4. Mud Guard (`defensive`): Guard sheen on Mudhorn.
5. Faint of Sprigdeer, then a capture attempt (success and fail) with no device drawn.
Report fps, particle count and draw calls on Windows and Android in the handoff. ART makes no performance claim.

## 5. Stinkbloom (confirmed allowance: subtle shader-based core pulsing and petal movement)
Static battler plus a small shader on the same texture: (a) core pulse: a radial mask centred on the flower core (cream disc) brightens and scales 3-5 % at 1.2 s, faster and stronger while charging a card; (b) petal sway: a vertex-wave or UV warp limited to the outer petal ring (about 2-4 px, 3 s loop), the stalk and vines not warped; (c) spores: `vfx_glow` motes (yellow-green) drifting from the bloom. It stays faceless and the core is never mouth-like. **Masks delivered (H-ART-0054):** `client/assets/beasts/beast_ph_08/beast_ph_08__mask_core.png` and `beast_ph_08__mask_petals.png`, same 326x496 size as `beast_ph_08__battler.png` so UV (0..1) is shared; white RGB, the **alpha channel is the mask** (soft 1.5-2 px feather). `mask_core` = the cream disc only (pulse brightness and 3-5 % scale about its centre, about x 0.585, y 0.31 of the image). `mask_petals` = the whole orange-red petal ring including its cream spots, **excluding** the core, stalk, leaves and arms (sway weight; ENG can also scale the warp by distance from the core so the petal tips move most). Both are derived from the battler by `_pipeline/make_stinkbloom_masks.py`; re-run it if the battler is rebuilt (the size class question, D-ART-019, would change the image size). No rig. Stinkbloom stays faceless: the core pulse must never read as a mouth.

## 6. Open points
- Capture device visual: TBD (DES/director). Do not invent.
- Colour-blind check of element accents in effects is not done.
- Android performance is unmeasured; proposed budget (ENG to confirm or replace): at most 40 live particles per effect, 120 for the whole screen, no full-screen post-processing except the flash on the target.
- Screen-shake and flash intensity need an accessibility option (ENG/DES).

## 7. Corrections from the DES review (PROPOSED, H-ART-0056; `documentation/design/vfx_review.md` C1-C14)
Mockup: `documentation/art/ui/ui_vfx_corrections_v2.png` (generator `make_v2_vfx_corrections.py`). Presentation only; DES owns meaning. **No new texture is added to the library before approval**; ENG can build the strip from simple shapes/icons below.
| DES | Correction | Visual spec (PROPOSED) |
|---|---|---|
| C9, V1-V11 | "Use Capsule" wording; no container | Button "Use Capsule xN", log "Capsule used: captured!" / "It broke free!". Never throw/ball/toss in text, code names or briefs. Build-up = neutral light motes + one ring on the target, constant length for both outcomes; the capsule appearance is Q-V1 and is NOT drawn. |
| C10 | Single roll, no multi-shake | Remove the 3x shake. Failure: ring fades, text "It broke free!" (no recoil). Success: motes converge, Beast fades, text "Captured! (needs taming)". |
| C11 | Others leave | On success other wild Beasts retreat and fade sideways (not the faint cue, no EXP text). |
| C1 | Defend vs Guard distinct | Defend: ground stance (gold-light ring + down-chevrons) with chevron icon, no count (until its next turn). Guard: hexagonal shield outline (teal) + hex icon with turn number. Different shape AND icon; both visible when stacked. |
| C2, C3 | Persistent status strip incl. Empower | Per Beast: circular dark icon, status-coloured rim, turn badge (server number). Empower: double-up arrows, gold, 2 turns, no "consumed" flash. Strip shown for the acting/targeted Beast, full list in the detail panel (Q-VFX-2 open: phone legibility not tested). |
| C8 | Poison, Burn, Slow, Stun, skipped turn | Poison: droplet+bubbles icon (violet); Burn: flame (orange); Slow: hourglass (blue) and later position in the turn bar; Stun: burst icon (yellow), small bursts circling the head, banner "Stunned: turn skipped". Poison/Burn ticks: small number with the status icon beside it, no strength tag. Shape-coded, not colour-only. |
| C4, C14 | Damage notes, contrast | Dark outline on every number; small text note "Guarded"/"Defending"/"Strong +25%"/"Resisted -20%" under it (mark+text). |
| C6, C7 | "Faint", player Beast stays | Beast greys and sinks; party panel keeps it dimmed with a "Fainted" badge. Wild/NPC Beasts may fade. "Defeat" = Tamer losing only. |
| DES §6 | Rows | Row scale 0.8/0.64/0.52 is depth only; Front/Mid/Back label always visible; default target has gold corner brackets (not bigger size). |
| C12 | No internals | Never show `roll`, `chance`, `variance`. |
Not checked: colour-blind simulation, phone legibility of the strip at 0.52 scale, motion.

### 7.1 DES conditions on the mockup (vfx_followthrough.md §8.2, accepted by ART) and implementation status
- Capture build-up ring sits **around the body**, never at ground level, and its colour differs from Defend's gold-light ground stance, so it cannot be read as Defend. It must not look like a container (V1-V11, Q-V1).
- Slow's position in the turn bar must equal the engine's actual turn order; the Stun banner fires on the `turn_skipped` event; turn badges show the server's number.
- Events ENG may add (R-DES-010, PROPOSED): damage mitigation sources, remaining turns on status events, `turn_skipped` cause, fleeing wild Beasts on capture success, data-driven strings.
| Item | Visual reference (ART) | Godot implementation (ENG) |
|---|---|---|
| Guard vs Defend | documented, mockup | NOT implemented |
| Persistent status icons + turns | documented, mockup | NOT implemented |
| Empower 2-turn | documented, mockup | NOT implemented |
| Poison, Burn, Slow, Stun, skipped turn | documented, mockup | NOT implemented |
| Faint presentation + dimmed party entry | documented, mockup | NOT implemented |
| Capture success/failure, "Use Capsule", others leave | documented, mockup | NOT implemented (strings still "Throw Capsule" / "Capsule thrown" per DES) |
Nothing above is complete until ENG ships it and DES re-reviews (DES §8.1: 0 of 14 verified on a build). ART supplied no new VFX textures for this; the status icons (7 shapes) are drawn in code from the mockup's shapes, and ART will build 64 px icon PNGs only after the corrected prototype is reviewed.
