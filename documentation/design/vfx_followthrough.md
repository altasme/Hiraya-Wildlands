# VFX review follow-through: status tracker (DES)

Companion to `vfx_review.md` (findings C1–C14, requirements V1–V11). Written 2026-12-21 per the director's follow-through directive. **Confirmed rule** = CLIENT-APPROVED or documented DES rule. **Proposed visual** = PROPOSED presentation. No combat rule is changed here (D-DES-028).

> **ROUND 2 (2026-12-21, D-DES-032): ENG delivered the corrected build and review pack. §9 below is the current result and supersedes the status columns of §2 and §8.1. Final assessment: CONDITIONALLY APPROVED for VS-1 on desktop/Windows; Android usability BLOCKED; device performance NOT VERIFIED; library expansion NOT authorized.**

## 0. Result of this check
Evidence examined: `main` at this date. The only VFX code/recording is still the ENG-018 prototype (`documentation/review/vfx_prototype/`, client commit `2954053`). `battle_screen.gd:394` still reads "Throw Capsule"; `battle_event_player.gd:117` still reads "Capsule thrown". **No corrected implementation has been delivered, so no correction can be marked verified.** The prototype remains **NOT APPROVED for expansion** (re-review gate closed).

## 1. Rules the visuals must match (confirmed)
| Rule | Source | Status |
|---|---|---|
| Three stage slots per side | GDD §8.3 | confirmed |
| Up to three active combatants; party capacity six (3 active + up to 3 reserve) | GDD §8.3 | confirmed |
| NPC Tamer cap three (`player_party_cap` 3) | D-DES-016 | confirmed (director) |
| Nine Beasts per side | no source in repo | **not a rule**; not to be implemented (KI-DES-029) |
| Capsules activated, not thrown; UI verb "Use Capsule" | GDD §5.5 CA; Q-VFX-5 verb is a director taste item, "Use Capsule" is the current interim | confirmed (CA); verb text TBD-director |
| Defend: −50 % until that Beast's next turn | CR-12 | confirmed |
| Guard: −30 % (×70/100) for 2 turns | `status_guard` | confirmed |
| Empower: ×120/100 for 2 turns (a two-turn status) | `data/statuses/` | confirmed |
| A Beast faints; a Tamer is defeated | CR-19 | confirmed |
| Capture is one roll; success ends battle; other wild Beasts flee | CR-16 | confirmed |

## 2. Correction tracker
| ID | Requirement | Status | Next |
|---|---|---|---|
| C1 | Defend ≠ Guard cue | OUTSTANDING | ENG/ART |
| C2 | Status icons with remaining turns | OUTSTANDING | ENG/ART |
| C3 | Empower shown as 2-turn status | OUTSTANDING | ENG/ART |
| C4 | Reduced damage identifiable (see §3 Q2) | OUTSTANDING, needs data | ENG |
| C5 | Strength tag text from data, not hard-coded | OUTSTANDING | ENG |
| C6 | "Faint" for Beasts, "defeat" for Tamers | OUTSTANDING | ENG |
| C7 | Player Beast stays visible, dimmed, in party panel | OUTSTANDING | ENG/ART |
| C8 | Poison, Burn, Slow, Stun, `turn_skipped` cues | OUTSTANDING | ENG/ART |
| C9 | "Use Capsule" wording; no "thrown" | OUTSTANDING (strings still present) | ENG |
| C10 | Capture fail implies a single roll | OUTSTANDING | ENG/ART |
| C11 | Other wild Beasts leave on success | OUTSTANDING | ENG |
| C12 | `roll`, `chance`, `variance` never shown | OUTSTANDING (not verified; prototype shows none in stills, but the recording must be re-checked after changes) | ENG |
| C13 | README/recording length and stray `guard` label | OUTSTANDING | ENG |
| C14 | Contrast (Terra ring, resisted tag) | PARTLY: ART delivered `vfx_ringground.png` and outline guidance (H-ART-0054); not yet wired in the client (R-ART-012) | ENG |
Verified: **none**. Approved as acceptable already (no change needed): A1–A12 in `vfx_review.md` §2.

