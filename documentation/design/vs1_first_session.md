# VS-1 first session, world text and UX copy (D-DES-039)

Owner: DES. Date: 2026-12-21. Status: **PROPOSED** unless marked. Master: `vs1_content_package.md`. Purpose: a person who has never seen the game can start, learn the loop and finish the first hour **without the quest system** (held by D-DES-023) and without staff help.
All strings are English placeholders with stable keys (`ux.*`, `world.*`); Filipino comes with the localisation pass (TBD). Cultural care (DESIGN.md §4): no line refers to a real ethnic or indigenous group, ritual or sacred place; nobody is an enemy by identity. Originality: no phrase taken from existing creature-collection games (avoid "super effective", "gotta", ball/catch terms).

## 1. Rules for hints (P)
1. A hint is a short card (max 2 lines) shown **once** when its trigger fires, dismissible, never blocking input, never shown during a Beast's animation.
2. Hints are presentation only: no reward, no rule, no server state. "Seen" flags may be stored on the device for the playtest (TBD ENG: server storage is better for a second device).
3. A hint never mentions BE, harvest value or payment amounts except H6 and H12, which are required by CA transparency and say only what the confirmation screen will show.
4. Every hint can be replayed from a **Help** list (all hints, in order). Players who skip never lose information.

## 2. First-session path (the order a new player meets things)
| Step | What happens | Source |
|---|---|---|
| 1 | Register / log in. A banner states: "Test build. Payments are simulated; no real money is used." (A-7) | `ux/tamer_creation.md` |
| 2 | Create the Tamer (appearance, name) | `ux/tamer_creation.md` |
| 3 | Choose the starter (Sprigdeer, Mudhorn or Hoodfang) and complete the sandbox ₱300 purchase | CA price; flow Q-B1 interim |
| 4 | Starter kit arrives: 3 Essence Capsules + 1 Healing Potion (P, `vs1_content_package.md` §6) | DD-1 |
| 5 | Land in the hub: H1 | §3 |
| 6 | Walk to the forest; the first encounter is the **guided fight** (fixed L2 wild Beast the starter beats, `starter_parity.md` §6; PROPOSED): H2–H5 | habitat data, DD-2b |
| 7 | First capture: H5, H6; then tame (optional, sandbox) | CR-16, `ux/capture.md` |
| 8 | Faint or low HP: H7; Tamer Center: H8 | `ux/` |
| 9 | Optional Tamers: Scout (forest), Angler (river), Prospector (cave road) | `world/vs1_region.md` |
| 10 | Level up, new card: H11. Warden at about L7: H10; defeat opens the Cave Gate | D-DES-024 |
| 11 | Cave, Glimmer Hollow, Eel Pool: discovery text (§4) | POIs |
| 12 | L10: harvest becomes possible: H12 | CA flow |
**Pacing target (P, SIM, from the economy docs):** hub to first encounter in under 3 minutes; first capture inside 15 minutes; Warden attempt at about 60 minutes. **Blocked until S1 is resolved** (`vs1_content_package.md` §8a): a Sprigdeer starter loses most early fights.

## 3. Hint cards
| ID | Trigger | Text (P) |
|---|---|---|
| H1 | first time in the hub | "Welcome, Tamer. Wild Beasts live in the habitats around town. Start with the forest to the west." |
| H2 | first encounter opens | "A wild Beast is here. Check your formation, then press Fight. You can also press Not now; the Beast will wait." |
| H3 | first turn of the first battle | "Every Beast has Attack Points (AP). Cards cost AP; Basic Attack and Defend are free. AP refills a little each turn." |
| H3b | the card dock opens in the guided fight | "This Beast is weak to your element. Use your first card." (names the card; PROPOSED, DD-2b) |
| H4 | first hit with an element advantage or resistance | "Elements matter. A matching advantage hits harder, a resistance hits softer. Details are on each card." |
| H5 | wild Beast first drops under half HP, and the player owns a capsule | "A weakened Beast is easier to capture. Use an Essence Capsule on your turn." |
| H6 | first successful capture | "Captured! To fight with this Beast it must be tamed. Taming is optional and has a price shown before you confirm. This build uses simulated payments." |
| H7 | first Beast faints | "Fainted Beasts rest at the Tamer Center. It is free and takes a little time." |
| H8 | first visit to the Tamer Center | "Rest your Beasts here. You can also buy Essence Capsules and Healing Potions with BC." |
| H9 | first Tamer battle opens | "Tamer battles: a Tamer brings up to 3 Beasts, so bring 3 of your own. You cannot capture and you cannot flee. Losing costs nothing; try again." |
| H10 | opening the Warden's challenge | "This challenger guards the cave gate. Beasts around Level 7 do best." (level 7 approved as DD-2d, D-DES-070; recommended-level hint, never a block; provisional, subject to the final balance sweep, D-DES-041) |
| H11 | first level-up that unlocks a card | "New card unlocked! Cards come with levels." |
| H12 | first Beast reaches Level 10 | "Harvesting is optional and permanent: the Beast is removed. Read the confirmation carefully before you decide." |
Defend and Guard icon words, status badges and the Switch action reuse the approved VFX/UX copy (`vfx_followthrough.md`); no new text.

