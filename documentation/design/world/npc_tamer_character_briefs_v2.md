# VS-1 NPC Tamers — short character briefs v2 (DES, 2026-12-29) — PROPOSAL

Update 2026-12-30: the Director typed the display names (relayed by QA): **Scout Jake, Fisher Angus, Gatekeeper Harald, Old Miner Mario**. They replace the names proposed earlier (Lakbay, Ilog, Bato, Tanod, withdrawn); ENG wires the display names. Everything else here is still PROPOSED. The Director also asked, typed in the ART session, that each NPC have its own identity on the male Tamer base, not a recolour; the age, silhouette and outfit cues here serve that.

Status: **PROPOSED, nothing approved** (except the four display names). Requested by QA after the Director asked for the NPCs to be designed, based on the male Tamer, replacing placeholders. Builds on `npc_tamer_visual_briefs.md` (approved for concept design, D-DES-058): age bands, silhouette hooks, palettes and the one allowed accessory are unchanged. Roles, positions, rosters and AI come from `vs1_region.md` §5 and do not change. ART owns all rendering; DES owns identity and text.

**Rules kept:** names are PROPOSED display names, ids stay `npc_ph_01..04`, and the `PH_` prefix stays on data names until the client approves. No pronouns in any line (pronouns are unspecified in the briefs), so dialogue uses none. The four display names are the Director's. Defeat is never mocked. Dialogue lines must fit the existing short text boxes; line 1 of each row is the line already in `vs1_first_session.md`, line 2 is new.
**Base:** each NPC uses the male Tamer body and layers (2 bodies, 3 hair styles, 2 outfits), plus at most one unique accessory.

| | Trail Scout | River Angler | Cave Prospector | Gate Warden |
|---|---|---|---|---|
| Id / data name | `npc_ph_01` PH_Trail Scout | `npc_ph_02` PH_River Angler | `npc_ph_03` PH_Cave Prospector | `npc_ph_04` PH_Gate Warden |
| Display name (Director) | **Scout Jake** | **Fisher Angus** | **Old Miner Mario** | **Gatekeeper Harald** |
| Age | 18–25 | 45–60 | 55–70 | 35–50 |
| Personality | Bright, quick, friendly rivalry; a little cocky; first Tamer a newcomer meets | Calm, wry, unhurried; judges a Tamer by temperament | Careful, dry, practical; trusts tough teams | Firm, composed, fair; the gate answers to this Tamer |
| Visual signature (one) | Rolled route-map tube on a trailing satchel strap and a neckerchief tail | Wide-brimmed hat and a long rod on a diagonal | Round pack hump and a small hooded hand lamp | Tall gate staff with a plain key-shaped head |
| Role | Forest road, fights on sight (5-tile cone), easy | Footbridge, interact | Cave road, interact | Cave Gate, interact, once per account |

## Dialogue (2 lines each; line 1 is already in the first-session text)
**Scout Jake (Trail Scout)**
- Challenge: "Hold on! Let me see how you battle." / "Every newcomer gets one race down this road."
- Player wins: "Nice work. The forest road is yours." / "You will want a stronger team deeper in."
- Player loses: "Good try. Come back when you are ready." / "The road will still be here."

**Fisher Angus (River Angler)**
- Challenge: "The river is calm. Let's see if you are." / "A hurried Tamer scares the fish."
- Player wins: "Well fought. Fish bite better when you are patient." / "The bridge is yours to cross."
- Player loses: "Patience wins. Try again." / "The river does not mind waiting."

**Old Miner Mario (Cave Prospector)**
- Challenge: "Careful in there. Prove your Beasts can take a knock." / "The rocks do not forgive a weak line."
- Player wins: "Solid team. The cave will not surprise you." / "Mind the dark past the gate."
- Player loses: "Not yet. The rocks are hard." / "Rest your Beasts and try again."

**Gatekeeper Harald (Gate Warden)**
- Challenge: "I guard this gate. Show me your team." / "Three Beasts, ready to stand together."
- Player wins: "You have earned the way. The gate is open." / "Walk well in there."
- Player loses: "Not today. Train and return." / "The gate will wait for you."

## Notes for ART and ENG
- ART: the four must still read apart with colours removed (silhouette hooks above) and by palette alone; names appear only in the dialogue name box.
- ENG: no data change needed now; names and second lines are text only and wait for approval. The `PH_` data names stay until the client approves.
- Not done: no names or lines are approved; no portrait (only the Warden gets a dialogue portrait, per the art counts); the NPC art itself is ART's and was deferred or reopened by the Director through QA, so ART must confirm what it is drawing.
