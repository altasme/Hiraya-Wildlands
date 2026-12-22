# DES calibration round 2: reconciliation report (PROPOSAL, not applied)

Owner: DES. Date: 2026-12-22. Status: **PROPOSED for director review. Nothing in this report has been committed, pushed or applied. No ENG- or ART-owned file was edited, no approved rule was changed, no proposal was promoted.** Everything labelled "DES proposes" below needs the director's yes before it is written into authoritative files.
Evidence base: repository at `main` 91eaa98 (ENG D-ENG-050) plus this branch; decision log, known issues, three handoffs, department briefs, `data/`, server source greps for the reason codes. Where I could not verify a claim I say so.
Related drafts (same status): `documentation/handoff/des/status.md`, `des_to_eng.md`, `des_to_art.md`.

## 1. Baseline and outdated records
| Baseline fact | Source | Note |
|---|---|---|
| Latest `main` at the time of writing: 91eaa98 (ENG, D-ENG-050). DES last merged work: 7836c5e (D-DES-042) | `git log` | the director's report named 6a0c513/CI #317; fixed by 1134f38 (DES) and 2b73c4e (ENG, identical) |
| Data checks: `npm run validate:data` 63 files, 0 errors, 5 intended warnings (the `be_to_php` and referral `null` fields) | run 2026-12-22 | |
| Applied balance data: PH_Sprigdeer 44/10/9/10, Leaf Dart cost 2 / power 14 (D-DES-041), simulation-validated only | `data/beasts/beast_ph_01.json`, `data/cards/card_leaf_dart.json` | |
| Latest decision IDs: D-DES-042, D-ENG-050, D-ART-039 | `documentation/decisions.md` | |

**Outdated records found (nothing corrected in this round):**
| # | Record | Problem | Owner | Evidence |
|---|---|---|---|---|
| O-1 | `implementation_status.md` | duplicate rows with contradictory status (Overworld BUILT vs POIs/NPC NOT STARTED; Progression and Recovery NOT STARTED vs BUILT); footer "everything except ENG-001 not done"; "Art pipeline proof NOT STARTED" | ENG | file read |
| O-2 | `handoff/engineering.md` §1 | "Working on: nothing open, waiting for DES re-review"; closed by D-DES-032 | ENG | D-DES-032 |
| O-3 | `handoff/engineering.md` §2 | R-ENG-001, 002, 004, 006 listed open; data and answers exist (R-ENG-004 acked closed in design.md H-DES log; R-ENG-002 and R-ENG-006: files exist, see §5) | ENG | `data/` |
| O-4 | `handoff/design.md` §1, §2 | "nothing in progress, DES-001…009", R-DES-002 and R-DES-006 open although the balance sim and NPC/POI/region schemas exist | DES | `tools/balance_sim`, `data/_schema/npc.schema.json` |
| O-5 | `handoff/art.md` §2 | R-ART-001 and R-ART-004 open although ART acked them (H-ART-0009); R-ART-016/018/019/020/021/023 have DES answers (D-DES-033/035/036/038/039) | ART (to confirm) | art.md log |
| O-6 | GDD §14.3 line 711, `departments/ART.md`, `departments/ENGINEERING.md` line 47, `TECHNICAL_ARCHITECTURE.md` line 101, `data/_schema/beast.schema.json` (requires `art.rig`) | still describe cutout rigs; the director chose static battlers (D-ART-015) | DES (GDD), ENG, ART | see §9 |
| O-7 | `design/vs1_content_acceptance.md` exit rule date | header status "as of 2026-12-21" | DES | updated in the migration, §11 |
| O-8 | `client/test/fixtures/vfx_sequence.json` | stale against `data/`, now officially frozen review evidence (D-ENG-048/049); not a live fixture | ENG | KI-DES-049 / KI-ENG-051 |

## 2. Classification reconciliation
**Scale (one meaning each, used in all three handoffs):**
| Label | Meaning | Who can set it |
|---|---|---|
| **CLIENT-APPROVED (CA)** | in the client's v1 brief or confirmed by the client (GDD §0.1) | client only |
| **DIRECTOR-APPROVED** | the director decided; applies beyond VS-1 unless stated; not a client decision | director |
| **DIRECTOR-APPROVED FOR VS-1** | director approval limited to the VS-1 playtest build; stays PROPOSED for the product | director |
| **PROPOSED (P)** | a design value or rule awaiting approval; may be used as a build default only when the handoff says so | DES/ENG/ART propose |
| **TBD** | unresolved, no default may be invented | owner named |
| **TECHNICAL REQUIREMENT (TR)** | engineering constraint, not a gameplay rule | ENG |
Implementation status is a **separate** axis (§3); approval never implies built, and built never implies approved.

