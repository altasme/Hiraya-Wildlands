# VS-1 loop: DES acceptance review and human observation sheet

Owner: DES. 2026-12-23. D-DES-081, H-DES-0091. Status of every threshold: **PROPOSED** (targets to observe, not rules). Complements `vs1_playtest_plan.md` §8b; does not replace it.

## Part A. DES review of ENG's D1 full-loop result (automated, in the build)
Fill one row per dossier §6 step from ENG's report; DES marks pass or fail from the evidence, never from the claim. Level of proof must be written (server test, Godot run, human).
| # | Step (dossier §6) | ENG evidence (file, commit) | Proof level | Encounters used | In-game minutes | DES verdict |
|--:|---|---|---|--:|--:|---|
| 1 | Free starter received | | | | | |
| 2 | Guided first encounter completed | | | | | |
| 3 | First six wild encounters use the early band (L2–3) | | | | | |
| 4 | Starter developed; two more Beasts captured | | | | | |
| 5 | All three tamed through the demo switch and levelled by field use | | | | | |
| 6 | Team level 7 or above | | | | | |
| 7 | Recovered at the Tamer Center | | | | | |
| 8 | Scout defeated; Warden challenged | | | | | |
| 9 | Warden defeated within 3 attempts; gate open; Glimmer Hollow reached | | | | | |
Negative cases (dossier §6): one Beast at L10 loses; the same team at L4 loses and at L5 in a non-default formation loses (D-DES-087; default L5 ordering is a known easier path); demo switch off = taming refused with no state change; switch cannot be turned on in a production configuration. Record result and seed for each.
DES bottleneck checks on the numbers (flag, do not fix silently): encounters or minutes more than twice the pacing target (about 60 minutes to the Warden); more than 15 encounters spent only to level the two captured Beasts; any step needing travel above the PROPOSED limits (forest 32 steps, river 30, gate row 56); any fight in steps 3–5 lost by a three-Beast team that followed the objective line.

## Part B. Human observation sheet (one per tester; observer records, tester is not coached)
Header: tester id, date, device (Windows, Android, browser), build id and commit, observer, taming switch on or off.
| Measure | How recorded | PROPOSED target (observe only) |
|---|---|---|
| Time to leave the Tamer Center area | clock from first input | under 2 min |
| Time to first wild encounter, steps taken | clock and step count | under 3 min; 32 steps expected |
| Time to starter chosen, guided fight done | clock | under 6 min |
| Encounters to captured Beast 1 and 2, capsules used | tally | within 8 encounters per capture |
| Time to river and to Scout | clock | river under 3 min walking from the bridge decision |
| Total time to Warden attempt 1 | clock | about 60 min |
| Warden attempts, wins, time stuck | tally | win in 3 attempts or fewer for 80 % of testers (target band first attempt 30–60 %) |
| Losses before the Warden; longest loss streak | tally | observe |
| Times the tester needed the objective line again, or asked where to go | tally | observe |
| Confusion points | free text with timestamp: where, what they tried, what they said | list all |
| Progression blockers | a point where the tester cannot continue for more than 2 min | any is a finding |
| Excess travel | tester states walking felt too long, where | note each |
| Recovery use | did they find the Tamer Center and understand the wait | yes or no and why |
| Objective line and result panel | could they say the next goal after each battle | yes or no |
Questions after (neutral): what was the goal, what was unclear, what would you do next, would you continue.

## Part C. Rules
Results are reported by level: document, automated, Godot, human. Human results need at least 5 testers before any claim (plan §4). A metric outside its band for 3 of 5 testers opens a DES correction proposal with the data; nothing is changed silently, and the Warden level needs director approval.

## Part D. Content and town verification in the actual Godot build (prepared in advance; fill only from what is seen running; D-DES-089)
Level of proof for every row must be **Godot (observed running)**; a data file or a server test is not enough. Record: seen (yes/no), works (yes/no), failure notes, screenshot or recording path, build id and commit.
| # | Item | What to observe | Seen | Works | Notes / evidence |
|--:|---|---|---|---|---|
| D1 | 8 Beasts | each of `beast_ph_01…08` appears in a battle or the Collection with the right name, element and portrait; species-habitat match (forest 01, 02, 03, 08; river 04, 05; cave 02, 06, 07). Expected stand-in (ART handoff H-ART-0194, files confirmed on disk by DES): static director-approved `client/assets/beasts/beast_ph_0N/beast_ph_0N__battler.png` in battle and `__card.png` / `__portrait.png` in the Collection; no rig (the 8 `validate:assets` warnings are the absent rig.tscn and parts.png, not a defect). Record what the running build actually shows for each species | | | |
| D2 | 24 combat cards (+ Basic Attack) | each card can be equipped and used once; cost, power and effect text match `data/cards`; unlock levels respected | | | |
| D3 | 4 NPC Tamers | Scout (28,51) sight challenge; Angler (68,55); Prospector (52,30); Warden (47,26): each starts the right battle, team and levels, win flag, rematch rule | | | |
| D4 | 2 discovery locations | Eel Pool (86,40) reached and triggers; Glimmer Hollow (48,3) gated until the Warden is beaten, then reachable | | | |
| D5 | Tamer Center | entrance (45,50), interaction, Recover and Recover all (PROPOSED timings), party button, defeat return text; no purchase path | | | |
| D6 | 3 habitats | forest, river, cave entry banners; encounters only inside zones; none in town or on the bridge | | | |
| D7 | Town layout | spawn (48,51); signposts; west lane; bridge x62–66 y54–56 is the only crossing; Cave Gate row; collision matches `data` (no walking through buildings, no stuck tiles); row 41 behind the Tamer Center walkable and drawn behind the roof | | | |
| D8 | Distances (actual play) | steps and seconds from spawn to the first forest tile (32 steps expected), the first river tile (30), the Scout (25), the Warden (53), gate row (56) | | | |
| D9 | First-session guidance | objective line text at each stage matches `ui.objective.*`; post-battle panel matches `ui.result.*`; Warden hint is the approved text | | | |
| D10 | Demo safeguards | demo taming button visible only when the server switch is on; 5-capsule demo kit only with the switch on; wild fights end by the 40-round draw once implemented (never for NPC or Warden) | | | |
Summary lines to write after the run: **Integrated** (present and functional), **Works with defects** (list), **Fails** (list), **Not tested**. Nothing is marked Accepted by this table; acceptance needs the nine steps in Godot (Part A) and then human playtest.
