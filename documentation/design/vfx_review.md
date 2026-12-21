# DES review: VFX validation prototype (ENG-018, `documentation/review/vfx_prototype/`)

Owner: DES. Date: 2026-12-21. Status of this document: **PROPOSED** (functional presentation rules) except lines marked CA. Decision record: D-DES-025. Issues: KI-DES-027…030. New client question: **Q-V1** (capture device).
**Reviewed:** README, nine screenshots, the recording (33 s; the README says about 55 s), and the code that produced them (`client/src/battle/{battle_fx,fx_catalog,battle_screen,battle_event_player}.gd`, `server/packages/core/src/combat/engine.ts`, `data/statuses/`, `data/cards/`, `elements.md`, `combat_rules.md` CR-09/12/15/16/18).
**Not reviewed / not possible here:** motion feel on a real device, sound, frame rate on Windows/Android (ENG says none measured), the other six Beasts, the other eleven elements.
**Authority:** DES is authoritative for rules and functional behaviour. **No rule was changed to fit the prototype.** Where the prototype disagrees with a rule, the prototype is corrected (or the question goes to the director).

## 1. Verdict
> Follow-through status (verified/outstanding per correction, questions, event changes): `vfx_followthrough.md`. **Round 2 result (2026-12-21, D-DES-032): corrected build conditionally approved for VS-1 desktop; Android usability blocked; expansion not authorized** (`vfx_followthrough.md` §9).

| Area | Verdict |
|---|---|
| Attack, damage, strong and resisted feedback | **Approved** with 3 small corrections |
| Guard, heal, empower | Heal **approved**; Guard/Defend/Empower **corrections required** (misleading) |
| Poison, burn, slow, stun | **Not built**: required before the library expands (list in §3) |
| Failed and successful capture | Sequence **approved**; **wording violates a CA rule** (see §4) |
| Defeat (faint) | **Approved with a condition**: the term and the player-side presentation |
| Capture device | **Do not draw one yet**: DES requirements in §5, appearance needs the director (Q-V1) |
| Row scale 0.8 / 0.64 / 0.52 | **Approved** as a depth cue, with conditions (§6) |
| Party size (nine) | **Not approved**; the prototype's stage (3 per side) matches the rules; the nine-Beast exploration conflicts with them (§7) |
**Library expansion:** may proceed only for the behaviours in §2 once the corrections in §3 are in the backlog. Nothing in §3 or §4 is "gameplay-approved" until fixed.

## 2. Approved visual feedback behaviours
| # | Behaviour | Why it is correct |
|---|---|---|
| A1 | The number on a hit is the server event's `amount` (final damage after element, variance, Empower, Guard, Defend); the client never recomputes | CR-10, GDD §15; ENG's test checks it |
| A2 | Strength wording and mark come from the event's `elementMod`: **125 → "▲ Strong hit +25%"**, **80 → "▼ Resisted −20%"**, **100 → nothing** | Matches `elements.md` §5 strings exactly. Verified in the data: Flora→Terra 125 (screenshot 11, Leaf Dart on Mudhorn: Strong), Terra→Flora 80 (screenshot 16, Mud Guard on Sprigdeer: Resisted). Basic Attack is element `none`, always 100, no tag (screenshot 03) |
| A3 | Mark **and** text, never colour alone; strong = larger gold number, resisted = smaller grey number | `elements.md` §5 rule 1 |
| A4 | Variance (90–110 %) is never visualised | There is no player-visible crit or roll; keeps outcomes honest |
| A5 | Physical (element `none`) attacks use a neutral cream burst with a nudge/streak; elemental attacks use the element's effect | element `none` has no matchup (CR-09) |
| A6 | Heal shows `+N` where N is the actual HP restored | engine: `min(maxHp − hp, floor(maxHp × %))`, so it is never overstated (screenshot 20: +5 of 59 max at 10 %) |
| A7 | Hit flash, recoil, screen shake as feedback only (large shake for strong hit or faint, small otherwise); shake can be switched off | pure feedback, no rule |
| A8 | Faint is shown when the `faint` event arrives; the Beast leaves its row (CR-15.1) | matches the rules: removed immediately; replacement at the next round start |
| A9 | Capture failure: the battle continues and the next Beast acts (the recording shows the foe acting after "it broke free"); capture success ends the battle | CR-16.4/16.5 |
| A10 | The wild Beast's HP bar visibly lowers before capture; chance is **not** printed | UX `capture.md`: band only |
| A11 | Rows stay put when a Beast faints (no sliding forward); a reserve enters an empty row at the next round start | CR-15.2 example |
| A12 | Physical "power band" dust is a **card weight cue only** | acceptable as long as it never predicts damage |