**Reconciled classification of the main items (checked against `decisions.md`):**
| Item | Class | Source |
|---|---|---|
| Taming prices ₱300/600/1,500, ₱300 initial Beast, harvest L10/L30, BC/BE, 10 % fee and ₱1,000 minimum, HIRAYA NETWORK 5/1/1/1/0.5/0.5, no Tamer EXP, 12 elements, card combat, activated capsule, Healing Potion 500 BC | CA | GDD §0.1 |
| Recovery location name "Trainer Center" | **CA (D-16) and director-renamed "Tamer Center" (D-ART-038): CONFLICT, see §10** | D-16; D-ART-038; KI-ART-005 |
| VS-1 formation (3 positions, 3 active, party 6, free formation, lock at confirmation, Switch to same position, no Reposition) | DIRECTOR-APPROVED FOR VS-1 | D-DES-035, D-DES-036 |
| Encounter lifecycle, cancellation returns Pending, expiry rules, U2/U6 copy | DIRECTOR-APPROVED FOR VS-1 | D-DES-037, D-DES-038 |
| Staged formation ladder (Stage 0/1/2) | DIRECTOR-APPROVED **IN PRINCIPLE, NOT IN FORCE** | D-DES-031 |
| 3×3 battlefield | NOT approved (study only) | D-DES-030/031 |
| NPC `player_party_cap` 3; Warden L7 | DIRECTOR-APPROVED FOR VS-1 | D-DES-016, D-DES-024 |
| Reward structure for BC (per-battle, one-time, damping) | DIRECTOR-APPROVED (structure only); **amounts PROPOSED** | D-DES-014 |
| BC amounts, capsule 100 BC, starter kit | PROPOSED, **DD-1 on HOLD** | D-DES-040 |
| Sprigdeer 44/10/9/10, Leaf Dart cost 2/power 14, guided first fight, first six encounters at L2–3 | DIRECTOR-APPROVED FOR VS-1, simulation-validated only | D-DES-041 |
| Warden hint "around Level 7" | provisional (director), subject to final sweep | D-DES-041 |
| Loaner Beasts / scaled Tamers | PROPOSED, **not approved** | D-DES-042 |
| Redmi 14C as primary physical device | DIRECTOR-CONFIRMED | D-DES-034 |
| Readability floors 1.2/1.5 cm, overlap limit 25 % | PROPOSED, unmeasured | `battlefield_scale.md` |
| Static battlers + reusable effects | DIRECTOR-APPROVED (production method) | D-ART-014/015 |
| Card art Option A (0 credits), card dock layout | Option A DIRECTOR-APPROVED as baseline (D-ART-039); dock layout PROPOSED | H-ART-0084 |
| Combat rule numbers not in the GDD CA list (damage variance, AP numbers, capture clamp, etc.) | PROPOSED, in `data/combat/params.json` | CR-xx |
| Quest system | HELD (later), director | D-DES-023 |
| Audio | TBD (DD-6) | |
| DD-3, DD-4, DD-5, DD-6 | awaiting director; **no answer on record** | D-DES-039 |
**Mis-classification risks I found:** (1) `departments/*.md` and several design files still call the formation "free" without saying "VS-1 only"; (2) KI-ART-005 treats "Trainer Center" as CA while D-ART-038 treats "Tamer Center" as decided; (3) the ART readiness docs sometimes say "approved" for items that the director approved only as a direction (e.g., background A, D-ART-027). I changed none of them.