## 3. The five questions
| # | Question | Answer | Status |
|---|---|---|---|
| 1 | Tamer position in battle | **Off-screen**; capsule origin = player side of the screen; no Tamer figure, hand or arm | ANSWERED by the director (D-DES-026) |
| 2 | Can the damage event show Guard/Defend reduction? | Not as sent: it carries `amount, hp, elementMod, variance`. **Event change requested (PROPOSED):** add `mitigation` (list of `{source: "defend"\|"guard", pct}`) or booleans `guarded`, `defending`. Fallback until then: derive from the target's displayed statuses. The server/core must remain the only source of the numbers | OPEN, ENG to confirm feasibility (Q-VFX-3, R-DES-010) |
| 3 | Are status icons and remaining turns legible at 0.52 back-row scale on Android landscape? | Cannot be answered from stills. **Test required on a real Android landscape device or an emulator at device DPI**. Proposed pass criteria (REVISED in §9.3, the first "icon 7 mm" figure was a DES error): status icon at least 24 dp (about 3.8 mm), text and turn digit at least 12 sp (about 1.9 mm em), inspect tap target at least 48 dp (about 7.6 mm); measured on a physical Android landscape phone| TBD, ENG/ART test, DES judges |
| 4 | Exact capture chance or a band? | **Client/director has not answered.** UI continues to use a band; the exact figure is not shown | TBD (taste, P) |
| 5 | Approved capture-device appearance | **None approved.** No container design, shape, material or throw/arc motion is approved. Only the name and "activated" are approved (CA) | TBD (Q-V1, client) |
No client answer was invented.

## 4. Event and data changes requested from ENG
1. `damage` event: mitigation info (Q2 above), PROPOSED. Not a rule change.
2. `capture_attempt` keeps `chance`/`roll` for logs only; the client must not render them.
3. Status events must carry remaining turns (confirm the existing state snapshot has them).
4. Strength tag text derived from `elementMod` via a data table or formula.
5. A `battle_end` / capture-success path must list the wild Beasts that leave (C11).
6. Replace "Throw Capsule" and "Capsule thrown" strings (data-driven text).

## 5. Client / director decisions still needed
Q-V1 (capsule appearance); exact capture chance vs band; the "Use Capsule" and "faint" UI terms (taste); whether the nine-Beast exploration is wanted (only then, with a rebalance). None blocks ENG's corrections.

