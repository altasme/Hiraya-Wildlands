# Animated Tamer spritesheet: placeholder review, production plan, credit estimate (ART, 2026-12-22, H-ART-0124)

Status: PROPOSED. Director priority (D-ART-075). **0 credits spent (153 left); no painted Tamer art exists; nothing in `client/` changed; no approved Beast art touched.** The director's order is followed: review the placeholder first, then design, then a four-direction walking proof tested in Godot, then refine, then the full set.

## 1. Review of the existing placeholder (evidence: `documentation/art/tamer/tamer_placeholder_review_sheet_v1.png`)
| What | Finding |
|---|---|
| In the game build today (ENG world view, `documentation/review/web_m2/local_04_world.png`, `world_scene.gd` `_mark`) | The Tamer is a **green square with the letter T**. It has no body, direction, scale or animation. ENG draws it; it is not a character. |
| ART placeholder kit (`client/assets/_pipeline/placeholder_kit/tamer/`, built by `_build/make_pngs.py`) | The only code-generated Tamer figure. 56 x 112 frame, 3 layers (body, outfit, hair) x 4 directions, one static pose each. Body 33 x 109 px, head about 24 px (1 : 4.5 of height), torso 28 x 50, legs 30, outline 2 px. Colours: grey skin (170,170,170), blue outfit (90,130,170) with a white direction letter, dark grey hair cap (60,60,60). No face, hands, feet or accessories. **Not referenced by any game scene.** |
| ART world stand-in (H-ART-0122, `world_ph__npc_player.png`, 96 x 128) | Made by ART last turn for scale only; yellow top, purple hair. It is **not** the established identity and is not the foundation. |
Honest reading: the placeholder is a mannequin, so what can be preserved is **scale, proportion, frame logic and colour direction** (about 105 px tall, 1.75 tiles, head about 1/4.5, blue outfit, dark hair, four directions, layered body/outfit/hair), not a rich identity. Nothing in this plan redesigns the character: the design stage (S1) starts from the mannequin's proportions and colours and is a director approval gate. **ENG is asked to confirm that no other Tamer visual exists in a build not yet on `main` (R-ART-044).**

## 2. Requirements that shape the method
- GDD 3.2 and ENG's creation screen: body type, skin tone (3), hair style (3), hair colour (3), starting outfit (3) are player choices (placeholder ids). The Tamer is **off-screen in battle** (D-DES-026), so the sprite lives in the overworld only.
- Quality bar: alternating contact and passing poses, weight transfer, arm swing, shoulder/hip counter-rotation, bob, secondary motion (hair, backpack, cloth), no foot slide, no flicker, no drifting details, seamless loops, browser-friendly.

## 3. Method comparison
| Method | Consistency | Foot contact and loops | Appearance options | Credits |
|---|---|---|---|---|
| M1 generate every frame (3 unique directions x (8 walk + 6 idle) = 42 frames per look) | weakest: details drift frame to frame | cannot be guaranteed | multiplies per option | about 48 / 60 / 78 per look: **rejected** |
| **M2 (recommended): painted parts, assembled and baked by a script** | highest: parts painted once, same pixels in every frame | exact: feet placed by foot-contact rules, loop closes by construction | hair, outfit, body are separate part sets; skin and hair colour by recolour | about 10 / 12 / 16 for the base Tamer |
| M3 live skeletal rig in Godot | high | high | same as M2 | same art cost, more ENG work and runtime cost in the browser |
M2 bakes the cut-out animation into ordinary frames, so ENG imports a plain spritesheet (no runtime rig). The risk of M2 is the part art: generated part sheets must match across the front, back and side views. That is unmeasured, so S1 and S2 are small gated stages, each frame and part is inspected, and a contingency stage exists.