## 3. Readiness taxonomy: defined, produced, integrated, playtest-ready
| Stage | Meaning | Evidence required |
|---|---|---|
| **Content-defined** | the rule/data/spec exists in an owned authoritative file and passes the validator | file + validator |
| **Content-produced** | the final-form asset exists (art, text, audio) | file in repo, `validate:assets` for art |
| **Integrated** | the build loads and shows/uses it end to end | test or recording with commit |
| **Playtest-ready** | integrated, device-checked, hint/telemetry in place, accepted by the acceptance checklist, director sign-off | checklist PASS + sign-off |
Current state by item (DES judgement from the evidence named; ENG and ART should correct anything they know better):
| Item | Defined | Produced | Integrated | Playtest-ready |
|---|---|---|---|---|
| 8 Beasts (data) | yes | art: battler/portrait/card for 01–08 reported by ART (`validate:assets` not re-run by DES, B-2) | server yes; client: placeholder world + battle; battler art shown for the two prototype Beasts only (R-ART-010, to confirm with ENG) | no |
| 25 cards | yes | card art Option A (layout only); dock proposal | server yes; card dock not built | no |
| 3 habitats and pools | yes | no environment art (ART plan only) | server encounter code built; client placeholder | no |
| 4 NPC Tamers, 2 POIs, region | yes (data); tile layout N3 not done | no | server built; client placeholder world | no |
| Tamer Center (screen, recovery, shop) | yes (ux spec); shop needs DD-1 | no | server recovery built; no screen (KI-ENG-028) | no |
| Formation and pre-battle | yes (DIR) | UI direction only | server done, client built and hosted in a placeholder scene; device not tested | no |
| Guided first fight, early band | yes (spec D-DES-041) | n/a | **not built** (KI-DES-048) | no |
| BC rewards, capsule shop, starter kit | proposed, DD-1 hold | n/a | **not built**, no schema | no |
| Hint cards H1–H12 | yes (text) | n/a | not built | no |
| Reason texts | 11 + network applied; 25 codes proposed in §4 | n/a | 11 applied (D-ENG-047) | no |
| Telemetry, seeded accounts | spec (R-DES-009) | n/a | not built | no |
| Android/Redmi 14C evidence | n/a | n/a | APK built, not run on a device | no |
**Playtest-ready count today: 0 of 12.** The acceptance checklist (52 rows): 12 PASS, 29 OPEN, 8 BLOCKED, 2 PARTIAL, 1 FAIL; 28 rows are ENG-owned.

