# Structured playtest — VS-1 browser build (ENG, 2026-12-22)

**What this is:** one tester (ENG, acting as a first-time player who has not been coached) played the current web build from guest entry to refresh, plus a few edge runs. Evidence: `shots/` (16 screenshots), `session_recording.webm` (full run, 1280x720), `session_log.txt` (timestamped network/console log).
**Conditions (read before trusting any number):** Chromium on Linux with SOFTWARE GL, local network (no real latency), desktop 1280x720, one main run plus edge runs on the same build (client = commit before the starter-kit change, server = current). Not a human playtester, not a phone, not Windows, not the Redmi 14C. "Game feel" statements are therefore the tester's judgement, labelled as such.
**Labels:** **[VERIFIED]** = observed on screen/in the log and reproducible. **[OBS]** = subjective design/presentation observation, not a defect by itself.

## 1. Step-by-step report

| # | Step | What happened | Evidence |
|---|---|---|---|
| 1 | Enter as guest | Opening the URL shows the logo and "Entering the demo..." on a plain grey screen; the account, Tamer and free starter are created in about 0.5 s (register/tamer/claim all 201); the world was on screen by the 10 s screenshot (software GL). No login, no form. | `01_boot`, log |
| 2 | Understand the Tamer and Beast setup | **Nothing explains it.** No Tamer name, no mention that a starter Beast was given, no objective. The only texts are the developer label "PLACEHOLDER WORLD VIEW (PH_ art, test host for the encounter flow)" and "At (48, 51)." The starter is fixed (Sprigdeer); there is no choice. | `02_world_first` |
| 3 | Navigate and explore | Arrow keys/WASD or the four on-screen buttons. Each step is confirmed by the server (reply 117-154 ms locally). The ground, props and walking Tamer render with the PH_ art. **Holding a key moves only one tile**; each tile needs its own press. The map window is 750x400 inside a 1280x720 screen; the rest is empty dark space. Nothing indicates where encounters can happen (they happen in the forest west of the hub). | `02`, `03_after_hold_key`, log |
| 4 | Reach and trigger a wild encounter | Walking into the forest started an encounter within ~4-15 steps in every run. A full-screen "Your formation" screen appears: raw names ("Beast Ph 01", opponent "Beast Ph 02 Lv 2"), empty Mid/Back slots, "Reserve (enters ... when a Beast faints)" with nothing under it, buttons Not now / Edit formation / Fight. | `05_encounter_confirmation` |
| 5 | Understand the encounter and battle UI | Battle screen is readable: two Beast sprites with art, HP bars, turn order, a "Target" marker, bottom bar Basic Attack / Leaf Dart / Defend / Use Capsule (3) / Flee, a text log bottom right. Card cost/AP, card effects and capture odds are not shown; "AP" is never explained. Names in the log are raw ids ("beast_ph_01 (yours)"). | `06`, `08` |
| 6 | Play cards, complete the battle | Leaf Dart: animation, damage number and "Strong hit +25%" feedback, log lines. Basic Attack, Defend and Flee work. Flee can fail ("You could not get away") and costs the turn. HP/AP update each round. | `07_card_feedback`, `09_flee_failed` |
| 7 | Capture, understand the aftermath | "Use Capsule (3)" captured the Beast (chance shown only in the server event, not to the player). Result screen: "Captured!" plus a log including "Captured a level 2 beast_ph_02: needs taming" and an EXP line; Continue returns to the world **with no message** about what was gained. | `10_captured_result`, `11_back_in_world` |
| 8 | Collection, inspect the party | Collection lists both Beasts with portraits (PH_ names, level, rarity, state). Details show a portrait, card art, element, EXP, HP/AP, stats, "Cards: 0 equipped, 1 unlocked". The captured Beast says "Captured - can't battle yet · Not ready for battle" and "Taming price: ₱300" with **no way to act on it**. There is no party/formation view; the starter shows "Damaged · Ready for battle" with no way to heal it. | `12`, `13` |
| 9 | Refresh and recover | Reload returns to the same account, same tile, same Beasts; a pending encounter comes back as "Resume encounter - The encounter is waiting"; a reload in the middle of a battle returns to the same round with the same HP. | `14`, `15`, `04_not_now_resume` |

## 2. Technical reliability [VERIFIED]
Zero uncaught page errors; zero websocket drops; every API call 2xx in the main run; account, position, Beasts and battle state were identical after each reload (world, pending encounter, mid-battle). Only console noise: "GPU stall due to ReadPixels" warnings, which come from software GL in this test machine. No state inconsistency found. Limits: one session of each kind, no latency, no touch input (my phone-sized attempt tapped the wrong spot because of a scaling mistake in my script, so phone touch is UNVERIFIED), NPC interaction and the Defend card not exercised beyond a click.

## 3. Prioritised issues

**Critical — none found.** (Nothing crashed, lost progress or blocked the loop.)

