# VFX review follow-through: status tracker (DES)

Companion to `vfx_review.md` (findings C1–C14, requirements V1–V11). Written 2026-12-21 per the director's follow-through directive. **Confirmed rule** = CLIENT-APPROVED or documented DES rule. **Proposed visual** = PROPOSED presentation. No combat rule is changed here (D-DES-028).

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
| 3 | Are status icons and remaining turns legible at 0.52 back-row scale on Android landscape? | Cannot be answered from stills. **Test required on a real Android landscape device or an emulator at device DPI**. Proposed pass criteria: icon at least 7 mm on screen, turn digit at least 12 sp, readable at arm length. Fallback if it fails: status strip for acting/targeted Beast only plus the detail panel (Q-VFX-2) | TBD, ENG/ART test, DES judges |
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

## 7. Change log
| Date | Change |
|---|---|
| 2026-12-21 | Created (D-DES-028) |
| 2026-12-21 | §8 re-review round 1: no build; mockup pre-check; R-DES-010 (D-DES-029) |