## 4. R-ENG-016 and the other ENG design questions
### 4.1 R-ENG-016: exact player-facing wording (DES proposes; class I final English; none applied)
Rules: plain, no blame, at most about 60 characters, no technical code, no hidden-rule leaks. `{t}` = time left when the server provides `retryAtMs` (format "2 h 5 min" / "40 min"). Localisation is separate (Filipino wording is TBD with a native reviewer).
| Group | Code | Text | Meaning checked in source |
|---|---|---|---|
| Movement | `blocked` | "You can't go that way." | region `blocked` rectangle |
| | `occupied` | "Someone is standing there." | tile occupied |
| | `out_of_bounds` | "That is the edge of the map." | outside region size |
| | `not_adjacent` | "Move one step at a time." | step not 1 tile |
| | `locked` | "This Tamer isn't ready to battle you yet." | NPC requires a flag |
| | `done` | "You have already beaten this Tamer." | rematch mode `once` |
| | `cooldown` | "This Tamer will battle you again in {t}." (no time: "…again later.") | 24 h rematch |
| | `gated` | "This way is closed for now." | gate flag not set |
| World | `in_battle` | "Finish your current battle first." | battle or setup open |
| | `too_far` | "Move closer first." | not within reach, or other region |
| | `no_tamer` | "Create your Tamer first." | no Tamer |
| | `no_beasts` | "You need a healthy, tamed Beast first." | empty party |
| | `npc_unavailable` | "This Tamer can't battle right now." | when no reason detail is shown |
| | `poi_unavailable` | "There is nothing to find here right now." | |
| | `unknown_npc` | "That Tamer isn't here." | no data |
| | `unknown_poi` | "There is nothing here." | no data |
| | `unknown_region` | "This area isn't available. Try again later." | server data error (500) |
| Battle | `battle_in_progress` | "Finish your current battle or encounter first." | one battle per account |
| | `battle_not_started` | "Confirm your formation to start the battle." | status setup |
| | `battle_over` | "This battle has ended." | |
| | `not_your_turn` | "It's not your turn." | |
| | `invalid_battle` | "This battle can't be started. Try again." | bad configuration |
| | `not_supported` | "That isn't available in this test build." | PvP/overworld off |
| Client | `unknown_position` | "That position can't be used." | client sent a bad key |
| Fallback | `beast_not_ready` (species name missing) | "That Beast can't be placed: it is fainted or resting." | |
Approved line stays for `beast_not_ready` with a name: "{A} can't be placed: it is fainted or resting." (D-ENG-047). **Open:** `{A}` still shows "Beast Ph 02" until names are used (F1/KI-DES-040/F-4).
### 4.2 Other ENG-addressed items (status from evidence)
| ID | Question | DES position | State |
|---|---|---|---|
| R-ENG-002 | one sample beast/card/habitat | all 8 Beasts, 25 cards, 3 habitats exist and validate | **answered**; ENG may close |
| R-ENG-004 | economy field names | delivered, acked in design.md log | **closed** |
| R-ENG-005 | blocked-name list; Tamer option ids; start region | start region `region_ph_01`, spawn [48,51] exists in data; **option ids** DES proposes from the approved counts (`vs1_art_counts.md`, P): `body_ph_01..02`, `hair_ph_01..03`, `outfit_ph_01..02`, `skin_ph_01..06`, `haircolor_ph_01..06`; **blocked-name list: NOT written.** I will not invent a profanity/slur list; it needs an established list reviewed by a native Filipino and English speaker `[VERIFY]` | **partly answered; list unresolved (reason stated)**; director to say who supplies it |
| R-ENG-006 | starter species data; is one purchased starter per account right? | data exists (`"starter": true` on 01–03); the question of one purchased starter per account is the client's (Q-B3, KI-03) | data **answered**; question stays open (client) |
| R-ENG-008 | 3×3 / party size | answered in D-DES-030/031/035: VS-1 = 3 active, party 6; 3×3 not approved | **answered**; ENG may close; see §7 |
| R-ENG-010 | VFX re-review | answered in D-DES-032; remaining: remaining-turn tick event (later) and badge size on a device (KI-ENG-031) | **mostly answered**; two items wait on devices |
| R-ENG-015 | battlefield pitch/stagger values | DES gives **requirements, not pixel values** (`battlefield_scale.md` A1–A6): at most 25 % of the smaller silhouette hidden, head and element feature visible, HP bar/row label/status chip never covered, draw order Front over Mid over Back, 48 dp tap area. The numeric pitch depends on device measurement (S1/S2) that does not exist yet, so DES cannot responsibly set a number. ENG/ART should propose a pitch and stagger and show that it meets A3.1–A3.5 with ART's overlap audit; DES verifies. Size classes: 01 S, 02 M, 03 M, 04 S, 05 M, 06 M, 07 L, 08 L (data `size_class`) | **unresolved by design; acceptance rule given** |
| R-ENG-016 | reason wording | §4.1 | **proposed, awaiting approval** |
| R-ENG-017 | living fixture scenarios | §6 | **proposed, awaiting approval** |
| R-ENG-009 | device names | director | open |

