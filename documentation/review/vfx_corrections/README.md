# VFX corrections build: review pack for DES re-review (ENG)

Built from the real Godot battle screen (`client/scenes/vfx_demo.tscn`) playing battles recorded from the real combat engine (`tools/vfx_fixture.ts` -> `client/test/fixtures/vfx_sequence.json`). Nothing here is a mockup. ART's `ui_vfx_corrections_v2.png` is a specification; this pack is the implementation of it.

**Scope held (director, 2026-12-21):** no new element recipes, no status auras beyond the cues DES requires, no idle animation, no sound, no capture device (Q-V1 open), still two Beasts with battler art (Sprigdeer, Mudhorn; others are coloured boxes). Three stage slots per side; the nine-per-side idea is not implemented.

## Files
| File | What it shows |
|---|---|
| `vfx_corrections.mp4` | 1920x1080, 30 fps, about 90 s, all six fixture battles in order (software GL, so it shows timing and look, not device speed). The last four battles are the ones DES asked for |
| `event_log.md` | For every player command: the server events as sent, the effects the screen presented, the text the player saw, the authoritative snapshot afterwards (statuses with the server's remaining turns) |
| `01_guard_and_defend_stacking.png` | Mudhorn hit while Guard 2 and Defend are both on: "Resisted -20%" and the note "Guarded + Defending"; the strip shows Defend (hollow square), Poison 2, Guard 2 |
| `02_defend_cue.png` | Defend cue: low ring and the word "Defend" (Guard uses the shield) |
| `03_poison_tick.png` | Poison tick: "Poison -6" in the status colour, no strength tag |
| `04_stun_turn_skipped.png` | "Stunned: turn skipped" on the Beast's turn |
| `05_player_beast_faints.png`, `06_...` | Player-side faint: it sinks and greys; the party panel keeps it, dimmed, labelled "Fainted". Screenshot 06 is the end of that battle where the Tamer loses: only that outcome says "Defeat..." |
| `07_empower_2_turns_badge.png`, `08_...` | Empower after Rile Up: badge "Empower 2", next step "Empower 1", gone only when the server sends `status_expired` |
| `09_capture_two_wild_beasts.png` | Capture with two wild Beasts: "Capsule activated", "Captured!", the other wild Beast leaves (not a faint) |
| `10_capture_fail_no_wobble.png` | Failure: ring and "It broke free!"; the Beast does not move (test checks sprite x never changes) |
| `11_back_row_status_strip.png` | Both Beasts in the Back row (scale 0.52) with Defend and all six statuses |

## Demonstrations requested
| # | Item | Where |
|---|---|---|
| 1 | Guard + Defend stacking | battle "Statuses", steps 2 and 3 (`guarded:true, defending:true` hits) |
| 2 | Poison tick | battle "Statuses", `dot` events |
| 3 | Stun and skipped turn | battle "Statuses", `status_applied` stun, then `turn_skipped` |
| 4 | Player-side faint | battle "Statuses" (Sprigdeer step 1, Mudhorn step 5) |
| 5 | Empower with turns | battle "Empower": Empower 2, Empower 1, expired |
| 6 | Capture with two wild Beasts | battle "Capture, two wild Beasts" |

## What changed (C1-C14)
| ID | Change | Test |
|---|---|---|
| C1 | Defend = low ring + "Defend" + hollow-square marker; Guard = shield + "Guard" + shield badge | `test_defend_and_guard_have_distinct_cues_and_distinct_markers` |
| C2 | Status strip per Beast: icon shape + name + the server's remaining turns; Defend marker without a number | `test_status_badges_show_the_servers_turns...`, `test_turns_seen_after_each_step_equal_the_servers` |
| C3 | Empower is a normal two-turn badge, not a one-shot flash | `test_empower_demo_keeps_its_badge...` |
| C4 | Note "Guarded", "Defending" or "Guarded + Defending" under the number, from the server's new `guarded`/`defending` flags (falls back to the displayed state if absent) | `test_guard_and_defend_stacking_is_named...`, `test_without_the_server_flags...` |
| C5 | Strength text built from `elementMod - 100` | `test_strength_text_is_built_from_the_servers_element_mod` |
| C6 | "faint" for Beasts everywhere (effect, trace, tests); "Defeat..." only for the Tamer's outcome | `test_a_beast_faints_it_is_never_defeated` |
| C7 | Player Beast sinks and greys; party panel lists every Beast, fainted ones dimmed with "Fainted" | `test_a_fainted_player_beast_stays...` |
| C8 | Poison/Burn tick text "Poison -N"; Slow/Stun application cues; `turn_skipped` text; turn-order bar from `round_start.order` | `test_poison_tick_stun_skip...`, `test_the_turn_order_bar...` |
| C9 | "Use Capsule (N)", "Capsule used: captured!" / "it broke free!", "Capsule activated"; no throw/toss/ball wording anywhere | `test_no_throw_wording_anywhere` |
| C10 | One constant build-up for both outcomes, then the reveal; no wobble; failure = ring + text | `test_capture_fail_and_success_share_one_build_up...` |
| C11 | Other wild Beasts retreat and fade on success; none faints or is hidden before it | `test_a_successful_capture_makes_the_other_wild_beast_leave...` |
| C12 | `roll`, `chance`, `variance` appear in no text (tests scan every text of every battle) | `test_roll_chance_and_variance_are_never_shown` |
| C13 | README length corrected (33 s -> now 90 s pack); statuses cleared on faint and on capture | event log |
| C14 | ART's `vfx_ringground.png` wired for Terra (normal blend, flattened); damage text outline 8 px; resisted grey lightened; burst capped at 70% of target height | `test_the_attack_battle_picks_effects...` (ring:ground) |
Also: capsule counter drops on both outcomes, "Captured: needs taming" in the result, default target marker, row name always shown, back row no longer clipped off screen (columns moved in), replaceable environment hook and independent layout table.

## Protocol
- **Changed (additive, needs DES confirmation, Q-VFX-3):** the server's `damage` event now also carries `guarded` and `defending` booleans (which reduction was in effect). The amount, the formula and every other event are unchanged. A server test covers it. The client works without them (falls back to the target's displayed state).
- **Not changed:** `status_applied` already carries `remaining`; snapshots carry every status's `remaining`. The server sends no event when remaining turns count down at the end of a turn, so between a status's application and the end-of-batch snapshot the badge shows the last number the server sent. If DES wants the number to tick down live, a server event is needed (requested, not made).
- **Not changed:** other wild Beasts leaving needs no new event: they are the other occupied rows of the captured Beast's side in the display model at the `capture_attempt{success}` event.
- **Not changed:** `roll`, `chance`, `variance` are still in the event stream (server logs); the client never renders them. Stripping them before they reach the client is a server change (KI-DES-030), requested but not made.