## 3. Corrections required
| ID | Sev | Finding | Required correction |
|---|---|---|---|
| **C1** | S1 | **Defend and Guard share one shield flash.** Defend (−50 %, until the Beast's next turn, CR-12) and Guard (−30 %, 2 turns, `status_guard`) are different mechanics and stack (×70/100 then ×50/100). `_guard` is called for both `defend` and `status_guard`, and the shield fades in about 0.8 s while the effect lasts much longer | Two distinct cues (different shape or icon, not only colour). The state must stay visible while it lasts (see C2) |
| **C2** | S1 | **No persistent status display.** Statuses appear only as the text "guard" in the status line; no icon, no remaining turns (GDD §14.5 asks for "status icons with remaining turns", P). A player cannot tell why a hit did little damage | A status strip per Beast: icon + remaining turns (Guard 2, Empower 2, Poison/Burn 3, Slow 2, Stun 1, from `data/statuses/`), plus a persistent Defend marker. Turns are the server's number, never counted by the client |
| **C3** | S2 | **Empower** is a one-shot mote flash. The data says ×120 for **2 turns**, not "next attack". The flash can imply a single-use buff | Persistent Empower icon with turns left (C2); no "consumed on next attack" animation |
| **C4** | S2 | **Damage while Guarded or Defending** shows only the final number. The tag only says element strength, so "Strong hit +25%" on a small number can look wrong | Show a small "Guarded" or "Defending" note on that number when the target had Guard or Defend. The `damage` event carries only `amount`, `hp`, `elementMod` and `variance` (the reductions are inputs to the engine, not event fields), so the client must derive the note from the target's displayed statuses/defend state, or ENG adds a field (Q-VFX-3) |
| **C5** | S2 | **Strength tag text is hard-coded** `+25%` / `−20%` from the sign of `elementMod`. Correct today (only 125/80/100 exist), but a future table change (Q-C1) would show a wrong number | Build the text from `elementMod − 100` or from the `elem.hint.*` string keys |
| **C6** | S2 | **Terminology:** the prototype calls a Beast's faint a "defeat". In DES rules "defeat" is the **Tamer** losing a battle (CR-19); Beasts **faint** (CR-15) | Rename the effect and tests to `faint`; Beasts are never "defeated" or "killed" in UI text |
| **C7** | S2 | **Faint presentation for a player's Beast** fades it out completely (alpha 0), like an enemy. A player's fainted Beast is not lost: it stays at 0 HP in the party until recovered (CA, GDD §9) | Player-side faint: Beast sinks and greys but the party panel keeps it visible, dimmed, labelled "Fainted". Wild and NPC Beasts may fade out. No "death" wording or imagery |
| **C8** | S2 | **Poison, Burn, Slow, Stun have no presentation** (`_status` ignores them) and **`turn_skipped` has none** (the event player says "change nothing by themselves"). Stun is a skipped turn the player must see | Before expansion: Poison and Burn tick numbers must differ from attack numbers by shape/icon (not only colour) and never carry a strength tag; Slow must update the turn-order bar; Stun must show "Stunned: turn skipped" on the turn; each status shows remaining turns (C2) |
| **C9** | S2 | **Capture wording violates a CLIENT-APPROVED rule.** GDD §5.5 (CA): capsules are **activated, not thrown**. The UI has a button "Throw Capsule" (`battle_screen.gd:355`) and a log line "Capsule thrown: …" (`battle_event_player.gd:117`) | Use "Use Capsule" / "Capsule used: captured!" / "It broke free!". Never "throw", "ball", "toss" in UI, code names, tests or ART briefs |
| **C10** | S2 | **Capture "fail" uses a three-shake wobble** of the Beast. Horizontal 8 px shakes are the same motion as the hit recoil (A7), and a counted wobble implies several checks. The rule is **one roll** (CR-16.3) | Failure: a distinct cue that is not a damage recoil and not a count (e.g. a short ring that fades). If any shake exists it must be identical for success and failure until the result is revealed |
| **C11** | S3 | On capture success the **other wild Beast(s) must leave** (CR-16.4); the prototype only removes the captured one | Show the others leaving (retreat/fade); never as faint, no EXP |
| **C12** | S3 | The event stream sends `chance` and `roll` for `capture_attempt`, and `variance` for every hit | UI must not show any of them (capture chance as a band only, UX `capture.md`; variance never, A4). ENG: consider stripping `roll` and `variance` from client events (S3, technical) |
| **C13** | S3 | The README says the recording is about 55 s; it is 33 s. The "capture success" screenshot shows an enemy with a leftover `guard` label | Fix the README; clear statuses on capture/faint display |
| **C14** | S3 | Terra ring is faint on a dark background (ENG notes this) and the resisted grey number is low-contrast | ART/ENG: raise contrast; check colour-blind accents (ENG already lists it) |

> **C7 reconciliation (2026-12-21, D-DES-036).** The battlefield Faint effect in `combat_vfx_spec.md` (grey, sink, fade to 0, about 0.8 s) is accepted for **every** Beast, including a player's; C7's real requirement is the **party panel**: the fainted player Beast stays listed, visible, dimmed and labelled "Fainted" until recovered. Rules: CR-15; formation: `ux/formation_setup.md` §4.


## 4. Capture and defeat: sequence check
| Gameplay sequence (CR-16, CR-15, CR-18) | Prototype | Verdict |
|---|---|---|
| Player chooses the capsule action: uses the acting Beast's turn, 0 AP, capsule consumed **either way** | the action exists; count not shown | add a capsule counter that decrements on **both** outcomes (the capsule is never refunded on failure) |
| One roll, `chance` from HP | one event; the HP bar is visible | approved |
| Failure: wild Beast stays, battle continues, next Beast acts | fail cue then the foe acts | approved after C10 |
| Success: Beast created `captured` at its level; battle ends as capture victory; others flee | Beast shrinks and fades, "Captured!" text, result "Caught a level N …" | approved after C11; also show **"Captured: needs taming"** on the result, because it cannot battle until tamed (CA) |
| Captured Beast counts as defeated for EXP, the captured Beast itself gets none, fled Beasts give none | not shown | result screen shows EXP as in CR-18 X6/X10 (already built in the result text: "EXP 200 each for 1 Beast(s)", checked: floor(10×100/5)=200 ✓) |
| Faint: removed from the row now; replacement next round start | fade and sink; the next frame has the row empty | approved after C6/C7 |
| Victory at the last faint | "Victory!" panel (recording end) | approved |

## 5. Capture device: DES requirements (Q-V1 for the appearance)
**What is approved (CA):** the item is the **Essence Capsule**; it is **activated during the capture process, not thrown** (GDD §5.5, Appendix A). **Everything else about its look is not approved.** DES does not design the capsule; DES sets these constraints so ART and ENG do not invent or imply a mechanic.
| # | Requirement | Reason |
|---|---|---|
| V1 | The capsule is an **item** (icon per the ART asset spec §8, inventory name "Essence Capsule", count shown). On use it is **activated**: appears or opens, then affects the target. No throw arc, no projectile flight from the player | CA |
| V2 | Nothing in the picture, name, text or code says "ball", "throw", "toss", "catch ball" | CA; also avoids the signature look of existing franchises (DESIGN.md §4) |
| V3 | **No wobble-count / click sequence.** The result is one roll, so the animation is one beat: activate, brief build-up of **constant length**, reveal. The build-up must not foreshadow success or failure | CR-16.3 (single roll); no implied multi-stage mechanic |
| V4 | One visual language for **both** outcomes up to the reveal; only the reveal differs | outcome must stay unknowable until the server answers |
| V5 | The capsule has **no tier, element or colour that encodes chance**. One capsule type in VS-1. A tint by the target's element is not allowed | no tier or element-dependent capture rule exists |
| V6 | The capsule's origin is the **player side of the screen**: the Tamer is **off-screen in battle** (director, D-DES-026), so no Tamer figure, hand or arm is ever drawn. It is not a Beast ability. It does not appear to be performed *by* the acting Beast | the action is the Tamer's; it only uses that Beast's turn |
| V7 | On failure the capsule is shown **spent** (cracks or fades) and the count drops; on success it is shown **consumed into the capture**. It never "returns" | one capsule is consumed either way (CR-16.2) |
| V8 | The device never shows the HP threshold or the chance; the chance band is a UI hint only (UX `capture.md`) | capture-chance hint is P (GDD §14.5) |
| V9 | After success the device and target leave the field; nothing remains to suggest the Beast is "inside" something that can be traded or opened | collection rules (captured Beasts are collection entries, no item form) |
| V10 | The design must be **original** and avoid sacred or ritual objects of any real people; flag sources in `data/_sources.md` with `[VERIFY]` | DESIGN.md §4 |
| V11 | Accessibility: the result is also shown as text ("Captured!" or "It broke free!") and sound/shape, never colour alone | UX README rule 4 |
Until the director answers Q-V1: keep the prototype's **no-device** presentation (light motes on the target), do not draw any container, and use the neutral phrase "Capsule activated".

## 6. Formation and scale (front 0.8 · mid 0.64 · back 0.52)
Facts (CA/P): three rows per side, Front → Mid → Back, **one Beast per row** (GDD §8.2 CA, §8.3 P slots per row = 1). Row decides **target priority only** (CR-08); there is no accuracy, range, stat or damage difference by row. Formation is free (director): the player picks any row for any Beast.
| Check | Result |
|---|---|
| Does the scale communicate the real rule? | **Yes, if read as depth**: Front is nearest the centre and largest, back is smallest and farthest, which matches "first / second / third target priority". Ratios 1 : 0.8 : 0.81 are even steps |
| Could it imply an unapproved advantage? | **Risk:** smaller could read as "harder to hit", "weaker", or "ranged". It must mean nothing but depth |
| Symmetric between player and enemy? | Yes, same scale and mirror layout (no advantage to either side) |
| Species size classes (S/M/L) | Size class is in ART's briefs; a small species at the back (0.52) may be tiny and a large one at the front huge. Size is identity, row is depth |
**Conditions (approved with these):**
1. Scale encodes **row only**; it must never change with HP, level, rarity, buffs or threat.
2. The row name (Front/Mid/Back) is always visible (the prototype reserves a label area; keep it) and the **current default target** (first occupied enemy row) is highlighted, so priority is explicit and not left to size.
3. Rows do not move when others faint (A11).
4. Minimum legibility: the smallest Beast (back row) must stay at least about 1.5 cm tall on a 6-inch phone in landscape (0.52 × 440 px at 1080p is about 1.6 cm: acceptable on paper; **superseded 2026-12-21: the physical reference device is the Xiaomi Redmi 14C and the floors are judged on it, see `battlefield_scale.md`, D-DES-034**); **ENG to confirm on an Android device**.
5. Cards that bypass priority (`any`, `row_back`, `all_enemies`) need target markers that do not rely on scale.
6. Reserve Beasts are not on stage (see §7).

## 7. Party size: slots, active combatants, party capacity
The prototype stage (3 slots per side) matches the rules. An **earlier "up to nine Beasts per side" visual exploration** is **not in the repository** (I searched `main`, the ART and ENG branches and all documentation): please send the file. The numbers below are the approved/proposed rules, and nine does not correspond to any of them.
| Term | Meaning | Value | Status | Source |
|---|---|---|---|---|
| **Visible formation slots** | places on the stage per side | **3** (Front, Mid, Back × 1 per row) | rows CA; 1 per row P | GDD §8.2, §8.3; `data/combat/params.json` |
| **Active combatants** | Beasts fighting now | **at most 3** (equals the filled slots) | P | `params` active 3; CR |
| **Party capacity** | tamed Beasts a Tamer carries into battle | **6** (3 active + up to 3 reserve) | P (D-09) | GDD §8.3 |
| **Reserve** | party Beasts off stage, enter at the next round start | up to 3 | P | CR-15 |
| **Collection** | all owned Beasts | 100 | P (D-24) | GDD §4.7 |
| **`player_party_cap` (NPC Tamer battles)** | Beasts the player may bring | **3** (all active, no reserve) | **approved**, D-DES-016 | `data/npcs/*.json` |
| **NPC team** | Beasts an NPC may own | 1–6, at most 3 active (VS-1 NPCs: 2–3) | P | GDD §8.3 |
How nine could arise, none of them approved: 3 rows × 3 slots per row (changes §8.3 and every balance result), or 6 party + 3 something. **No rule is changed here.** Rules for the visuals:
1. The stage shows **at most 3 Beasts per side**. Reserves are shown only in a party panel (icons, HP, "Fainted" where relevant), never as extra stage figures.
2. A wild battle may place the second wild Beast in the Mid row (GDD §8.3); no more than two wild Beasts.
3. In an NPC Tamer battle with cap 3 the party panel shows **no reserve**; an NPC with more than 3 Beasts shows its reserve as icons only.
4. A visual layout for more than three slots needs a **documented director decision** to change §8.3 (and a balance re-run). It is **REQUIRES DIRECTOR DECISION**, KI-DES-029.

## 8. Unresolved design questions
| ID | Question | Needed from | Interim |
|---|---|---|---|
| Q-V1 | Appearance of the capture device (concept, origin, name of the activation) within the constraints of §5 | **client / director** | no device drawn; "Capsule activated" |
| Q-VFX-1 | ~~Where is the Tamer in battle?~~ **ANSWERED by the director 2026-12-21: the Tamer is off-screen during battle** (D-DES-026). The capsule's origin is therefore the player side of the screen (V6); no Tamer figure, hand or arm is drawn | director | closed |
| Q-VFX-2 | Is a status strip (icon + turns) per Beast acceptable on a phone at 0.52 scale? | ART, ENG | strip shown for the acting and targeted Beast only, full list in the detail panel |
| Q-VFX-3 | ~~Can the `damage` event carry a flag for "target was Guarded/Defending"?~~ **CLOSED 2026-12-21: ENG added `guarded` and `defending`; DES accepted with conditions (`vfx_followthrough.md` §9.2)** | ENG | derive the note from the target's displayed statuses and `defending` state |
| Q-VFX-4 | Is the nine-Beast exploration meant to change slots per row? | director | The director calls 3×3 an intended concept; **under formal evaluation in `formation_3x3_evaluation.md`**. Rules unchanged: 3 slots per side for VS-1 until a separate decision. Presentation may be built slot-count-agnostic (1–3 per row) |
| Q-VFX-5 | Name of the activation verb in Filipino/English UI ("Use Capsule") | director | "Use Capsule" |

## 9. Changes that require client or director approval
| Change | Who |
|---|---|
| Any capture device appearance (Q-V1) | client / director |
| Any change to slots per row, active count or party capacity (the nine-Beast idea) | director (documented decision), then re-run balance |
| Showing the exact capture chance (instead of a band) | director (taste, P) |
| Terms in the client-facing UI ("Essence Capsule", "Use Capsule", "faint") | director |
Not requiring approval (DES authority, PROPOSED): corrections C1–C14, requirements V1–V11, scale conditions, party-size presentation rules.

## 10. What ENG/ART should and should not do now
- **Do:** fix C1–C13; keep the two designed recipes (Flora swirl, Terra ring); build the status strip and the remaining status cues from §3 C8; keep the "no device" presentation.
- **Do not:** draw any capture container; call it a throw; expand the other ten element recipes until C1–C9 are done and DES re-reviews; add a visible effect that a rule does not have (crit, accuracy, row bonuses); change the number of stage slots.
- **Re-review:** DES re-checks after C1–C9 with a new recording that includes Guard + Defend stacking, a Poison tick, a Stun skip, a player-side faint and a capture with two wild Beasts.

## 11. Reconciliation with the ART review (H-ART-0054, `documentation/art/vfx_prototype_review.md`)
ART reviewed stills only (not the recording, nothing run in Godot). DES watched the recording (33 s; ART and the README say 55 s, C13). Positions below are PROPOSED presentation rules; no combat rule changes.
| ART point | DES position |
|---|---|
| Physical / Flora / heal / Terra ring consistent; Flora burst capped at ~70% of target height | **Approved** (presentation only). Strength stays shown by the ▲/▼ tag and text, never by burst size alone (A3). |
| Terra ring: new `vfx_ringground.png`, normal blend, ENG change R-ART-012 | **Approved**, ENG presentation change only. |
| Guard shield: flat gold oval; soften, opacity ~0.5, tint by element | **Approved with conditions.** Softening is fine. Guard and Defend must stay distinguishable (C1) and Guard keeps a persistent icon + turns (C2). An element tint must not encode anything (not a strength cue) and must not make Guard and Defend look alike; if unsure use a neutral tint. |
| Damage numbers: 2 px dark outline/shadow; font [VERIFY] | **Approved**, same as C14 (contrast). Tag keeps mark + text, not colour alone. |
| Capture/defeat not reviewable | Agreed. The capsule device is **Q-V1 / KI-DES-030** (ART cites KI-DES-026, which is the desk-test findings entry; ART to correct the reference). No device is drawn. |
| Wide/tall sprites (Sailback ~2x slot, Hoodfang tall) | Slot width is presentation only; each side keeps **3 slots** (§7). A wide sprite may overlap slot margins but must not imply extra slots; size class does not change row. Min ~1.5 cm back-row on phone (§6). |
| "Terra misses fliers?" (Glimmerbat) | **No such rule exists.** Element modifier only; no flying/ground rule. ART/ENG must not draw a "miss" read. A flier-miss mechanic would be a new rule: director decision, not made. |
| Accessibility (shake/flash), colour-blind | Open. DES requirement: every cue has a non-colour, non-flash alternative (text/mark/icon); shake and flash switchable. Owner ENG/ART. |
No new open question; no approval needed beyond §9.

## 12. Change log
| Date | Change |
|---|---|
| 2026-12-21 | Created from the ENG-018 prototype review |
| 2026-12-21 | §11 reconciliation with ART review H-ART-0054 (D-DES-027) |
| 2026-12-21 | Round 2 re-review of the corrected build: see `vfx_followthrough.md` §9 (D-DES-032) |
