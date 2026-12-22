# Scalewall pilot: import and in-game review plan (H-ART-0102) — request R-ART-030 to ENG

Director decision 2026-12-22: Scalewall candidate accepted as the **pilot asset for the validation stage** (conditional; not final approval; does not authorise the other seven). ART has not imported anything and cannot: no Godot here, and the battle scene, loader and device are ENG's / the director's. Nothing in `client/` changed; approved `beast_ph_06__battler.png` untouched.

## Status ladder (Scalewall battler)
| Level | State |
|---|---|
| Concept-selected | yes (D-ART-054) |
| Production candidate | yes, accepted as pilot asset (D-ART-057) |
| Imported (Godot) | **no** |
| Integrated (battle scene) | **no** |
| Visually reviewed in game (Front/Mid/Back) | **no** |
| Device-verified (Windows, Android, Redmi 14C) | **no** |
Portrait and card: **not started** (only after the battler passes integration review). Credits: 0 spent, 153 of 185 left, none requested.

## Request R-ART-030 to ENG (PROPOSED way to import without overwriting)
Source: `documentation/art/production_pilot/scalewall/beast_ph_06__battler_v2.png` (602x436 RGBA, silhouette 420 = class M, 8 px padding, facing right).
1. Add it under a **non-approved path** (suggest `client/assets/_candidates/beast_ph_06/beast_ph_06__battler_v2.png`, or a path ENG prefers) and let Godot write the `.import`. Do not replace `beasts/beast_ph_06/beast_ph_06__battler.png`. ENG owns the loader switch (e.g. a debug/candidate flag for species 06 in `BATTLER_SPECIES`) and any validator exemption for `_candidates`.
2. Import settings: `compress/mode=0`, `process/premult_alpha=false`, `mipmaps/generate=true` (asset_spec §1), default filter as the other battlers use.
3. Anchors (ART PROPOSED, `battler_anchor_spec.md` convention): ground (0.56, 0.979), body (0.52, 0.55), eye/cast (0.89, 0.49) as fractions of the 602x436 file. Scale: class M, same scale rule as Mudhorn (02, also M); report if ENG's rule scales by file height (436 incl. padding) so the silhouette is 420 as intended.
4. Put Scalewall at Front, Mid and Back in the actual battle scene (ally and foe sides if both exist), with the approved Mudhorn alongside for scale.
5. Run on Windows and an Android landscape device (Redmi 14C preferred; director's device or ENG's). If no physical device is available, say so; ART will not claim device verification.

## ART review checklist (fill with ENG screenshots; capture at the real render size)
- [ ] Transparency: no halo, fringe or box edge on any battle background; no flicker when the sprite scales or moves.
- [ ] Edge quality and texture filtering at Front/Mid/Back; mipmap shimmer or softening when scaled down.
- [ ] Anchors: feet on the ground line at all three rows; shadow/contact position; tail and stack tops not clipped by the screen or HP bar (known R-ENG-015: Mid covers Back's HP bar; layout is DES/ENG).
- [ ] Scale against Mudhorn: M-class parity looks right; Scalewall not visually larger/smaller than intended.
- [ ] Readability: eye/visor, tail loop, three stacks, orange glow at each row at real size; against actual battle backgrounds, not ART's proposed ones.
- [ ] Hit-flash and status tint (ENG shader) on a mostly dark metal sprite: does flash/tint still read?
- [ ] Performance: draw time/memory of a 602x436 texture with mipmaps; frame rate on the Redmi 14C.
- [ ] Defects log: each with screenshot, row, device, severity, proposed fix and owner (ART/ENG/DES).

## Not decided here
Portrait and card (after the pass); the other seven (the director's gate: if Scalewall passes, he may approve the pipeline, still with individual asset review); body-height sizing ruling (DES); B-3 stays a separate OPEN / NOT VERIFIED acceptance item and is not closed by this.

## Device test owner (director correction, 2026-12-22): ENG
Replaces the earlier note that the director would test. ENG owns the Godot build, battle scene and device integration, so **ENG runs the Redmi 14C validation under R-ART-030**, on the **actual physical device; emulator results are not device verification** and will be recorded as emulator-only.
ENG evidence required:
1. Device model and Android version.
2. Build / commit tested.
3. Front, Mid and Back screenshots at actual render size.
4. Performance observations, including any frame-rate issue.
5. Any import, scaling, filtering, transparency or clipping defect.
If ENG has no physical Redmi 14C, ENG reports that limitation and **device verification stays PENDING** (ART will not mark it, and will not accept an emulator or another phone as the Redmi 14C).
ART then reviews the submitted evidence against the checklist above and documents the visual findings in `handoff/art.md` and a findings note. Windows evidence also comes from ENG. The other seven Beasts do not start until the director has reviewed the Scalewall pilot results.
