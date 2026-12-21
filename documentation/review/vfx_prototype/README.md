# Static battler + combat VFX prototype: first visual validation (ENG-018, director review 2026-12-21)

Scope exactly as directed: **Sprigdeer (`beast_ph_01`) and Mudhorn (`beast_ph_02`)** only, one representative elemental effect family, no rigs, no combat-rule or server changes. Nothing is expanded to the other six Beasts or the other eleven elements until you approve this.

## How to see it
- Recording: `vfx_sequence.mp4` (1280×720, 30 fps, about 33 s: attack battle, capture fail then success, a foe faints; corrected 2026-12-21 (DES C13)). Rendered with Godot's movie writer on a software GL driver, so it shows timing and look, not device speed.
- Stills: `screenshots/` (physical impact, Flora impact with a 125 hit, Terra ring, guard, heal, capture fail, capture success, defeat).
- Playable in Godot: open `client/` and run `res://scenes/vfx_demo.tscn` (Space replays, Esc quits). It plays three battles **recorded from the real combat engine** (`client/test/fixtures/vfx_sequence.json`, made by `node tools/vfx_fixture.ts`) through the real `BattleScreen`. The same screen still works live against the server (unchanged protocol).
- Screenshots or a recording of your own: `HIRAYA_VFX_CAPTURE=<dir> godot --path client res://scenes/vfx_demo.tscn` (screenshots, needs a display such as `xvfb-run`), or add `--write-movie out.avi --fixed-fps 30` with `HIRAYA_VFX_BENCH=1`.

## What is built
Selection is by **card data** (`client/src/data/card_fx.json`, generated from `data/cards/` by `tools/export_client_data/cards_fx.ts`, kept in sync by a test) and **server events** (`card_used`, `damage` with `amount` and `elementMod`, `heal`, `status_applied`, `defend`, `faint`, `capture_attempt`). The client does not compute or infer any outcome: the number shown is the event's `amount`, the strength wording comes from the event's `elementMod`, and the display model still moves only by events and the final snapshot.

| # | Required | Implemented | Where |
|---|---|---|---|
| 1 | Approved static battler PNGs instead of boxes | Yes: Sprigdeer, Mudhorn (ART `__battler.png`). Other species still show the old coloured box | `battle_screen.gd` |
| 2 | Server-authoritative architecture kept | Yes: no protocol, rule or server change; presentation runs before the display model applies each event, and the snapshot still wins at the end | `battle_screen.gd`, `battle_fx.gd` |
| 3 | Physical attack | Yes: 32 px nudge toward the target, motion streak, cream burst, 3–5 debris specks, dust for heavy power bands | `battle_fx.gd` |
| 4 | Impact feedback | Yes: white hit flash (shader), 8 px recoil, screen shake (small 5 px / large 9 px for a 125 hit or defeat, switch `shake_enabled`) | `battle_fx.gd`, `hit_flash.gdshader` |
| 5 | Damage feedback | Yes: rising number, larger and gold for strong, smaller and grey for resisted, with the "▲ Strong hit +25%" / "▼ Resisted −20%" tag from `elements.md` (mark and text, not colour alone) | `battle_fx.gd` |
| 6 | One representative elemental effect | Yes, two designed recipes sharing one engine: **Flora swirl projectile** (Leaf Dart: windup glow, leaves orbiting to the target, tinted impact) and **Terra ground ring + dust + burst** (Ground Stomp, area, staggered per target) | `battle_fx.gd` |
| 7 | Defeat and capture from real events | Yes: defeat (grey, sink 26 px, fade, dust, large shake) on `faint`; capture success (motes converge on an empty point, Beast shrinks to 0.4 and fades) and capture fail (3× shake, break ring) on `capture_attempt`. **No capture device is drawn** | `battle_fx.gd` |
| 8 | Effects driven by card data and events, nothing recalculated | Yes: `FxCatalog` is pure; tests check every damage number equals the server's | `fx_catalog.gd` |
Also built because the sequence needs them: Guard sheen (Mud Guard, Defend), Empower motes, Heal sparkles with `+N`.

## Not implemented (honest list)
- The other 10 element recipes: Pyro, Aqua, Volt, Aero, Cryo, Umbra, Lux, Arcane, Venom, Mecha. A card of such an element shows a **generic tinted windup glow and burst** (marked `:generic` in the trace), not a designed recipe.
- Status auras (Burn, Poison, Stun, Slow), the forked Volt bolt, the Stinkbloom core pulse and petal shader (needs the Stinkbloom master and mask images).
- Slash arcs (`vfx_slash`) and the other physical variants; the idle breathing/bob (spec §2 "idle presentation"); ground shadow.
- Beast art for the other six Beasts is not wired (ART has delivered all eight `__battler.png`, but the director limited this milestone to two).
- A dedicated accessibility setting for shake and flash (the switch exists in code, no settings screen); colour-blind check of accents.
- Sound. Real HP bars and names (still placeholders from ENG-011).
- Floating text uses the default font.

## Tests
- Godot (GdUnit4): **72 cases, 0 failures** after this work (was 55): `fx_catalog_test.gd` (9, selection from data), `battle_fx_test.gd` (8: the two battlers on screen, box fallback, effects chosen from card data and events, damage numbers equal the server's, screen ends on the server snapshot with all effect nodes freed and the shake reset, capture fail then success and the caught Beast leaves the field, defeat, shake switch).
- Vitest: `tools/export_client_data/test/cards_fx.test.ts` fails if `card_fx.json` is stale.

## Performance observations
- **Desktop (this container, software GL only, 4 vCPU, 1920×1080, Compatibility renderer under Xvfb + Mesa llvmpipe):** whole 3-battle sequence averages **17.2 ms/frame (about 58 fps) on the CPU rasterizer**, worst frame about 80 ms (a screenshot-free run), **max 41 draw calls per frame**, **peak 11 live effect nodes**, 138 effect nodes spawned in total (none left alive afterwards). This is a floor, not a real GPU measurement.
- **A real Windows machine and an Android device have NOT been measured.** There is no device here. What is known: one 2-texture sprite per effect (ART textures ≤ 256 px), additive blending via `CanvasItemMaterial`, one tiny canvas shader (hit flash, one texture read), no particles systems, no full-screen post-processing, no lights. Against ART's proposed budget (≤ 40 particles per effect, ≤ 120 per screen) the sequence peaked at 11. **Needs a device run** (see ENG-018 on-device checklist): frame time and draw calls from the same `HIRAYA_VFX_BENCH=1` demo.

## Remaining integration requirements from ART
1. The other six `__battler.png` are on ART's branch (`claude/relaxed-bell-6i33i5`); this milestone copied only Sprigdeer and Mudhorn and the VFX textures from it. ART's branch is not merged to `main`, so ART should merge or confirm these files are final.
2. **Capture device visual: TBD** (DES/director). Nothing is drawn; the convergence point is empty.
3. Stinkbloom core and petal masks (after its master is approved).
4. Painted effect textures are optional later; the current procedural `vfx_*.png` are flat. The Terra ring in particular is faint on a dark background; ART may want a stronger ring texture.
5. Battler anchor: bottom centre works for both walkers. Glimmerbat (flying) needs its body-centre anchor rule confirmed.
6. Confirm the row scale (front 0.8, mid 0.64, back 0.52 of the 1080p art height) so Beasts read at the intended size on a phone.
7. Element accents for the 10 undesigned elements are used only as tints; colour-blind check pending.