## 4. World text
**Habitat entry banners** (shown once per visit to a zone, 2 s): "PH_Dense Forest", "PH_River and Lake", "PH_Cave".
**Cave Gate (closed, on interact):** "The gate is shut. The Warden decides who goes through." **Open:** "The gate stands open."
**Tamer Center keeper line (menu header):** "Welcome to the Tamer Center. Your Beasts can rest here." (a menu title, not a character)
**Discovery locations**
| POI | On arrival (before the fight) | After it |
|---|---|---|
| PH_Eel Pool | "The water is still. Something stirs beneath it." | "The pool is quiet again." (first visit shows the first-visit reward line, §6 of the master) |
| PH_Glimmer Hollow | "Faint lights drift in the dark hollow. A Beast watches you." | "The lights fade." |
**NPC Tamers** (one challenge line, one line when the player wins, one when the player loses; generic titles)
| NPC | Challenge | Player wins | Player loses | Rematch (cooldown) |
|---|---|---|---|---|
| PH_Trail Scout | "Hold on! Let me see how you battle." | "Nice work. The forest road is yours." | "Good try. Come back when you are ready." | "Again? Sure." / "Not yet. Give me a day to train." |
| PH_River Angler | "The river is calm. Let's see if you are." | "Well fought. Fish bite better when you are patient." | "Patience wins. Try again." | same pattern |
| PH_Cave Prospector | "Careful in there. Prove your Beasts can take a knock." | "Solid team. The cave will not surprise you." | "Not yet. The rocks are hard." | same pattern |
| PH_Gate Warden | "I guard this gate. Show me your team." | "You have earned the way. The gate is open." | "Not today. Train and return." | none (once) |
Interaction hint above an NPC: the NPC's name only. All lines may be edited by the director; none is a rule.

## 5. UX texts for reason codes (answers R-ENG-014; class I, final English)
Codes are ENG's implemented set (KI-ENG-046). `{A}`/`{B}` are species names; show names from data (see content package F1).
| Code | Text |
|---|---|
| `formation_locked` | "Positions can't be changed once the battle has started." |
| `beast_not_ready` | "{A} can't be placed: it is fainted or resting." |
| `duplicate_beast` | "A Beast can hold only one position." |
| `unknown_beast` | "That Beast can't be used right now." |
| `no_active_beast` | "Place at least one Beast in a position." |
| `reserve_too_large` | "Your reserve holds up to 3 Beasts." |
| `party_too_large` | "A party holds up to 6 Beasts." |
| `invalid_formation` | "That formation can't be used. Check the positions." |
| `version_conflict` | "Your formation was changed somewhere else. It has been reloaded." |
| `encounter_expired` | "This encounter has ended." (wild: "The Beast has moved on.") |
| `not_found` | "That encounter isn't available any more." |
| client `network` | "Can't reach the server. Try again." |
**U6 line (approved behaviour):** "Your formation was adjusted: {A} is {fainted|resting}, {B} took its place." Use the reason when the server provides it; otherwise "is unavailable".
No code is reworded to hide a failure; a rejected Fight never starts a battle.

## 6. What this file does not do
No quest system, no tutorial that forces input, no scripted battle (S1 option A is a decision, DD-2), no audio, no Filipino text, no change to a rule.

## Change log
| Date | Change |
|---|---|
| 2026-12-21 | Created (D-DES-039) |