**High**
- **PT-01 [VERIFIED] No onboarding or objective.** A new player sees developer text and a coordinate, no goal, no mention of the starter, no hint that the forest holds encounters. (Step 2, 3)
- **PT-02 [VERIFIED] Capture leads to a dead end.** The captured Beast "can't battle yet", a ₱300 taming price is shown while payments are off, there is no tame, add-to-party or party action, and no message explains it. The loop after capture has no continuation. (Step 7, 8) Linked to open decision R-ENG-023.
- **PT-03 [VERIFIED] Raw names/ids on core screens.** "Beast Ph 01/02", "beast_ph_01 (yours)", "PH 01 L1", "Interact: NPC Npc Ph 01" while the Collection uses "PH_Sprigdeer". Inconsistent and un-cheerful on the first screens. (Step 4-6) On your list already.
- **PT-04 [VERIFIED layout, OBS weight] The overworld uses about 30% of the screen.** 750x400 map in a 1280x720 window (and the same fixed size on a phone-landscape viewport) with a large empty dark area, and the dev header. Hurts the "cheerful, polished" goal most in the first 10 seconds. (Step 3, `16_phone_landscape_world`)

**Medium**
- **PT-05 [VERIFIED] Starter kit invisible and its potion unusable.** No message about the 3 capsules + 1 potion; the only capsule use is in battle and there is no UI that uses the Healing Potion, so a damaged starter cannot be healed from the client. On your list already (message); the potion use is new.
- **PT-06 [VERIFIED] Holding a movement key does not repeat** (one tile per press, max about 4 per second). Exploration feels like tapping. On-screen button hold behaviour not tested. (Step 3)
- **PT-07 [VERIFIED] Battle information gaps.** No AP cost or description on card buttons, "AP" unexplained, capture chance not shown, log in raw ids. (Step 5-7)
- **PT-08 [VERIFIED] The battle button bar moves between rounds** (y about 650 on round 1, about 630 on round 3) while the text log grows: a risk of mistaps on touch. (`06` vs `08`)
- **PT-09 [VERIFIED] No party/formation view.** Collection is a list; "Edit formation" exists only inside the encounter screen. Cards: "0 equipped" gives no way to equip. (Step 8)
- **PT-10 [VERIFIED] Silent return to the world after battle**: no summary of EXP, capture, or what to do next. (Step 7)
- **PT-11 [VERIFIED, weight OBS] The formation screen appears before every encounter** with mostly empty slots; repetitive for a one-Beast party.
- **PT-12 [VERIFIED] Guest has no identity.** Tamer name and starter choice are never shown or offered (the starter is fixed). Fine for a demo, confusing as a first experience.

**Low**
- **PT-17 [VERIFIED once, found later while testing the ZIP] An NPC Tamer can ambush a brand-new player.** Walking west along the start row (y 51) made PH_Scout (L4 Beast Ph 08 + L4 Beast Ph 02) challenge a level-1 starter in 3 of 5 later runs that took that route; the screen looks like a wild encounter but the player cannot reasonably win. DES: confirm NPC placement/sight and the first-session difficulty; ENG: no change made.
- **PT-13 [VERIFIED]** Boot screen: default grey background, small logo, "Entering the demo..."; first paint of the world takes about 10 s in this software-GL run (real devices unmeasured; hosted first load is about 24 MB).
- **PT-14 [VERIFIED]** "Reserve ..." caption with nothing beneath it; "Not now" wording does not say the encounter stays pending (the world later says it does).
- **PT-15 [OBS]** Tamer sprite is a grey placeholder figure facing left/away; no audio; no ambient effects (known: PH_ art, no audio).
- **PT-16 [OBS]** Battle stage is a flat dark background; sprites are strong but the surroundings do not carry the "adventure" tone.

## 4. Recommended fixes by owner (for the decision, not started)
**ENG**
- PT-03: show display names everywhere (formation, battle header/log, NPC buttons) from the species/NPC name data.
- PT-04: scale the world view to the window (and to phone landscape); remove the dev header from builds shown to players.
- PT-01/PT-05/PT-10: a one-line objective/hint strip, a starter-kit message and a post-battle summary panel (texts come from DES).
- PT-06: repeat movement while a key/button is held.
- PT-07/PT-08: show card cost and short description, keep the bottom bar fixed, show capture chance if DES approves.
- PT-02/PT-09: a party/formation screen and, only after DES/director decide R-ENG-023, a taming action; until then hide the price and say why a captured Beast cannot battle.
- Healing Potion use UI (PT-05) once DES specifies where it applies.
- Playtest follow-up: touch input and real phone testing (Redmi 14C) remain a separate outstanding gate.

**DES**
- Decide taming flow while payments are off (R-ENG-023) and what a captured Beast can do (PT-02).
- Write the onboarding/objective text, the starter-kit message (starter_kit_spec section 7), result-summary wording, card descriptions and AP explanation (PT-01, 05, 07, 10).
- Decide whether the guest demo should offer the 1-of-3 starter choice and show the Tamer name (PT-12), whether the formation screen is skipped for a single-Beast party (PT-11), and where the Healing Potion is usable.
- Confirm display names for starters, NPCs and wild Beasts (PT-03).

**ART** (no credits spent or proposed here without your authorisation)
- Brief for a real boot/loading screen and background colour (PT-13); a non-placeholder Tamer; a battle backdrop per habitat (PT-16); UI panel/button style so the screens do not look like grey debug panels (PT-04, PT-15). All integration of ART output stays with ENG.

## 5. Not covered
Real-device and touch play, hosted-URL latency, NPC challenge and Gate flow, Defend and the other cards beyond clicks, multiple Beasts in a party, long sessions, sound (none exists), accessibility.
