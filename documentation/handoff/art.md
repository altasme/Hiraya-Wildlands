# Handoff — Game Art & Animation Production

## 1. Current state (rewritten H-ART-0054; older detail is in the log below)
- **Merged to `main`** (director instruction, 2026-12-21): ART branch `claude/relaxed-bell-6i33i5`, merge commit `f0b8561` (docs conflicts resolved keeping both sides; ENG's files untouched). Next merge commit is in H-ART-0054.
- **Available to ENG now (all pass `npm run validate:assets`, 0 errors):** `client/assets/beasts/beast_ph_01…08/` (`__battler`, `__portrait`, `__card`), Stinkbloom `__mask_core` / `__mask_petals`, `vfx/textures/` (10 tintable textures + `vfx_ringground.png`), `brand/hiraya__logo_v1.png`. Docs: `combat_vfx_spec.md`, `battler_anchor_spec.md`, `vfx_prototype_review.md`, UI docs v0.2 NATUREBOUND FUTURISM in `documentation/art/ui*`.
- **Direction:** static Beast battlers + reusable procedural/tintable VFX (D-ART-015). Rigs and the ART-003 placeholder kit are kept experiments under `client/assets/_pipeline/` (not validated, not shipped).
- **Credits:** 65 of 250 spent, **185 left** (updated H-ART-0075). 0 spent on the playtest-package planning.
- **Not done / open:** VFX library is NOT complete (prototype validates 2 Beasts, 1 Flora + 1 Terra recipe); capture device appearance TBD (DES/director); UI v2 not yet approved by the director; true-alpha logo cutout needed; Sparkeel portrait re-crop; style proposals 01/02 unapplied; R-ART-011 and R-ART-012 open with ENG; nothing tested on an Android device or yet seen in Godot by ART.
- Session context: `documentation/art/session_handoff.md`.


## 2. Requests to other departments
> **Standing check (director, H-ART-0080, refined H-ART-0082):** first step of every ART session until R-ART-023 and R-ART-025 are resolved: read DES and ENG handoffs/decisions/commits for replies. **Report to the director only when** DES or ENG gives a new answer/decision, changes an earlier recommendation, a conflict or new dependency emerges, Redmi 14C measurements become available, or new information materially changes the compact resting hand; cite the request number, decision or commit and the impact on the card design. Otherwise stay silent. The "Foe" row stays unchanged until DES explicitly rules; no revised proof before DES/ENG decisions and device measurements; no more cards, credits or bulk production without approval.

| ID | To | Request | Needed for | Status |
|---|---|---|---|---|
| R-ART-001 | DES | Beast briefs for the 8 VS-1 Beasts (template in DESIGN.md §7), incl. size class S/M/L and part notes. Use `beast_ph_01`…`08` until then | ART-004, ART-006 | open |
| R-ART-002 | ENG | Confirm the **[ENG]** items in `documentation/art/asset_spec.md` | ART-002 v1.0 | **partly answered** (H-ENG-0008): 1920×1080, `canvas_items`/`expand`, max texture 2048×2048, Godot 4.8-stable, Compatibility renderer. Still open: import/compression, Git LFS for `art_source/`, `anim_event` hook, shadow, recolor shader, TileMap vs fill |
| R-ART-003 | DIR | Mostly answered by the vendor pages (production_plan §2). Left: (1) rotate the chat-exposed API key and store the new one as a network secret for `api.gamelabstudio.co`, header `X-API-Key`, in the environment settings; (2) is $20 one month or per month, inside the ₱8,300?; (3) generative-fill cost and bundle prices from the Studio; (4) who operates Studio edits; (5) approve Option A | ART-004, ART-006 | open |
| R-ART-004 | DES | VS-1 counts not in GDD §2.2: Tamer creation options (bodies/hairs/outfits), NPC dialogue portraits yes/no, Trainer Center interior yes/no | ART-005, ART-009, tracker | open |
| R-ART-005 | DES | World questions D-1…D-6: region identity; encounter-zone appearance; the 2 POIs; placement of roads/bridges/camps/Trainer Center; any VS-1 settlement; lore environment traces may reference (ART assumes none); habitat IDs for naming. See `world_art_bible.md` §9 | ART-012a–c, ART-013 | open |
| R-ART-006 | ENG | Review `environment_art_standards.md` (E-1 ground method, E-2 y-sort/occlusion/fade, E-3 collision authoring, E-4 camera/min device, E-5 lighting/particles on Android, E-6 texture budget) and `environment_asset_pipeline.md` §10 addendum A-1…A-7 | ART-013, asset_spec v1.0 | open |
| R-ART-008 | DES | Clarify in the Beast brief template that "Must not resemble" means avoid generic mascot styling and copies of existing creatures, **not** "must look realistic"; charming, expressive faces are wanted (director, 2026-12-21). Proposed wording in `style_guide_change_proposal_01.md` C-5. ART does not edit briefs | ART-004, later Beasts | open |
| R-ART-009 | DES | Add one **combat personality** (aggressive, defensive, agile, cunning, territorial, mysterious, powerful) and the visible combat features to each Beast brief; decide how a faceless plant Beast (Stinkbloom) shows combat personality. Proposed text: `style_guide_change_proposal_02.md` B-6. ART does not edit briefs | ART-010 | open |
| R-ART-010 | ENG | **ACTIVE (D-ART-014 confirmed, D-ART-015):** build the static-battler presentation prototype in Godot; inputs: `__battler.png` for beast_ph_01 and beast_ph_02, effect catalog and card mapping in `static_battler_and_vfx_plan.md` §3-4; effects selected from card data and combat events only; first validation = Mudhorn attacks Sprigdeer (physical, elemental, hit reaction, damage, defeat, capture). ART supplies effect art after confirmation | D-ART-014 | open |
| R-ART-011 | ENG | **OPEN (found H-ART-0050):** the main-branch asset validator (`tools/validate_assets/validate.ts` `BEAST_FILES`) and `data/beasts/*.json` `art.rig` still require `rig.tscn` + `parts.png` per Beast; static battlers ship `__battler.png` instead. Please accept `battler.png` as an alternative to rig+parts (or make rig optional) and add an optional `art.battler` field; ART will not touch `tools/` or `data/` | open |
| R-ART-012 | ENG | **OPEN (H-ART-0054):** (a) Terra ring: load `vfx_ringground` (normal blend, not additive) in `_ground_ring` for Terra; (b) apply the anchor rule in `documentation/art/battler_anchor_spec.md` (ground anchor = row position, body anchor for hit/impact/numbers, Glimmerbat hover); (c) Stinkbloom shader may use `beast_ph_08__mask_core.png` and `__mask_petals.png` (same UV as the battler); (d) outline or shadow on damage numbers; (e) cap Flora burst at about 70 % of target height. ART made no change to `client/src` or `tools/` | VS-1 VFX | open |
| R-ART-013 | ENG / DES | **OPEN (H-ART-0056, PROPOSED):** ENG: implement the VFX corrections in `combat_vfx_spec.md` §7 ("Use Capsule" wording, single-roll capture without shake, others leave, Defend vs Guard cues, status strip with server turns, Empower persistent, Poison/Burn/Slow/Stun cues, "faint" naming, dimmed fainted party entry, damage-number notes). DES: confirm functional meaning of the status icons and the Q-VFX-2 phone-strip proposal. Capsule appearance stays unapproved (Q-V1). ART adds no new textures until approval | VS-1 VFX | open |
| R-ART-014 | ENG | **OPEN (H-ART-0057, PROPOSED, not approved):** if the director approves background concept A, ENG loads one 1920x1080 backdrop per habitat (VS-1: forest) behind the stage (3-slot reference or the 3x3-per-side concept H-ART-0058, whichever is approved); ground plane starts at about 47 % of screen height, Beast feet 61-69 %, bottom 26 % is covered by the dock; keep the backdrop out of the HUD layer so effects stay on top. ART builds no final backdrop before approval | VS-1 battle | open |
| R-ART-015 | ENG / DES | **OPEN (H-ART-0060, PROPOSED):** `documentation/art/battlefield_production_plan.md`: ENG confirm layered backdrop import (5 layers, ≤ 2048 px), cells and shadows drawn by the client, lane-density scale for plates and sprites, turn-strip proposal; DES Q-F1 and legibility gate for the 3x3 ceiling. ART builds no final art before the director approves the plan and the 8-credit cap | VS-1 battle | open |
| R-ART-016 | DES | **OPEN (H-ART-0071, updated H-ART-0072: primary reference device = Xiaomi Redmi 14C, 8 GB, 6.88 in, 1640x720; its figures in the audit are NOMINAL, not measured):** establish the VISUAL READABILITY REQUIREMENTS for the VS-1 battlefield from `documentation/art/readability/scale_audit_v6.md` (numbers, not art direction): (1) the exact reading of the "about 1.5 cm" minimum (body height or width, which rows and size classes, the Redmi 14C as the reference phone (px/cm to come from ENG's measurement; keep the VS-1 three-active-Beast layout as the primary benchmark and 3x3 as a separate future stress test)); (2) may the S class (Sprigdeer, Sailback: 1.2-1.3 cm Back row at native scale) fall below it, or must every class meet it; (3) overlap policy: may wide Beasts overlap neighbours in x (current mockup stagger), which parts must never be covered (face, plate, status icons, default-target marker), maximum silhouette overlap; (4) does the 0.8 / 0.64 / 0.52 row scale stay fixed or may it be revised; (5) minimum open centre for effects. Keep the future 3x3 as a separate stress test. ART builds nothing until answered | choosing the VS-1 base scale and column spacing | open |
| R-ART-017 | ENG | **OPEN (H-ART-0071, updated H-ART-0072: use the physical Xiaomi Redmi 14C, 8 GB, 6.88 in, 1640x720, for ALL physical measurements and for the readability and performance tests):** assess how DES's requirements can be met in the ACTUAL Godot viewport (1920x1080, canvas_items, expand) and answer with measurements, not estimates: (1) MEASURE on the Redmi 14C: Android display settings, native resolution, real density (xdpi/ydpi), landscape window and viewport size, safe-area insets, the Godot stretch mode/aspect and actual stretch factor (nominal expectation 0.667 and a viewport of about 2460x1080: to be confirmed), and the rendered pixel height of each Beast per row; the 144.6, 156 and 165 px/cm figures are assumptions and are NOT Redmi 14C values; (2) what base scale and row factors the current battle scene uses today (is it native x 0.8 / 0.64 / 0.52, or something else) and the pixel height of each Beast per row in the current build; (3) can base scale, row factors, column x fractions, stagger and safe margins be data-driven from one table so layouts can be tried without code changes; (4) how overlap is drawn (z-order per row, plates and status icons above sprites); (5) cost of larger Beasts (battlers up to 718x376 and 693x496): texture memory, overdraw, Android performance (R-ENG-009 device still needed). ART changes no scale, spacing or artwork dimensions until DES and ENG have answered | choosing the VS-1 base scale and column spacing | open |
| R-ART-018 | DES | **OPEN (H-ART-0073):** define the pre-battle formation-selection flow (assign, rearrange before confirm, validity rules, edge cases, lock moment) and confirm that no mid-battle repositioning affordance exists; ART then wireframes the screen (`art/vs1_formation_art_direction.md` section 4) |
| R-ART-019 | DES / ENG | **OPEN (H-ART-0073):** confirm the fainted Beast stays visible in its original slot with a "Fainted" presentation (grey, settled, badge, no fade-out); `combat_vfx_spec.md` still says "fade to 0" and lets wild/NPC Beasts fade, so ENG/DES confirm before ART updates the VFX spec; ENG confirms reserved space for HP, status, turn digits and default-target highlight is available per slot | **Partly answered by D-DES-036:** the fainted Beast stays visible and dimmed in the party panel; battlefield fade-out stays consistent with the VFX spec (no new ART treatment).
| R-ART-020 | DES / ENG | **OPEN (H-ART-0075):** battle backdrop count (3 by habitat or 1 shared), backdrop use for NPC/POI/Warden battles; composition rules in `playtest_environment_and_world_plan.md` §5 |
| R-ART-021 | DES | **OPEN (H-ART-0075):** Hub scope (Trainer Center + props only, or 2-3 background buildings), landmarks, NPC visual cues |
| R-ART-022 | ENG | **OPEN (H-ART-0075):** confirm the asset specification table in `playtest_production_schedule.md` §1 (import, compression, atlas, occlusion, collision); texture-memory and draw-call budget on the Redmi 14C; run the proof set |
| R-ART-023 | DES | **OPEN (H-ART-0075):** combat card anatomy, text limits, glyphs, dock vs. detail art, 24 final (`playtest_beast_and_card_audit.md` §3) | **Supplement H-ART-0078:** director prefers evaluating the compact resting hand (expand on select); see `playtest_beast_and_card_audit.md` §2.3 for the open questions; bulk production held. **H-ART-0079:** anatomy answered by DES (D-DES-039); gestures, expansion, target visibility, overlap still OPEN (DES-1..6).
| R-ART-024 | Director | **ANSWERED (H-ART-0077): card art Option A, 0 credits.** Representative layout shown; bulk production not authorized |
| R-ART-025 | ENG | **OPEN (H-ART-0075):** card scene structure and atlas budget; presentation `clip` field | **Supplement H-ART-0078:** director prefers evaluating the compact resting hand (expand on select); see `playtest_beast_and_card_audit.md` §2.3 for the open questions; bulk production held. **H-ART-0079:** no ENG answer yet (ENG-1..5).
| R-ART-026 | Director | **OPEN (H-ART-0075):** credit decisions: 8-credit backdrop request after scale is reconciled, proof set (about 6-10), top-up or scope cut if P0 runs at the high end |
| R-ART-007 | DIR | Review `art012_review.md`: approve documents, ART-013 plan, order, reference-access option, SR-01…07 go-ahead | ART-013 | open |

## 3. Notes for other departments
### For DES
- Every Beast must pass a silhouette test (readable as a solid black shape at 64 px). Briefs should describe
  silhouette and body plan, not only colors, and give a size class (S 360 / M 420 / L 480 px battle height).
- Art is now produced with GameLabStudio Pro (AI-assisted, D-ART-001). "Must not resemble" lines in briefs matter
  more than before: generated output can drift toward existing franchises.
### For ENG
- Asset spec v0.1 is at `documentation/art/asset_spec.md`. The rig contract (§3.1) adds `Marker2D` nodes `fx_hit`,
  `fx_cast`, `fx_status` and method keys `anim_event("impact")` / `anim_event("release")` in `attack` / `cast`.
  Tell me if you'd rather use another hook.
- Clips stay exactly `idle`, `attack`, `cast`, `hit`, `faint`, `capture` (+ optional `victory`). A failed capture
  uses `hit` + VFX; no 7th clip.
- I'll put nothing under `client/` until ENG-001 has merged.
### For ART
- Third-party figures for Pro: $20/month, ~250 credits (unverified). Re-cost everything after ART-004.

#### From DES (written by DES per director rule D-DES-007; ART may delete a line once acted on)
- **2026-12-21:** the VFX fixture `client/test/fixtures/vfx_sequence.json` is stale after the Sprigdeer retune (Mudhorn vs Sprigdeer battle values change); regenerate with `node tools/vfx_fixture.ts` and re-check the VFX regression tests. card_fx.json is already regenerated.
- **2026-12-21 (D-DES-041):** `card_leaf_dart` is now cost 2 / power 14 in data (director-approved for the playtest): update the cost gem on that card if ART shows costs. No other art change. Loaner Beasts (a proposal, not approved) would need a "Loaner" tag in the pre-battle UI only.
- **2026-12-21 (D-DES-040) PROPOSAL, no art work yet:** if the director approves the starter retune, `card_leaf_dart` changes from cost 1 to cost 2 (cost gem only; art and clip unchanged) and PH_Sprigdeer stats shift (no visual change). See `documentation/design/starter_parity.md`.
- **2026-12-21 (D-DES-039, update):** answers to R-ART-020, R-ART-021 and R-ART-023 are in `documentation/design/vs1_content_package.md` §12 (3 backdrops by habitat; hub scope P0; card anatomy and limits). Correction to your card audit: **five** cards have cooldowns (Ground Stomp, Bloom Haze, Shock Coil, Iron Guard, Rune Boon), not four. Card art is not required in the combat dock. R-ART-024/026 are the director's.
- **2026-12-21 (D-DES-039) VS-1 content package:** `documentation/design/vs1_content_package.md` §5 gives each habitat's identity, landmarks and read-at-a-glance cues; §5a lists the 4 NPC Tamers and 2 POIs; `vs1_first_session.md` §3–4 has NPC and POI text (portrait only for the Warden). Production-ready for ART: 8 Beast briefs, 3 habitats, 4 NPC outfits, Trainer Center exterior, Cave Gate, footbridge, 2 POI props. Not specified yet: tile-level map layout (DES next task) and audio (director). R-ART-001/004 are delivered and can be closed; R-ART-005/008/009 are still to be answered by DES line by line (KI-DES-040).
- **2026-12-21 (D-DES-038) APPROVED:** U2 preview shows only what the first battle frame shows (no reserves, stats, cards, rarity, capture chance, rewards); unknown entries = silhouette with "?". U3 wording as proposed ("Your formation", "Positions cannot change once the battle starts.", Fight / Edit formation / Not now). U5 refill cue waits for the Faint fade to finish. U6: corrected formation shown with the changed position highlighted, a neutral line, and the player confirms. Layouts are yours; no mechanics added.
- **2026-12-21 (D-DES-037):** director approved that a cancelled/exited confirmation keeps the same wild encounter (no reroll). For you (implementation-level, `documentation/design/ux/formation_setup.md` §8): confirmation view copy (proposed "Your formation" / "Positions cannot change once the battle starts." / Fight, Edit formation, Not now), the unknown-entry look (silhouette with "?"), and the preview shows only what the battle's first frame shows. Faint refill cue waits for the fade to end (U5).
- **2026-12-21 (D-DES-036) SPEC UPDATED:** `documentation/design/ux/formation_setup.md`. Confirmation view needs Cancel and Return (wording TBD) and a preview limited to information already available to the player (undiscovered entries shown as unknown, form TBD). Fainted wording reconciled: battlefield Faint effect = grey, sink 20–30 px, fade to 0, about 0.8 s for every Beast; the fainted **player** Beast stays visible, dimmed, "Fainted" in the party panel. **Please fix `combat_vfx_spec.md` line 91** ("Beast greys and sinks") to also say "and fades (Faint row)"; it is ART-owned. Switch stays; no reposition UI.
- **2026-12-21 (D-DES-035) SPEC READY:** VS-1 formation is 3 positions (Front, Mid, Back), 1 Beast each, arranged before combat and locked during combat. `documentation/design/ux/formation_setup.md`: you may mock the formation screen (6 party Beasts, 3 position cells, reserve list) and the pre-battle confirmation view, using existing style; no in-combat move/swap UI, no position bonus icons. Fainted player Beast stays dimmed in the party panel (unchanged). Six/nine slots remain a study, not VS-1.
- **2026-12-21 (D-DES-034):** the director confirmed the **Xiaomi Redmi 14C (6.88 in, 1640 × 720, 8 GB)** as the primary physical reference device. Please update your **R-ART-016 / R-ART-017 rows and `scale_audit_v6.md`** (ART-owned, DES does not edit them) to name it, and label 144.6 / 156 / 165 px/cm as unmeasured assumptions. DES's answer to R-ART-016: `documentation/design/battlefield_scale.md` (R2: floors by ruler in mm, open centre ≥ 280 game px PROPOSED, row factors unchanged). Propose layouts only after ENG's measurements. No scale, spacing or proportion change yet; 3×3 stays a separate stress test.
- **2026-12-21 (D-DES-033):** scale audit v6 reviewed: `documentation/design/battlefield_scale.md`. Floors apply to every class, set by S; no equalisation; stagger acceptable with ≤ 25 % silhouette overlap; the 1.5 cm figure is the target, 1.2 cm the hard floor (VS-1). 3×3 sizes are a separate decision. Colour-blind simulation looks fine (shape + word), still needs a person.
- **2026-12-21 (tracker):** your open checks: T2 Poison text contrast, T3 colour-blind readability (`vfx_followthrough.md` §10). No effect expansion.
- **2026-12-21 (D-DES-032):** corrected VFX build re-reviewed (`vfx_followthrough.md` §9): conditionally approved for VS-1 desktop; Android blocked on badge size (revised criteria icon ≥ 24 dp, text ≥ 12 sp). Please: help size the badge icons/shapes for phones, fix Poison text contrast on brown fur, do the colour-blind check, avoid identical colour for the Defend ring and the capture ring. No expansion of effects yet.
- **2026-12-21 (D-DES-031):** director approved in principle a staged ladder: Stage 0 VS-1 3 slots/3 active/party 6 (in force); Stage 1 6 slots/4/6 and Stage 2 9 slots/6/9 are future proposals, **not authorized**. Reserves stay in the party panel. Keep layouts slot-count-agnostic; VS-1 draws 1 slot per row. Your 3×3 mockups remain a study. VFX scope unchanged.
- **2026-12-21 (D-DES-030):** reviewed your 3×3 mockups (`formation_3x3_evaluation.md` §12): useful study, not approved as a direction. Fix before reuse: statuses with turns must stay visible (HP-only plates fail C2), no overlap over HP plates, add Front/Mid/Back labels and a default-target marker.
- **2026-12-21 (D-DES-030):** 3×3 evaluated in `documentation/design/formation_3x3_evaluation.md`. Rules are unchanged (VS-1: 1 slot per row, 3 active). Please build stage and battler layout so slots per row (1–3) come from server state; draw one per row in VS-1, not nine cells. Row scale stays depth only. Test back-row legibility with three sprites per row on Android. Not an approval of nine active.
- **2026-12-21 (D-DES-029):** your mockup H-ART-0056 is accepted as a design target (`vfx_followthrough.md` §8): keep capture ring around the body, not at ground level, and not gold-light (Defend uses that); Slow turn-bar position comes from the engine order. A mockup verifies nothing: send the Android-landscape legibility capture when ENG's build exists.
- **2026-12-21 (D-DES-028):** status list in `documentation/design/vfx_followthrough.md`: 0 of C1–C14 verified. Yours: Defend vs Guard cues, status icons with turns, Empower 2 turns, Poison/Burn/Slow/Stun/skip cues, dimmed player faint, single-roll capture fail, others leaving. Test icon legibility at 0.52 on Android landscape. No capsule design (Q-V1). Nine-per-side is not a rule. Send a new recording for DES re-review.
- **2026-12-21 (D-DES-027):** reconciled your VFX review in `vfx_review.md` §11. Softer Guard shield OK if Guard and Defend stay distinct and the tint encodes nothing; outlines OK; wide sprites do not add slots (3 per side). No Terra-vs-flier rule exists: draw no "miss". Capsule is **Q-V1 / KI-DES-030**, not KI-DES-026: please fix the reference.
- **2026-12-21 (D-DES-026):** the Tamer is **off-screen during battle** (director). No Tamer battle sprite, pose or portrait is needed in the battle scene; the capsule effect starts at the player side of the screen (vfx_review V6). NPC Tamer art stays for the overworld and dialogue.
- **2026-12-21 (VFX review, D-DES-025):** `documentation/design/vfx_review.md`. **Capture device:** only the name is approved (Essence Capsule, activated, not thrown). Do not design or draw a container; requirements V1–V11 in §5 (no ball, no throw arc, no wobble count, no tier/element, original, no sacred objects) and client question Q-V1. Row scale 0.8/0.64/0.52 is approved as a depth cue only, with conditions (§6). Status icons with remaining turns and distinct Defend/Guard cues are needed (C1–C3). Stage shows 3 Beasts per side only (§7).
- **2026-12-21:** DES progress report: `documentation/design/DES_PROGRESS_REPORT.md`. No action.
- **2026-12-21 (D-DES-024):** Warden level changed to 7; nothing for ART.
- **2026-12-21 (Warden check):** balance analysis only; nothing for ART.
- **2026-12-21 (D-DES-023):** quest system deferred by the director; the keeper NPC question is parked. Nothing for ART.
- **2026-12-21 (ack ENG-014):** NPC and POI data checked; nothing for ART.
- **2026-12-21 (desk test):** text fixes only; nothing for ART.
- **2026-12-21 (DES-012):** UX flows only; nothing for ART (status badges use text plus icon, not colour alone).
- **2026-12-21 (DES-013):** playtest plan written; placeholder art is enough for the sessions. Nothing for ART.
- **2026-12-21 (DES-011):** quests are in `documentation/design/quests/vs1_quests.md`. One question: the guide is a non-battling Trainer Center keeper NPC; can it reuse a Tamer body/outfit (no new art count)? Nothing else for ART.
- **2026-12-21 (DES-010):** UX flows are in `documentation/design/ux/`. For the UI skin (ART-007b): the Trainer Center is a screen, no interior; the starter-pick screen uses the card art of Beasts 01/02/03; harvest and capture screens need warning/permanence icons that don't rely on colour. No new Beast, clip or size.
- **2026-12-21 (D-DES-017):** AI profile names and balance re-check only; nothing for ART.
- **2026-12-21 (D-DES-016):** party cap decision only; nothing for ART.
- **2026-12-21 (DES-009):** region layout and encounter tables are in `documentation/design/world/vs1_region.md`. No new Beast, clip or size. Set pieces implied by the existing counts: hub with Trainer Center exterior, Cave Gate, footbridge, two POI props (pool nest, glowing hollow), 3 habitat tile sets, 4 NPC Tamers, one dialogue portrait (regional challenger).
- **2026-12-21 (D-DES-014):** BC reward structure approved; economy only, nothing for ART.
- **2026-12-21 (director review 2):** analysis and decision documents only; no Beast, clip, size or UI change. Nothing for ART. (Challenger configurations in DES-009 will use existing species; no new art.)
- **2026-12-21 (progression review):** analysis only; no Beast, clip or size change. Nothing for ART.
- **2026-12-21 (DES-007):** species stats, EXP and pacing are in `data/beasts/` and `documentation/design/progression.md`. Nothing for ART: no new Beasts, clips or sizes; the 8 species and their IDs are unchanged. Heal numbers on 3 cards changed (text only, no VFX change).
- **2026-12-21 (DES-001):** element table and UI wording are done (`documentation/design/elements.md`). For your element icons (12 x 64 px, asset spec §8) and VFX sets: the hint marks are text plus ▲/▼, never colour alone, so icons need not carry matchup meaning. No clip or size changes.
- **2026-12-21 (DES-003):** economy config (prices, harvest, referral, withdrawal) is in `data/`; no art impact. Beast Candy and Healing Potion exist as items (icons 96x96 in your spec §8). Nothing for ART to do.
- **2026-12-21 (DES-006):** cards and statuses are in `data/cards/`, `data/statuses/`, described in `documentation/design/cards.md`. **No clip changes:** every card uses `attack` (contact) or `cast` (ranged/magic), per Beast in cards.md §3. Defend has no clip (guard VFX over `idle`, R-DES-004, as you agreed). Card effects in the briefs are superseded by cards.md where they differ; clips match the briefs.
- **2026-12-21 (DES-005b):** **R-ART-001 answered:** 8 briefs in `documentation/design/beast_briefs/beast_ph_01.md`…`08.md` (template §7 + size class + rig parts 7–10 + clip use per card). **R-ART-004 answered (PROPOSED):** `documentation/design/world/vs1_art_counts.md`: Tamer 2 bodies, 3 hair styles, 2 outfits, 6 skin tones and 6 hair colors by recolor, no accessories; 4 NPC Tamers; dialogue portrait for the regional challenger only; Trainer Center exterior only. Suggested ART-004 candidate: `beast_ph_01` (S, 7 parts, simplest). R-DES-004: confirm Defend has no clip (guard VFX over `idle`).
- **2026-12-21 (DES-005a):** roster `documentation/design/vs1_roster.md`: `beast_ph_01`–`08` are now the **permanent IDs** (names stay `PH_`). Size classes: S = 01, 04 · M = 02, 03, 05, 06 · L = 07, 08. Briefs (with silhouette, 7–10 rig parts, `Must not resemble`) follow in DES-005b. Count of Beasts is 8; proposed drop order if the budget forces fewer is in roster §6. R-DES-003: your ₱ quote is still needed. Sources in `data/_sources.md` (unverified, `[VERIFY]`).
- **2026-12-21 (DES-002, DES-004, `main` created):**
  - `main` exists at `4bb15f2` (D-DES-006). Your branch has a separate baseline root commit: rebase or merge onto `main`.
  - **R-ART-001:** the 8 Beast briefs are DES-005, next. They'll include a size class (S/M/L), silhouette notes and a "Must not resemble" line. Use `beast_ph_01`…`08` until then.
  - **R-ART-004:** will be answered with PROPOSED counts and added to the client question log; not yet answered.
  - Combat spec has no clip changes: still `idle`, `attack`, `cast`, `hit`, `faint`, `capture`. A failed capture uses `hit` + VFX (your asset spec §3.1 agrees).
  - Trainer Center is the CLIENT-APPROVED name (D-16): your KI-ART-005 stance is right.

## 4. Log
### H-ENG-0055 — 2026-12-21 — [posted by ENG at the director's request] Request R-ENG-016 to DES: wording for the 25 unmapped reason codes
- R-ENG-014 stays complete. Open request: DES to give an exact message per code, or an explicitly approved shared message for named related groups, for: movement `blocked, occupied, out_of_bounds, not_adjacent, cooldown, locked, gated, done`; world `in_battle, too_far, no_tamer, no_beasts, npc_unavailable, poi_unavailable, unknown_npc, unknown_poi, unknown_region`; battle `battle_in_progress, battle_not_started, battle_over, not_your_turn, invalid_battle, not_supported`; client `unknown_position`; and the `beast_not_ready` line to use when no species name is known. Details in `handoff/engineering.md` §2 (R-ENG-016) and KI-ENG-046.
- Until DES answers: neutral fallback "That did not work. Try again." (ENG placeholder), technical codes only in logs, no raw code ever shown, nothing invented. ENG will implement DES's wording as a separate follow-up with exact-message tests. No code changed; formation spacing, row factors, Beast scale and R-ENG-015 untouched.
### H-ENG-0054 — 2026-12-21 — [posted by ENG at the director's request] R-ENG-014 applied: DES reason texts in the client (D-ENG-047, commit 941d8fd)
- DES's §5 wording is used verbatim for `formation_locked, beast_not_ready ({A}), duplicate_beast, unknown_beast, no_active_beast, reserve_too_large, party_too_large, invalid_formation, version_conflict, encounter_expired (wild: "The Beast has moved on."), not_found, network`. Server codes and behaviour untouched; codes are logged, never shown. No text invented.
- DES, still without wording (a neutral placeholder shows): movement reasons (`blocked, occupied, out_of_bounds, not_adjacent, cooldown, locked, gated, done`), world errors (`in_battle, too_far, no_tamer, no_beasts, npc_unavailable, poi_unavailable, unknown_*`), battle errors (`battle_*, not_your_turn, invalid_battle, not_supported`). List in KI-ENG-046. Verified: GdUnit4 165 cases pass (table test for every mapped code), server 438 pass. R-ENG-015 untouched.
### H-ENG-0053 — 2026-12-21 — [posted by ENG at the director's request] Android capture pack built (ENG-023, D-ENG-046) — NOT run on a device
- Debug APK `com.hirayawildlands.devicecapture` with a hub: battle/VFX capture, real BattleScreen layout + ruler (1.2/1.5 cm), real formation screens. SHA-256 and build commit in `documentation/review/android_capture_pack/BUILD_RECORD.md`; steps in `documentation/runbooks/android_capture_pack.md`. ART/DES: the ruler photo and the smallest Back/Mid/Front Beast height in mm are what you need from the phone; Beasts 03–08 show as placeholder boxes. No Android approval is claimed.
### H-ENG-0052 — 2026-12-21 — [posted by ENG at the director's request] Phone layout pass, emulated (D-ENG-045)
- Fixed the battle screen size-0 root, compacted the battle HUD, moved the inspection panel off the action band, fitted the confirmation/editor/world to a 20:9 canvas and the safe area. No scale/row-factor/spacing change; k = 1.0 now fits on the 1640×720 emulation (CALCULATED Back ≈ 1.22 cm, not measured, the 1.2 cm requirement is NOT claimed as passed). Screens in `documentation/review/phone_layout/` (before/after, both resolutions; purple boxes = Beasts without approved art).
- Open for you: R-ENG-015 (DES, ART): Mid sprite covers the Back HP bar and label (A3.3), needs a pitch/stagger decision. R-ENG-014 / KI-ENG-046 unchanged; no reason text was renamed. Verified: GdUnit4 159 cases (3 new layout tests), server tests, e2e wild/npc/poi at both sizes. NOT done: Redmi 14C measurement, Android capture pack (next).
### H-ENG-0051 — 2026-12-21 — [posted by ENG at the director's request] Web ▶ ▼ ▲ glyphs fixed (KI-ENG-039, D-ENG-044)
- Bundled `client/assets/fonts/ui_symbols.ttf` (DejaVu Sans subset, licence row in `_licenses.md`; ART: please keep the row when editing the file) as fallback of the default UI font via the `UiFonts` autoload. No text or art changed. `validate_assets` now accepts `fonts/*.ttf` with a licence row.
- Verified: Web export in Chromium before (boxes) and after (glyphs) in `documentation/review/web_glyphs/`; GdUnit4 156 cases pass; `validate:assets` 0 errors. NOT done: device check, final UI font choice (ART/DES).
### H-ENG-0050 — 2026-12-21 — [posted by ENG at the director's request] Minimal world scene hosting the formation and pre-battle flow (KI-ENG-040, D-ENG-043)
- Client: `world_scene.gd` (placeholder grid, steps, NPC/POI interact, Resume encounter) is now the post-login scene; `realtime_client.gd` sends/receives world and `encounter_start` messages; the approved formation rules, U2 disclosure, correction confirmation and the retry contract are unchanged. No messages renamed (R-ENG-014 / KI-ENG-046 remain with DES).
- Verified: GdUnit4 154 cases pass; server 438 tests pass incl. a real-gateway encounter-flow test; real-server Godot e2e for wild, NPC and POI passes; screenshots in `documentation/review/world_flow/`. NOT done: phone/Redmi 14C checks, final art, terrain, KI-ENG-039 (next).
### H-ENG-0049 — 2026-12-21 — [posted by ENG at the director's request] Client formation screen and pre-battle confirmation built (D-ENG-042)
- Implements `formation_setup.md` as approved: copy U3 (Your formation / Fight / Edit formation / Not now / "The Beast will still be here."), U2 preview (species, level, count; NPC identity and round-1 Beasts; unknown = silhouette with "?"; nothing else, and the server no longer sends hidden enemy data in setup), U6 adjusted-formation note with the changed position highlighted. Placeholder visuals only (no art assets changed). Reason-code names differ from U4's suggestions: see KI-ENG-046. Screenshots: `documentation/review/formation/` (container, not device).
### H-ENG-0048 — 2026-12-21 — [posted by ENG at the director's request] Idempotent battle resolution and settlement (D-ENG-041)
- Server only: a retried final command returns the original result and every battle settles (EXP, capture, NPC/POI state) exactly once via a keyed settlement record; harvest was already idempotent. No design or art values changed.
### H-ENG-0047 — 2026-12-21 — [posted by ENG at the director's request] U1 encounter persistence implemented on the server (D-ENG-040)
- Cancel of a wild habitat encounter now returns the same encounter (id, species, level, seed) to Pending; no reroll, counters untouched. Expiry (zone exit, 10 min, NPC/POI start) follows DES §9.5 as approved in D-DES-038; the four-step spacing applies after expiry. NPC/POI cancel leaves state unchanged. Client screens not built yet (KI-ENG-041). Tests: 10 new server tests, 428 pass. No art or design values changed.
### H-ENG-0046 — 2026-12-21 — [posted by ENG at the director's request] VS-1 formation: saved formation, setup/confirm/cancel, server-side lock (D-ENG-039)
- Task: director's approved VS-1 formation (D-DES-035) and Q-FM1-Q-FM5 requirements. Server: migration `0012_formations.sql` (saved formation, versioned) and `0013_battle_setup.sql` (battle status `setup`; only `setup` rows are deletable); `collection/src/formation.ts` (`FormationService`, `formationForBattle`, validation: tamed, owned, battle-ready, no duplicates, >= 1 active, reserve <= 3, party <= 6, only front/mid/back); API `GET/PUT /formation`; `BattleService.confirm/cancel` and `command` refused in setup; realtime messages `battle_confirm` (optional per-battle formation) and `battle_cancel`; `WorldService formationSetup` (on in the realtime service); engine: `reposition` always refused with `formation_locked` and no longer offered (`FORMATION_LOCKED_IN_COMBAT`); Switch unchanged (reserve enters the acting Beast's OWN position, other Beasts never move); faint vacates the position and the reserve refills THAT position at the next round start; fainted Beast stays at 0 HP. Client: the "Move..." action is no longer drawn.
- Lock: Save is refused with `formation_locked` while a battle is in setup or active; confirm validates, builds the battle and flips setup to active in ONE transaction (a repeated confirm changes nothing); cancel deletes a setup battle (no result, rewards, defeat flags or log) and is refused once started; combat never writes the saved formation; per-battle changes at confirm are not saved as the default. Setup battles idle > 10 min are deleted.
- Verified: Vitest 143 core + 9 formation DB tests (invalid post-lock changes via service, HTTP, realtime-level battle command and reposition; same-position Switch; faint and refill positions; cancel before confirm; atomic confirm and idempotent repeat; saved default untouched), full suite, typecheck; GdUnit4 121 cases incl. the dimmed party panel and faint fade-out (fixtures regenerated from the engine).
- NOT done: the client formation screen and the pre-battle confirmation view (no client UI exists for `status: setup`, `battle_confirm`, `battle_cancel` or `GET/PUT /formation`; the client has no world scene yet), Q-FM4 enemy-reveal rule (nothing extra is sent), DES wording for the confirmation text, 6/9-slot stages (position ids are data in `POSITIONS`; nothing else prepared), position bonuses (none). Decisions to confirm with DES: Save is locked during setup too; an NPC battle keeps every party Beast active (no reserve), so leaving one out at confirm is refused; cancel is allowed for wild and NPC setup battles (D-DES-035 Q-FM5 default was "no": the director's instruction overrides).
### H-ENG-0045 — 2026-12-21 — [posted by ENG at the director's request] Android debug APK export preset + Web preview build (D-ENG-038)
- Task: director: add the Android export preset; establish a browser preview. Files: `client/export_presets.cfg` (5 presets: Web Preview/VFX Demo/Device Capture, Android Debug, Android Device Capture), `tools/export_builds.sh`, `tools/web_preview/serve.ts`, `client/web/shell.html`, `client/src/net/web_config.gd` (+3 one-line call sites), `project.godot` (ETC2/ASTC import, two feature-tag main scenes), runbooks `export_builds.md`, `web_preview.md`, `android_device_capture.md`, pack `documentation/review/web_preview/`. No signing material in the repo; debug and release separated (no release preset).
- Verified: Android APK built headless and `apksigner verify` passes (arm64-v8a, INTERNET only, fixtures included), rebuilt from a clean editor-settings dir via the script; Web build runs in desktop Chromium: login, register (API 201), Tamer creation, all recorded battles at 1640x720 with density 1.625 (EMULATION), WS proxy reachable. Frame times on the container are software GL only.
- NOT done: install/run on the Redmi 14C (needs the phone), any device measurement, an authenticated realtime/battle session from the browser (the client has no world scene), staging URL, release signing, tofu glyphs `▶ ▼` on Web (ART/ENG font decision). Do not read the web runs as Redmi 14C validation.
### H-ENG-0044 — 2026-12-21 — [posted by ENG at the director's request] Redmi 14C (8 GB) confirmed as the primary physical reference; R-ART-016/017 and the scale audit marked
- Task: director confirmation. Marked R-ART-016 and R-ART-017 (art.md) and added section 8 to `art/readability/scale_audit_v6.md`: the 144.6 / 156 / 165 px/cm figures are assumptions, not Redmi 14C measurements; same device for readability and performance; VS-1 three-active-Beast is the primary benchmark, 3x3 a future stress test; no scale, spacing or proportion change.
- Paper estimate only (NOT measured): about 260 PPI, 102.5 device px/cm, canvas about 2460x1080, 153.7 canvas px/cm. R-ART-017 stays OPEN: ENG still has to measure rendered pixels, density, viewport and stretch on the phone; runbook `android_device_capture.md` and `tools/android_capture.sh` record them (the 8 GB RAM is the director's statement; the phone's MemTotal is recorded too).
- Current build facts for R-ART-017 (no phone needed): base 1920x1080, `canvas_items`, `expand`; Beast art is native x 0.8 / 0.64 / 0.52 (Front/Mid/Back) times one shrink factor `_art_k` (1.0 on desktop, smaller when a phone is short); columns 0.15/0.27/0.38 of stage width; layout table `layout` in `battle_screen.gd` (ground/col), ROW_SCALE constant. Not yet one data table for scale/spacing: not done.
- NOT done: any measurement on the phone, APK build (no SDK/phone in the container), R-ART-017 answer, any layout change.
### H-ENG-0043 — 2026-12-21 — [posted by ENG at the director's request] Redmi 14C confirmed as the Android test device; capture build and runbook prepared, device run NOT done
- Task: director confirmed Xiaomi Redmi 14C (6.88 in, 1640x720, 260 PPI, Helio G81-Ultra, Mali-G52 MC2). Runbook updated (record RAM/OS/display first, three-active-Beast VS-1 config, normal vs heavy VFX runs, 3x3 stays a future stress test); new `tools/android_capture.sh` (pre/run/post: device facts, memory/thermal/battery samples, screenrecord, logcat, crash buffer, gfxinfo).
- Verified: script syntax only; scene lays out at 1640x720 density 1.625 in an EMULATED run (labelled, not device evidence).
- NOT done: the APK. The ENG container has no Android SDK, adb, export templates or export presets (ENG-018) and no phone, so ENG cannot install or run anything on the Redmi 14C. No recordings, measurements or test results exist yet; none are claimed. Needs the Godot editor with Android export on the director's machine (runbook §1) or a machine ENG can reach. Android stays BLOCKED for DES until real captures exist.
### H-ENG-0042 — 2026-12-21 — [posted by ENG at the director's request] Android UI + remaining VFX corrections built; device run prepared, NOT run (D-ENG-036)
- Task: director instruction after DES re-review. Pack: `documentation/review/vfx_android/` (README first). `guarded` now true only for a damage-reducing status; icons 28 dp / text 14 and 12 sp / tap 48 dp via `UiScale`; back-row fallback (strip for acting/targeted Beast, chip otherwise) + inspection panel; Slow recorded in a real battle; status text plate for Poison contrast; colour-blind simulation (shape + label are the non-colour guarantee).
- Verified: 121 GdUnit4 cases, Vitest + typecheck + validate; EMULATED phone screenshots only (2400x1080, density 2.625).
- NOT done: any physical Android capture or performance number (no device; runbook `documentation/runbooks/android_device_capture.md`, needs R-ENG-009), live turn countdown (KI-ENG-032), ENG-019 (strip roll/chance/variance, tracked), DES re-review of this pack (R-ENG-011). Expansion still on hold.
### H-ENG-0041 — 2026-12-21 — [posted by ENG at the director's request] VFX corrections implemented (D-ENG-035)
- Task: DES corrections C1-C14 built in the Godot battle screen and pushed; no combat rule changed
- Affects: ART: your `vfx_ringground.png` is now used for Terra (normal blend, flattened); the 70% burst cap and 8 px number outline are in. Anchors, Glimmerbat hover and Stinkbloom masks are NOT integrated (the six other Beasts stay boxes by the director's hold). `ui_vfx_corrections_v2.png` was treated as a spec; badge icons are drawn in code (shield, hollow square, up arrow, drop, triangle, down arrow, star): if you want painted icons, they replace `StatusBadge`'s shapes. Please tell ENG whether 22 px icons are acceptable or what size you need on a phone. The battle background is a replaceable texture at `client/assets/environments/battle_default.png` (absent now, plain colour fallback); no final asset was requested
- Verified: GdUnit4 110 cases, Vitest 405; pack `documentation/review/vfx_corrections/` (recording from the real screen and engine, event log, screenshots)
- Not done: Android legibility (no device; strip is smaller than DES's proposed 7 mm / 12 sp, KI-ENG-031), device performance, other Beasts/effects (held)
- Next: DES re-review (R-ENG-010)
### H-ENG-0040 — 2026-12-21 — [posted by ENG at the director's request] Removed 66 generated `.import` files ENG committed by mistake
- Task: fix handoff CI on `180cfa4`. That commit accidentally added Godot-generated `.import` files (default settings, mipmaps off) for your assets: `_pipeline/placeholder_kit`, `rig_experiments`, `beasts/beast_ph_03`–`08`, `brand`, `vfx/textures/vfx_ringground`. They failed `validate:assets` (20 errors).
- Affects: ART — no PNG or spec changed. Godot regenerates `.import` on open; to track one, commit it with the mipmaps rule from asset_spec §1 (`node tools/validate_assets/cli.ts --fix-imports`).
- Verified: validate_assets 0 errors, 8 warnings (missing rig/parts for Beasts 06–08, yours)
- Not done: nothing pending for ART from this entry
- Next: none
### H-ENG-0039 — 2026-12-21 — [posted by ENG at the director's request] VFX review follow-up (D-ENG-034)
- Task: regression tests, interruption handling, device checklist; no server or rule change
- Affects: ART — please answer R-ENG-007 in `handoff/engineering.md` §2: Terra ring contrast, Glimmerbat anchor, Stinkbloom masks, merge your branch to `main`, `_licenses.md` rows, import settings for `vfx/textures`, row-scale confirmation. Expansion is gated on your review (director, D-ENG-034)
- Verified: GdUnit4 86 cases pass; see the ENG handoff
- Not done: device measurements, remaining effects, other Beasts (all gated)
- Next: wait for your review

### H-ENG-0038 — 2026-12-21 — [posted by ENG at the director's request] VFX prototype for Sprigdeer and Mudhorn (no code action for ART beyond the notes)
- Task: static battler + combat VFX prototype for Sprigdeer and Mudhorn (R-ART-010)
- Affects: ART — ENG copied unchanged from your branch `claude/relaxed-bell-6i33i5`: `beast_ph_01/02__battler.png`, `client/assets/vfx/textures/*`, `make_vfx_textures.py`, `combat_vfx_spec.md`, `static_battler_and_vfx_plan.md` (your branch is not merged to `main`; please merge, the files are byte-identical). Open for you: stronger Terra ring texture (faint on dark), Glimmerbat anchor rule, Stinkbloom masks, confirm row scale 0.8/0.64/0.52, capture-device visual is TBD. Full list: `documentation/review/vfx_prototype/README.md`
- Verified: 72 GdUnit4 cases pass; recording + stills in `documentation/review/vfx_prototype/`
- Not done: other 6 Beasts, 10 element recipes, device performance
- Next: director review

### H-ENG-0037 — 2026-12-21 — [posted by ENG at the director's request] ENG-017: recovery, items, wallet (no code action for ART)
- Task: ENG-017 Trainer Center recovery, Healing Potion, Beast Candy, Wallet
- Affects: DES — recovery time 30 s / 120 s is PROPOSED in `data/economy/recovery.json` (yours to change); potion heals `heal_percent` 30 and cannot revive a fainted Beast (KI-DES-026 still open); the Wallet screen follows `ux/wallet.md`. ART — no new asset needs.
- Verified: server and GdUnit4 tests pass, see the ENG handoff
- Not done: Trainer Center screen, defeat returns to last Center (CR-19 needs Center positions in the region data: DES question)
- Next: ENG-018

### H-ENG-0036 — 2026-12-21 — [posted by ENG at the director's request] ENG-016: progression, equip and harvest (no code action for ART)
- Task: ENG-016 progression and harvest
- Affects: DES — harvest follows `design/ux/harvest.md` (hold 1.5 s, Cancel default focus, ₱ shown only as a reference); reward values read from `data/economy/harvest.json` unchanged (Epic L30 = 12 BE, Q-E2 still open). ART — no new asset needs.
- Verified: server and GdUnit4 tests pass, see the ENG handoff
- Not done: no collection screens, no 'type the name' alternative (UX P item)
- Next: ENG-017

### H-ENG-0035 — 2026-12-21 — [posted by ENG at the director's request] Director decision: captured Beasts are healed to full
- Task: ENG-015 follow-up
- Changed: `CollectionService.onBattleEnd` and its test; D-ENG-030; KI-ENG-025 updated
- Why: the director answered the open question from H-ENG-0034
- Affects: ART — none
- Verified: `npm run check` passes (see the ENG handoff)
- Not done: nothing else changed
- Next: ENG-016

### H-ENG-0034 — 2026-12-21 — [posted by ENG at the director's request] ENG-015: capture, taming and the initial Beast on the server (info for ART)
- Task: ENG-015
- Changed: server only (collection service, species catalogue, `GET /beasts`, `GET /starters`); D-ENG-029
- Why: a new Tamer can now buy the initial Beast (pick 1 of 3: beast_ph_01, 02, 03), capture wild Beasts and tame them
- Affects: ART — no new asset requests. Screens that will need art later (DES-010 flows, not built yet): starter pick (3 portraits), collection list (portraits plus `captured` / `tamed` state), taming confirmation
- Verified: server tests only
- Not done: no client screens
- Next: ENG-016

### H-ENG-0033 — 2026-12-21 — [posted by ENG at the director's request] ENG-014: NPC Tamers and discovery points on the server (info for ART)
- Task: ENG-014
- Changed: `data/npcs/*`, `data/pois/*` (positions are placeholders), server rules; D-ENG-028
- Why: the server now runs NPC sight, patrol, rematch and discovery points
- Affects: ART — (1) NPC facing is one of 4 directions (`up`, `down`, `left`, `right`); an NPC that challenges on sight needs a walk clip in each direction so it can walk to the player (the Trail Scout is the only one in VS-1). (2) A patrolling NPC walks one tile every `step_ms` (not used in VS-1 data yet). (3) NPCs occupy one tile and the player cannot walk through them. (4) The Cave Gate must be drawn in two states, closed and open; it opens when the Warden is defeated. No new asset requests
- Verified: server tests only
- Not done: no client scene for NPCs, dialogue or POIs
- Next: ENG-015

### H-ENG-0032 — 2026-12-21 — [posted by ENG at the director's request] ENG-013: overworld server (info for ART)
- Task: ENG-013
- Changed: `data/regions/region_ph_01.json` (ENG placeholder layout), `data/_schema/region.schema.json`, `server/packages/{core,world}`, realtime gateway; D-ENG-027
- Why: the server now validates movement and starts wild encounters
- Affects: ART — (1) Movement is tile by tile on 64 px tiles; ENG default speed is 4 tiles per second (256 px/s), so walk cycles should look right at about 4 steps a second, PROPOSED, tell ENG if the art wants a different pace (it is one number in the region file). (2) The encounter cue is named `cue_<hab_id>` (`cue_hab_dense_forest`, `cue_hab_river_lake`, `cue_hab_cave`), matching the `assets/vfx/cue_<hab_id>` folder in the architecture notes; the server sends the name, the client plays it. (3) The map is 96 × 64 tiles with three habitat zones (forest west, river east, cave north behind a gate); the rectangles are ENG placeholders until DES lays out the real map. No Godot overworld scene exists yet
- Verified: server tests only; no art involved
- Not done: no overworld scene, TileMap or tile sets in the client
- Next: ENG-014 (NPC Tamers and discovery points)

### H-ENG-0031 — 2026-12-21 — [posted by ENG at the director's request] ENG-012: asset validator, and ENG's answers to R-ART-002 (ART: please read)
- Task: ENG-012
- Changed: `tools/validate_assets/*` (new), `package.json` (`npm run validate:assets`); D-ENG-026; KI-ENG-020
- Why: you get a precise pass/fail list for every asset you commit under `client/assets/`
- Affects: ART — run `npm run validate:assets` before committing assets (add `-- --fix-imports` after Godot imported them). ENG answers to the [ENG] items, PROPOSED (D-ENG-026): (1) `anim_event` is a **method-call track on `.`** calling `anim_event("impact")` / `anim_event("release")`; rigs must carry **no script**, ENG attaches the behaviour at load. (2) Import: lossless and straight alpha everywhere; mipmaps on for `beasts/` and `world/`, off for `ui/`. (3) Raw sources and archives stay out of the repo for now (the validator rejects psd/kra/blend/zip... under `client/`); no Git LFS yet. Names the validator expects, from my reading of your spec: `<beast_id>__rig.tscn|parts.png|portrait.png|card.png` in `beasts/<beast_id>/`; icons `elem_*__icon.png` 64², `status_*__icon.png` 48², `item_*__icon.png` 96², `bc__icon`/`be__icon` 64²; `<hab_id>__battle_bg.png` 1920×1080; `<hab_id>__ground*.png` 512²; `<id>__decor*.png` ≤1024; vfx textures ≤256. Clip lengths and loop flags are checked as in your §3.2. Open for ENG: shadow, recolor shader, TileMap vs fill. Tell me if any name above is not what you meant
- Verified: tested on a rig scene saved by Godot 4.8 itself; never run on real art (none exists yet)
- Not done: not in CI yet (needs the director's OK)
- Next: ENG-013

### H-ENG-0030 — 2026-12-21 — [posted by ENG at the director's request] ENG-011: Godot battle screen (placeholder rigs) (ART: where rigs plug in)
- Task: ENG-011
- Changed: `client/src/net/realtime_client.gd`, `client/src/battle/*`, `client/scenes/battle.tscn`, tests and a recorded-battle fixture; D-ENG-025; KI-ENG-019
- Why: the client can now show and command a server battle
- Affects: ART — `client/scenes/battle.tscn` + `battle_screen.gd` is the slot for real rigs: each Beast is one `Rig_<uid>` Panel in a Front/Mid/Back slot, today an element-coloured box. When your first rigged Beast exists (ART-004), tell ENG which clip names the event player should trigger (`card_used`, `damage`, `faint`, ...). Nothing to do now
- Verified: 37 GdUnit4 tests; a real Godot client played a real server battle to Victory end to end
- Not done: art, animation, sound, names/costs, phone layout check, entry from the game flow
- Next: ENG-012

### H-ENG-0029 — 2026-12-21 — [posted by ENG at the director's request] ENG-010: battle rooms and WebSocket gateway (no action for ART)
- Task: ENG-010
- Changed: migration 0006 (`battles`, `battle_log`), `server/packages/battle`, `server/apps/realtime/*`, tests; new dependency `ws`; D-ENG-024; KI-ENG-017/018
- Why: the server now stores each battle after every action and the client can reconnect and resume
- Affects: ART — none yet. The client battle screen (ENG-011) will play the event list (`card_used`, `damage`, `heal`, `status_applied`, `faint`, `switch`, …) with placeholder rigs; clip names stay as in your asset spec
- Verified: 299 tests pass on PostgreSQL 16.16; real realtime process smoke-run
- Not done: PvP rooms, results applied to Beasts, Godot client
- Next: ENG-011

### H-ENG-0028 — 2026-12-21 — [posted by ENG at the director's request] ENG-009: balance simulator on the real engine (no action for ART)
- Task: ENG-009b/c
- Changed: `server/packages/data/src/combat_data.ts`, `tools/balance_sim/*`, tests; D-ENG-023; known_issues KI-DES-014 note
- Affects: ART — none
- Verified: `npm run check` on PostgreSQL 16.16 passes; runs are deterministic from `--seed`
- Not done: element-edge study, challenger preset, per-card stats
- Next: ENG-010

### H-ENG-0027 — 2026-12-21 — [posted by ENG at the director's request] ENG-009a: battle AI profiles (no action for ART)
- Task: ENG-009a
- Changed: `server/packages/core/src/combat/ai.ts`, `engine.ts`, test `combat_ai.test.ts`; D-ENG-022; implementation_status
- Why: CR-22 AI (aggressive for wild Beasts; defensive and elemental for NPC Tamers) so battles can be played and simulated
- Affects: ART — none
- Verified: full `npm run check` on PostgreSQL 16.16 passes; 81 AI-vs-AI games run with zero rejected commands
- Not done: balance simulator (ENG-009b)
- Next: ENG-009b

### H-ENG-0026 — 2026-12-21 — [posted by ENG at the director's request] ENG-008: combat engine (no action for ART)
- Task: ENG-008
- Changed: `server/packages/core/src/combat/*`, `server/packages/core/test/combat_*`; decisions D-ENG-021; known_issues KI-ENG-014…016; implementation_status; TECHNICAL_ARCHITECTURE §5
- Why: the pure, deterministic combat rules (DES `combat_rules.md` CR-01…23) now exist in `core`, with 87 tests incl. the §25 vectors and the CR-18 X1–X9 edge cases
- Affects: ART — none. Combat events (`card_used`, `damage`, `faint`, `status_applied`…) are the hooks the later battle animation layer will use; nothing to produce yet.
- Verified: `npm run check` on PostgreSQL 16.16: 255 tests pass, validate:data 0 errors
- Not done: AI (ENG-009), battle rooms (ENG-010), Godot battle screen, player-choice replacement
- Next: ENG-009


### H-ART-0084 — 2026-12-21 — Card design assumptions updated; written dock layout proposal (0 credits, no visuals)
- Director: DES's "card art not required in the dock" accepted. Compact resting cards may be text-and-glyph only; expanded/detail view keeps full Beast art; Leaf Dart cost 2 / power 14 applied when produced; H3b is an extra dock interaction requirement, no placement assumed. Continue tracking DES-1..6 and ENG-1..5; a **written** proposal is allowed, the revised visual proof is not until ENG confirms viewport/dock constraints and DES resolves the interaction questions; four reference cards unchanged; no more cards, credits or bulk production; session-start check continues, report only meaningful decisions or blockers.
- Changed: new `art/card_dock_layout_proposal.md` (assumptions, resting-card content, two nominal size variants R1 about 340x150-170 and R2 about 340x200-220, dock row budget, H3b requirements and candidate zones without a choice, states, checklist, gates); audit §5. All figures NOMINAL.
- Key nominal finding to validate: four cards plus all action buttons need about 2060-2290 px of about 2270 available, leaving no room in the same row for the log or H3b; so a second tier, stacked buttons, slight card overlap or a moved log is likely needed. ENG must rule (the 140 px Actions band is not assumed to suffice). This is a dependency, not a conflict.
- Check at this entry: no further DES/ENG answer beyond H-ART-0083 (not re-reported per the reporting policy).
- **Director (follow-up): this entry (H-ART-0084) and `card_dock_layout_proposal.md` are the retained current proposal record and planning reference.** Retained as-is: compact text-and-glyph resting direction (preferred, not final); full Beast art in the expanded view; four reference cards, Option A sheet and the "Foe" row (unmodified); H3b as a required dock consideration with no placement chosen; all dimensions and space calculations nominal until verified on the Redmi 14C. Session-start check at this point: nothing new on `main` (no report needed).
- NOT done: visual proof, other cards, production.

### H-ART-0083 — 2026-12-21 — Check result: DES clarification and D-DES-041 (0 credits, documentation only)
- Director: "Check DES and ENG for replies."
- **Newly found, DES:** (1) a DES note in this handoff (D-DES-039 update, already on `main` before my tracker; I had listed it as open, my miss): **card art is not required in the combat dock**. Impact: supports the compact resting card without an art window; the art window stays for the detail/collection view. It is not yet a ruling on what a resting card must show (DES-6 stays open). (2) **D-DES-041** (`0aa0596` chain, commit `01bbb3a`): `card_leaf_dart` is now cost 2 / power 14 (director-approved). Impact: cost gem and power on that card only; not a reference card; audit §4 records it; no layout effect.
- **ENG:** no answer on R-ART-025 (ENG-1..5); ENG's D-DES-041 build request concerns the guided first fight and starter data, not the dock. Its spec mentions a hint H3b shown "when the card dock first opens in a guided fight", which confirms a dock-level hint also needs room (new dependency to watch; no layout change).
- Still unresolved: DES-1 gesture, DES-2 expanded size/stage overlap, DES-3 collapse during target choice, DES-4 resting overlap, DES-5 "Foe" row (unchanged), DES-6 resting content; ENG-1..5; no Redmi 14C measurements. Conflicts DES vs ENG: none. Compact resting hand: preferred, not final.
- Changed: audit tracker row added, audit §4; no artwork touched.

### H-ART-0082 — 2026-12-21 — Reporting policy for the R-ART-023/025 standing check (0 credits)
- Director: keep the session-start check until both requests are resolved; report only on a new DES/ENG answer, a changed recommendation, a conflict or new dependency, Redmi 14C measurements, or a material change to the compact resting hand (cite request/decision/commit and card impact); "Foe" row unchanged until DES explicitly rules; compact hand preferred, not final; no revised proof before decisions and measurements; no more cards, credits or bulk production.
- Check at this entry: nothing new on `main` since H-ART-0081. Policy text updated in the Requests section header. No other change.

### H-ART-0081 — 2026-12-21 — Session-start check; DES-5 clarified, "Foe" row held for DES (0 credits)
- Director: wait for DES to rule on the "Foe" row (D-DES-039 settles the glyph, not the text label); keep the row unchanged in the Option A sheet; include DES-5 in the outstanding questions; continue the session-start checks; revised four-card proof only after DES and ENG respond and Redmi 14C measurements exist; compact resting hand preferred but not final; no more cards, credits or bulk production.
- Check result (`main` includes DES `0aa0596` D-DES-040 and ENG `f496852` R-ENG-016): **no new answer on R-ART-023 or R-ART-025.** Unrelated new items: D-DES-040 (BC economy on hold; starter parity pass proposed) and ENG's reason-code wording request. One card-relevant PROPOSAL inside D-DES-040: `card_leaf_dart` would change cost 1 to 2 if the director approves the starter retune (cost gem only, not one of the four reference cards, no layout effect); noted for the later card set, not acted on.
- Unresolved: DES-1..6 (DES-5 now worded as: keep the text label on default-target cards, with or without a glyph, or drop the row), ENG-1..5, device measurements. Conflicting DES/ENG recommendations: none. Effect on the compact resting hand: none.
- Changed: audit §2.4 DES-5 wording; DES handoff note. `combat_card_layout_a_v1.png` and its script unchanged.
- NOT done: revised proof, other cards, any production.

### H-ART-0080 — 2026-12-21 — Session-start check of R-ART-023 / R-ART-025 (standing rule); no new replies (0 credits)
- Director: at the start of every ART session, before other work, check DES and ENG for replies on R-ART-023 and R-ART-025 and report (newly answered with citation, unresolved, conflicts for the director, effect on the compact resting hand). Keep D-DES-039 rulings (16-char names, 24-char effect text, five cooldown cards, target glyph only for non-default targets); do not remove the "Foe" row without DES/director; do not assume the 140 px Actions band fits without ENG validation; nominal Redmi 14C numbers are not device evidence; artwork untouched; no other cards, credits or bulk production; revised four-card proof only after both respond and device measurements exist, then for review.
- Check result (`main` at the time of this entry): **no new DES or ENG reply on either request.** Last substantive DES answer remains D-DES-039 / H-DES-0045 / `vs1_content_package.md` §12 (anatomy only). Commits since my tracker (H-ART-0079) are ENG R-ENG-014 reason-text work (`941d8fd`, `23ed5a2`, D-ENG-047), unrelated to cards or the dock.
- Unresolved: DES-1 select/inspect gesture, DES-2 expanded size/anchor and stage overlap, DES-3 collapse during target choice, DES-4 resting-card overlap, DES-5 keep/drop the default-target ("Foe") row (**for DES or the director; ART will not remove it**), DES-6 what a resting card must show; ENG-1 measured viewport and dock budget (including whether the 140 px Actions band can hold any of this: **not validated, not assumed**), ENG-2 layer above stage, ENG-3 animation/atlas cost, ENG-4 card scene approach, ENG-5 constraints from BattleScreen/UiScale; device measurements (R-ART-017) not available.
- Conflicting DES/ENG recommendations: none, because neither has given one on cards. Watch-list unchanged (§2.4 of the card audit).
- Effect on the compact resting-hand layout: **none**; it remains the director's preferred direction under evaluation, not final.
- NOT done: everything blocked above; artwork untouched.

### H-ART-0079 — 2026-12-21 — R-ART-023/025 coordination tracker (0 credits, documentation only)
- Director: keep coordinating until R-ART-023 and R-ART-025 are resolved, in order DES rulings, ENG confirmation, Redmi 14C measurements, then the revised mockup (same four cards: compact hand, expanded card, target-selection state); flag conflicting recommendations instead of resolving them; do not start the mockup before the decisions; no remaining cards, credits or bulk production; the Option A sheet and four reference cards stay unchanged.
- Found on `main`: DES already answered the anatomy part of R-ART-023 (`vs1_content_package.md` §12: 16-character names, 24-character effect text, glyph list, five cooldown cards, target glyph only for non-default targets). Gesture, expansion, target-visibility and overlap rulings are still open. ENG has not answered R-ART-025; its build facts (text-button cards in a 140 px minimum Actions band, 813/1080 px battlefield on the emulated phone, 48 dp touch targets) are recorded. No device measurements exist.
- Changed (documentation only): `playtest_beast_and_card_audit.md` §2.4 (tracker, the ART-vs-DES default-target-row question, potential conflicts, numbered questions DES-1..6 and ENG-1..5), cooldown count corrected from four to five; notes to DES and ENG. No image, script or mockup touched; `combat_card_layout_a_v1.png` unchanged.
- NOT done: the revised mockup (blocked by instruction), the other 20 cards, any production.
- Next: replies to DES-1..6 and ENG-1..5; Redmi 14C measurements; then the revised proof for review.

### H-ART-0078 — 2026-12-21 — Card layout reviewed: approved as direction, rollout held (0 credits)
- Director: the Option A card layout is approved as the visual direction and representative design (portraits, glyphs, hierarchy, four states, detail view accepted) but **not** for rollout to all 24. Keep the current card dimensions and DES readability minimums; hold bulk production until DES/ENG resolve R-ART-023 and R-ART-025; evaluate the compact resting hand (expand on select) as the preferred direction, not final; prepare one revised representative mockup after the departments agree, then send for review before other cards; check battlefield visibility, HP bars, action buttons, touch use and full card info; keep all measurements nominal until Redmi 14C tests; retain all four examples (Horn Ram, Ground Stomp, Pollen Mend, Shock Coil); no remaining cards, credits or bulk production without approval.
- Changed (documentation only): `playtest_beast_and_card_audit.md` §2.3 (decision, conditions, evaluation table, open questions, sequence); R-ART-023 and R-ART-025 supplemented; D-ART-040; notes to DES and ENG. No image, no script, no mockup change.
- Findings (nominal): a compact resting card can hold the minimums in about 130-150 px; the expanded 340x420 card would rise about 250 px into the stage band and is wider than the 280 px open centre, so the interaction must collapse or relocate the card during target selection; the dock row also has to share about 2,460 px with the action buttons. Unverified until DES/ENG rulings and the device.
- NOT done: revised mockup, other 20 cards, Basic Attack card, any production; DES/ENG answers.
- Next: DES/ENG rulings on R-ART-023/025; Redmi 14C measurements; then the revised representative mockup for review.

### H-ART-0077 — 2026-12-21 — Card art Option A chosen; representative card layout (0 credits)
- Director: Option A (0 credits) is the VS-1 card art baseline (conditions: keep identity/quality, existing art + anatomy + glyphs, no credits, show a representative layout before all 24, readable on the Redmi 14C, no loss of information). Proof set (6-10 credits) and 8-credit backdrop stay unapproved until DES/ENG reply and Redmi 14C measurements exist. Use Tamer Center throughout production docs. Continue R-ART-020..026; no bulk production.
- Changed: new `art/ui/make_card_layout_a.py` and `art/ui/combat_card_layout_a_v1.png` (4 cards, 4 states, detail view, legibility key; nominal Redmi 14C sheet); `playtest_beast_and_card_audit.md` §2.2 (decision and findings); schedule step 9 and credit status; R-ART-024 answered; "Tamer Center" re-checked in every `documentation/art/*.md`; D-ART-039; notes to DES and ENG.
- Findings: at DES's 1.9 mm text / 3.8 mm icon floors a full-information dock card is about 340x420 game px (2.2 x 2.7 cm); the 170 px dock band cannot hold it (options a/b/c in audit §2.2, for DES/ENG). Earlier mock cards (13-16 px text) fail the floor. Values nominal, not measured.
- NOT done: the other 20 cards, Basic Attack card, 12 element frames, glyph files, Godot scene, ruler/reader test, colour-vision check; DES/ENG answers; no credits spent.
- Next: DES/ENG answers on R-ART-023/025 and the dock question; director review of the representative layout before the 24-card rollout.

### H-ART-0076 — 2026-12-21 — "Trainer Center" renamed "Tamer Center" in ART documents (0 credits)
- Director: the Trainer Center must be renamed **Tamer Center**.
- Changed: display name replaced in all ART-owned documents under `documentation/art/` (asset spec, tracker, production plan, world bible/plan, pipeline, standards, playtest plan files, UI inventories); D-ART-038. **Identifiers are unchanged on purpose** (`trainer_center` asset id, `TrainerCenter` node/class, `trainer_center.md` file name): IDs are never renamed (handoff README §1.5), so no asset, data or save is affected; only display text changes. Older log entries in this handoff, `decisions.md` and `known_issues.md` keep the historical wording.
- Not mine to edit, so flagged to DES and ENG: GDD (the CA name appears in §9 and elsewhere), `data/`, DES design docs and UX file, `departments/*.md`, `TECHNICAL_ARCHITECTURE.md`, server and client strings. The name is a CLIENT-APPROVED GDD term, so DES should record the director's change in the GDD and decisions; ENG changes player-facing strings only.
- NOT done: renaming outside ART-owned files; any art with the name baked in (none exists, the art carries no text).

### H-ART-0075 — 2026-12-21 — VS-1 external playtest package: visual production plan (0 credits)
- Director: first external playtest starts only when the complete VS-1 package is ready (1 region, 3 habitats, 8 Beasts, 24 combat cards, 3-4 NPC Tamers, 2 discovery locations, 1 Trainer Center). Asked for: environment plan; Beast audit; combat card visual requirements; NPC/POI/Trainer Center plan; battle background revisit; ENG coordination; prioritized schedule with placeholders identified. Constraints: painted 2D identity, naturebound-futurism UI, no Beast change, no scale/spacing finalization, no credit spend.
- Split into three files (CLAUDE.md §3 size rule): `art/playtest_environment_and_world_plan.md` (items 1, 4, 5), `art/playtest_beast_and_card_audit.md` (items 2, 3), `art/playtest_production_schedule.md` (items 6, 7 + budget + placeholder register). R-ART-020..026 opened; D-ART-037; "From ART (H-ART-0075)" notes added to DES and ENG handoffs.
- Findings: (1) world art is almost empty: only 2 placeholder ground tiles per habitat, no props, NPCs, POIs, Trainer Center or backdrops beyond concepts; ENG world scene is a marker grid. (2) All 8 Beasts have battler/portrait/card; no new Beast generation needed; open work is Godot import (03-08), contrast on 3 backdrops, Stinkbloom shader test, VFX overlay, Redmi 14C readability. (3) Combat cards: 24 cards plus Basic Attack need a card kit and glyph set; default art option A costs 0 credits. (4) P0 generation need is about 150-240 credits against 185 left: fits only at the low end; levers and a decision request are in the schedule §4. (5) D-DES-036 settles the party-panel dimming; battlefield fade follows the VFX spec.
- NOT done: any asset, proof set, backdrop or card; measured durations (none exist); ENG/DES answers; layouts and scale (still blocked); credit approval.
- Next: DES/ENG replies (R-ART-016..026) and Redmi 14C measurements; then the proof set and layout proposals.

### H-ART-0074 — 2026-12-21 — Director clarifications: wait for DES/ENG (0 credits)
- Director: wait for DES and ENG before layouts; formation screen directions accepted (tap-to-assign, optional drag, rearrange before confirm, nothing during combat); fainted Beast dimmed and visible in the party panel, battlefield fade-out is DES/ENG's call and ART creates no contradictory treatment; the 0.84-1.12 cm Back row is not validated; no scale proposal before Redmi 14C and Godot measurements; layout proposals must also explore spacing and UI, not only enlargement.
- Changed: `art/vs1_formation_art_direction.md` section 7 (supersedes the fainted-state wording); D-ART-036. No other change. R-ART-019 stays open.
- NOT done: layouts (blocked on DES specs and ENG measurements), wireframe, any art.

### H-ART-0073 — 2026-12-21 — Approved VS-1 formation: art direction updated (0 credits)
- Director: VS-1 is 3 active Beasts per side in 3 positions (Front/Mid/Back), 1 per position; formation selected before combat and locked at combat start; no mid-battle repositioning. Art requirements 1-7 given; P1 retained as the primary three-active reference subject to validation, P2 future 3x3 stress test only, P3/P4 not production layouts. No change to proportions, spacing, scale or dimensions until DES requirements and ENG's Godot measurements are reconciled.
- Changed: new `documentation/art/vs1_formation_art_direction.md` (rule, mockup statuses, per-requirement direction, formation-selection UI direction, sequence); status banner in `battlefield_production_plan.md`; R-ART-018 and R-ART-019 added; D-ART-035; "From ART (H-ART-0073)" notes in `handoff/design.md` and `handoff/engineering.md`.
- Flagged: `combat_vfx_spec.md` faint row ("fade to 0"; wild/NPC may fade) conflicts with "fainted Beast stays visible"; not edited yet, pending R-ART-019. Nominal Redmi 14C figures put the current VS-1 mockup Back row (0.84-1.12 cm) below DES's 1.2 cm floor: a layout question for the later proposal, not changed now.
- NOT done: any layout, art, mockup or VFX change; formation-selection wireframe; fainted-state art; device measurement; DES/ENG replies.
- Next: wait for R-ART-016/017/018/019, then propose 2-3 VS-1 layouts and the formation-selection wireframe.

### H-ART-0072 — 2026-12-21 — Physical reference device confirmed: Xiaomi Redmi 14C (0 credits)
- Director: the target Android device is the Xiaomi Redmi 14C (8 GB RAM, 6.88 in, 1640x720 native). Update R-ART-016, R-ART-017 and the scale audit to name it the primary physical reference; do not treat 144.6, 156 or 165 px/cm as measured Redmi 14C values; ENG measures rendered pixels and density on the device and records display settings, resolution, density, landscape viewport and Godot stretch; the same device for the readability and performance tests; VS-1 three-active-Beast is the primary benchmark, 3x3 a separate future stress test; DES defines requirements, ENG validates feasibility, then ART prepares layouts. **No scale, spacing or Beast proportion change authorized.** 0 credits (65/250 used, 185 left).
- Done: R-ART-016 and R-ART-017 updated; `scale_audit_v6.md` has an update banner, a corrected assumptions table (phone A and DES phone marked as superseded assumptions) and new section 8 (nominal Redmi 14C conversion, results, and the list ENG must measure); `make_v6_scale_audit.py` adds the Redmi 14C as device R (Godot stretch 0.667, viewport about 2460x1080, 153.7 game px/cm, all NOMINAL) and regenerates `scale_audit_tables_v6.md` / JSON with device px and cm columns; "From ART" update notes added to `handoff/design.md` and `handoff/engineering.md`.
- Nominal findings (NOT measured): the cm figures barely change (153.7 vs 156 game px/cm) because the physical screen height is about the same (7.02 cm), but the screen is only 720 device px tall: VS-1 Back-row bodies at the current mockup scale are 86-115 device px (0.84-1.12 cm), at native scale 125-166 device px (1.22-1.62 cm); the 3x3 stress Back row would be only 30-40 device px. The Android mockups are 2340x1080 while the Redmi 14C viewport would be about 2460x1080, so fraction-based columns would spread about 5 % wider.
- NOT done: any measurement on the device (needs ENG or the device holder), DES answer, ENG answer, any layout proposal; the v5 readability report still quotes the earlier assumed phones (it carries a correction note to the v6 audit).
- Next: wait for DES (R-ART-016) and ENG's device measurements (R-ART-017); then ART proposes VS-1 layouts.
### H-ART-0071 — 2026-12-21 — Scale audit sent to DES and ENG for the VS-1 scale and spacing decision (0 credits)
- Director: scale audit accepted for cross-department review; send `scale_audit_v6.md` and the supporting comparisons to DES and ENG; resolve the VS-1 scale and spacing from the real layout constraints, not isolated artwork adjustments. Preserve approved proportions and silhouettes, size classes, the VS-1 three-active-Beast configuration, and keep 3x3 a separate stress test. **No change to base scale, artwork dimensions or spacing.** Sprigdeer/Sparkeel refinements stay, subject to normal art review. **0 credits (65/250 used, 185 left).**
- Sent (by handoff, the only channel between departments): requests R-ART-016 (to DES: visual readability requirements) and R-ART-017 (to ENG: assess within the actual Godot viewport), plus "From ART" notes in `handoff/design.md` and `handoff/engineering.md` listing the files: `readability/scale_audit_v6.md`, `scale_audit_tables_v6.md`, `scale_audit_v6.json`, `overlap_audit_v6.json`, `scale_compare_v6.png`, `scale_backrow_true_size_v6.png`, `readability_sheet_v5.png`, `readability_vs1_desktop_c1_nativescale.png`, `readability_3x3_*_stress.png` and `make_v6_scale_audit.py` (re-runnable). Sequence: DES defines the requirements, ENG assesses feasibility, then ART proposes concrete layouts for the director.
- Noted for ENG's emulation: its 2400x1080 / density 2.625 phone implies about 165 px/cm, a third px/cm value next to the audit's 156 and 144.6; the director has not named a phone (R-ENG-009), so every cm figure remains an assumption.
- NOT done: any answer from DES or ENG (none yet), any layout proposal, any device measurement.
- Next: wait for R-ART-016 / R-ART-017; then propose 2-3 concrete VS-1 layouts (base scale + column spacing) within the answers.
### H-ART-0070 — 2026-12-21 — Sprigdeer/Sparkeel refinements and scale audit (0 credits)
- Director: fix Sprigdeer ground contrast and Sparkeel accents (approved local refinements); reconcile the physical sizes before a DES/ENG scale decision; do not change approved proportions, base scale or spacing. **0 credits (65/250 used, 185 left).**
- Refinements (colour/value only, alpha identical): `enhancement/roster/refine_local.py`, `enh_01_r1.png`, `enh_05_r1.png`; battler/portrait/card of 01 and 05 rebuilt (same sizes and size classes). Sprigdeer worst-position low-lightness-gap share 99 % -> 56 %, min dE 29 -> 34; Sparkeel accents thicker/brighter at Back size, body 8 % darker.
- Audit in `documentation/art/readability/`: `scale_audit_v6.md` (assumptions, scale chain, reconciliation, overlap causes), `scale_audit_tables_v6.md` (every Beast x row x 10 configurations), `scale_audit_v6.json`, `overlap_audit_v6.json`, `scale_compare_v6.png`, `scale_backrow_true_size_v6.png`, `make_v6_scale_audit.py` (formulas checked against the real `place()` calls: 0 mismatches). v5 report corrected with a note.
- Findings: (1) 0.87-1.14 cm = VS-1 Back row (image height; body 0.83-1.10); "~55 px" = 3x3 Back row, really 44-60 px = 0.28-0.38 cm: different configurations, consistent with each other; (2) the real conflict: the ART mockups scale by 0.714 x native, DES's 1.5 cm arithmetic uses 1.0 x native; native gives Back row 1.20-1.60 cm (phone A) / 1.30-1.73 (DES phone); 1.5 cm for every class needs base 525 / 486; (3) published v4 mockups used flat heights per row (no S/M/L classes); (4) overlap: for Sparkeel/Scalewall at native scale ~72 % of the overlap is the narrow Back-Mid pitch (221 vs 298 px, my mockup choice), the rest artwork width; composition limits a typical triple (997 px at base 420) to more than the 800/934 px available per side; max overlap-free base at current spacing 231 desktop / 282 Android.
- NOT done: any device measurement, any change to scale/spacing/proportions, Godot/shader checks, the final backdrop. Phones are assumptions (no model chosen).
- Next: send `scale_audit_v6.md` to DES/ENG for the base-scale and column-spacing decision (options listed, none applied).
### H-ART-0069 — 2026-12-21 — Battlefield readability test, all 8 enhanced Beasts (0 credits)
- Director: approved the readability test (art-readiness assessment, not approval of the final battlefield, UI or 3x3). **0 credits (65/250 used, 185 left).**
- Delivered in `documentation/art/readability/`: `readability_report_v5.md` (results, pass/needs-refinement, technical checks), `make_v5_readability.py`, `readability_metrics_v5.json`, `readability_sheet_v5.png`, `readability_lineup_v5.png`, `readability_vs1_desktop_c1/c2/c3.png`, `readability_vs1_desktop_c1_nativescale.png`, `readability_vs1_android_c1/c3.png` (simulation, unverified), `readability_greyscale_c1.png`, `readability_3x3_desktop_stress.png`, `readability_3x3_android_stress.png`. Also `style_guide_change_proposal_03.md` (richer rendering, UNAPPLIED) and the re-measured anchor table in `battler_anchor_spec.md`. Stinkbloom petal mask cleaned (`make_stinkbloom_masks.py`: 1 connected region, 96 % of orange inside, 0 overlap with core).
- Findings: (1) no Beast is muddy or lost; detail at Back size is higher than before for all 8; (2) value risk on background A for Sprigdeer, Stinkbloom's stalk, Sparkeel, Sailback's body (hue separates, lightness does not); Sprigdeer and Sparkeel flagged "needs refinement"; (3) **scale conflict:** at the mockup base (300) Back-row Beasts are 0.87-1.14 cm on a 6.5-inch phone (estimate), under DES's 1.5 cm; at native class px x row scale they pass but wide Beasts overlap neighbours (Sparkeel/Scalewall 24 %, Hoodfang/Scalewall 13 %): column spacing vs base scale is a DES/ENG decision (proposal: base ~360 with wider columns, not built); (4) 3x3: Back row about 55 px tall (0.35 cm), not legible on Android without zoom or tap-to-inspect; (5) anchor table was stale after the rebuilds and is now updated (Sparkeel ground x 0.70 = tail tip); (6) rig experiments for 01/02 are on old art; only 01 has Godot .import files.
- NOT done: any physical-device test, Godot import/shader test, colour-blind simulation beyond greyscale, VFX over the new battlers, fixing Sprigdeer/Sparkeel, final backdrop, style-guide proposal approval.
- Next: director decides on base scale and column spacing with DES/ENG; approve or amend proposal 03; ART optionally adds a local value/rim fix for 01 and 05 (0 credits).
### H-ART-0068 — 2026-12-21 — Stinkbloom enhancement applied; masks regenerated (0 credits)
- Director: "Apply Stinkbloom". Rebuilt `beast_ph_08__battler.png` (337x496, L class 480 px), `__portrait.png` (flower head + stalk, box 0,0,753,753), `__card.png` from `enhancement/roster/enh_08b.png`. Masks regenerated with `_pipeline/make_stinkbloom_masks.py` (CORE_XY now (202,150), measured on the new battler): `__mask_core.png`, `__mask_petals.png` 337x496. Credits unchanged (65/250, 185 left). Old files in git history.
- Checked: validator 0 errors; masks viewed (core disc, petal ring without core). Minor: the petal mask has a few thin stray slivers at the lower petal edge near the stalk (not cleaned).
- NOT done: shader/engine test of the masks, battle-size/Android readability, battle background check, anchor re-measure, style-guide change proposal, rig/parts, ENG pickup of R-ART requests. All 8 Beasts now carry the enhanced art.
- Next: a battlefield readability test with all 8 enhanced Beasts (desktop and Android mockups) and the style-guide change proposal.
### H-ART-0067 — 2026-12-21 — Stinkbloom enhancement retry (1 credit), candidate staged
- Director: "Retry Stinkbloom". Pose-locked prompt; **65/250 credits used, 185 left**. Result keeps the flower-head identity and pose; staged, NOT applied (approved Stinkbloom unchanged).
- Files: `enhancement/roster/raw_08b.png`, `enh_08b.png`, `cmp_08b.png`, `prompts/enh02_stinkbloom_retry.py`, plan section 10.
- NOT done: director approval, battler/portrait/card rebuild, mask regeneration (CORE_XY re-measure), readability and Godot tests.
- Next: approve/reject; if approved ART rebuilds the set and the masks.
### H-ART-0066 — 2026-12-21 — Roster enhancement applied for Beasts 01, 03, 04, 05, 06, 07 (0 credits)
- Director: "Apply all but 08". Rebuilt battler, portrait and card with `make_static_beast_assets.py` from `enhancement/roster/enh_<id>.png` on the SR-01 card background. Size classes kept: 01 and 04 = 360 px, 03/05/06 = 420, 07 = 480. Battlers: 01 369x376, 03 321x436, 04 718x376, 05 509x436, 06 668x436, 07 693x496. Portrait boxes: 01 700,130,1104,534; 03 180,0,819,639; 04 1180,90,1500,410; 05 900,310,1304,714; 06 1060,420,1488,848; 07 840,130,1340,630. Old files are in the git history. **0 credits** (64/250 used, 186 left).
- Validator: 0 errors. Beast 08 Stinkbloom is unchanged (pose drift; retry not approved).
- Silhouette changes to watch: Sparkeel arch more open, Glimmerbat wings wider, Sailback sail taller. Ground anchors not re-measured in `battler_anchor_spec.md`.
- NOT done: Stinkbloom decision, battle-size/Android readability, view on battle background A, Godot import, the style-guide change proposal, anchor re-measure, rig/part files (still absent), ENG pickup.
- Next: Stinkbloom decision (retry 1 credit or keep), then a battlefield readability test with all enhanced Beasts.
### H-ART-0065 — 2026-12-21 — Roster enhancement candidates for Beasts 01, 03-08 (7 credits)
- Director: "Improve the others as well". 7 generations, no retries. **Credits 64/250 used, 186 left.** All approved Beast files (except Mudhorn, H-ART-0064) are unchanged: candidates are staged for review.
- Delivered: `documentation/art/enhancement/roster/` (enh_01, 03-08 cutouts, raw, cmp_all.png), `prompts/enh02_roster_gen.py`, plan section 9 with per-Beast verdict.
- Findings: 01, 03, 04, 06 good; 05 and 07 acceptable with silhouette changes; **08 Stinkbloom drifted in pose** (recommend reject or 1 retry, not approved).
- NOT done: director per-Beast approval, battler/portrait/card rebuild, size classes and anchors, mask update for Stinkbloom, readability and Godot tests, style-guide change proposal.
- Next: director marks each Beast approve / retry / reject; ART rebuilds the approved ones with `make_static_beast_assets.py`.
### H-ART-0064 — 2026-12-21 — Mudhorn v2 approved: battler, portrait, card rebuilt (0 credits)
- Director: "Approve v2". Built with `_pipeline/make_static_beast_assets.py` (M class 420 px, as before) from `enhancement/mudhorn/mudhorn_enh_j2_cutout.png`: `beast_ph_02__battler.png` (582x436, was 622x436), `__portrait.png` 512x512 (head box 1020,100,1477,557), `__card.png` 512x720 on the SR-01 forest background. Previous versions kept in the git history (commit before this one). 0 credits (57/250, 193 left; 1 of the 3 approved credits unused).
- Validator: 0 errors. Anchor: ground contact of the new battler differs slightly (feet are at the bottom with 8 px padding, same rule); body anchor in `battler_anchor_spec.md` not re-measured.
- NOT done: battle-size/Android readability, view on battle background A, Godot import, style-guide change proposal (D-ART-028 pending), the other 7 Beasts, ENG pickup (rig experiment for Mudhorn in `_pipeline` still shows the old look).
- Next: pick the next Beast for the same treatment (credits to be approved), or test Mudhorn on the battlefield first.
### H-ART-0063 — 2026-12-21 — Mudhorn enhancement v2 following the director's direction image (1 credit)
- Director: follow the supplied reference, keep horns and bulk. One generation (2 references). **Credits 57/250 used, 193 left; 1 of the 3 approved credits unused.**
- Delivered: `enhancement/mudhorn/J2.png`, `mudhorn_enh_j2_cutout.png` (1477x1096), `cmp_J2.png`, `direction_ref.png`, `prompts/enh01_mudhorn_gen2.py`, plan section 8.
- Result: horns and bulk preserved; richer fur, moss/vines, markings, rim light, rocky hooves. New details (moss/vines, markings) are PROPOSED identity additions. Style is above the approved storybook guide.
- NOT done: director approval, style-guide change proposal, battler/portrait/card rebuild at the size class, battle-size/Android readability test, Godot check, the other 7 Beasts. Approved assets unchanged.
- Next: director approves or adjusts Mudhorn v2; then the next Beast for the roster (credits to be approved).
### H-ART-0062 — 2026-12-21 — Mudhorn enhancement probe (generated, 1 credit)
- Approved: up to 3 credits for the Mudhorn-only probe. **Used 1 (56/250, 194 left); 2 approved credits unused.** Image-conditioned generation verified at 1536x1152.
- Delivered: `documentation/art/enhancement/mudhorn/` (J1.png raw, mudhorn_enh_j1_cutout.png, cmp_J1_clean.png), `prompts/enh01_mudhorn_gen.py`, results in `beast_enhancement_plan.md` §7.
- Verdict: clear quality gain (fur, materials, shading, face) but identity drift (horns, legs) and a style step beyond the approved storybook guide; magenta fringe remains. Approved assets unchanged.
- NOT done: horn/leg restoration retry, cutout cleanup, battler/portrait/card rebuild, Godot check, style-guide change proposal, the other 7 Beasts.
- Next: director picks accept / restore horns+legs (1 credit) / reject.
### H-ART-0061 — 2026-12-21 — Client feedback: Beast enhancement, Mudhorn probe (zero credits)
- Client: enhance existing Beasts (premium look) without redesign; probe on one Beast first; no extra credits or vendor costs.
- Delivered: `documentation/art/enhancement/beast_enhancement_plan.md`, `enhance_local_probe.py`, `probe_mudhorn_compare.png`, `probe_mudhorn_local_v1.png`. Approved assets unchanged. **0 credits spent (195 left).**
- Result: local relight/rim/grain gives only a small lift; anatomy, face, textures and materials cannot be improved without generation or paint-over. Honest verdict: not the premium upgrade yet.
- Proposed (not approved): up to 3 credits for a reference-guided Mudhorn regeneration at 1536x1152; roll-out ~21 credits only after review. API support for image-conditioned generation is unverified.
- NOT done: any generated enhancement, Godot/Android check, other 7 Beasts.
- Next: director approves the 3-credit Mudhorn probe or another route.
### H-ART-0060 — 2026-12-21 — Background A approved as visual direction: battlefield production plan (pre-production submission)
- Director: background A approved as the visual direction only; produce a slot-count-agnostic plan; DES feedback on the 3x3 mockups to be addressed; no extra credits. **0 credits spent (55 of 250, 195 left).** Mockups are not final UI; 3x3 is not a rule; future combat stages not approved.
- Delivered: `documentation/art/battlefield_production_plan.md` (composition, zones with pixel bands, asset breakdown and dimensions, desktop/Android considerations, estimate, dependencies, DES finding table); mockups `ui/ui_battle_vs1_v4.png`, `ui_battle_vs1_android_v4.png`, `ui_battle_3x3_desktop_v4.png`, `ui_battle_3x3_android_v4.png`, `ui_battlefield_zones_v4.png` (generator `make_v4_battlefield.py`). DES items: status icons + turns on plates, no sprite/plate overlap, FRONT/MID/BACK labels, default-target marker, turn strip window + scroll + "+N".
- Findings: (1) concept A's horizon is at about 45 %, which makes 3 lanes tight; the final backdrop should put the horizon at about 37-40 %. (2) In the 3x3 ceiling a Beast is about 100 px at 1080 p (about 0.9 cm on a phone), below DES's 1.5 cm minimum: the ceiling needs zoom or tap-to-inspect on phones. (3) Final layers must respect the validator's 2048 px limit: 5 layers planned (far, two frames, ground, foreground) + a shadow texture.
- Estimate: 5 images + 3 retries = **8 credits requested (hard cap), about 2 sessions; NOT approved yet.** Other habitats (river, cave) not included.
- NOT done: any final environment asset; Godot import test; Android legibility test; colour-blind check; detail panel for more than 2 statuses.
- Next: director approves the plan and the 8-credit cap (or adjusts); DES/ENG reply to R-ART-015.
### H-ART-0059 — 2026-12-21 — Follow-up directive: background, VFX sync, logo, handoff (mostly already delivered)
- The follow-up repeats work already done in H-ART-0057/0058; no new credits spent. **Credit status: 3 of the 6 approved credits used (concepts A/B/C), 0 retries, 55 of 250 total, 195 left; no further spend without approval.** Concept status: A/B/C delivered with comparison and recommendation A (`concepts/battle_bg/`, `ui/ui_battle_bg_compare_v3.png`); **no concept selected by the director yet; no final environment assets built.**
- Layout note: the follow-up says "three-slot-per-side", but the director's later correction (D-ART-026) asks for the 3x3-per-side exploration. ART delivered both: 3-slot mockups (`ui_battle_mockup_v3.png`, `ui_battle_android_v3.png`) as the rules-compatible reference and the 3x3 concept (`ui_battle_3x3_*_v3.png`) pending DES. Please confirm which one the backdrop should serve; the backdrop works for both.
- VFX sync: `ui_vfx_corrections_v2.png` and `combat_vfx_spec.md` §7.1 updated with DES §8.2 conditions (capture ring around the body not at ground and not gold; Slow position = engine order; Stun on `turn_skipped`) and an implementation-status table: **every item is "NOT implemented" in Godot**; documentation is not completion. No VFX textures added; status icons stay shapes in the mockup until the corrected prototype is reviewed. ENG items: R-ART-012, R-ART-013, DES R-DES-010.
- Logo: re-ran the cutout (`_pipeline/make_logo_cutout.py`, alpha only, artwork pixels unchanged). Result keeps the whole logo (lower ring and leaves) but still leaves dark-green halo remnants at the top-left and edges, visible on light surfaces; fine on dark green or painted backgrounds. A clean light-surface version needs the layered or transparent original from the director; I did not redraw anything.
- Assets supplied to ENG so far: 8 battlers/portraits/cards, Stinkbloom masks, 11 vfx textures (incl. `vfx_ringground`), brand logo PNG and cutout, anchor spec. Remaining art: final backdrop after approval, status-icon PNGs after prototype review, Sparkeel portrait re-crop, painted shield texture (optional), clean logo, UI v2 approval, 3x3 target markers if adopted.
- NOT done: Godot implementation (ENG), Android legibility test, colour-blind simulation, final environment assets.
### H-ART-0058 — 2026-12-21 — Director correction: 3x3-per-side battle formation exploration (PROPOSED, pending DES review)
- Director correction: the battle environment and formation exploration use **3 rows x 3 columns per side (9 positions per side, 18 total)**, not the 3-slot layout. It does NOT change documented rules (active combatants 3, party capacity 6, NPC Tamer cap 3) and no targeting, movement or AP is invented for the extra positions. This supersedes the 3-slot choice in H-ART-0057 for the exploration mockups (the 3-slot mockups stay as the rules-compatible reference).
- Done (0 credits; 3 of 6 approved credits spent in total, 55/250, 195 left): `documentation/art/ui/ui_battle_3x3_desktop_v3.png` (1920x1080), `ui_battle_3x3_android_v3.png` (2340x1080, safe area), `ui_battle_3x3_bg_compare_v3.png` (grid on backgrounds A, B, C); generator `make_v3_grid.py`. Layout: 3 depth rows (Front/Mid/Back, scale 0.8/0.64/0.52, depth cue only) x 3 lanes; every mockup carries the label "PROPOSED FORMATION CONCEPT 3x3 ... pending DES review ... not a combat rule". All 18 positions are filled for the demonstration with repeated species (illustrative); plates are compact (element + HP) with name/status on tap.
- Findings: A and C have enough ground for 3 lanes; B's river sits close behind the back lane. With 18 positions the open ground shrinks, so a calm low-contrast backdrop matters more (recommendation A unchanged). Beasts are about 100-150 px tall on desktop and smaller on Android: legibility on a real phone NOT tested and a risk. The turn-order strip would need to scroll for up to 18 units.
- Open for DES: which positions a Beast may occupy, how targeting reads, turn-order strip for 18 units, how it relates to KI-DES-029 (nine per side was not a rule). Open for ENG: backdrop is layout-agnostic; the stage needs 3 lanes x 3 columns of anchors if adopted (anchor rule in `battler_anchor_spec.md` unchanged).
- NOT done: no rule or data change; no final backdrop; not seen in Godot; no phone test; no 3x3 VFX target markers designed.
- Next: DES review of the 3x3 concept; director picks the background.
### H-ART-0057 — 2026-12-21 — Battle background concepts, v3 mockup, logo cutout (PROPOSED)
- Director approved up to 6 credits (3 concepts + up to 3 retries). **Spent 3 (jobs e333fd88, a5512f12, 3528be8c; 1280x720, `2d=true`). Total 55 of 250; 195 left. 3 of the 6 approved credits unused; no retries made.**
- Concepts (`documentation/art/concepts/battle_bg/battle_bg_concept_a|b|c.png`, prompts in `prompts/battle_bg_concepts_prompts.py`): A Mossy Sanctum Clearing (forest glade, teal-lit stone pylons); B Riverbank Terrace at dusk (amber sky, stream, far light-rail bridge); C Highland Meadow Observatory (daylight, white-and-green masts, teal aurora ribbon). Comparison with the same Beasts: `ui/ui_battle_bg_compare_v3.png`.
- **Recommendation: A.** Painted brushwork and soft shapes sit closest to the Beast art; teal pylons give the fantasy-meets-sci-fi hint without holograms or dashboards; the centre is an empty, calm ground plane with depth separation (framing trees, mist, far trees). B's amber fights the ivory/green UI; C is lightest but sky and towers compete with effects. Risks: green ground behind Flora Beasts (Sprigdeer, Stinkbloom); backdrop is AI-generated and 1280x720 upscaled 1.5x (soft; a final would be built at 1920x1080 or 2560x1440); not tested in Godot.
- Mockups: `ui/ui_battle_mockup_v3.png` (desktop 1920x1080) and `ui/ui_battle_android_v3.png` (2340x1080 with safe area), 3 slots per side, row scale 0.8/0.64 applied as depth only, "Use Capsule" wording, default target brackets. Generator `make_v3_battle.py` (env `BG=a|b|c`). Composition check: ground plane runs about 47-74 % of height on both; dock covers the bottom 26 %; Beast feet sit at 61-69 %. Effects in the mockup (dust, burst) are still old placements and not final.
- Layout question: the director asked "aren't we using 3x3?" after the mockup was built with 3 slots per side per his directive and DES (KI-DES-029: nine per side is not a rule). Not changed by ART; pending director decision. The background suits either layout.
- Logo: the supplied alpha was a rough blob with a dark halo (RGB under it is a dark-green glow). `_pipeline/make_logo_cutout.py` rebuilds only the alpha (artwork pixels untouched) into `client/assets/brand/hiraya__logo_cutout_v1.png`. It works on light and dark; edges are still ragged in places (top-left of the ring, lower leaves) because the artwork's dark edges are close to the halo colour. PROPOSED; a clean cutout needs the original layered or transparent file from the director. The original `hiraya__logo_v1.png` is unchanged; no redraw, no identity change.
- NOT done: final backdrop assets; retries; Godot test; legibility check on a real phone; colour-blind check; clean logo cutout and emblem/wordmark variants.
- Next: director picks a background (or asks for retries within the remaining 3 approved credits) and decides 3-slot vs 3x3.
### H-ART-0056 — 2026-12-21 — Directive: battle environment redesign, VFX corrections, UI consistency (part 1: VFX corrections)
- Task: director directive (NATUREBOUND FUTURISM approved as overall direction; current forest battle background NOT approved). Deliverables asked: 3 background concepts, recommendation, revised battle mockup (desktop + Android landscape), VFX correction mockups, updated asset/implementation requirements. 0 credits spent (52 of 250).
- Done: read DES `vfx_review.md` (C1-C14, V1-V11); VFX correction mockup `documentation/art/ui/ui_vfx_corrections_v2.png` (+ generator); `combat_vfx_spec.md` §7 (PROPOSED corrections); "defeat" renamed "faint" for Beasts in ART VFX docs; R-ART-013 to ENG/DES. Formation: only 3 slots per side, party 6, NPC cap 3; the nine-per-side mockup is exploration only and must not be used for production art; row scale 0.8/0.64/0.52 is depth only.
- NOT done: the three battle-background concepts, recommendation and revised battle mockup (they need image generation; credits not approved yet, see question to the director); desktop/Android composition checks; no colour-blind simulation; no phone legibility test of the status strip; no capture container drawn (Q-V1); no new VFX textures; logo already committed as `client/assets/brand/hiraya__logo_v1.png` (alpha is a rough blob, cutout still needed).
- Next: director approves a credit cap for the background concepts, then ART generates 3 concepts, recommends one, builds the full mockup.
### H-ART-0055 — 2026-12-21 — Sailback and Stinkbloom rebuilt at their data size classes
- Director: "Rebuild both". 0 credits (52 of 250). Sailback rebuilt at 360 px (S; battler 774×376), Stinkbloom at 480 px (L; battler 326×496), same approved masters, portrait boxes and SR-01 card background; portrait/card regenerated (RGBA, 4 px padding). Stinkbloom masks regenerated at the new size (`CORE_XY` updated). Anchor table and `combat_vfx_spec.md` §5 updated. Closes the size-class question in KI-ART-011.
- Verified: `validate:assets` 0 errors; core/petal masks viewed over the battler. NOT done: not seen in Godot; ENG must reload (image sizes changed, so any hard-coded Stinkbloom UV/scale in the shader prototype needs a check); Sparkeel re-crop; UI v2 approval.
### H-ART-0054 — 2026-12-21 — Branch merged to main; validator conformance; Terra ring, Glimmerbat anchors, Stinkbloom masks; VFX prototype review
- Task: director's integration + visual review brief (ENG VFX prototype). 0 credits (52 of 250).
- Integration: diff vs `main` inspected. Everything ART adds is under ART-owned paths (`client/assets/`, `documentation/art/`, `handoff/art.md`) plus appended rows in `decisions.md`/`known_issues.md` and "From ART" notes in the ENG/DES handoffs. Files both sides had (`make_vfx_textures.py`, Sprigdeer/Mudhorn battlers, 10 vfx textures, `combat_vfx_spec.md`, `static_battler_and_vfx_plan.md`) were byte-identical after the merge, so ENG's copies were preserved. Conflicts were only in `decisions.md`, `known_issues.md` and this file; both sides kept (ENG's KI-ENG-013 RESOLVED line used instead of my stale copy). Merge commit `2bed988`, pushed to `main` with the conformance commit `f0b8561` (fast-forward, no PR, director authorised). A later commit carries the review work below.
- Validator: first real run of `npm run validate:assets` on ART assets gave **146 errors**. Fixed in ART-owned files: cards were RGB (now RGBA), portraits lacked 4 px transparent edge (now cleared; pipeline script updated), `.import` mipmaps (via `--fix-imports`), `_licenses.md` rows added for the Beasts and brand, logo WebP converted to `brand/hiraya__logo_v1.png` (original kept in `documentation/art/brand_source/`), Sprigdeer/Mudhorn rigs + `beast_rig.gd` moved to `_pipeline/rig_experiments/`, ART-003 placeholder kit moved to `_pipeline/placeholder_kit/` (both use scripts, RESET and Tamer clips outside spec §3). Result: **0 errors, 8 warnings** (missing `rig.tscn`/`parts.png` per Beast: R-ART-011, ENG). Only `validate:assets` was run; `validate:data`, `npm test` and Godot were NOT run (no `node_modules`/engine run here).
- Done: Terra ring `vfx_ringground.png` (+ generator); `battler_anchor_spec.md` (Glimmerbat body/cast/hover/shadow rule, ground and body anchors for all walkers); Stinkbloom `__mask_core.png` and `__mask_petals.png` (+ `make_stinkbloom_masks.py`, spec added to `combat_vfx_spec.md` §5); `vfx_prototype_review.md` (stills only; recording not watched).
- Affects: ENG (R-ART-012 open), DES (capture device and Terra-vs-flier depend on open rules), director (size-class rebuild question, UI v2 approval, logo cutout).
- NOT done: full VFX library (prototype covers 2 Beasts and 2 recipes only, **not complete**); no painted shield texture; no new effects; nothing seen in Godot or on a device; masks and ring only checked by compositing; other six Beasts not wired by ENG; Sparkeel re-crop; size-class rebuilds.
- Next: ENG applies R-ART-012 and R-ART-011; ART awaits director on UI v2 approval and the Sailback/Stinkbloom size classes.
### H-ART-0053 — 2026-12-21 — Logo received; brand test
- Director uploaded the logo (zip with one WebP). 0 credits (52 of 250). Stored unmodified as `client/assets/brand/hiraya_logo_v1.webp`; provenance and licence not recorded by ART (director's file). Decision D-ART-022; KI-ART-010 downgraded
- Changed: that file; new `documentation/art/ui/ui_brand_test_v2.png` and `make_v2_brand_test.py`; moodboard now shows the real logo (`ui_moodboard_v2.png` regenerated); `ui_style_guide.md` §1, `ui_asset_inventory.md`, `ui_mockup_plan.md`; decisions, known issues
- Findings: creative test passes on palette and luminous geometry; logo colours are brighter than the UI tokens (proposed `glow_teal`, `gold_bright`); the logo alpha is a rough blob (works on dark green/painted, smudged on ivory), so a true cutout, emblem and small wordmark are needed; it has sky craft that lean sci-fi; the “H” legibility at small sizes is borderline
- NOT done: no logo editing, no title/login flow (DES defines none), no Godot use; approval of v2 still pending
### H-ART-0052 — 2026-12-21 — UI revision: NATUREBOUND FUTURISM v2 (for director review)
- Task: director directive to revise the UI around NATUREBOUND FUTURISM. Re-read DES handoff/decisions/known issues and UX flows (unchanged since H-ART-0051). 0 credits (52 of 250). Decision D-ART-021, KI-ART-010
- **Logo not available:** no logo file exists on any branch or in the session, so I did not use or imitate it; the moodboard shows a labelled slot and the match is unchecked. Please commit it to `client/assets/brand/`
- Changed: the five `documentation/art/ui_*.md` docs (v0.2); `documentation/art/ui/`: `ui_moodboard_v2.png`, `ui_colour_tokens_v2.png`, `ui_components_v2.png`, `ui_battle_mockup_v2.png`, `ui_battle_android_v2.png`, `ui_battle_3x3_exploration_v2.png`, `ui_collection_mockup_v2.png`, `ui_wallet_mockup_v2.png`, generators `ui2_kit.py`, `make_v2_sheets.py`, `make_v2_battle.py`, `make_v2_screens.py` (v1 files kept as history; `ui_kit.py` got optional medallion colours); decisions, known issues
- Proposed tokens: the 11 from the directive unchanged plus derived tokens (details in `ui_style_guide.md` §2). Findings: text_secondary is 4.3:1 on bg_primary and 4.0:1 on surface_secondary (fail), gold is 3.0:1 and mystic_teal 2.4:1 on white (fail for text); fixes: `text_secondary_aa #5B685F`, `gold_text #8A6422`, `teal_text #2F7F6C`; gold and teal restricted to non-text on light
- Battle: desktop (current DES rules), Android landscape layout (2340×1080, targets ≥126 px, compact plates, “More” actions), and a 3×3 exploration (9 per side, duplicated species used only to fill slots; labelled not a DES rule). Collection follows DES (Captured can't battle; Tame ₱300 for a Common Hoodfang from data; Harvest hidden below L10, permanent, hold, Cancel default). Wallet: BC and BE separate, closed withdrawal state kept, no BE-to-PHP figure
- Limitations: stand-in fonts; placeholder card art; crude VFX composites; no real-device check; Android layout only for battle; contrast measured by formula not on devices; glow/shadow runtime cost unverified
- Outstanding decisions: director approval of the direction, logo, fonts (Marcellus + Noto Sans [VERIFY]), rarity colours, BC/BE icons, dark vs ivory battle dock, whether to pursue 3×3
- Technical validation required: see `ui_mockup_plan.md`. Dependencies: DES (3×3 rules, capsule, quest tracker, settings flow, referral privacy, Q-E1/Q-A1/Q-P1, Hoodfang rarity example, battle action list); ENG (theme/9-patch import, ui validator, fonts, phone reflow, R-ART-011)
- NOT done: any final asset; remaining screens; Android layouts beyond battle; ENG handoff (waits for approval)
### H-ART-0051 — 2026-12-21 — UI theme and design system, milestone 1 (for director review)
- Task: director's UI assignment plus the addendum that UI follows DES UX docs. Read first: DES `handoff/design.md`, `decisions.md`, `known_issues.md`, `design/SESSION_HANDOFF.md`, all nine files in `design/ux/` (from `origin/main`). 0 credits (52 of 250). Scope note: five required documents plus a mockup group exceed the 2–3-file rule; the director specified the set, so I treated docs and mockups as one group (D-ART-020)
- Changed: `documentation/art/ui_style_guide.md`, `ui_component_spec.md`, `ui_screen_inventory.md`, `ui_asset_inventory.md`, `ui_mockup_plan.md`; `documentation/art/ui/` (5 PNG mockups plus generators `ui_kit.py`, `make_battle_mockup.py`, `make_component_sheets.py`, `make_screen_mockups.py`); decisions D-ART-020; KI-ART-009; tracker untouched
- Mockups: moodboard, components, battle (Mudhorn and Sprigdeer vs Sprigdeer and Hoodfang, static battlers + existing VFX textures), collection and Beast detail (Tamed vs Captured, Tame, Harvest preview), wallet plus purchase history plus closed withdrawal. Everything composited from approved assets and drawn procedurally
- DES compliance: BC and BE have different icons and colours; no BE-to-PHP figure anywhere; harvest shows permanence, not recoverable, reference value labelled not a payout, Cancel default; Captured Beast shows “can't battle yet” and server price; capsule shown only as a blank labelled TBD; status and element cues always have a shape twin; quest journal marked DEFERRED. Fixes made after my own review: a locked card now reads “Unlocks at Lv 12” (it had wrongly shown a cooldown) and Hoodfang uses its data rarity (Common, ₱300)
- Discrepancies for DES: the harvest and taming doc examples show Hoodfang as Rare but `data/beasts` says Common; I followed the data. Battle action list: DES capture doc lists Cards/Capsule/Defend/Flee, combat_rules CR-06 also has Basic Attack, Switch and Reposition; the mock shows all, DES to confirm the final set
- Limitations: stand-in fonts; placeholder card art; crude VFX composites; plate layout tight; Sparkeel portrait crop weak; not tested on Android; rarity and currency visuals are my proposals
- NOT done: any final UI asset; capture/taming/starter/Trainer Center/referral/open-withdrawal mockups; login, quest, map, NPC, settings visuals; ENG handoff (waits for approval)
- Dependencies: DES (capsule, quest tracker, settings flow, referral privacy, Q-E1/Q-A1/Q-P1); ENG (9-patch theme import, `ui/` validator rules, font import, phone reflow, R-ART-011)
- Affects: none yet (no ENG/DES file touched)
### H-ART-0050 — 2026-12-21 — Review of ENG's handoff (origin/main) for art needs
- Read `origin/main` `engineering.md`, `data/beasts/*.json`, `tools/validate_assets`. No code or assets changed; 0 credits
- Findings: (1) ENG's main has no mention of D-ART-014/015 or `__battler`; the validator (`BEAST_FILES` = rig.tscn, parts.png, portrait.png, card.png) and each beast's `art.rig` would warn/fail on our static assets, so R-ART-011 (ENG; I may not edit `tools/` or `data/`). My branch has not merged main, so ENG should merge my branch or ART must rebase first. (2) Size classes in `data/beasts` (DES) differ from my battler heights: Sailback is S (I built 420 = M), Stinkbloom is L (I built 420 = M); Sprigdeer S, Mudhorn M, Hoodfang M, Sparkeel M, Scalewall M and Glimmerbat L match. Data is the authority, so say whether to rebuild Sailback at 360 and Stinkbloom at 480 (0 credits) (3) Asked of ART by ENG: a UI theme and real Tamer-creation options (ENG-006 screens use the default Godot theme and `*_ph_NN` option ids); no ART brief exists for either yet (R-ART-004 counts are PROPOSED). Overworld map/tiles, NPC and POI art are not requested yet: ENG-013/014 have placeholder layouts and no Godot overworld (KI-ENG-021). (4) The validator was never run on real art (KI-ENG-020) and `_licenses.md` rows are required per final asset: I have not checked that these assets have them
- NOT done: size-class rebuilds, `_licenses.md` check, merge with main, UI theme or Tamer option art
### H-ART-0049 — 2026-12-21 — Scalewall and Stinkbloom approved; static assets built (all eight masters approved)
- Director approved both as is (D-ART-019). 0 credits (52 of 250 used, 198 left). Scalewall M 420 px (battler 707×436, portrait box 690,250,1000,560 head close-up); Stinkbloom 420 px (battler 287×436, portrait box 150,10,650,510 flower close-up, faceless kept); 512×720 SR-01 cards for both
- Changed: `client/assets/beasts/beast_ph_06/` and `beast_ph_08/` (3 PNG each), tracker, decisions, this file
- Notes: Scalewall's domed shell still reads partly tortoise and has rounded toes; accepted. Stinkbloom is tall and narrow with weak static battle presence; relies on the shader pulse and spore VFX. Stinkbloom core/petal mask images for the shader allowance are NOT yet made. Size classes and crops are PROPOSED. Not engine-tested
- NOT done: Stinkbloom masks; engine validation (ENG prototype R-ART-010); Flora/Venom contrast check; the director's gameplay-sequence review before expansion
- Affects: ENG can now use static battlers for all eight Beasts
### H-ART-0048 — 2026-12-21 — Sailback and Glimmerbat approved; static assets built
- Director approved master M1 for Sailback and Glimmerbat (D-ART-018). 0 credits (still 52 of 250). Built with `make_static_beast_assets.py`: Sailback M class 420 px (battler 901×436), Glimmerbat L class 480 px (battler 639×496), plus 512² head portraits and 512×720 SR-01 forest cards. Portrait boxes Sailback 730,190,1024,484 and Glimmerbat 500,180,780,460 (checked visually; Glimmerbat crop clips the wing edge slightly)
- Changed: `client/assets/beasts/beast_ph_04/` and `beast_ph_07/` (3 PNG each), tracker, decisions, this file
- Notes: Sailback is wide (aspect about 2.1:1), ENG should allow about 900 px layout width. Glimmerbat is a flier: anchor at body centre, no ground shadow in battle (the card shadow is composited only). The size classes are my PROPOSED choices. Not engine-tested
- NOT done: Scalewall and Stinkbloom decisions; engine validation; Flora/Venom contrast check; glimmerbat chest-fur blockiness at 1x
- Affects: ENG (R-ART-010) can add these two to the static-battler set
### H-ART-0047 — 2026-12-21 — ART-011 painted masters M1 for Sailback, Scalewall, Glimmerbat, Stinkbloom (for review)
- Task: director said "Do them all". Four image-to-image masters from the approved thumbnails (Sailback T3, Scalewall re-roll T2, Glimmerbat T1, Stinkbloom re-roll T2), STYLE v2 and AVOID v2 blocks, battle-ready prompts, one run each, **4 credits, no retries** (jobs 06 `76403f9f-4c70-4da6-bf1c-261f56021cc7`, 04 `16f5cbc8-0bf7-4bc6-9896-7299927a2f21`, 07 `dce154f8-d21b-4a14-86e5-7ac24f5fe171`, 08 `b8740234-cdf8-4ef7-9242-530906a205f2`). **52 of 250 used, 198 left by our ledger**. Stinkbloom used a cyan key (red petals) and a cyan version of the edge cleaner
- Changed: `documentation/art/masters/beast_ph_04|06|07|08__master_m1.png` (cleaned-edge RGBA), `documentation/art/concepts/art011_beast_ph_04|06|07|08_master_m1_review.jpg` (reference vs master on light, green, dark), `documentation/art/prompts/art011_masters_04_06_07_08_gen.py`, tracker, this file. Nothing under `client/` touched; no battlers, portraits or cards made (after approval)
- Time (container clock, lower bound): 09:09:18 to 09:10:32 for four generations, downloads, cleaning and review sheets
- Per Beast (my read, you decide): **Sailback**: good. Silhouette, sail, tail and colours kept; face alert and cunning with a narrowed eye, the claws are now visible; no smile. The far legs sit in shadow and read weakly. **Glimmerbat**: good. Wings, crest, hooked thumbs and palette kept; the face is now brooding and focused, not red-eyed or fanged; the big ears still read a little cute and the chest fur has some blocky artefacts at 1x. **Scalewall**: partly. Silhouette and plates kept and the face is determined, but it still reads as a TORTOISE (a smooth domed shell on stubby legs with rounded toes), the prompt asked for visible claws and they did not appear, and the pangolin identity is weak; fixing it likely needs a revised thumbnail or a second, approved attempt. **Stinkbloom**: faceless and clean (no eyes, mouth, teeth, no halo), the centre is botanical; but the requested tense, coiled stance and muscular vines did NOT appear (the pose is basically the approved T2) so the battle read is weak; per the director, combat personality will come from the shader pulse, petal motion and spore VFX
- Findings for production: (1) the image-to-image route kept silhouette and palette in 7 of 7 masters, but it follows "change only the face" far better than "add claws" or "change the posture"; anatomy additions need a new or edited thumbnail, not a prompt; (2) one credit per master held in 7 of 7 (no retry used), but 2 of the latest 4 have quality gaps that a retry might not fix; (3) Scalewall and Stinkbloom are the weakest on the director's battle-ready test, in line with my earlier warnings; (4) cyan keying worked for red petals (no halo)
- Limitations: no numeric palette check; not tested in engine; at 420 px battle height the faces are small and the expressions will be subtle on a phone; none is approved
- NOT done: approvals, battlers, portraits, cards for these four; no retries or variations (not authorised); Glimmerbat L-size (480 px) not yet applied; Stinkbloom masks for shader (core and petal) wait for its approved master
- Recommended: approve Sailback and Glimmerbat if you agree; for Scalewall, choose between approving as is, one extra credit for a claw-focused revision, or accept the tortoise read with a note; for Stinkbloom, approve (faceless, effects-driven) or ask for one posture revision
- Affects: none
### H-ART-0046 — 2026-12-21 — Sparkeel master M1 approved; static battler, portrait, card
- Director: "Approve M1" (Sparkeel), recorded as D-ART-017. Built its static assets from the approved master with `make_static_beast_assets.py`. 0 credits (48 of 250)
- Changed: `client/assets/beasts/beast_ph_05/` (`beast_ph_05__battler.png` 537x436 = 420 px creature height plus padding, `__portrait.png` 512x512 head close-up, `__card.png` 512x720, Godot import files), `documentation/decisions.md`, tracker, this file
- Time (container clock, lower bound): about 2 minutes including three portrait crops (the first showed the whole body, the next two put the head off-centre because it sits near the master's right edge; the third keeps the head at the lower right)
- Findings: (1) WIDE BEASTS: the arch is 537 px wide at 420 px high, the widest Beast so far; ENG's layout must allow roughly 1.3 x height in width for Sparkeel and about 1.5 x for Mudhorn (622 px); (2) the portrait crop is Beast-specific, so portrait boxes need a quick look per Beast (about one extra run); (3) the card floats the eel above the ground, fine for a floating Beast; (4) the card is a proof composite on an SR-01 crop, and a blue-slate Beast on a green forest card reads fine but a river background would lose contrast
- NOT verified in Godot; not tested against effects; no other Beast; no ENG files touched
- Affects: ENG (new input `beast_ph_05__battler.png`, anchor at the body centre for a floating Beast)
### H-ART-0045 — 2026-12-21 — ART-011 Sparkeel painted master M1 (for review; static-battler pipeline)
- Task: director chose Sparkeel as the next master. Method as Hoodfang: image-to-image from the approved T1 thumbnail, STYLE v2 and AVOID v2 blocks, battle prompt (agile, mysterious, focused predator, narrowed intent eye, lowered brow, slightly sharper head, closed mouth, no teeth, no smile; electrical accents kept thin and restrained per the director's note). **1 credit** (job b08e81c6-f585-4ebd-979d-5e07c11f0965), no retry; **48 of 250 used, 202 left by our ledger**
- Changed: `documentation/art/masters/beast_ph_05__master_m1.png` (1024x768 RGBA, cleaned edge, bbox 118,42-967,727), `documentation/art/concepts/art011_beast_ph_05_master_m1_review.jpg`, `documentation/art/prompts/art011_sparkeel_master_gen.py`, tracker, this file. Nothing under `client/` touched
- Time (container clock, lower bound): 09:01:55 to 09:03:14 for generate, download, clean and review
- Result (my read): the open arch ring, flowing body, long dorsal ridge, fins and tail are unchanged; the body is a slightly deeper slate blue; the gold and white-blue electrical lines stay distinctive and thin without swamping the anatomy; the face is now focused (narrowed amber eye, lowered brow, sharper head, closed mouth, no smile); edges are clean on light, green and dark grounds; the arch reads at 64 px
- Findings for the remaining Beasts: (1) CONSISTENCY: third image-to-image master in a row that kept silhouette and palette; credit planning of 1 per master holds so far (no retries needed in 3 of 3); (2) READABILITY: the eye is small relative to the body, so the battle expression reads at the head only; at 420 px battle height the head is about 70 px wide, so the narrowed eye is a few pixels tall and the expression will be subtle on a phone; (3) a blue-slate body on a river or lake background (teal and deep blue, `style_guide.md` §3) may lose contrast, so Sparkeel needs a warm or light battle background or a rim light in the battler; (4) the dorsal gold edges are what separate it from the water; (5) cost: static pipeline from master to battler, portrait and card is one script call (`make_static_beast_assets.py`)
- Limitations: no numeric palette check; no test in engine; not approved
- NOT done: no battler, portrait or card yet (after approval); no slicing or rig; no effects test; no other Beast; no ENG files touched
- Affects: none
### H-ART-0044 — 2026-12-21 — Hoodfang master M1 approved; static battler, portrait, card
- Director: "Approve M1" (Hoodfang). Recorded as D-ART-016. I then produced the static-battler assets from the approved master, as the confirmed pipeline lists them (master, then portrait and card, then only the animation needed; for static battlers that is the battler image). 0 credits (47 of 250). If you meant the approval to cover the master only, say so and I will keep them as unreviewed drafts
- Changed: `client/assets/beasts/beast_ph_03/` (`beast_ph_03__battler.png` 274x436 = 420 px creature height plus 8 px padding, `__portrait.png` 512x512, `__card.png` 512x720, Godot import files), `client/assets/_pipeline/make_static_beast_assets.py` (new generic tool: master to battler, portrait, card with a soft composited ground shadow), `documentation/decisions.md`, tracker, this file
- Time (container clock, lower bound): about 1 min including one portrait re-crop (the first crop clipped the hood on the right, fixed). Per-Beast static pipeline from approved master is one script call
- Verified: viewed the battler, portrait and card; the portrait now shows the whole head and hood, the card places the Hoodfang on an SR-01 forest crop. NOT verified: in Godot (ENG prototype), the battler's anchor and scale against the other Beasts
- Limitations: the card is a proof composite (background is an SR-01 crop, no frame or text); a dark slate Beast on a green forest card reads fine, but dark cave backgrounds would lose contrast; no battle-background test; Hoodfang's shadow is faint
- NOT done: no other Beast; not touching ENG files; the prototype is not approved until tested in Godot
- Affects: ENG (new input for the validation: `beast_ph_03__battler.png`, a tall reared snake whose anchor is the coil base)
### H-ART-0043 — 2026-12-21 — ART-011 Hoodfang painted master M1 (for review; static-battler pipeline)
- Task: director said proceed with the next Beast master while ENG builds the static-battler prototype; battle-ready faces, no unapproved variations, no slicing or rigging. Chosen: PH_Hoodfang (starter, approved silhouette T1). Method: image-to-image from the approved T1 thumbnail, STYLE v2 and AVOID v2 blocks, battle-ready face prompt (alert, territorial, ready to strike, narrowed eyes, lowered brow, closed mouth with two small fang tips, no smile, no skull or face marks on the hood). **1 credit** (job 4c033b75-109f-4019-8a0e-5f99f5460cd7), no retry; **47 of 250 used, 203 left by our ledger**
- Changed: `documentation/art/masters/beast_ph_03__master_m1.png` (1024x1024 RGBA, cleaned edge, bbox 237,18-844,1007), `documentation/art/concepts/art011_beast_ph_03_master_m1_review.jpg`, `documentation/art/prompts/art011_hoodfang_master_gen.py`, tracker, this file. Nothing under `client/` touched
- Time (container clock, lower bound that excludes my reasoning): 08:58:39 to 08:59:43, about 1 min 4 s for generate, download, clean and review sheet
- Result (my read): the silhouette is unchanged (tall S-curve, broad flared hood, tight tail coil); the colours are kept (slate body, green and purple only at the hood edge and body stripes); the face now reads alert and ready to strike (narrowed green eyes, lowered brow, no smile, two small fang tips); edges are clean on light, green and dark grounds; the 64 px silhouette reads as a reared cobra
- Findings for the remaining Beasts: (1) CONSISTENCY: the image-to-image route from an approved thumbnail keeps the silhouette and colours reliably (2 of 2 so far, Mudhorn and Hoodfang), so one credit per master is a realistic planning figure, with unknown retry risk; (2) READABILITY: a dark slate body loses contrast on dark cave grounds and the hood edge stripes carry the read; battle backgrounds should be mid or light for Hoodfang; (3) COST: no slicing or rig means a master plus the battler crop is about 1 credit and one short session per Beast; (4) the hood edge colour is brighter yellow-green than the earlier thumbnail, near Flora's green; the Venom accent in `style_guide.md` is a darker bluer green (`#8BC34A` with `#5A2D82`), so Flora vs Venom separation should be checked in the 64 px icon test; (5) two fang tips are visible: allowed by the battle direction, but the hood must keep no skull or face marks (met)
- Limitations: no numeric palette check; the face is a small area, so at battle size (about 420 px tall) the expression reads mainly through the brow and eye shape; not tested in engine
- NOT done: not approved until you say so; no battler crop, portrait or card yet (only after approval); no slicing or rigging (not planned); the other Beasts untouched
- Affects: none
### H-ART-0042 — 2026-12-21 — D-ART-014 CONFIRMED; combat VFX spec and procedural effect textures
- Director confirmed static battlers + reusable effects (D-ART-015 records the confirmation; D-ART-014 is now CONFIRMED). Mudhorn vs Sprigdeer validation: ENG builds it, ART supplies inputs. Capture-device visual stays TBD. Mudhorn rig = technical experiment only. No credits without approval
- Changed: `documentation/art/combat_vfx_spec.md` (new: textures, event specs for idle, physical, impact, elemental, area, hit, shake, damage, Guard/Empower/status, heal, defeat, capture; 12 element recipes; validation script; Stinkbloom shader allowance; open points), `client/assets/vfx/textures/` (10 white+alpha procedural PNGs: glow, ring, burst, spark, slash, streak, speck, leaf, dust, shield), `client/assets/_pipeline/make_vfx_textures.py`, `documentation/decisions.md`, `documentation/handoff/engineering.md` (From ART note), this file. 0 credits (46 of 250); nothing generated
- Verified: I viewed the textures tinted with element accents on a dark ground; the first slash and dust renders were wrong (empty slash, blocky dust) and I fixed both. NOT verified: how they look in motion or in engine; no performance data
- Limitations: the textures are flat procedural shapes, a first pass and not the painted look; element recipes, timings and sizes are PROPOSED starting values; the Volt forked line and Stinkbloom masks are not made (the masks wait for the approved Stinkbloom master); capture draws no device; colour-blind check not done
- NOT done: the Godot prototype and gameplay sequence (ENG, R-ART-010 now active); no effect painted upgrade; no gameplay review yet; masters for Beasts 03-08 continue one at a time only when you ask
- Affects: ENG (R-ART-010 active), DES (capture device visual TBD)
### H-ART-0041 — 2026-12-21 — Direction: static battlers + reusable effects (PROPOSED); battler inputs for the first validation
- Direction received (PROPOSED, director confirmation required): static Beast battlers, reusable combat effects, no per-Beast slicing/rigging/six clips, Mudhorn rig kept as an experiment and NOT extended. Recorded as D-ART-014. ENG owns the Godot prototype and the first Mudhorn-attacks-another-Beast sequence; I did not touch `client/` outside `client/assets/`
- Changed: `documentation/art/static_battler_and_vfx_plan.md` (new: battler spec, effect catalog driven by card category/element/target and combat events, VS-1 mapping, open points), `client/assets/beasts/beast_ph_01/beast_ph_01__battler.png` (Sprigdeer, 360 px) and `client/assets/beasts/beast_ph_02/beast_ph_02__battler.png` (Mudhorn, 420 px) cropped from the approved masters, `documentation/decisions.md`, `documentation/handoff/engineering.md` ("From ART" note only), this file. 0 credits (46 of 250); nothing generated
- Preserved: the Mudhorn and Sprigdeer rigs, clips, pipeline scripts and their handoff entries (H-ART-0029, 0039, 0040) are untouched; `beast_production_workflow.md` stays but its tiers are on hold if D-ART-014 is confirmed
- Open points (details in the plan §5): (1) capture device shape must not be a ball or capsule; (2) a static battler cannot meet the director's earlier Stinkbloom petal/core motion direction, so I propose optional subtle shader tweens only if confirmed; (3) Android cost of effects is unmeasured and is ENG's to prototype
- NOT done: no effect art (textures/sprites), no battlers for Beasts 03-08 (their masters are not approved), no style guide change, no in-engine validation sequence (ENG), no ENG answer yet
- Next: on director confirmation, ART makes the effect art set (procedural first) and ENG builds the first validation; masters for the remaining Beasts continue one at a time
- Affects: ENG (R-ART-010 below); DES (capture device shape)
### H-ART-0040 — 2026-12-21 — Simplified Beast pipeline: Mudhorn production test (D-ART-013)
- Director direction: simplify; per Beast approve master, portrait and card, only the animation needed for tactical combat, simplest suitable technique, reuse techniques and effects without forcing different anatomies into one rig; finish Mudhorn as the production test and MEASURE time, quality and limits; no new generation or credits without approval
- Changed: `client/assets/beasts/beast_ph_02/` (rig, atlas 1024x514, portrait, card rebuilt), `client/assets/_pipeline/clip_templates.gd` (new: one generic implementation of the six clips driven by a small config), `slice_beast_ph_02.py`, `build_beast_ph_02.gd`, `check_beast_ph_02.gd`, `documentation/art/beast_production_workflow.md` (new, PROPOSED), `documentation/art/concepts/art011_beast_ph_02_rig_poses.png`, `documentation/decisions.md` (D-ART-013), tracker, this file. 0 credits (46 of 250)
- What changed in the rig: 8 parts cut to 6 (horns painted into the head, hump into the torso; ears kept for the flick); legs now sit behind the torso and the torso is feathered against them; head fill reduced; the 100-line hand-written clip block became a 3-line config on the shared templates. All six clip names and the events `impact` and `release` are kept
- MEASURED time: the simplified pass ran from 08:50:59 to 08:52:10 on the container clock (about 1 min 11 s of tool time for 6 slicer/build/check/render runs). This excludes my own reasoning time, so it is a LOWER BOUND, not a production estimate; the earlier 8-part version (H-ART-0039) was not timed. I have no operator-hours data from a person. Proposal: for the next Beast log start and end stamps around each step and ask the director to note review time
- Quality (my read, from real Godot renders): idle and hit read well; the charge and stomp read as a heavy animal; the face stays stern; seams are clearly reduced compared with H-ART-0039 (the vertical streaks behind the head and at the chest are mostly gone)
- Limitations: (1) the tail tuft still separates slightly from the strand; (2) front legs are ONE part and overlap; (3) faint still reads as sinking, not tipping onto its side; (4) a thin straight cut remains at the hump/head edge in extreme head tilts; (5) cast has no dust ring until ENG adds the VFX at `fx_cast`; (6) the card is a proof composite, no ground shadow; (7) clip templates are my proposal and not reviewed by ENG; (8) no person has watched the clips at full speed
- Verified: `check_beast_ph_02.gd` = PASS (6 parts, height 420 +/- 6, feet at y=0, six clips with lengths and loop flags, idle seamless, events fired, capture ends alpha 0, portrait and card sizes); eight poses rendered in real Godot (Xvfb)
- NOT done: not applied to other Beasts; Sprigdeer not changed; no hand paint-over; no style guide change applied
- Recommended next (needs approval): the director reviews Mudhorn in engine; then I apply tier A to Sprigdeer's leftover cleanups only if asked, and start the next Beast's master (Hoodfang or Scalewall) with timing stamps
- Affects: ENG (review `clip_templates.gd` and whether a 6-part minimum satisfies asset_spec §3)
### H-ART-0039 — 2026-12-21 — beast_ph_02 (PH_Mudhorn) sliced, rigged, animated (ART-011)
- Task: director authorised "Rig Mudhorn" after approving master M1. Size class M (420 px). 0 credits (46 of 250). Hours not measured by a clock; one working session including two slicing iterations (mask fixes for horns, ears and hump)
- Changed: `client/assets/beasts/beast_ph_02/` (`__rig.tscn`, `__parts.png` 1024x461, `__portrait.png` 512x512, `__card.png` 512x720, Godot import files), `client/assets/_pipeline/` (slice_beast_ph_02.py, build_beast_ph_02.gd, check_beast_ph_02.gd, render_beast_ph_02.gd, layout_beast_ph_02.json), `documentation/art/concepts/art011_beast_ph_02_rig_poses.png`, tracker, this file. Root script reused: `client/assets/beasts/beast_rig.gd`
- What I did: 8 parts per the DES brief (tail, hind legs, torso, front legs, shoulder hump with mud clumps, head, ears, horns), hierarchy root > torso > head > ears, horns; torso > hump, tail; legs on root. Clips per the brief: idle (slow breathing, hoof stamp), attack (head down, short charge, `impact` at 0.35 s), cast (rear and stomp, `release` at 0.5 s), hit (shudder, mud shake), faint (kneel, then lower onto its side, holds), capture (crumble and fade, ends alpha 0)
- Verified: headless Godot 4.8 `check_beast_ph_02.gd` = PASS (nodes and markers, 8 parts, atlas <= 2048, height 420 +/- 6, feet at y=0, clip lengths and loop flags, idle seamless, track paths resolve, `impact` and `release` fired, attack/cast return to idle pose, capture ends alpha 0, portrait and card sizes). Rendered eight clip poses in real Godot (Xvfb) to `concepts/art011_beast_ph_02_rig_poses.png` and looked at them
- PROBLEMS (not fixed): (1) visible vertical streaks and straight cut seams where automatic fills meet: chest/front-leg junction, the left edge of the head near the neck, and the hump's lower edge; they show most in attack and cast poses; (2) the tail tuft separates slightly from the tail strand in some poses; (3) front legs are ONE part, so the two overlap and cannot move independently; (4) faint legs squash (scale) instead of folding, and it reads as sinking rather than tipping onto its side; (5) the cast's dust ring is not drawn (ENG VFX at `fx_cast`), so the stomp reads weakly with legs alone; (6) the card is a proof composite on an SR-01 crop, the Beast floats without a ground shadow; (7) the brief's "mud clumps" ride on the hump part, not a separate part; (8) no ENG `validate_assets` or atlas import review
- Cost data for planning: this Beast needed 1 credit for the master (plus 3 for thumbnails) and one session of slicing and rigging with the reused pipeline, so later Beasts should be faster, but animation time is not measured and the seam cleanup is not included
- NOT done: no hand paint-over of joints; no director review of the clips at full speed; Beasts 03-08 have only approved silhouettes (and, for 02, this rig)
- Affects: ENG (second real rig, same contract as beast_ph_01)
### H-ART-0038 — 2026-12-21 — Mudhorn master M1 approved
- Director: "Approve M1". Recorded as D-ART-012 (master only). 0 credits (46 of 250), no generation, no files under `client/`
- Tracker status for beast_ph_02 updated to "master approved"
- Proposed next stage (needs your go-ahead): slice M1 into the 8 brief parts (head, horns, torso, shoulder hump with mud clumps, front legs, hind legs, tail, ears), rig, six clips (`impact` at the horn strike, `release` on the stomp), portrait and card, reusing the Sprigdeer pipeline (`client/assets/_pipeline/`); 0 credits; my estimate is one session, hours will be measured this time. Known carry-over limits: front legs overlap (one part), joint seams from automatic fills, the card is a proof composite
- NOT done: slicing, rig, clips, portrait, card for Mudhorn; everything for 03-08 beyond silhouettes
- Affects: none
### H-ART-0037 — 2026-12-21 — ART-011 Mudhorn painted master M1 (for review)
- Task: director said "Yes" to starting the painted master stage with Mudhorn. Approach: image-to-image from the approved T1 (flattened on grey) with the STYLE v2 and AVOID v2 blocks and the battle-ready direction (stubborn, planted, determined, no smile, moderate eyes). 1 credit (job aac1c6ce-06c2-4b33-8593-723520d3a79d), no retry; 46 of 250 by our ledger. A second variant (heavier brow, thicker horns) is prepared in the script but NOT run
- Changed: `documentation/art/masters/beast_ph_02__master_m1.png` (1024x768 RGBA, cleaned edge, bbox 40,55-992,715), `documentation/art/concepts/art011_beast_ph_02_master_m1_review.jpg`, `documentation/art/prompts/art011_mudhorn_master_gen.py`, tracker, this file
- Result (my read): silhouette, hump with mud clumps and stones, V horns, colours and posture match approved T1. The face is now stern and focused (lowered brow, closed straight mouth), eyes moderate. Edge is clean on light, green and dark grounds. The 64 px silhouette reads as a low heavy horned quadruped
- PROBLEMS / for you to judge: (1) the brow may read angry rather than stubborn-and-calm; the brief and your note say not every Beast should look angry, so tell me if it should be softer; (2) a few mud clumps and stones changed from T1 (fewer on the lower shoulder); (3) the fur has fine strokes at 1x that I have not checked against the simple look numerically; (4) front legs overlap on the near side, so the "front legs" part will have the same overlap issue as Sprigdeer; (5) brief asks for tail and ears as parts: both are visible and separable; (6) stones/mud are painted on the hump, but the brief wants "mud clumps" as a rig part; they can ride on the hump part
- NOT done: no slicing, rigging, clips, portrait or card; no numeric palette check; the Mudhorn master is not approved until you say so
- Affects: none
### H-ART-0036 — 2026-12-21 — Hoodfang T1 and Sparkeel T1 approved; all eight silhouettes selected
- Director decisions (silhouette only): Hoodfang T1, Sparkeel T1. Hoodfang: keep the tall S posture, broad flared hood and tight coil; battle read alert, territorial, ready to strike. Sparkeel: keep the open arch and flowing body; gold and white-blue electricity stays distinctive but must not overwhelm the anatomy. No substantial redesign of any approved silhouette
- Changed: `documentation/decisions.md` (D-ART-011), `documentation/art/concepts/beast_silhouettes_index.md` (new index of all eight, with approved pick, source sheet, suggested combat personality, master-stage notes), `documentation/art/asset_tracker.md` (Beasts 02-08 status and thumbnail credits), this file. 0 credits (45 of 250); no generation
- Gates: silhouettes for 01-08 are selected. NOT approved and NOT started for 02-08: painted masters, slicing, rigs, animations, portraits, cards. Sprigdeer remains the only Beast with a master and rig proof. Style proposals 01 and 02 are still unapplied. R-ART-005, R-ART-006, R-ART-008, R-ART-009 are still open
- Next recommended task (needs your go-ahead and a credit budget): painted master stage for the Beasts, one at a time, starting with Mudhorn (a starter, size M); about 2 credits each from the Sprigdeer experience (1 master plus 1 retry), unmeasured for the others; then a review before any slicing
- Affects: DES, ENG: none new
### H-ART-0035 — 2026-12-21 — Scalewall T2 and Stinkbloom T2 silhouettes approved
- Director decisions (silhouette direction only; painted masters need separate review): Scalewall T2 (middle of the re-roll sheet) and Stinkbloom T2 (middle of the re-roll sheet). Hoodfang and Sparkeel are NOT finalized
- Changed: `documentation/decisions.md` (D-ART-010), this file. 0 credits (45 of 250); no generation, no files under `client/`
- Scalewall brief for the master stage: low powerful defensive posture, strong quadrupedal anatomy, heavy readable layered shell, lowered determined head, distinctive raised armoured tail; sturdy and imposing; must not read as a harmless tortoise or a realistic dinosaur. My earlier risks stand: tortoise read at 64 px (fix: pangolin snout, claws, tail, and a determined eye rather than a soft one)
- Stinkbloom brief for the master stage: **faceless**, no eyes, mouth, teeth or any facial feature; the centre stays botanical and not mouth-like. Combat personality through motion and VFX, not a face: petal open/close, tense coiled stem, active vines and tendrils, poison pollen/spore effects, a pulsing flower core when charging. RIG IMPLICATIONS to confirm at the rigging stage: the DES brief lists 9 parts (front and back petals, centre, stalk, leaf collar, two vine arms, two root-leg pairs); vines may need extra bones (a vine chain per arm, within the 6-14 part limit asset_spec §3), the core pulse can be a scale/modulate track on the centre part, and spore effects belong to ENG VFX at the `fx_cast` and `fx_status` markers. The approved T2 shows soft short vines and has no thorns or tendrils, so the master stage must add more active, expressive vines without a face; that is a design addition to the approved silhouette, so I will show it for review before any rigging
- Affects: DES (R-ART-009 can now be answered for Stinkbloom by this decision)
- NOT done: Hoodfang and Sparkeel not selected; no masters, slicing, rigs or clips for any of Beasts 02-08; no style guide change applied (proposals 01 and 02 still unapplied)
### H-ART-0034 — 2026-12-21 — Direction clarification: charming but battle-ready; evaluation of the four pending thumbnail sets
- Director clarified: cute does not mean friendly or harmless. Required: confident/aggressive species-appropriate poses, alert or intimidating expressions, combat features, silhouettes that state a combat identity; avoid pet-like smiles, timid defaults, baby eyes, mascot styling; not every Beast angry; one combat personality per species. Preserve approved decisions; Sprigdeer silhouette and the middle face direction are kept, only battle presentation may change
- Changed: `documentation/art/style_guide_change_proposal_02.md` (new, PROPOSED, UNAPPLIED; `style_guide.md` and ART-001 untouched), this file. 0 credits (45 of 250)
- Evaluation, six criteria (64 px read / species / battle presence / appeal / rig feasibility / painterly consistency), ART opinion only, **no selection made; the director picks**:
  - Hoodfang: **T1 recommended** (tall S-curve, wide hood, tight tail coil: strongest 64 px read and species cue; a hood is an intimidation display; limbless bone chain rigs easily; the smile must go at master stage). T3 stacked coil is stable but reads heavy and static. T2 low wave has the weakest presence
  - Sparkeel: **T1 recommended** (open arch ring is the brief's silhouette and reads at 64 px; strongest "coiled and ready"; chain rig feasible; the eye is small and the face gentle, so give it a focused look). T3 vertical spiral also reads at 64 px but is less distinct from Hoodfang's reared form; T2 flat wave is weak
  - Scalewall (re-roll): **R2 recommended** (braced defensive stance with head tucked and curled tail: best "defensive" combat identity, strong silhouette; R1 keeps the pangolin identity best but is a passive walk). Risk: tortoise read at 64 px; paint stage must add pangolin snout, claws and the tail; the eye must lose its soft look
  - Stinkbloom (re-roll): R2 has the largest bloom and the most presence, but **the creature has no face and no combat features** (no claws, no spines, the vine arms are soft), so it reads as a harmless flower under the new direction. I will not pick without a decision on how a faceless plant Beast shows combat personality (e.g. thorned vines, a heavy petal "hood", a posture). Needs a director or DES answer
- Also flagged: the approved Mudhorn T1, Glimmerbat T1 and Sailback T3 have smiling friendly faces; see proposal 02 §3 (shape stays, face is redirected at master stage)
- NOT done: no selections recorded for the four Beasts; no style guide change applied; no Sprigdeer change; no generation; R-ART-009 (DES combat-personality line per brief) added below
- Affects: DES (R-ART-009)
### H-ART-0033 — 2026-12-21 — ART-010: director selections and Scalewall/Stinkbloom re-rolls
- Director decisions (silhouette direction only; masters need separate review): Mudhorn **T1**, Glimmerbat **T1**, Sailback **T3** approved; Hoodfang and Sparkeel await the director's pick; re-roll of Scalewall and Stinkbloom authorised with a cap of 6 credits including retries
- Changed: `documentation/art/concepts/art010_beast_ph_06_thumbnails_reroll.jpg`, `..._08_thumbnails_reroll.jpg`, `documentation/art/prompts/art010_reroll_prompts.py`, tracker, this file. **6 credits spent (3 + 3), cap reached, no retries**; 45 of 250 by our ledger
- Scalewall: new prompt asks for a sturdy simple quadruped, about a dozen large plates, no rivets, no dinosaur or robot. All three (R1 walking, R2 braced with curled tail, R3 walking head up) now match the simple storybook look and read as defensive and sturdy with friendly eyes. RISK: the domed shell plus stubby legs reads somewhat like a TORTOISE at 64 px; the pangolin identity comes from the tail and the overlapping plates, which R1 shows best and R2 has a curled tail. If chosen, the paint stage should push the pangolin snout, claws and tail
- Stinkbloom: new prompt makes the centre a smooth cream disc with soft dots, no mouth, no teeth, face kept off the bloom, and a cyan key colour to avoid the magenta halo on red petals. Result: no halo seen (visual check on a grey ground only; edge not zoomed), no teeth, charming and simple. RISK: it now reads as a generic five-petal flower, losing the Rafflesia scale and bulk of the brief (giant bloom about 1.5 Tamer heights, spotted lobes). R2 has the biggest bloom. Expressiveness comes from posture only, because there is no face; the director should say if that is enough
- NOT done: Hoodfang and Sparkeel selection not given; no Scalewall/Stinkbloom pick; no masters, slicing or rigs for any of 02-08; cyan key not tested on edges at 2x zoom; the older Scalewall/Stinkbloom thumbnails stay in the repo for comparison
- Affects: none
### H-ART-0032 — 2026-12-21 — ART-010 stage 1: thumbnails for Beasts 02-08
- Task: ART-010. Director replied "250" when asked for the balance, so I retried once: it worked. The earlier "Insufficient credits" (H-ART-0031) was transient and its cause is unknown; later bursts also hit "Rate limit exceeded" (about 9 jobs per minute), which cost nothing, and I re-sent those after a pause
- Changed: `documentation/art/concepts/art010_beast_ph_02…08_thumbnails.jpg` (one sheet per Beast, T1-T3 with 64 px silhouette), tracker, this file. 19 credits this step (1 + 18), 39 of 250 by our ledger (sum of `credits_debited`); the dashboard figure may lag
- Results (my read, director chooses): 02 Mudhorn good, three distinct postures, the sitting T3 is least readable at 64 px. 03 Hoodfang good, T1 and T3 read well; T3 is a stacked coil. 04 Sailback good; T2 (rearing) is the most distinct but reads bipedal-dino. 05 Sparkeel good; the arch T1 matches the brief best. 07 Glimmerbat good; T1 and T3 read as bats at 64 px, T2 weak
- PROBLEMS: (1) 06 Scalewall is far more realistic and detailed than the Sprigdeer look (fine metal rivets, near-photographic), so it breaks the simpler direction D-ART-006; T2 reads as a standing dinosaur and the brief bans a robot or tank look. It likely needs a re-roll with stronger "simple storybook" wording, 3 credits. (2) 08 Stinkbloom is also detailed and less charming; T2 has a magenta halo (key failure; needs re-key or re-roll) and a toothed centre, which the brief forbids ("no teeth"). (3) Eyes are small on 06 and 08, so the cute-but-not-mascot direction is weak there. (4) Prompts included the Sprigdeer direction wording; no reference image was passed, so cross-species consistency is by prompt only
- NOT done: no thumbnail selected for any Beast; no masters, slicing, rigs, portraits or cards for 02-08; Scalewall and Stinkbloom not re-rolled (would cost about 6 credits); the pipeline cost per Beast is still unmeasured
- Affects: DES, none required. DES brief note for Stinkbloom: "five-lobed" is shown by the AI as a large flat bloom; fine
### H-ART-0031 — 2026-12-21 — ART-010 started: Mudhorn thumbnails T1, T2; BLOCKED on credits
- Task: ART-010 (Beasts 02-08), stage 1 = three silhouette thumbnails per Beast. Prompts for all 7 are in `documentation/art/prompts/art010_thumbnail_prompts.py` (STYLE BLOCK v2 + AVOID BLOCK v2 + the Beast's DES brief; no franchise terms)
- Changed: `documentation/art/concepts/art010_beast_ph_02_thumbnails_T1_T2.jpg`, the prompts file, tracker, this file. Credits: 2 spent (jobs a5172a53-1675-47fd-89ee-d4a01587bf91, 63a421a1-308d-44ca-be41-3930fa1e76f2), our count 20 of 250
- BLOCKER: the third call returned `{"detail":"Insufficient credits"}` (HTTP 402 per the API docs) although our ledger says about 230 left. I stopped, spent nothing more and did not retry. Possible causes (unknown, not verified): the account balance differs from the 250/month assumption, credits used outside this session, or the key now belongs to another account. The director must check the balance at gamelabstudio.co
- Result so far: T1 (standing, level head) and T2 (charging, head down) read as a Tamaraw-like young buffalo with shoulder hump, stones and mud, V horns; friendly faces; clearly different postures. T3 (sitting) NOT generated. Nothing selected: director chooses
- NOT done: T3 for Mudhorn; thumbnails for Beasts 03-08 (18 more credits at 3 each); no masters, slicing or rigs for any of them
- Affects: none
### H-ART-0030 — 2026-12-21 — Director approved beast_ph_01 rig proof
- Recorded D-ART-008 in `documentation/decisions.md`; updated Current state. No assets changed, 0 credits. NOT done: the H-ART-0029 problems list is unchanged; ART-010 not started
- Affects: none
### H-ART-0029 — 2026-12-21 — beast_ph_01 (PH_Sprigdeer) sliced, rigged, animated (ART-004)
- Task: ART-004 after director approval of M3. Brief: DES Beast 1 (7 parts: head, ears, crest, torso, front legs, hind legs, tail fan; size class S)
- Changed: `client/assets/beasts/beast_ph_01/` (`__rig.tscn`, `__parts.png` 1024x223, `__portrait.png` 512x512, `__card.png` 512x720, plus Godot import files), `client/assets/beasts/beast_rig.gd` (relays `anim_event`; copy of the placeholder script, ENG may replace), `client/assets/_pipeline/` (slice_beast_ph_01.py, build_beast_ph_01.gd, check_beast_ph_01.gd, render_beast_ph_01.gd, layout json), `documentation/art/concepts/art004_beast_ph_01_rig_poses.png`, tracker, this file. 0 credits spent (18 of 250). Hours not measured
- What I did: cut M3 into 7 parts with polygon plus colour masks, downscaled to 360 px height, extended hidden areas about 45 px by nearest-colour fill (AUTOMATIC, not painted), feathered the torso/leg joint; hierarchy root > torso > head > crest, ears; torso > tail fan; legs on root. Six clips authored in code with `impact` at 0.35 s and `release` at 0.5 s. Draw order back to front: tail, hind legs, front legs, torso, head, crest, ears
- Verified: headless Godot 4.8 `check_beast_ph_01.gd` = PASS (node contract, 7 parts, atlas <= 2048, height 360 +/- 6 and feet at y=0, clip lengths and loop flags, idle seamless, track paths resolve, events impact and release fired, attack/cast return to idle pose, capture ends alpha 0, portrait and card sizes). Rendered poses in real Godot (Xvfb, GL compatibility) to `concepts/art004_beast_ph_01_rig_poses.png` and looked at them
- NOT done / problems: (1) torso-to-leg and neck-to-head joints show faint seams in some poses (e.g. attack lunge, head tilt); needs hand or generative paint-over of joint areas; (2) front legs are ONE part, so the two legs overlap and cannot swing independently; (3) faint squashes the legs (scale) rather than folding them, and reads crude; (4) the leaf crest and tail fan still have low contrast on mid-green ground; (5) the card is a proof composite on an SR-01 crop, the Beast floats without a ground shadow, no frame or text; (6) fx markers are static in the rig (not following bones); (7) motion is code-authored keyframes, not reviewed in a full-speed playback by a person; (8) no ENG validate_assets or atlas-import settings review yet; (9) animation hours and per-asset time not measured, so no production-cost estimate for the other 7 Beasts can be made yet
- Affects: ENG (R-ART-002: first real rig, scene at `client/assets/beasts/beast_ph_01/beast_ph_01__rig.tscn`; root script is `beast_rig.gd`). DES: none
### H-ART-0028 — 2026-12-21 — Sprigdeer refined master M3 (director chose the middle facial variant)
- Task: ART-004 painted master review. Director: keep expressive proportionate eyes, gentle face, elegant anatomy, layered leaf crest and tail, warm hand-painted look; remove or soften remaining fawn-like body spots; do not enlarge the eyes; avoid a childish mascot; present for review before slicing/rigging
- Changed: documentation/art/masters/beast_ph_01__master_m3.png (replaced by the cleaned-edge version), documentation/art/concepts/art004_beast_ph_01_master_m3_review.jpg (new), documentation/handoff/art.md. 0 credits spent this step (18 of 250, 232 left); no new generation
- What I did: no image was regenerated, so the approved face is unchanged (eyes not enlarged). I checked the body at 2× zoom: **M3 has no spots**, only soft tonal shading and fur strokes (the spots were in M4, which was rejected). If a spotted look is visible to you on a specific area, tell me where and I will soften it. I **re-keyed the cutout**: the earlier key left a thin lime-green rim on the body edges (visible at 2× zoom on a light ground); the new method takes edge colours from the nearest clean interior pixel and uses a soft alpha. Edges are now clean on light, dark and mid-green grounds
- Verified (visual): the review sheet shows three grounds, battle-size placement (360 px height) beside the 112 px Tamer placeholder, the face at battle size (eye and catchlight read), and the 64 px silhouette (crest, neck, tail fan and legs read). Silhouette, posture, crest and tail fan unchanged from approved T2
- Problems (not fixed): (1) the leaf crest and tail fan are a similar green to the forest ground, so on a mid-green background their outer edges lose contrast; battle backgrounds and the crest/tail value contrast need checking (rim light or darker leaf edge); (2) the front legs overlap (far leg behind near leg); the brief's part list has one front-legs part so rigging can proceed, but you asked for clear separation: decide whether to retry or paint a gap while slicing; (3) at 2× zoom the alpha edge shows slight stair-stepping; it is not visible at battle size; (4) no numeric palette check; no in-engine render
- Affects: none. Style proposal 01 is still unapplied and awaiting approval (the director's positive message is not recorded as approval of the specific text changes)
- Not done: director approval of M3; slicing, rig, 6 clips, portrait, card; cost and hours totals
### H-ART-0027 — 2026-12-21 — Appeal clarification: style change proposal and Sprigdeer master revision (M3)
- Task: ART-004 + ART-001 interpretation. Director: Beasts should be cute, charming and emotionally appealing, not realistic or serious; keep T2's silhouette; softer face, expressive eyes, gently rounded muzzle, warm expression; no oversized eyes, baby proportions or generic mascot; do not rewrite the style guide without proposing changes
- Changed: documentation/art/style_guide_change_proposal_01.md (new, proposal only; `style_guide.md` untouched), documentation/art/masters/beast_ph_01__master_m3.png (new, keyed RGBA), documentation/art/concepts/art004_beast_ph_01_master_compare_m2_m3_m4.jpg, documentation/art/asset_tracker.md, documentation/handoff/art.md (+ R-ART-008 to DES)
- Credits: 2 (M3 bf8e1b84-50c0-464f-bc65-a9097155c68b, M4 487a0b3e-da03-4266-b5fa-40d072b06269; M2 as reference; total 18 of 250, 232 left)
- Verified (visual): **M3 recommended**: same silhouette, posture, crest, tail fan and tusks; no spots; warmer, softer face with a gently rounded muzzle and expressive natural-sized eyes with a catchlight; approachable, not a mascot. **M4 rejected**: faint body spots came back (against the direction) and the fixed smile edges toward generic mascot. Edge test not repeated for M3 (same key method as M2, which passed on three grounds); M3 not yet checked at 360 px or against the Tamer placeholder
- Problems: (1) the front legs still overlap (the far leg is behind the near leg), so the previous retry request did not change them; the brief's part list has one "front legs" part, so rigging does not need them apart, but the director asked for clear separation: needs a decision; (2) the body is still fairly deer-like; (3) eye size is not measured, only judged by eye (numbers deferred in the proposal)
- Affects: DES — R-ART-008. ENG — none
- Not done: director approval of the proposal and of M3; slicing, rig, 6 clips, portrait, card
### H-ART-0026 — 2026-12-21 — ART-004: Sprigdeer painted master (M2) for director review
- Task: ART-004 step 3 (painted master). Director: T2 approved, refinements: no spots, keep posture/arched back, swept crest, raised tail fan, separated legs, tusks; do not slice or rig before master review
- Changed: documentation/art/masters/beast_ph_01__master_m2.png (keyed RGBA, 1024×1024; interim storage until R-ART-002), documentation/art/concepts/art004_beast_ph_01_master_review.jpg (edge test on 3 grounds + in-game scale test), documentation/art/asset_tracker.md, documentation/handoff/art.md
- Credits: 2 (M1 e56db527-5590-453b-baaf-577a6b4c7014, M2 517b9ca2-4279-41ec-bbd7-741cc79c7fcb; 1024×1024 each, T2 given as the `images=` reference; total 16 of 250, 234 left). M1 (a near-identical alternative) was not kept in the repo
- Prompt: repaint of T2 as a final character painting; style = soft visible brush texture, natural earthy colours, controlled warm light from upper left; avoid = pixel, flat vector, photoreal, plastic 3D, big-eyed cartoon, cute mascot, ordinary deer, spots, text, capsules
- Verified (visual): spots gone; T2 silhouette, posture, arched back, swept crest, raised tail fan and tusks preserved; small natural eyes; leaf veins painted; warm upper-left light with cool shadow; no text. Key removal re-done with colour unmixing: clean edges on light, dark and mid-green grounds (no halo seen); chroma-key size exact (1024). Scale test: placed at the 360 px size-class height next to the 112 px Tamer placeholder over the (rejected, busy) forest ground texture: still reads clearly
- Problems found (not fixed): (1) **the two front legs touch and overlap for most of their length**; the brief and the director asked for clearly separated legs; the hind pair is separated. Rig options: paint a gap/fill part during slicing (manual work), or one more targeted generation; (2) the body still reads as a fairly ordinary deer; the fantasy identity comes from the leaf crest, tail fan and tusks only; (3) brush texture is visible but soft; surface is smoother than "visible brush strokes" suggests and could read as digital painting; (4) not numerically checked for palette; (5) 64 px silhouette check was made on the keyed alpha but not reviewed side by side with the T2 thumbnail
- Not done: director approval; slicing into 7 parts, rig, 6 clips, portrait, card; cost and hours totals; any in-engine render
### H-ART-0025 — 2026-12-21 — D-ART-007 (3/4 camera) recorded; ART-004 step 1: Sprigdeer silhouette thumbnails
- Task: ART-004 (beast_ph_01 PH_Sprigdeer), brief `documentation/design/beast_briefs/beast_ph_01.md`
- Changed: documentation/decisions.md (D-ART-007), documentation/art/concepts/art004_beast_ph_01_thumbnails.jpg (new), documentation/art/asset_tracker.md, documentation/handoff/art.md; merged `main` (conflict in decisions.md only, kept both sides)
- Why: director: "Yes, record 3/4 and start ART-004"; ART brief §6 step 2 = 3 silhouette thumbnails, 64 px test, director picks one
- Affects: none (3/4 matches asset_spec and standards; no spec text changed). Credits: 3 (jobs aaedc77f-9d16-4fb1-af47-b3c38ecc0d0e, fca1e2e7-695c-4596-afeb-fb8c2d1eb730, 15b4d19a-82b5-4f3a-9eff-8643cdb8edcf; each 768×768 transparent, 1 credit; total 14 of 250, 236 left)
- Prompts: STYLE/AVOID v2 + one shared subject paragraph (mouse-deer-inspired, warm brown body, leaf-fan crest and tail, side view facing right) + a pose line: T1 low alert crouch with tall upright crest; T2 tall elegant stance with swept plume crest and raised tail fan; T3 timid hunched with drooping crest and curled tail
- Verified (visual + 64 px test): three clearly different silhouettes; all face right, tiny tusks, leaf crest and tail, no text; chroma-key cutouts clean (my soft key, no fringe visible on light ground). 64 px black test: T2 most readable (tall, plume and tail), T1 reads as a low quadruped with a crest, T3 is the lumpiest. Rig suitability: T2 has legs not crossing and crest, tail and head clear of the torso; T1 and T3 have overlapping legs
- Risk notes: T2 is the most deer-like (brief says "not a realistic deer", "no big-eyed cartoon fawn"): it has fawn-like spots; remove the spots and keep the arched back and leaf plume. Body detail is more refined than the simpler look (fur shading still moderate)
- Recommendation (ART): T2, with spots removed. Director picks one
- Not done: the pick; the painted master and everything after (parts, rig, 6 clips, portrait, card); cost and hours totals; ART-005; ART-013

### H-ART-0024 — 2026-12-21 — Concept C-003: 3/4 top-down comparison
- Task: director question "what does 3/4 view look like?" (answered with an image)
- Changed: documentation/art/concepts/forest_with_players_c3_three_quarter.jpg (new), documentation/art/asset_tracker.md, documentation/handoff/art.md
- Why: lets the director compare C-002 (near-overhead) with a 3/4 view before choosing the camera angle (D-17 is PROPOSED)
- Affects: none. Credits: 1 (job 2f6de151-c12e-4366-b94c-5610ccb1e991; total 11 of 250, 239 left)
- Verified (visual): trunks, roots, rocks and characters show their fronts; ground stays flat; no horizon; players and path readable
- Concerns: the tool's leaf clusters and characters have strong stepped edges that read close to pixel art (not allowed, GDD §14.1); one character is a generic pointed-hat wizard (tool output, not a design); not built from reusable assets
- Not done: the director's camera decision; pixel-edge check; ART-004

### H-ART-0023 — 2026-12-21 — Concept C-002: true top-down correction of C-001
- Task: director correction ("Isn't it a top down RPG?")
- Changed: documentation/art/concepts/forest_with_players_c2_topdown.jpg (new), documentation/art/asset_tracker.md, documentation/handoff/art.md
- Why: **C-001 was wrong for this game.** It showed a perspective scene with horizon and sky; the GDD requires a painted top-down RPG (GDD §14.1/14.2; standards §2: no horizon). My prompt said "3/4 top-down" and the tool ignored it; I should have rejected it before sending. C-001 is superseded and must not be used as a view reference
- Affects: none. Credits: 1 (job 781f9f36-82a7-499f-a1bf-8756943dd251, 1344×768; total spent 10 of 250, 240 left)
- How: STYLE/AVOID v2 plus "no horizon, no sky, no vanishing point, camera looking almost straight down", API flags `camera_orientation=top`, `2d=true`
- Verified (visual): true overhead view: canopy crowns from above, a readable earth path, a giant-tree landmark at the top, five players clearly readable against the open path. Lesson: for top-down views state "no horizon, no sky" and set `camera_orientation=top`; add this to the prompt conventions
- Concerns: leaf clusters show blocky stepped edges that edge toward a pixel-art look (pixel art is not allowed, GDD §14.1); characters are generic fantasy travellers, not the Tamer design; the scene isn't built from reusable assets; the tool is overhead rather than the 3/4 look in asset_spec (trunks and rocks drawn from above, little front face), so the asset_spec 3/4 convention must still be decided with ENG/DIR (D-17 is PROPOSED)
- Not done: SR-R re-test; pixel-edge check; ART-004; ART-013

### H-ART-0022 — 2026-12-21 — Concept image: forest with players (C-001)
- Task: director request, concept only (not an asset, not ART-013)
- Changed: documentation/art/concepts/forest_with_players_c1.jpg (new), documentation/art/asset_tracker.md, documentation/handoff/art.md
- Why: director asked to see what the world looks like with players in it
- Affects: none. Credits: 1 (job 8093b208-3ed6-4743-936f-1cc7e8b4829b, 1344×768 requested and delivered; 9 of 250 spent in total, 241 left)
- Verified: visual review only. Used STYLE BLOCK v2 / AVOID BLOCK v2 (simpler look, D-ART-006): the result is clearly simpler than Run 1, with large shapes, a calm readable path, five small characters and a giant-tree landmark in the distance. This is the first evidence the S2 blocks work, from one image. No text or UI in the image
- Caveats: a concept illustration, **not** a gameplay screen: the camera is a high 3/4 scene view and the scene is not built from reusable assets, tiles or collision. Characters are generic fantasy travellers made by the tool; they are not the Tamer design. The overall look is close to a "storybook animation" feel, so the originality check (style_guide §7) must be repeated on every production asset. Raw PNG is not in the repo (storage decision R-ART-002); the committed JPEG is the quality-88 conversion
- Not done: the SR-R1…R4 re-test (still needs approval for its credits; C-001 partly answers it), ART-004, ART-013

### H-ART-0021 — 2026-12-21 — Direction "push simpler" applied (D-ART-006)
- Task: ART-001 style guide update
- Changed: documentation/art/style_guide.md (§1b), documentation/art/prompts/style_refs.md (S2/A2/G blocks, §6 re-test plan), documentation/decisions.md (D-ART-006), documentation/handoff/art.md
- Why: director answered the Run 1 question with "Push simpler"
- Affects: DES — none (Beast briefs unchanged; simpler art also suits their 7–10 part limit). ENG — none. DIR — approve 4 credits for the SR-R1…R4 re-test
- Verified: documents only, no generation, 0 credits. The new rules are untested: Run 1 used the old blocks
- Not done: the re-test; S2 effect on cost, quality, tiling and edge cleanup is unmeasured; SR-08…20 should use S2 once the re-test passes

### H-ART-0020 — 2026-12-21 — Style refs SR-01…SR-07 run
- Task: ART-001 style_refs (partial, 7 of 20 ops), director go-ahead
- Changed: documentation/art/prompts/style_refs_results.md (new), documentation/art/prompts/style_refs_contact_sheet.jpg (preview), documentation/art/asset_tracker.md, documentation/handoff/art.md
- Why: validate the style guide against the tool and prepare ART-013
- Affects: ENG — R-ART-002: raw outputs are not in the repo (kept only in the session scratchpad) until the storage decision; ground tiling cannot be requested through the API. DES/DIR — none besides the decisions below
- Verified: 7 jobs completed, each `credits_debited` = 1 (7 credits; 8 in total with T-001). Delivered sizes differ from requested for opaque images (1088×624, 816×816). Ground textures measured not seamless (edge diff 2–10× the inner diff) and too busy; SR-07 chroma-key cutout clean on light ground with a faint magenta fringe on dark ground after my own despill. Visual review of all 7 images
- Verdicts: SR-01/02/03/07 accepted (reference / with cleanup); SR-04/05/06 rejected as ground, retry needed
- Not done: SR-08…SR-20; retries of SR-04…06; despill tuning script; numeric palette check; director approval of palettes (S-1) and the rendering-style question (S-7); ART-004; ART-013 (waits for the ART-004 order decision and ENG E-1…E-4)

### H-ART-0019 — 2026-12-21 — ART-003 placeholder kit; director approved ART-012 documents and plan
- Task: ART-003 (director: "Approve ART-012 documents and plan; run ART-003 placeholder kit first")
- Changed: `client/assets/_placeholder/` (8 Beast rigs with 6 clips + RESET, atlases, portraits, cards; Tamer layers 4 dirs + rig; 6 ground tiles; `_build/` generator and check scripts; README), `client/assets/_licenses.md`, `documentation/handoff/art.md`. Godot `.import`/`.uid` files are included as Godot generates them
- Why: unblocks ENG and the later proofs; creates `client/assets/`. ART-012 documents are now approved by the director (status in each doc stays PROPOSED until a doc-level approval is logged; ENG items still proposals)
- Affects: ENG — rigs follow asset_spec §3.1/§3.2; `anim_event` is relayed by `placeholder_rig.gd` (replace if you prefer another mechanism); method tracks are deferred by default; `_placeholder/` is the validate_assets fallback; habitat IDs `hab_forest/river/cave` are placeholders (DES). DES — none
- Verified: Godot 4.8-stable headless: every rig loads; node contract present; 6–14 parts (7–10); atlas ≤ 2048; silhouette height equals the size class (±6 px); 6 clips with the right loop flag and length range; `attack` and `cast` played in real time fired 16 `anim_event` calls and returned to the idle pose; root never moves; Tamer has 4 dirs × idle/walk and 112 px height; 6 ground tiles 512×512. Command in `_placeholder/README.md`, exit 0
- Not verified or not done: nothing rendered visually in Godot (headless, no display); on-device performance; the shapes are crude and only approximate each brief's silhouette (the real silhouette work is ART-004); Pillow's default font licence `[VERIFY]`; no battle backgrounds, VFX or UI placeholders; `tools/validate_assets` doesn't exist yet; accessory layer empty. 0 credits spent. ART-013 prerequisites: kit done; still need style_refs SR-01…07 go-ahead and ART-004
### H-ART-0018 — 2026-12-21 — ART-012 review and ART-013 execution plan presented
- Task: ART-012 review
- Changed: documentation/art/art012_review.md (new), documentation/handoff/art.md (requests R-ART-005/006/007)
- Why: director required a review before ART-013
- Affects: DES — R-ART-005; ENG — R-ART-006; DIR — R-ART-007. Conflicts found: C-1 world cost model vs production_plan (94 ops baseline), C-2 proof vs ART-009 allocation, C-3 ART-004 priority
- Verified: cross-read of all four documents against production_plan §4 and asset_spec; no generation, 0 credits
- Not done: ART-013 (waits), director approval, any DES/ENG answer

### H-ART-0017 — 2026-12-21 — ART-012d Reference and research system v0.1
- Task: ART-012d
- Changed: documentation/art/prompts/reference_log.md (new), documentation/art/prompts/style_refs.md (pointer section), documentation/handoff/art.md
- Why: director-approved sequence; honest reference log (verified / licensed / interpretation / needs verification)
- Affects: DES — `_sources.md` is unverified (own statement), not usable as research; ENG — raw/reference storage R-ART-002. DIR — reference-access option (a/b/c) and G-1…G-6
- Verified: only vendor pages (read earlier), GDD and project docs count as READ; **no external research performed, no external image or licence obtained**; 0 credits; no asset generated
- Not done: any reference collection; the ART-012 review (presented next); ART-013 not started

### H-ART-0016 — 2026-12-21 — ART-012c Environment Asset Pipeline v0.1
- Task: ART-012c
- Changed: documentation/art/environment_asset_pipeline.md (new), documentation/handoff/art.md
- Why: director-approved sequence. Departure from my proposal: the asset_spec addendum is **inside the pipeline doc (§10)**, not an edit to `asset_spec.md`, because the director said not to change the agreed spec independently
- Affects: ENG — please review §10 addendum A-1…A-7 with E-1…E-6 (naming `<set>__<family>_<name>_<variant>`, base/top split, collision hints as metadata, overlays vs shaders, texture budget). DES — habitat IDs for naming (P-2), structure list (P-3). `asset_spec.md` unchanged
- Verified: sizes and naming checked against asset_spec §1, §2, §6, §7; cost model is unmeasured planning only, 0 credits spent; no asset generated
- Not done: ART-012d; ENG review; ART-013 not started (awaits the review)

### H-ART-0015 — 2026-12-21 — ART-012b Environment Art Standards v0.1
- Task: ART-012b
- Changed: documentation/art/environment_art_standards.md (new), documentation/handoff/art.md
- Why: director-approved sequence; standards must work for forest, river/lake and cave (§14 maps every rule to all three)
- Affects: ENG — **please review and answer E-1…E-6** (ground method, y-sort/occlusion/fade, collision authoring, camera/min device, lighting/particles, texture budget); all technical conventions are PROPOSALS, none are adopted. DES — D-2 (encounter-zone look), D-4 (roads/bridges/camps placement)
- Verified: checked against asset_spec §5–7, GDD §5.1, ART brief §5, world_art_bible. No image generated; 0 credits
- Not done: ART-012c/d; ENG review; director approval

### H-ART-0014 — 2026-12-21 — ART-012a World Art Bible v0.1 (includes VS-1 regional bible)
- Task: ART-012a
- Changed: documentation/art/world_art_bible.md (new), documentation/handoff/art.md
- Why: director approved the ART-012a–d sequence 2026-12-21. Conditions: keep ART-001…006 and their priorities; bible covers the whole world with volcanic/frozen/coastal as concept only (no asset commitment); standards must work for forest, river/lake and cave; strict separation of visual proposals from lore; honest reference log; technical standards stay proposals until ENG review; no asset generation in ART-012a–d. ART-013 conditionally approved, hard ceiling 45 credits including retries, inside the existing ART-009 allocation, not an increase to ₱8,300; do not begin ART-013 until the ART-012d review is presented
- Affects: DES — W-1…W-6 questions (region identity, zone look, POIs, placement, lore, day/night); ENG — W-7 effects techniques/budgets. Nothing in `asset_spec.md` changed
- Verified: cross-checked against GDD v2.1 §3.1, 5.2, 5.3, 5.4, 14.x, style_guide.md, data/_sources.md, vs1_art_counts.md. Every statement about architecture, storytelling and future environments is a P visual proposal, not lore. No image generated; 0 credits
- Not done: ART-012b/c/d; director approval of the bible; no references researched (access limits)

### H-ART-0013 — 2026-12-21 — World art expansion: inspection and proposal (ART-012)
- Task: ART-012 (proposal only)
- Changed: documentation/art/world_art_plan.md (new), documentation/handoff/art.md
- Why: director directive to expand ART into a complete world-art identity; the directive asks to inspect first and propose the sequence
- Affects: DES — questions D-1…D-6 (region identity, encounter-zone look, POIs, placement, settlements, lore); ENG — confirmations E-1…E-6 (ground method, occlusion/y-sort, collision authoring, camera/min device, lighting, texture budget). DIR — approve sequence, ART-013 cap (25 planned / 45 hard credits), reference-access option, architecture rule
- Verified: inspection of repo and GDD only; no asset, scene or credit work in this entry
- Not done: world_art_bible.md, environment_art_standards.md, environment_asset_pipeline.md, expanded style_refs, forest proof; client/assets/ still does not exist (ART-003); no references could be researched (environment reaches gamelabstudio.co only)

### H-ART-0012 — 2026-12-21 — ART-001 style guide v0.1 and style_refs prompt pack
- Task: ART-001
- Changed: documentation/art/style_guide.md (new), documentation/art/prompts/style_refs.md (new), documentation/art/asset_tracker.md, documentation/handoff/art.md, "From ART" notes in the design and engineering handoffs; merged `main` into this branch (conflict only in this file, kept both sides)
- Why: next task in the backlog; briefs and element table now available on `main`
- Affects: DES — element accents/palettes to review; ENG — none yet
- Verified: documents cross-checked against asset_spec §3/§5/§6, vs1_roster, all 8 briefs, elements.md (12 elements). All hex values and tests are PROPOSED and **untested against the tool**; only T-001 has been generated
- Not done: any style_refs generation (20 credits, needs go-ahead); director approval of palettes; icon color-distinguishability check; halo cleanup method; whether the tool follows written avoid sentences
### H-ART-0011 — 2026-12-21 — API auth verified; first test image (T-001)
- Task: setup + one style test
- Changed: documentation/handoff/art.md, documentation/art/asset_tracker.md, documentation/known_issues.md
- Why: director rotated the key; auth check passed; director approved up to 1 credit for one test
- Affects: DIR — API images cost 1 credit each (no quality parameter); plan's 0.5 estimate applies to Studio only (unverified)
- Verified: `POST /v1/generate/image`, 512x512, transparent_bg + chroma key; job completed in ~25 s, 1 credit debited, output RGBA PNG; the chroma-key download (magenta) and the auto background-removed download both came back. Visual check: original deer-fox forest creature, painterly, clean silhouette; the removed-background version has a faint light halo at the edges. Image kept in the session scratchpad only (not committed; art_source/LFS decision R-ART-002 pending)
- Not done: ART-001 style guide; palette/seed notes for repeatability (API returned no seed); halo cleanup; Option A approval; the main merge (main is ahead of this branch)
### H-ENG-0021 — 2026-12-21 — [posted by ENG at the director's request] ENG-005: ledger package and reconciliation (no action for ART)
- Task: dev edge runbook, then ENG-005
- Changed: `documentation/runbooks/dev_edge.md` (runbook, unverified); `server/packages/ledger/src/{ledger,reconcile,reconcile_cli,index}.ts`, `server/packages/ledger/test/ledger.test.ts`; TECHNICAL_ARCHITECTURE §8; decisions D-ENG-018; known_issues KI-ENG-009; implementation_status
- Why: money code must be atomic, idempotent, append-only and never negative before any purchase, harvest or withdrawal exists
- Affects: ART — none; no data or asset change
- Verified: `npm run check` with a real PostgreSQL 16.16: typecheck, validate:data (0 errors), 122 tests pass (17 new ledger tests, run through the `hiraya_app` role). Reconcile CLI: exit 0 on a clean DB, 2 on a missing database
- Not done: no feature yet calls the ledger (purchases ENG-007, harvest, withdrawals, referral); reconciliation is not scheduled and does not write `audit_log` (KI-ENG-009); the dev edge runbook has never been run (needs Docker, KI-ENG-006/008); issuance report (GDD §10.6) not built
- Next: ENG-006 accounts and sessions API plus Godot Login/Register/TamerCreation screens

### H-ENG-0023 — 2026-12-21 — [posted by ENG at the director's request] ENG-006a: accounts and sessions API (ART request R-ENG-005)
- Task: ENG-006a (006 split: a = server accounts/sessions/Tamer API, b = Godot Login/Register/TamerCreation screens)
- Changed: `server/packages/accounts/src/*` (passwords, tokens, validation, ratelimit, service), `server/apps/api/src/{app,main}.ts`, tests `server/packages/accounts/test/unit.test.ts` and `server/tests/api_auth.test.ts`; `compose.yaml` and `.env.example` (`ACCESS_TOKEN_SECRET`); TECHNICAL_ARCHITECTURE §13; D-ENG-019; KI-ENG-010/011; R-ENG-005
- Why: ENG-006; players need accounts, sessions and a Tamer before anything else can be tied to them
- Affects: ART — R-ENG-005: which Tamer creation option sprites will exist (ids per field). No other action
- Verified: `npm run check` with real PostgreSQL 16.16: typecheck, validate:data 0 errors, 145 tests pass (23 new: password, token, validation and rate-limit units; 11 API integration tests through the `hiraya_app` role covering register, login, refresh rotation and reuse revocation, immediate logout, suspended accounts, Tamer creation, simultaneous duplicate registration, login rate limit)
- Not done: Godot screens (006b); not run in Docker; no password reset, email verification or account deletion; rate limits are in-memory; real appearance options, blocked-name list and start region do not exist (R-ENG-005)

### H-ENG-0024 — 2026-12-21 — [posted by ENG at the director's request] ENG-006b: Godot Login / Register / Tamer creation screens (no code action for ART)
- Task: ENG-006b (completes ENG-006)
- Changed: `client/src/net/api_client.gd`, `client/src/autoload/session.gd` (autoload `Session`), `client/src/ui/{form_screen,account_hints,login_screen,register_screen,tamer_creation_screen,boot}.gd`, `client/scenes/boot.tscn` (new main scene), `client/project.godot`, tests `client/test/{api_client_test,account_screens_test}.gd`; implementation_status; KI-ENG-012
- Why: ENG-006; a player can now create an account, sign in and create a Tamer from the client
- Affects: ART — the account screens use the default Godot theme and `*_ph_NN` placeholder Tamer option ids; a UI theme and the real option sprites are yours (see R-ENG-005)
- Verified: GdUnit4 headless on Godot 4.8-stable: 19 tests pass (smoke 2, ApiClient 9 with a fake transport incl. refresh-and-retry and network failure, screens 8). End to end: a headless Godot script using the real `ApiClient` registered, read `/me`, created a Tamer, got `invalid_credentials` for a wrong password, and recovered from a stale access token by auto-refresh, against the real API on a real PostgreSQL 16.16. The main scene starts headless with no errors
- Not done: nobody has seen it on a screen (KI-ENG-012); default Godot theme and no art; placeholder option ids and a text-only `ready` state (the world scene comes later); no sign-out button outside Tamer creation; no password reset; Android untested
- Next: ENG-007 (payments sandbox) or ENG-008 (combat engine, needs DES vectors D1–D7, already in `combat_rules.md`)

### H-ENG-0025 — 2026-12-21 — [posted by ENG at the director's request] ENG-007: payments package, sandbox provider, purchases and webhook flow (ART)
- Task: ENG-007
- Changed: `server/db/migrations/0005_purchases.sql`; `server/packages/payments/src/*`, `server/packages/data/src/skus.ts`; `server/apps/api/src/{app,main}.ts` (routes, wiring); `compose.yaml`, `Dockerfile`, `.dockerignore` (`data/` now in the image), `.env.example` (`SANDBOX_WEBHOOK_SECRET`, `SANDBOX_PAYMENTS`); tests `server/tests/{payments,payments_api}.test.ts`, `migrations.test.ts` and `db_helper.ts` (no longer hard-code four migrations); TECHNICAL_ARCHITECTURE §9; D-ENG-020; KI-ENG-013; R-ENG-006
- Why: ENG-007; purchases are the first real-money path and must be correct before any live provider
- Affects: ART — none
- Verified: `npm run check` with real PostgreSQL 16.16, three runs in a row: typecheck, validate:data 0 errors, 168 tests pass (23 new payments tests, run through the `hiraya_app` role; a deliberate break of the amount check was caught by a test). The real API process was started and walked through: payments_disabled, then enabled, create (35,000 centavos from `data/skus`, client price ignored), sandbox pay, fulfilled. Fixed on the way: a 413 (body too large) was reported as invalid_json after a refactor; caught by the existing test
- Not done: only Beast Candy is sellable until Beast data exists (KI-ENG-013); sandbox only, no live provider (Q-P1); nothing schedules the reconcile job; no referral hook; no refund policy (Q-P2); no Godot purchase screen; the Docker image with `data/` was not built (no Docker)
- Next: ENG-008 (combat engine, DES vectors D1–D7 in `combat_rules.md`)

### H-ENG-0020 — 2026-12-21 — [posted by ENG at the director's request] Cloudflare dev edge Worker deployed (D-ENG-017) (no action for ART)
- Task: director request, option A
- Changed: `deploy/cloudflare/{dev-edge.js,deploy.sh}`; Cloudflare account: new Worker `hiraya-dev-edge` on workers.dev (enabled), nothing else touched
- Why: stable HTTPS dev URL for the Godot client in front of the Compose stack
- Affects: ART — none
- Verified: token valid; Worker `/health` returned 200 `origin_configured:false`; `/api/x` returned 503 `origin_not_configured`; unknown paths 404
- Not done: no tunnel and no origin yet (KI-ENG-008), so no traffic reaches the server; Compose still never started (KI-ENG-006)

### H-ENG-0019 — 2026-12-21 — [posted by ENG at the director's request] ENG-004b: Docker Compose stack added (no action for ART)
- Task: ENG-004b
- Changed: `compose.yaml`, `Dockerfile`, `deploy/Caddyfile`, `server/` stubs, `.env.example`
- Why: deployable server skeleton (postgres, migrate, api, realtime, Caddy proxy)
- Affects: ART — none; no data or asset change
- Verified: compose file parses; steps run by hand against PostgreSQL 16.16; 105 tests pass
- Not done: containers were never started (no Docker daemon in the ENG session)
### H-ENG-0018 — 2026-12-21 — [posted by ENG at the director's request] ENG-004a: database migrations on `main` (no action for ART)
- Task: ENG-004a
- Changed: `server/db/migrations/`, `server/db/migrate.ts`, DB tests, CI Postgres service
- Why: ledgers, accounts and Beast storage now exist in PostgreSQL 16
- Affects: ART — nothing to do. No asset-related change.
- Verified: 102 tests pass on a real PostgreSQL 16
- Not done: Docker Compose (ENG-004b); remaining tables arrive with their features

### H-ART-0010 — 2026-12-21 — Outside skill repos reviewed and parked
- Task: research (director asked "can we use this?")
- Changed: documentation/art/session_handoff.md (§6b), documentation/handoff/art.md
- Why: the director shared three GitHub repos; ART read them read-only (nothing installed or copied) and the director decided to use them later
- Affects: none. ENG/DES: no action
- Verified: licenses read from each repo (Apache-2.0, MIT, none found); no scripts were run
- Not done: reading any skill in full; copying anything; the cutout-rig vs video-spritesheet comparison (an idea for ART-004)

### H-ART-0009 — 2026-12-21 — Auth check run (401), catch-up file rewritten
- Task: setup
- Changed: documentation/art/session_handoff.md, documentation/handoff/art.md
- Why: the director asked for a catch-up file for a new session; DES delivered the Beast briefs and art counts, ENG finished ENG-001/002/003
- Ack: R-ART-001 (briefs on `main`, `documentation/design/beast_briefs/`), R-ART-004 (`documentation/design/world/vs1_art_counts.md`) — not yet reviewed in detail; R-DES-004 open for ART
- Verified: `get_environment` shows secret host `api.gamelabstudio.co`, header `X-API-Key`; the free job-lookup call returned 401 "Invalid API key" after a 75 s wait (host reachable, no credits used)
- Not done: working API auth; any generation; ART-001; ART-003 (now unblocked); tracker update to DES counts; R-DES-004 answer

### H-ENG-0016 — 2026-12-21 — [posted by ENG at the director's request] New CI job `handoff` can fail your pushes
- Task: ENG-003
- Changed: `.github/workflows/ci.yml` (job `handoff`), `tools/check_handoff/`
- Why: handoff README §1 rule 1 is now enforced
- Affects: **ART** — if a push or PR changes `client/assets/` or `documentation/art/` without changing your handoff file (`documentation/handoff/art.md`) in the same range, the `handoff` job fails and says which files. Fix: add a log entry and update Current state in your handoff file, then push. Shared files (`decisions.md`, `known_issues.md`), `CLAUDE.md`, `documentation/departments/` and the handoff files themselves never trigger it. Run it locally: `node tools/check_handoff/cli.ts --base origin/main` (Node 26, no install needed). The ownership table is in `tools/check_handoff/check.ts`: tell ENG if it is wrong for you
- Verified: 40 tests; no failures when run over the existing history on `main`
- Not done: not yet run on GitHub Actions at the time of writing; no per-commit mode

### H-ENG-0014 — 2026-12-21 — [posted by ENG at the director's request] Beast schema is on `main`
- Task: ENG-002c
- Changed: `data/_schema/beast.schema.json` and the other data schemas
- Why: DES data contract
- Affects: ART — Beast data must carry `art.rig`, `art.portrait`, `art.card` equal to `<beast_id>__rig`, `__portrait`, `__card`, plus an optional `size_class` S/M/L. Keep file names per your asset spec in `client/assets/beasts/<beast_id>/`. Nothing checks the files yet (ENG-012)
- Verified: 36 tests pass
- Not done: `tools/validate_assets`; ENG answers to the [ENG] items in asset_spec v0.1
### H-ART-0008 — 2026-12-21 — API key setup status for the next session
- Task: setup (no generation run)
- Changed: documentation/handoff/art.md, documentation/art/session_handoff.md, documentation/known_issues.md
- Why: director stored a key as a network secret, but it was saved for host `api.gamelabstudio.com` with header `Authorization`; the API docs say host `api.gamelabstudio.co`, header `X-API-Key`. Director says it is fixed and is starting a new session
- Affects: ENG, DES — none
- Verified: nothing about the new setting (it was changed after this session started); the old setting was read with get_environment
- Not done: the first auth check and any generation. Next session: (1) `curl` GET `https://api.gamelabstudio.co/v1/jobs/00000000-0000-0000-0000-000000000000` with a placeholder `X-API-Key` header (free; a 404/422 means auth worked, 401 means the secret is wrong, a proxy 403 means the host isn't allowed); (2) one low-quality painted-style test image (0.5 credit), logged in the tracker; (3) then ART-001. Never print or store the key

### H-ENG-0012 — 2026-12-21 — [posted by ENG at the director's request] Data validator on `main` (no action for ART)
- Task: ENG-002a/b
- Changed: `data/_schema/`, `tools/validate_data/`, CI step; `tsconfig.json`, `package.json`
- Why: DES data contract
- Affects: ART — none today. Beast `art` fields (rig/portrait/card IDs) arrive in the beast schema in ENG-002c; `tools/validate_assets` (ENG-012) will later check that those IDs resolve to files in `client/assets/`
- Verified: 21 tests pass
- Not done: ENG answers to the [ENG] items in asset_spec v0.1 (still open); ENG-012

### H-ART-0007 — 2026-12-21 — GameLabStudio docs, pricing and Terms read; plan updated
- Task: ART-006 (part 1) update
- Changed: documentation/art/production_plan.md, asset_tracker.md, asset_spec.md, session_handoff.md, documentation/decisions.md (D-ART-005), documentation/known_issues.md (KI-ART-002/003 updates, KI-ART-008, KI-ART-009), documentation/handoff/art.md, plus "From ART" notes in the engineering and design handoffs
- Why: director supplied the GameLabStudio docs link; the environment `hiraya-wildlands-art` (director-approved) allows `gamelabstudio.co`, so the vendor pages could be read
- Findings: Pro $20/mo = 250 credits, never expire; artwork 0.5–1 credit; resolution up to 1920×1080 at the same cost; transparent output, references and tileable textures exist; full commercial rights, no resale of raw outputs as packs, no non-infringement warranty. Estimated full VS-1 scope ≈ 460–610 credits ≈ $37–49 (planning case), so the gap is smaller than first estimated. Unknown: generative-fill cost; painted-style quality (tool leans pixel art)
- Affects: ENG — none yet; if ART later commits raw generations, `art_source/` needs a Git LFS decision (R-ART-002). DES — R-DES-003: ~33 ops/Beast ≈ 17–33 credits ≈ $1.3–2.6 per Beast at Pro rates before editing and manual work; ₱ figure after the ART-004 measurement. DIR — R-ART-003 left items, KI-ART-008
- Verified: figures quoted from the vendor pages read on 2026-12-21; capacity arithmetic re-checked in production_plan §4. No generation was run (no key available to ART)
- Not done: any generation; painted-style test; API key setup; ART-001 style guide; per-Beast ₱ quote; Option A approval

### H-ENG-0010 — 2026-12-21 — [posted by ENG at the director's request] ENG-001 is on `main`
- Task: ENG-001a/b/c, merged to `main` (`5f6cfad`); CI green on GitHub (Godot client and server jobs)
- Changed: `client/` (Godot 4.8-stable project), `tools/godot_pins.env`, `tools/setup_godot.sh`, `.github/workflows/ci.yml`, Node/TypeScript workspace, docs/decisions.md (D-ENG-001…010)
- Why: director rule — ENG updates the ART and DES handoff files after every finished task (D-ENG-010); this overrides the README "write only your own file" rule, and ENG only appends log entries here
- Affects: **ART** — (1) `client/` now exists, so ART-003 (placeholder kit, `client/assets/`) is unblocked; create `client/assets/` yourself, ENG does not touch it. (2) Open the project only with Godot **4.8-stable** (`tools/setup_godot.sh` on Linux). (3) Answer for R-ART-002 so far: 1920×1080, stretch `canvas_items`, aspect `expand` (D-19, PROPOSED); max texture 2048×2048; Compatibility renderer; Android sensor-landscape (D-ENG-005, PROPOSED). Your wider [ENG] list in asset_spec v0.1 (import/compression, Git LFS, `anim_event`, shadow, recolor shader, TileMap vs fill) is NOT answered yet; ENG will answer it in `engineering.md` Notes for ART
- Verified: GitHub CI green on `c13056c` (client and server jobs); local client 2/2 and server 6/6 tests
- Not done: ENG-002 onward not started; `tools/validate_assets` (ENG-012) not built, so nothing checks your asset names or sizes yet
### H-ART-0006 — 2026-12-21 — Director rule: update ENG and DES handoffs after every finished task
- Task: process
- Changed: documentation/handoff/engineering.md and design.md (a short "From ART" note under Notes), documentation/handoff/art.md
- Why: director instruction 2026-12-21, overriding handoff README §1.2 (one writer per file) for ART's "From ART" notes. To limit merge conflicts, ART only adds that one block per file and never edits other lines
- Affects: ENG, DES — read the "From ART" block in your file; ENG and DES may overwrite or remove it when they have acted on it
- Not done: README §1.2 still says one writer per file; director to update the README (KI-ART-007)

### H-ART-0005 — 2026-12-21 — Merged to main; ENG answer to R-ART-002 logged
- Task: housekeeping (director: "always merge to main")
- Changed: documentation/handoff/art.md. Merge of `claude/relaxed-galileo-0f2r49` into `main` (conflicts in decisions.md, known_issues.md, GDD, design.md, art.md resolved: shared files keep both departments' rows; the GDD and design.md are DES's versions; art.md is ART's)
- Why: director standing rule; `main` was created by DES at `a7188e3` (D-DES-006)
- Affects: ENG — ART files are now on `main` (`documentation/art/`). KI-ART-001's "no `main`" caveat no longer applies; the branch name deviation remains
- Ack: H-ENG-0008 (R-ART-002 answered in part: resolution, stretch, 2048 max texture, Godot 4.8-stable); H-DES-0006 (R-ART-001 goes to DES-005; R-ART-004 open)
- Verified: `git ls-remote origin refs/heads/main` = merge head after push; no conflict markers left in the shared files
- Not done: ART-001 style guide; Option A approval; R-ART-003; remaining [ENG] items; ART-003 (needs ENG-001 on `main`)

### H-ART-0004 — 2026-12-21 — Session handoff note
- Task: session handoff
- Changed: documentation/art/session_handoff.md, documentation/handoff/art.md
- Why: the session is ending; the next ART session needs the director direction, the pending answers and the environment facts in one place
- Affects: none
- Verified: paths and IDs cross-checked against the repo files
- Not done: same as H-ART-0003; Option A approval and R-ART-003 still awaited

### H-ART-0003 — 2026-12-21 — GameLabStudio Pro production plan, asset spec v0.1, tracker
- Task: ART-006 (part 1), ART-002; baseline import
- Changed: documentation/art/production_plan.md, documentation/art/asset_tracker.md, documentation/art/asset_spec.md,
  documentation/handoff/art.md, documentation/decisions.md (D-ART-001…004), documentation/known_issues.md
  (KI-ART-001…006, KI-07 update). Separate earlier commit: unmodified import of the director's 15 baseline documentation files
- Why: client direction 2026-12-21 — GameLabStudio Pro is the art tool with a $20 subscription budget; verify limits;
  document gaps; branch deviation; fix the R-ART-001 template reference
- Affects: ENG — review asset_spec [ENG] items (R-ART-002); `validate_assets` (ENG-012) should check the rig
  contract in asset_spec §3.1–3.2. DES — R-ART-004 counts; briefs need a size class. DIR — R-ART-003 checklist;
  `[CLIENT]` items KI-ART-002, KI-ART-003, KI-ART-005; brief wording KI-ART-006
- Ack: R-ENG-001 (answered by asset_spec v0.1, pending ENG confirmation); R-DES-003 (estimate of 33 ops per Beast;
  ₱ quote waits for R-ART-003 and ART-004)
- Verified: estimate arithmetic cross-checked between plan §4 and tracker totals. The vendor site couldn't be reached;
  Pro figures come from third-party listings only (sources in production_plan §2.1)
- Not done: Pro Plan verification; ₱ cost per Beast; style guide (ART-001); placeholders (ART-003, waits on ENG-001);
  any generated or rigged asset; `client/assets/_licenses.md` (created with the first asset)

### H-ART-0002 — 2026-12-21 — Paths and clip list updated
- Task: setup
- Changed: documentation/departments/ART.md, documentation/handoff/art.md
- Why: monorepo puts assets in `client/assets/`; GDD v2.1 adds the `capture` clip and economy UI screens
- Affects: ENG — validate_assets must expect 6 clips
- Verified: n/a
- Not done: everything in the ART backlog

### H-ART-0001 — 2026-12-21 — Handoff file created
- Task: setup
- Changed: documentation/handoff/art.md
- Why: department bootstrap
- Affects: none
- Verified: n/a
- Not done: everything; see ART.md backlog
