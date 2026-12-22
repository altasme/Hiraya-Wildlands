# Test fixtures

## `vfx_sequence.json` — FROZEN (director decision, D-ENG-048)

**Do not regenerate, overwrite, relocate or edit.** SHA-256: `b38874f582f86e449aef99f0901ca596fa327644949c68ac1d293ea88180979d`
(a test, `tools/fixtures/test/frozen_vfx_fixture.test.ts`, fails if the file changes; `tools/vfx_fixture.ts` refuses to write it).

What it is: seven battles recorded from the real combat engine and `data/` for the VFX presentation reviews, replayed by the historical
presentation tests (`battle_fx_test.gd`, `battle_fx_regression_test.gd`, `battle_corrections_test.gd`) and the review demo.

What it is NOT: **the exact recording the director/DES approved.** Its relationship to the review evidence:
- The committed content was last written by commit `3e67a69` (D-ENG-039, formation lock), after the VFX reviews. Earlier versions: `2954053` (3 battles,
  prototype), `4c7305f` (6 battles, corrections C1–C14, D-ENG-035), `677cd60` (7 battles, D-ENG-036).
- The review videos and `event_log.md` files under `documentation/review/vfx_prototype/`, `vfx_corrections/` and `vfx_android/` were produced from the
  earlier versions, not from this exact file. The committed file differs from the `677cd60` version by 50 values (the formation-lock engine change).
  Which review artefact came from which version has not been established file by file; treat them as related, not identical.
- The file carries no engine, data or seed record. Provenance beyond the commit above is UNKNOWN.
- It is also out of step with the current engine and `data/` (DES data commits `86733d3`, `01bbb3a` would change roughly 150 values on a regeneration).
  That is intended: it is historical presentation evidence, not current gameplay evidence.

Current gameplay regression evidence belongs in a separate living fixture (planned, H-ENG-0057; not built until DES defines the scenario coverage).
Existing historical tests stay pointed at this file; their positional assertions are not edited until their purpose has been reviewed.

## `battle_sequence.json`
Recorded by `tools/battle_fixture.ts`, replayed by the battle-scene tests. Currently matches the engine; no staleness check yet (planned with the living fixture).
