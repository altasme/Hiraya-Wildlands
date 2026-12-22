# Habitat encounter behaviour: formal specification (DES, D-DES-066)

Owner: DES. 2026-12-22. **Formalises what is already approved or implemented; adds no new rule, value or decision.** It is a single reference for ENG, QA and ART. Sources: GDD §5.1, §5.2, §5.6 (system CA, values P); `ux/formation_setup.md` §9 (lifecycle, DIRECTOR-APPROVED D-DES-037/038); `data/habitats/*.json` (PROPOSED values, D-DES-015); `data/combat/params.json`; ENG's implementation (`server/packages/core/src/encounter/rules.ts`, `server/packages/world/src/service.ts`, read by DES, not re-run). Labels: **CA** client-approved · **DIR** director-approved · **P** proposed value (currently in data) · **IMPL** what the server does today. Untouched and unresolved: DD-1/DD-2 (guided fight and early band are a separate layer, see §9), Warden and gate, taming, texts, art.

## 1. Principles (CA)
Beasts do not roam; wild Beasts appear only through a **habitat encounter check** on tile steps inside a designated habitat zone (GDD §5.1). The **server** validates every step and runs the check; the client only reports steps and shows results. Integer math, named RNG stream `encounter`, seeded per account on the server.

## 2. Where checks happen
| Rule | Behaviour | Label |
|---|---|---|
| Zones | A habitat zone is a set of rectangles `[x, y, w, h]` (tile units) in the region data; a tile belongs to the habitat if it is inside any of its rectangles; no tile belongs to two habitats | IMPL |
| Region 1 | forest `[10,24,30,40]`, river `[60,24,28,36]`, cave `[33,0,30,24]`; the hub (x 40–55, y 46–58) is in no zone, so **no encounter in the hub** | P / IMPL |
| Eligible tile | a walkable tile inside a zone rectangle. Blocked tiles can never be stepped on, so they never matter | IMPL |
| Step | one legal 4-directional tile step (64 px tile); a refused step (blocked, gated, out of bounds, not adjacent, too fast) runs no check and changes no counter | IMPL |
| Gate | the cave zone is reachable only through the Cave Gate once its flag is set (data-driven) | P |

## 3. The check, in order, for each accepted step
1. A battle, an open confirmation, or a started battle forbids the step itself (`in_battle`).
2. **Post-battle immunity (P, GDD §5.6):** for 2 s after a battle or encounter ended, no habitat check and no NPC sight challenge. The 4-step quiet period restarts when a battle has ended or an encounter expired.
3. **NPC sight first:** an NPC that challenges on sight and sees the Tamer takes precedence over the habitat check on that step (IMPL; conforms to the earlier DES ruling).
4. **Pending encounter:** if an unresolved wild encounter exists and the Tamer is still in its zone and under 10 minutes, no new check runs, pity and step counters do not move (DIR §9 rules 3, 3b).
5. **Party:** a Tamer with no battle-ready Beast triggers no check and adds no pity (IMPL).
6. **Quiet period (P):** if fewer than `min_steps_after_battle` (4) steps have passed since the last battle, the step runs **no check and adds no pity**; the step counter increases by 1.
7. **Check:** chance % = `min(100, base_chance_percent + pity_percent × pity)`; draw `roll(100)`; success if the draw is **less than** the chance. Failure: pity += 1. Success: pity = 0 and a wild encounter is created. P values: base 10, pity +3.
8. **Outside any zone** (hub, roads): no check; the step still counts toward the 4-step quiet period (IMPL); pity is unchanged.
Pity is a single per-account counter (not per habitat) and is kept when leaving a zone (IMPL; GDD says only "per failed check, resets on encounter"; if the director wants per-habitat pity that is a new decision, not made here).

## 4. What is rolled (order is fixed)
1. **Rarity** by the habitat's `rarity_weights` (only rarities that have at least one species and positive weight take part).
2. **Species** within that rarity by `weight`.
3. **Level** uniform in `level_range` (inclusive).
4. **Number of Beasts: 1.** Wild encounters are single-Beast in VS-1; `wild_two_chance_percent` exists in `params.json` but nothing reads it (D-DES-062, KI-DES-043; no change here).
5. The **battle RNG seed** is drawn once at creation and stored (DIR §9 rule 8).
All of it is stored on the pending encounter with a stable encounter id. Nothing is rolled again at cancel or resume.
Region 1 tables (P, `data/habitats`): forest levels 2–7, Common 80 / Rare 20, species 01, 02, 03 (Common), 08 (Rare); river 3–8, Common 75 / Rare 25, species 04 (Common), 05 (Rare); cave 5–12, Common 55 / Rare 37 / Epic 8, species 02, 06, 07. Resulting probabilities: forest Common species 26.7 % each, 08 20 %; river 04 75 %, 05 25 %; cave 02 55 %, 06 37 %, 07 8 %. The Beast's element matches its habitat per GDD §5.2.

