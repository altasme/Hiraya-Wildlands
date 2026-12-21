# VFX re-review follow-up: Android battle UI, Slow, Poison contrast, colour-blind check (ENG, 2026-12-21)

**Read this first: there is NO Android device or emulator in the ENG container.** Nothing here is a device legibility or performance result.
Items marked EMULATED are the real Godot scene run at a phone-sized canvas (2400x1080) with the phone density forced
(`HIRAYA_UI_DENSITY=2.625`, about 420 dpi): they prove the layout and sizes the code produces, not how a screen looks in the hand.
The physical run is prepared in `documentation/runbooks/android_device_capture.md` and needs R-ENG-009 (which phone).

## What changed
| Request | Done |
|---|---|
| 1. `guarded` only for a damage-reducing status | `guarded = any reduction < 100%`, `defending` separate. A Guard-type status with percent > 100 no longer reads as guarded. No damage rule changed. Server test added (vulnerability case). |
| 2. Android sizes | `UiScale`: status icon 28 dp (floor 24 dp), text 14 sp / small 12 sp (floor 12 sp), tap 48 dp; density from the screen DPI on Android, 1.0 on desktop. Buttons >= 48 dp. Safe-area margins applied to the HUD. |
| 2. Mandatory back-row fallback | Strip shown for the acting Beast, the targeted (default target) Beast, any Beast just acted on and an inspected Beast. Front/Mid with <= 2 markers always show theirs. Others show a chip "N statuses · tap". |
| 2. Inspection panel | Tap any Beast (>= 48 dp target): every status with turns left ("Guard: 2 turns left", "Defend: until its next turn"), HP/AP; second tap or Close dismisses. All combat info is still reachable. |
| 4. Slow | New recorded battle "Slow" (real engine): Slow applied, shown with turns, turn order changes, expires. `slow_applied.png`, `slow_displayed_*.png`, `event_log.md` section "Slow", `vfx_android_round.mp4`. |
| 4. Poison text contrast | Status float texts (tick, affliction, skipped) use a lightened status colour on a dark rounded plate. Test asserts contrast >= 4.5:1 over brown, mud, pale, cream and green fur. `poison_damage_text_plate.png`. |
| 4. Colour-blind | `colourblind_simulation.png` (original, protanopia, deuteranopia, tritanopia; Machado 2009, severity 1.0; script `colourblind_sim.py`). |
| 5. Strip `roll`/`chance`/`variance` | Tracked as **ENG-019** (before any public or payment build; not a VS-1 closed-test blocker). `it.todo` in `combat_engine.test.ts`. Not built. |

## Colour-blind finding (simulation only; no person tested)
Every marker has its own **shape and its own word** (Empower up-arrow, Slow down-arrow, Stun four-point star, Poison pentagon, Guard shield, Defend square), so no status depends on colour alone.
Under protan/deutan the Poison green, Stun yellow and Guard cream shift toward the same yellow, but shape + label stay distinct (a test asserts all shapes and labels are unique). Under tritan the Slow blue turns teal and Empower orange turns pink: still distinct by shape. Weakest point: Guard (shield) vs Stun (star) share a pale-yellow hue in protan/deutan; separated by shape only. A tester with a colour-vision deficiency should confirm.

## Emulated phone screenshots (EMULATION, 2400x1080, density 2.625)
`EMULATED_phone_01_rows_chips.png` (Front/Mid/Back, back row shows a chip), `EMULATED_phone_02_acting_strip.png` (acting back-row Beast shows its full strip, target marked), `EMULATED_phone_03_inspection_panel.png`.
Known layout limits seen here (KI-ENG-036): the art shrinks (about 0.4-0.6 of desktop) so labels fit; with 3 wrapped badges in the back column the strip can touch the neighbouring Beast's info line; the inspection panel can cover a foe label. Needs a real-device look and a DES/ART call on whether to simplify the 3-per-side screen for phones.

## Measurements
CONTAINER only (software GL, not a device): the demo still runs at about 20 ms average frame time and 61 draw calls (previous pack). Not re-measured as a device figure. Android performance: NOT RUN.

## Not done
Physical Android capture, Android performance run, reader test at arm's length, person colour-blind test, live turn countdown (KI-ENG-032), ENG-019 server change, `validate:assets` in CI (open question, CI file untouched). VFX expansion stays on hold; capture chance and capsule appearance unchanged.