## 6. Gate and approvals
- **Rejected for expansion:** the current prototype, until C1–C13 are verified. **Approved to keep:** damage/strength/heal/faint timing (A1–A12), the two designed recipes (Flora swirl, Terra ring with ART's new texture), ART's outline and softer-Guard notes (D-DES-027).
- **Re-review input DES needs:** a new recording plus screenshots including Guard + Defend stacking, a Poison tick, a Stun skip, a player-side faint, an Empower with turns, and a capture with two wild Beasts, with the event log alongside. DES will then mark each C-item VERIFIED / FAILED here.
- Do not expand the VFX library beforehand.

## 8. Re-review, round 1 (2026-12-21): what could and could not be checked
**Build/recording: not delivered** (ENG has not changed `client/`; the two capsule strings remain). The six required scenarios, event log, and the Android legibility test therefore cannot be judged. ART delivered a **mockup and spec** (H-ART-0056: `documentation/art/ui/ui_vfx_corrections_v2.png`, `combat_vfx_spec.md` §7). DES reviewed it as a **design target only**; a mockup is not an implementation and verifies nothing.

### 8.1 Pass/fail per correction
Build = result against the implementation; Mockup = does ART's proposed treatment match the rules (design acceptance).
| ID | Build | Mockup (design) | Note |
|---|---|---|---|
| C1 Defend ≠ Guard | NOT MET | ACCEPT | Defend = ground stance, no count; Guard = hex shield + turn number. Both visible when stacked. Condition: Defend's ground ring must not be reused for capture build-up (§8.2) |
| C2 Status strip with turns | NOT MET | ACCEPT, legibility untested | Turn badge must be the server number |
| C3 Empower 2 turns | NOT MET | ACCEPT | "2 left", then "1 left"; no consumed flash |
| C4 Reduced-damage note | NOT MET (blocked on event data) | ACCEPT | Needs mitigation field, R-DES-010 |
| C5 Tag text from data | NOT MET | n/a | Code only |
| C6 Faint vs defeat | NOT MET | ACCEPT | |
| C7 Player Beast stays, dimmed | NOT MET | ACCEPT | "Fainted" badge in party panel |
| C8 Poison/Burn/Slow/Stun/skip | NOT MET | ACCEPT with condition | Slow turn-bar position must equal the engine's actual turn order (×70 speed), not a decorative guess; stun banner must fire on the `turn_skipped` event |
| C9 Use Capsule wording | **FAIL (verified in code)** | ACCEPT | `battle_screen.gd:394`, `battle_event_player.gd:117` |
| C10 One-roll capture fail | NOT MET | ACCEPT | No multi-shake; same build-up both outcomes |
| C11 Others leave | NOT MET | ACCEPT | Not the faint cue, no EXP text |
| C12 No internals | NOT VERIFIED | ACCEPT | Re-check every frame of the new recording |
| C13 README/recording | NOT MET | n/a | |
| C14 Contrast | PARTLY (assets, not wired) | ACCEPT | Outline + dark text |
Verified PASS on the build: **0 of 14**. Mockup accepted as the design target: C1–C4, C6–C12, C14.

### 8.2 Mockup conditions (PROPOSED, no rule change)
1. Capture build-up uses "one ring on the target" (spec §7 C9). It must sit around the body, never at ground level, so it cannot be read as Defend's ground stance; colour must differ from Defend's gold-light.
2. Panel F shows a ring and motes around the captured Beast: acceptable as neutral light only; it must not look like a container (V1–V11, Q-V1).
3. The chance band hint stays; exact chance is not shown (director TBD). The mockup's "Captured! needs taming" is consistent with CA taming by PHP.
4. Q3 legibility: unresolved until tested on Android landscape (criteria in §3, Q3). Mockup itself says it was not tested.
5. Colour-blind simulation not done (ART). Shape-plus-number coding is the right approach.

### 8.3 Coordination with ENG
Requested (R-DES-010, PROPOSED event changes, no rule change): `damage` carries mitigation sources (`defend`, `guard`, percent); status events and the state snapshot carry remaining turns; `turn_skipped` names its cause; capture success lists the fleeing wild Beasts; strings data-driven. ENG's reply on feasibility is still pending.

### 8.4 Recommendation
**Prototype NOT ready for expansion.** ENG must deliver (a) corrected build, (b) recording of the six scenarios, (c) event log with the same run, (d) Android landscape legibility capture. DES then marks each C-item PASS/FAIL in §8.1. Exact capture chance and capsule appearance stay unresolved.

## 9. Re-review, round 2: ENG corrected build (2026-12-21)
**Evidence reviewed:** `documentation/review/vfx_corrections/` (README, `event_log.md` 480 lines, 11 screenshots, recording 89.6 s, which I sampled every 1.25 s across all six battles) and the client source (`client/src/battle/`, grep for wording and for `roll`/`chance`/`variance`). **Not done by DES:** the Godot tests were not re-run (no Godot in this container), no physical device was used, no desktop screenshot is treated as Android evidence.
Status words: VERIFIED · PARTIALLY VERIFIED · NOT VERIFIED · BLOCKED.

### 9.1 C1–C14
| ID | Status | Evidence | Remaining discrepancy | Blocks approval? |
|---|---|---|---|---|
| C1 Defend ≠ Guard | **VERIFIED** | Shots 01/02, recording: Defend = ring at the feet + word + hollow-square marker, no number; Guard = shield + badge with turns; both show when stacked | Defend and capture-fail both use a pale low ring (see §9.5 note); text differs | no |
| C2 Status strip with turns | **PARTIALLY VERIFIED** | Icon shape + name + server turns present (shots 01, 04, 11; log snapshots match the strip) | Phone legibility fails (§9.3); numbers update at batch end (§9.4) | **Android only** |
| C3 Empower 2 turns | **VERIFIED** | Log: `status_applied remaining 2` → snapshot 2 → 1 → `status_expired`; badge 2 → 1 → gone; no consumed flash | none | no |
| C4 Guard/Defend named | **VERIFIED** | "Guarded + Defending" on stacked hit (shot 01) from server flags; flags checked against the engine (§9.2) | flag semantics note (§9.2) | no |
| C5 Strength text from data | **VERIFIED** | `fx_catalog.gd:91-94` builds `+%d%%`/`−%d%%` from `elementMod`; log shows +25 / −20 | none | no |
| C6 Faint vs defeat | **VERIFIED** | Log text "faints"; "Defeat…" only on the Tamer's loss (shot 06); no "defeat" for a Beast | none | no |
| C7 Player Beast stays, dimmed | **VERIFIED** | Shots 05/06: "Fainted" label, party panel lists it dimmed; recording shows it greying | party panel is a plain text strip: functional, not final UI | no |
| C8 Poison/Burn/Slow/Stun/skip | **PARTIALLY VERIFIED** | Poison tick "Poison −6" (shot 04), Stun cue and "Stunned: turn skipped" on `turn_skipped`, turn-order bar | **Slow** has two VS-1 cards (`card_murk_charge`, `card_murk_spray`) but no recording; **Burn** has no VS-1 card (data check) so its cue is badge/text only | Slow recording needed before VS-1 playtest; not a design blocker |
| C9 "Use Capsule" | **VERIFIED** | Client source: no "throw/thrown" string (only in tests that assert absence); UI "Use Capsule (N)", "Capsule used: …", "Capsule activated" | none | no |
| C10 One roll, no wobble | **VERIFIED** | Log: one `capture_attempt`; fail = ring + "It broke free!", sprite x constant (test) and shot 10; same build-up both outcomes | none | no |
| C11 Others leave | **VERIFIED** | Log `wild_leaves:wild_f`; recording: second Beast retreats and fades, not the faint cue, no EXP text | none | no |
| C12 No internals | **VERIFIED (static)** | No client code reads `roll`/`chance`/`variance`; no player-facing text contains them in all six battles | values are still transmitted (§9.4) | no (see §9.4) |
| C13 README/recording | **VERIFIED** | 89.6 s recording matches "about 90 s"; stale guard label gone (statuses cleared on faint and capture) | fixtures show Guard on both wild Beasts, a fixture artefact | no |
| C14 Contrast | **PARTIALLY VERIFIED** | Ground ring wired; outline 8 px; burst capped | Terra ring only on the dark field; "Poison −6" muted green on brown fur is low contrast; colour-blind check not done | no (later) |
Count: **VERIFIED 11 (C1, C3–C7, C9–C13) · PARTIALLY VERIFIED 3 (C2, C8, C14) · NOT VERIFIED 0 · BLOCKED: Android legibility (part of C2).**

### 9.2 `guarded` and `defending` on the `damage` event (Q-VFX-3)
Read against `server/packages/core/src/combat/engine.ts:261-269`, `formulas.ts`, CR-10/CR-12 and `data/statuses/`:
- `defending` = `t.defending` at the moment of the hit. Defend lasts until the start of the Beast's next turn (CR-12; cleared at `engine.ts:340`). **Correct.**
- `guarded` = `taken.length > 0`, i.e. the target had at least one `damage_taken` status. Today only `status_guard` has `damage_taken` (×70/100, two turns). **Correct for VS-1.**
- The amount, formula, order of floors and every other event are unchanged; the flags are information only. The log shows correct stacking (`guarded:true, defending:true`, amount 1 after both floors, minimum 1). DoT events carry no flags and are not reduced by Guard in this model, consistent with CR-11.
- **Decision: ACCEPTED (additive protocol change), with conditions:** (1) define `guarded` in the protocol notes as "a reducing `damage_taken` status (percent below 100) applied to this hit"; a future vulnerability status (percent above 100) must not set it, so the formula should be `taken.some(p => p < 100)` or the field should become a mitigation list when more sources exist; (2) flags are display-only: the client never recomputes or adjusts amounts; (3) the client fallback (no flags → displayed state) may stay for old logs but the server field is authoritative; (4) naming accepted as `guarded`, `defending`. R-DES-010 item 1 is done; Q-VFX-3 closed.

### 9.3 Mobile status-badge legibility
- ENG's arithmetic is right (22 px icon and 18 px text on a 1920×1080 canvas on a six-inch 16:9 phone ≈ 14.4 px/mm → about 1.5 mm and 1.3 mm). **Not a measurement; no physical device was used. Android usability is NOT verified.**
- **DES correction of its own proposed criteria.** The earlier "icon ≥ 7 mm" was inconsistent with "text ≥ 12 sp" (7 mm is a tap-target size, about 100 px, not an icon size). REVISED PROPOSED criteria: status icon ≥ 24 dp (about 3.8 mm), text and turn digit ≥ 12 sp (about 1.9 mm em, about 27 px at the same density), inspect tap target ≥ 48 dp (about 7.6 mm). To be confirmed on a device.
- Against the revised criteria the build is still about 2.5× too small (icon) and 1.5× too small (text): **it cannot be accepted for Android as built.**
- **Is the fallback mandatory?** The fallback (strip only on the acting and targeted Beasts, details in an inspection panel) reduces clutter but does not fix size, so it does not pass anything by itself. DES position: **size increase is mandatory; the fallback is mandatory for the back row (0.52) and for any state with more than two badges**, unless a physical-device test shows the full strip fits at the revised sizes. Tapping a Beast opens the inspection panel listing every status with turns.
- **Is more device testing required? Yes.** Required before any Android approval: a capture of the build on a physical Android landscape phone (and one tablet if supported), with the badge sizes measured on screen, the back-row scenario of shot 11, and a reader test at arm's length. Desktop screenshots, container renders and theoretical sizes do not count.
- Windows desktop: the strip at this size is acceptable for a closed VS-1 test on a monitor.

### 9.4 Remaining limitations: blockers vs later
| Limitation | Implication | Class |
|---|---|---|
| Durations update only at the end-of-batch snapshot and on `status_applied`/`status_expired` (KI-ENG-032) | The number is correct at the player's decision point; during the enemy-turn animation a badge can lag by one tick (for example "Stun 1" while the skip is shown). It never shows a value the server did not send. Wording and rules stay accurate | **Later** (scheduled): add a tick event or `remaining` on the relevant events. Condition: never invent a countdown on the client |
| `roll`, `chance`, `variance` still sent to the client (KI-DES-030, R-DES-010) | Not displayed (C12 verified statically), but a modified client or a log could show them. `chance` would expose the exact capture figure that the director has not approved showing; `roll` exposes the RNG result | **Not a blocker for the closed VS-1 playtest. Must be fixed before any public or payment-enabled build:** strip or replace with a band server-side. DES accepts a static test scan as the interim guard |
| Windows and Android performance not measured on a device (KI-ENG-029); draw calls 41 → 61 | Container figures (software GL: 20.3 ms average, 61 draw calls) are not device results; the status strips added 20 draw calls | **Blocker for any claim about device performance and for the Android playtest.** Not a blocker for design approval of the behaviours. ENG runs R-ENG-009 on a real device |
| Slow has no recording although two VS-1 cards apply it | The cue is untested in motion | Needed before the VS-1 playtest; not a design blocker |
| Colour-blind check, Terra ring on a light field, Poison text contrast | Presentation polish | Later |

### 9.5 Notes
- The capture-fail ring and the Defend ring are both pale and low; they are told apart by position (wild target vs own Beast) and by their words. Acceptable; ART should still avoid identical colour treatment (condition 8.2.1 of round 1 is only partly met).
- The log and screens show raw IDs ("beast_ph_02 (yours)"): interim and acceptable pre-localisation; player-facing names come with the data.
- ART's `ui_vfx_corrections_v2.png` is realised functionally, not visually (placeholder boxes for four of six Beasts, text strip party panel). Acceptable for this review.

### 9.6 Final assessment
**CONDITIONALLY APPROVED for VS-1 (desktop/Windows closed test).** The corrected presentation represents the existing rules and the server events accurately; every rule-bearing correction is verified. Conditions: (1) `guarded` semantics fixed as in §9.2; (2) a Slow recording; (3) the Android items below are met before any Android test.
**BLOCKED for Android usability:** badge size and the back-row fallback (§9.3), and a physical-device capture.
**NOT VERIFIED:** Windows and Android performance (§9.4).
**Before public or payment builds:** strip `roll`/`chance`/`variance`.
**VFX library expansion: NOT authorized.** DES recommends no expansion until the Android legibility capture and the device performance checklist pass; the director decides. No combat rule or value was changed, and the capture chance and device appearance remain unresolved (Q-V1, exact chance).

## 10. Open-check tracker and approval boundaries (updated 2026-12-21 against ENG's Android pack, `documentation/review/vfx_android/`, D-DES-033)
**Boundaries in force (director):** Desktop/Windows conditionally approved for VS-1. Android BLOCKED until physical-device legibility and performance evidence are reviewed. VFX expansion ON HOLD. Q-V1, exact capture chance and other capture decisions unchanged. No combat-rule or VFX scope change authorized.
**Evidence basis:** ENG's pack is **container and EMULATION only** (real Godot scene at 2400×1080 with density forced to 2.625). It proves layout and sizes the code produces, **not** a device result. Nothing below is marked as device-verified.
| # | Check | Status now | Evidence and finding | Still needed |
|---|---|---|---|---|
| T1 | Slow recording | **VERIFIED** (real-engine recording) | Battle "Slow": `status_applied` slow remaining 2 → badge "Slow 1" and turn order `[volt, wild_h]` in round 2 → `status_expired`, order back to `[wild_h, volt]` in round 3 (`event_log.md`, `slow_displayed_turn1.png`) | Rule observation KI-DES-033 (below) |
| T2 | Poison text contrast | **VERIFIED for desktop** (visual on the enhanced Mudhorn; ENG test asserts ≥ 4.5:1 on five fur colours, not re-run by DES) | `poison_damage_text_plate.png`: light text on a dark plate, readable | Outdoor brightness on a device |
| T3 | Colour-blind readability | **PARTIALLY VERIFIED** (simulation only; no person tested) | `colourblind_simulation.png` (protan, deutan, tritan): every status has its own shape and word; weakest pair Guard (shield) vs Stun (star) share a pale-yellow hue under protan/deutan and are separated by shape and text | A tester with a colour-vision deficiency |
| T4 | Android legibility (device: **Xiaomi Redmi 14C, 6.88 in, 1640 × 720**, D-DES-034; measurement record in `battlefield_scale.md` R3) | **BLOCKED for approval; layout EMULATED** | Code now sets icon 28 dp (floor 24), text 14/12 sp, tap 48 dp: on paper the revised criteria (§9.3) are met; acting/targeted strip, back-row chip "N statuses · tap", inspection panel (shots `EMULATED_phone_01..03`). **Defects seen:** the inspection panel overlaps the action bar (Close sits on "Soft Bloom") and a foe label; the strip touches the neighbouring Beast; art shrinks to about 0.6 cm at Back (`battlefield_scale.md`) | Physical-device capture, measured sizes, reader test at arm's length, fixes for the defects |
| T5 | Windows and Android performance (device: **Xiaomi Redmi 14C**, D-DES-034) | **NOT VERIFIED** | Still the container 20 ms / 61 draw calls (not re-measured as a device figure) | R-ENG-009 run on a phone (director names it) |
| T6 | `guarded` semantics | **VERIFIED** (code) | `engine.ts:269` `guarded: taken.some(pct => pct < 100)`; ENG added a vulnerability test (not re-run by DES) | none |
| T7 | Strip `roll`/`chance`/`variance` | **OPEN** (tracked as ENG-019, `it.todo`, not built) | Not a closed-VS-1-test blocker | before public or payment builds |
| T8 | Status tick event | **LATER** (KI-ENG-032) | Badges still update at the batch snapshot | none for VS-1 |
**Summary:** T1, T2 (desktop) and T6 closed; T3 partial; T4 blocked (emulation only, with layout defects); T5 not verified; T7 open (scheduled); T8 later. Evidence still awaited: **a physical Android capture and performance run** (R-ENG-009), the layout fixes, and a colour-vision tester.
**Rule observation (KI-DES-033, no rule change):** Slow lasts "2 turns" counted on the holder's turns and applies "from the next round" (CR-03.3, CR-11). In the recording the slowed Beast acted after the applier in round 1, so its first turn (round 1) used one of the two turns before the effect began: Slow changed the order for **one** round only. Badge numbers are correct and the engine matches the rules as written; a player may expect two slowed rounds. Question for the director, default unchanged.

## 7. Change log
| Date | Change |
|---|---|
| 2026-12-21 | Created (D-DES-028) |
| 2026-12-21 | §8 re-review round 1: no build; mockup pre-check; R-DES-010 (D-DES-029) |
| 2026-12-21 | §9 round 2: corrected build reviewed; conditionally approved; Android blocked; criteria revised (D-DES-032) |
| 2026-12-21 | §10 open-check tracker T1–T8 and approval boundaries |
| 2026-12-21 | §10 rewritten against ENG Android pack (emulation); T1/T2/T6 closed (D-DES-033) |
| 2026-12-21 | T4/T5 name the Redmi 14C as the physical reference device (D-DES-034) |