## 4. Motion study already done at 0 credits (`documentation/art/tamer/`)
An articulated version of the placeholder (same colours, proportions, outline) with proper walk mechanics: `tamer_motion_study_sheet_v1.png` (4 directions, idle x6 + walk x8, frame 96 x 144, pivot (48,128) PROPOSED), previews `tamer_walk_preview_{down,up,left,right}_v1.gif`, data `tamer_motion_study_v1.json`.
- Walk = 8 frames (contact, down, passing, up, then the other leg), 2 steps per cycle. Body bob 2.4 px, lowest just after contact, highest at passing; torso shifts toward the stance leg and shoulders counter-rotate against hips in front/back views; arms swing opposite to the legs; ponytail and backpack run on damped springs solved to steady state, so the loop is seamless. Idle = 6 frames of breathing and weight shift. Right = mirror of left.
- **Foot-slide rule, measured:** speed-synced animation. Ground pixels per 8-frame cycle: left/right 64 (one tile per cycle), up/down 32; playback rate = 8 x speed / px-per-cycle. Measured stance-foot drift over a stance phase: left and right 0.0 px, up 1.1 px, down 2.3 px. Up/down need refinement (the target is under 0.5 px); this is exactly what the Godot test must tune.
- Limits: it is a mannequin study. It proves timing, pivots, frame layout and contact, not the look. The ponytail and backpack are motion-study accessories, **not** design decisions.

## 5. Production stages and credits (PROPOSED; none authorised)
Retry factors 1.14 / 1.43 / 1.86 are assumptions (yield unmeasured; 1 credit per image is measured).
| Stage | Contents | Images | Credits (min / expected / max) | Gate |
|---|---|---|---|---|
| S0 | review, motion study, ENG coordination, Godot test harness | 0 | 0 | done / now |
| S1 design | turnaround references front, back, side from the placeholder's proportions and colours, plus one detail and palette sheet | 4 | 5 / 6 / 8 | director approves the design |
| S2 parts and walking proof | part sheets per view (front, back, side) plus backpack and hair extras; scripted four-direction walking proof baked from them (0 credits for the animation) | 4 | 5 / 6 / 8 | ENG tests the proof in Godot with real overworld movement; director views it |
| S3 contingency | regeneration of parts that fail inspection or the Godot feel test | up to 3 | 4 / 5 / 6 | only if needed, authorised separately |
| S4 full base set | idle and walk, four directions, baked from the approved parts | 0 | 0 | director approves |
| S5a hair styles 2 and 3 | part sets for three views | 6 | 7 / 9 / 12 | separate authorisation |
| S5b outfits 2 and 3 | part sets for three views | 6 | 7 / 9 / 12 | separate authorisation |
| S5c body type B | full part set | 7 | 8 / 10 / 13 | separate authorisation |
| Skin and hair colour | recolour (shader or baked variants) | 0 | 0 | ENG decision |
Base Tamer S1 + S2: **10 / 12 / 16 credits**; with S3: 14 / 17 / 22; all options: 36 / 45 / 59. Together with the overworld stages O1 to O5 (35 / 46 / 60) the maximum is 119 of 153. **First request: S1 only (4 images, expected 6 credits, cap 8, then stop).** It is not requested yet: ENG's review of the placeholder (R-ART-044) comes first, as ordered.

## 6. Quality tests (every stage)
Every frame inspected by eye at 1x and 4x; silhouette and palette check across frames (details must not change); loop closure (frame 8 to frame 1 step equals any other step); foot drift per stance (target under 0.5 px); no flicker (frame-to-frame pixel difference outside moving parts); anatomy proportions identical in all views; transparency clean (key-colour residue test KI-ART-014); Godot test on real movement; 112 px readability still pending device validation.

## 7. Coordination (R-ART-044 ENG, R-ART-045 DES)
ENG: (1) confirm which Tamer visual is in the build and whether another exists; (2) sprite frame (96 x 144 proposed, pivot (48,128) = feet at tile centre) and sorting by feet; (3) how movement works: server step duration per tile and whether the client can tween, so playback speed can follow the speed-sync rule; (4) AnimatedSprite2D/SpriteFrames vs sheet, texture format and import settings, memory (one 14 x 4 frame sheet is 1344 x 576, about 3 MB RAM per look); (5) recolour approach for skin and hair colour; (6) a test scene or hook where ART frames can be shown with the real overworld movement. DES: confirm the VS-1 minimum appearance set (which of the 3 x 3 x 3 x 3 + body type must be playable in VS-1), and whether any starting accessory is allowed.

## 8. Not done
No painted art, no Godot test (needs ENG's scene), no device test, no appearance variants, no credits spent. The motion study is not a deliverable for the game. VS-1 is not complete.