## Performance (CONTAINER measurement, software GL llvmpipe, 1920x1080; NOT a device result)
Before (D-ENG-034 baseline, 3 battles): 17.57 ms average, 41 draw calls, peak 11 effect nodes. Now (6 battles, so not strictly comparable): 20.28 ms average, p95 23.61, p99 27.24, worst 113.93 (first-frame shader/texture load), 61 draw calls, peak 13 effect nodes. **The draw calls went up by 20** because every Beast now has a status strip, plus the party panel and turn-order bar. That is a real regression in draw calls and a likely one in frame time on llvmpipe; whether it matters on a phone is unknown until the checklist is run on a device.

## Not tested / open
- **Android landscape legibility: NOT tested.** No device or emulator is available in this environment. On paper the strip is 22 px icon and 18 px text on the 1920x1080 canvas; on a 6-inch 16:9 phone (about 14 px per mm) that is about 1.5 mm and 1.3 mm. DES's proposed pass criteria (icon at least 7 mm, text at least 12 sp) are NOT met by this build. The strip does not scale with the row (it is the same size at 0.52 as at 0.8, screenshot 11), so the open question is size, not the row scale. Q-VFX-2's fallback (strip only for the acting and targeted Beast plus a detail panel) is not built.
- Windows and Android device performance: NOT run (checklist unchanged, R-ENG-009). The movie's frame times are fixed-step and meaningless; the container benchmark is unchanged apart from the extra UI nodes.
- Terra ring contrast on a light background and colour-blind check: looked at on the dark battlefield only.
- Not built (held): Burn has no VS-1 card, so it is only shown by the badge and the tick text, never in a recording. Slow has no live recording either (turn-order bar reads the server's order).