## 5. R-ART-001/004/005/008/009 and related
| ID | State | Answer / reason |
|---|---|---|
| R-ART-001, R-ART-004 | answered (H-ART-0009 acks) | ART's table still says open; ART to close |
| R-ART-005 (D-1…D-6) | **answered below; some items intentionally unresolved** | table below |
| R-ART-008 | answered below (wording) | needs director OK to write into the 8 briefs and the template |
| R-ART-009 | answered below (PROPOSED values) | needs director/ART review |
| R-ART-013/016/018/019/020/021/023 | answered earlier (D-DES-025/032/033/035/036/038/039) | ART to update its table |
**R-ART-005: D-1…D-6, with the authoritative source**
| Item | DES answer | Source | Unresolved because |
|---|---|---|---|
| D-1 region identity | one region, placeholder name "PH_Region One"; welcoming first region with three clearly different habitats and one gated cave; no lore | `world/vs1_region.md` §1, `vs1_content_package.md` §5 | the region's real name and mood board need the client/director; cultural references are not researched `[VERIFY]` (KI-DES-007) |
| D-2 encounter-zone look | per habitat: forest = enclosing canopy; river/lake = open water edge; cave = dark enclosed; defined in the content package habitat identities | `vs1_content_package.md` §5 | exact look is ART's, subject to the habitat banner and zone cue (acceptance H-3) |
| D-3 the 2 POIs | PH_Eel Pool (river, first-visit BC proposed), PH_Glimmer Hollow (cave, needs the open gate); fixed wild encounters | `vs1_region.md` §3, content package §5a, `data/pois/` | names are placeholders; descriptions are PROPOSED |
| D-4 placement | region 96×64 tiles; hub centre-south at about (48,12 on the design sketch; data spawn [48,51]); forest west, river east, cave north behind the Cave Gate; footbridge; Scout on the forest road, Angler on the footbridge, Prospector on the cave road, Warden before the gate | `vs1_region.md` §1, `data/regions/region_ph_01.json` | **tile-level layout N3 not done**; the design sketch (row 12) and the data spawn (row 51) use different y-axis conventions: ENG/DES must confirm (new finding, F-7) |
| D-5 settlement | one hub town, PH_Hub, with the Tamer Center exterior only and a shop counter; no other settlement; no interior (R-ART-004 answered) | `vs1_region.md` §4, `vs1_art_counts.md` | none |
| D-6 lore traces | **none in VS-1**; ART must not invent history; DES agrees with ART's assumption | this report | none |
| habitat ids | `hab_dense_forest`, `hab_river_lake`, `hab_cave` (stable) | `data/habitats/` | none |
**R-ART-008 exact wording DES proposes for every brief's "Must not resemble" field and the template:** "'Must not resemble' means avoid generic mascot styling and copies of existing creatures. It does not mean the Beast must look realistic. Charming, expressive faces are wanted." Not applied (needs the director's yes; the template sits in `departments/DESIGN.md` §7, which DES does not own).
**R-ART-009 combat personality (PROPOSED; derived from each brief's personality text, ART may adjust; duplicates are unavoidable with 7 labels for 8 Beasts):**
| Beast | Personality | Visible combat features (from the brief's idle/attack text) |
|---|---|---|
| 01 Sprigdeer | agile | quick hop on attack, alert ears forward, leaf crest flares when casting |
| 02 Mudhorn | territorial | head lowered, planted stance, hoof stamp before the charge |
| 03 Hoodfang | aggressive | hood flares, coiled lunge, droplets at the mouth |
| 04 Sailback | agile | sprint-and-snap, sail ripples and stiffens |
| 05 Sparkeel | cunning | coiling posture, sparks gather before the strike |
| 06 Scalewall | defensive | plates tighten, low braced stance, shield flare on hit |
| 07 Glimmerbat | mysterious | hangs back, hover pulse, crystal glints before a swoop |
| 08 Stinkbloom | defensive | faceless: personality is shown by petal posture (open and lifted when relaxed, clenched and lowered when guarding), haze density (thin when lazy, thicker when threatened) and vine tension; no face is required |
These do not change any combat stat or rule (personality is presentation only). Not written into the briefs (needs approval).

## 6. R-ENG-017: living VFX regression fixture, DES scenario list (PROPOSED)
(1) **Keep from the frozen set (still matter):** Mudhorn vs Sprigdeer (starter pair and element advantage), capture fail then success (CR-16, single roll), a foe faints (faint presentation D-DES-036), statuses (Guard with Defend, Poison, Slow, Stun), Empower, Slow. **Retire for the current gameplay fixture:** two-wild capture, because the server creates single wild Beasts only (KI-DES-043); keep it as historical evidence only.
**Add (new scenarios, each with the rule it protects):**
| # | Scenario | Rule |
|---|---|---|
| N1 | guided first fight, three paths: Sprigdeer v Mudhorn L2, Mudhorn v Hoodfang L2, Hoodfang v Sprigdeer L2 (starters at L1) | D-DES-041, G3–G5 |
| N2 | retuned Sprigdeer: Leaf Dart costs 2 AP and hits for power 14; AP spend visible | D-DES-041 |
| N3 | formation: confirm, lock, same-position Switch accepted, Reposition refused | D-DES-035/036 |
| N4 | faint of an active Beast with a reserve: replacement into the same position | D-DES-035 |
| N5 | NPC Tamer 3 v 3: no capture, no flee offered | D-DES-016, CR-19 |
| N6 | defeat: all party fainted, no penalty | CR-19 |
| N7 | a card with a cooldown (Ground Stomp 1, Bloom Haze 1, Shock Coil 2, Iron Guard 2, Rune Boon 2) shows cooldown | `cards.md` |
| N8 | `guarded` and `defending` flags (Guard vs Defend cues distinct) | D-ENG-036, D-DES-032 |
| N9 | wild flee: failure then success (75 %) | CR-17 |
(2) **Android capture should use the living data for current device validation: DES agrees**, because device layout must be judged on the current game; this changes no rule. (3) **`vfx_demo` writes review output only to new directories, with provenance, never over existing evidence: DES agrees.** DES cannot decide ENG's file structure; these are scenario requirements only.

## 7. VS-1 formation (in force) versus future proposals
| Aspect | **VS-1 (in force, DIRECTOR-APPROVED FOR VS-1)** | Future proposal (**not in force**) |
|---|---|---|
| Positions | Front, Mid, Back; 1 Beast each | Stage 1: 2 per row; Stage 2: 3 per row (D-DES-031, approved in principle only) |
| Active per side | 3 | up to 6 / 9, only by later decision |
| Party / reserve | party 6, reserve up to 3 (D-DES-035) | unchanged until staged |
| Roles | none; free formation (no row roles) | unchanged |
| Targeting | Front → Mid → Back priority (CA); inside a row: n/a | Q-F2, Q-F3 unresolved |
| Changes in battle | Switch allowed, **same position only** (Q-FM1); no Reposition | open |
| Lock | at confirmation; cancel returns the same encounter to Pending (D-DES-037/038) | n/a |
| Scale | 0.8/0.64/0.52 depth cue only; floors 1.2/1.5 cm PROPOSED | scale per slots-per-row, re-derived per stage (A6) |
| 3×3 mockups | study only | not approved |
**ENG instruction:** keep slot counts data-driven where cheap, but build and test only Stage 0. ART instruction: 3×3 artwork is a stress test, not production.

## 8. Static-battler reconciliation in DES-owned documents and data (PROPOSED edits, none applied)
| Where | Stale content | Proposed edit | Blocker |
|---|---|---|---|
| `design/beast_briefs/beast_ph_01…08.md` | "Combat role and preferred row"; "Personality & motion: clips are exactly idle, attack, cast, hit, faint, capture", "bone-local" lunges | drop "preferred row" (no row roles); say these are presentation events played by static battler plus shared effects (D-ART-015); add personality (§5) and the R-ART-008 sentence | director yes |
| `design/vs1_roster.md` | "Preferred row" column (already marked "only a suggestion", line 18) | remove the column or rename "suggested role note" | director yes |
| `design/world/vs1_art_counts.md` lines 15, 35 | "8 Beasts (rig, 6 clips, portrait, card)", accessory layer in the rig | "8 Beasts (static battler, portrait, card)" | director yes |
| `design/cards.md` Clip column | `cast`/`attack` | stays valid as the VFX family selector; add note | none |
| `design/SESSION_HANDOFF.md`, `formation_3x3_evaluation.md` | one rig mention each | reword | none |
| GDD §14.3 (line 711) | "Production (P, D-18): painted cutout rig; clips…" | amend to static battlers + reusable effects (change log entry) | director yes (GDD edit) |
| `data/beasts/*.json` `art.rig` field | `"rig": "beast_ph_0N__rig"` | cannot change: `beast.schema.json` (ENG) requires `art.rig` and the validator expects rig files (R-ART-011 open, 8 warnings) | **ENG schema change first** |
| `departments/ART.md` (lines 18, 28, 48, 64, 73), `ENGINEERING.md` 47, `TECHNICAL_ARCHITECTURE.md` 101 | rig pipeline | owners update | not DES-owned |
New finding F-7 (y-axis): see §5 D-4.

## 9. "Tamer Center" terminology
**Conflict:** D-16 (CLIENT-APPROVED) keeps "Trainer Center" and withdrew the rename. D-ART-038 (director, 2026-12-21) renames it **Tamer Center**, ART display text updated, identifiers stable (`trainer_center`), and tells DES/ENG to update GDD, data and code strings. KI-ART-005 records that the client has not confirmed. GDD §8 and the glossary call it "Trainer Center (v1 name, CA)".
**DES proposes (director to choose):**
| Option | Effect |
|---|---|
| **A (recommended)** | Use **"Tamer Center"** for all player-facing text and DES documents; keep the identifier `trainer_center` and the CA note "client v1 name: Trainer Center" in GDD §8 until the client confirms; ask the client (new question, can ride with Q-FM6) |
| B | Keep "Trainer Center" until the client confirms (D-16 stays authoritative); ART's text then differs from DES/ENG |
**Places that need updating if A is approved (none changed now):** GDD (5 mentions); DES files (about 20, e.g. `vs1_first_session.md` H8, `ux/trainer_center.md`, `vs1_region.md`, `vs1_content_package.md`); `data/habitats/hab_dense_forest.json` description (DES data); ENG strings in `server/packages/collection/src/recovery.ts` and `client/src/net/api_client.gd` (ENG-owned; display strings only, not identifiers); `data/_schema/economy.schema.json` text (ENG).

## 10. First session, starter balance, Tamer progression, acceptance criteria
**First session** (`vs1_first_session.md`): content defined for H1–H12, H3b added; nothing built (S-2 OPEN). Needed changes already decided: H10 reads "Level 7" (provisional); H9 stays "bring 3 of your own" **until KI-DES-044 is decided**; H8 and others carry the terminology question (§9); F1 (species names instead of ids, F-4 FAIL) is the largest first-impression defect and is ENG's. The guided first fight and early band are specified (D-DES-041) but have no ENG task yet.
**Starter balance:** a first win within the first three encounters was 3 % for Sprigdeer before the retune, is 41 % with the retune alone, and 100 % only with the guided fight, which is not built (`balance/out/final_A.md`, `final_B.md`). All numbers are engine simulations with AI players: **simulation-validated only, no human data.** Known side effects: Mudhorn loses to wild Sprigdeer at every equal level; every Tamer is 4–15 points easier at equal level; Prospector is easy at L8 (KI-DES-047).
**Tamer progression:** without owning three battle-ready Beasts no Tamer can be beaten at its level (KI-DES-044); loaners/scaling are **not approved**; recommendation L4 stands in `tamer_gate_comparison.md`. Until decided the first-session text and acceptance S-1 ("first Tamer without staff help") cannot pass for a free player.
**Content acceptance** (`vs1_content_acceptance.md`): 52 rows (12 PASS, 29 OPEN, 8 BLOCKED, 2 PARTIAL, 1 FAIL). DES-owned rows: C-1…C-3, C-6, B-1, B-6, N-4, E-1 (item data), A-9, L-2, L-3, F-1. **Missing criteria I found:** (1) no row for the guided first fight, early band and starter kit acceptance tests (they are in `guided_first_battle_spec.md` §2 but not in the checklist); (2) no row for the Tamer-gate access rule; (3) no definition of "playtest-ready" sign-off (§3 above proposes one); (4) no row for hint-card build; (5) no row for the terminology change. DES proposes adding rows G-1…G-3 (guided fight, early band, starter kit), T-3 (Tamer gate access), T-4 (terminology), S-4 (sign-off) when the director approves the structure.

## 11. Handoff migration (proposed, not performed)
Drafts: `documentation/handoff/des/status.md`, `des_to_eng.md`, `des_to_art.md`. They **link** to authoritative files and keep all IDs; they do not copy specifications. Each open item has an ID, a status, an approval class (separate from implementation status), a source and a "needs from receiver" column. The old `design.md` stays as the historical log and is not edited or deleted. `check_handoff` (ENG tool) does not know the new paths; **ENG must update `tools/check_handoff` ownership paths and the README rules before the migration is committed** (ENG-owned; DES asks, does not edit).

## 12. Decisions requiring the director
| ID | Decision | DES recommendation |
|---|---|---|
| DR-1 | Approve the readiness taxonomy (§3) and the class scale (§2) for all three departments | approve |
| DR-2 | Tamer Center vs Trainer Center (§9) | A |
| DR-3 | Approve R-ENG-016 wording (§4.1) for ENG to apply | approve |
| DR-4 | Approve R-ENG-017 scenario list (§6) | approve |
| DR-5 | Approve the personalities (§5) and the R-ART-008 sentence; allow DES to write them into the briefs | approve |
| DR-6 | Approve the static-battler edits to DES documents and GDD §14.3 (§8) and ask ENG for the schema change | approve |
| DR-7 | Who supplies the blocked-name list (R-ENG-005) | director names the source/reviewer |
| DR-8 | KI-DES-044 (Tamer gate: L4/L2/L5 or reject) | L4 |
| DR-9 | DD-1 (hold), DD-3…DD-6 | answer or keep holding |
| DR-10 | Handoff structure and ENG's `check_handoff` update | approve after ENG confirms the tool change |
| DR-11 | Y-axis convention for region maps (F-7) | ENG and DES confirm in writing |
**What I did not verify:** server behaviour of any approved rule in a running game, the art files themselves, the CI status of any commit after 1134f38.