## 5. Lifecycle of a wild encounter (DIR, `formation_setup.md` §9; IMPL)
`pending` → `setup` (confirmation open) → `active` (Confirm accepted, formation locked) → resolved with exactly one outcome: **Captured, Won, Fled, Lost, Expired**.
| Event | Result |
|---|---|
| Player cancels or exits the confirmation | back to `pending`; same Beast, same id, same seed; nothing rerolled; counters unchanged; the 10-minute clock keeps running |
| Leaves the zone it was created in | **Expired**: no rewards, EXP or defeat; the 4-step quiet period applies |
| 10 minutes without Confirm | **Expired**, same as above |
| Starts an NPC challenge | pending encounter **Expired** |
| Disconnect or logout while pending | does **not** expire it before 10 minutes |
| After Confirm: disconnect over 10 minutes | wild battle ends as **Fled** |
| Repeated command (retry, double tap, reconnect) | idempotent; resolves once; pays once |
| Walking while an encounter is pending | allowed inside the zone; an open confirmation or a started battle stops movement |
The player sees only what the first battle frame shows (species, level, Beast count); never rarity, stats, capture chance or rewards (DIR U2).

## 6. Battle options, exit and capture (CA / P, unchanged)
Capture and flee are available in wild battles; NPC battles have neither. After the battle: result screen, return to the saved overworld position, **2 s** immunity (§3 step 2). Capture rules, rewards and EXP are in the combat and economy documents and are not restated here.

## 7. Fixed encounters that are not habitat checks
Discovery locations (Eel Pool, Glimmer Hollow) and NPC challenges are authored, deterministic content: cancel leaves their state unchanged, no reroll, and they do not use the habitat check or pity.

## 8. Known gaps and questions (reported, not decided)
| # | Item | Owner |
|---|---|---|
| E-1 | **Bridge tiles:** the bridge (x 66–72, y 44–46) lies inside the river rectangle, so today it is encounter-eligible. The DES proposal (OPEN-2) was that bridge tiles are not eligible. Not changed; ENG or the director decide, and the zone rectangles can exclude it without code | ENG / director |
| E-2 | Pity is account-wide, not per habitat (§3) | director if it matters |
| E-3 | `formation_setup.md` §9.1 still says the stored roll includes "the 15 % two-Beast roll"; VS-1 is single-Beast. Wording only; the field is always 1 | DES (stale text) |
| E-4 | ENG code comments call the 10-minute expiry "PROPOSED needs approval"; §9 is approved (D-DES-038). Comment only | ENG |
| E-5 | Cue name `cue_<habitat_id>`: art for the three cues is ART's (no new request here) | ART |

## 9. Layers recorded elsewhere and not reopened
The **guided first fight** and the **early level band** (first six wild encounters at levels 2–3) change only the species or level of the rolled encounter; they are recorded as approved for the VS-1 build (D-DES-041/046), with KI-DES-051 still open. This document does not alter, confirm or withdraw them.

## 10. Acceptance (testable; seeded RNG scripted by the test)
| ID | Test | Expected |
|---|---|---|
| HE-1 | Step in the hub, on the road, or on the bridge-excluded tiles | no check; step counter +1; pity unchanged |
| HE-2 | Four steps after a battle inside a zone | no check, no pity change; fifth step runs a check |
| HE-3 | Scripted draws 100 times with pity 0..n | chance = 10 + 3×pity, capped at 100; success when draw < chance; pity resets on success |
| HE-4 | Roll with the forest table, 10 000 seeded rolls | species and rarity shares within 2 points of §4; levels 2–7 only |
| HE-5 | Cancel and resume the confirmation five times | same encounter id, species, level, seed; counters unchanged |
| HE-6 | Leave the zone with a pending encounter | encounter Expired; no rewards; quiet period applies |
| HE-7 | 10 minutes pass | Expired; no EXP, no defeat |
| HE-8 | Pending encounter, keep walking inside the zone | no new check; no new pity |
| HE-9 | Step within 2 s after a battle | no check, no NPC sight |
| HE-10 | Scout sight and a habitat check on the same step | the NPC challenge is created; no wild encounter |
| HE-11 | No battle-ready Beast | no check, no pity |
| HE-12 | Duplicate resolve command | stored outcome returned, nothing paid twice |
| HE-13 | Cave tile with the gate closed | step refused (`gated`), no check |
Evidence status: ENG reports tests for most of these; DES did not re-run them. No human playtest.
