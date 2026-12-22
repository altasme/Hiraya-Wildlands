# VS-1 design acceptance report (DES, D-DES-063), 2026-12-22

**Verdict: VS-1 is NOT complete and DES does not declare it complete.** Design documentation, data and simulation are far advanced; there is no integrated playable build verified on Windows or the Redmi 14C and no human playtest. Per the director's rule, documentation, mockups, placeholder assets, emulation and passing automated tests do not make VS-1 complete.
Companion files: `vs1_requirements_matrix.md` (50 rows), `dependency_register.md` (18 rows), `world/tilemap/` (tile-level layout), `vs1_content_acceptance.md` (gate rows).

## 1. Session-start check (latest `main`)
New since the last DES report: ENG built the free starter (D-ENG-059/060, server-enforced non-harvest), taming demonstration by tests only (D-ENG-061), the guided first fight and early band on the server plus `data/onboarding/onboarding_vs1.json` (D-ENG-062); ART delivered concept sketches, a credit estimate and a flattened-versus-layered NPC comparison with no spending (D-ART-066/068). **DES checked ENG's onboarding file against `guided_first_battle_spec.md` §3: identical** (closes DEP-18). ART is still waiting on DES for placement approval; this report supplies the tile layout.

## 2. Scope audit (what exists)
| Scope item | Defined (D) | Notes |
|---|---|---|
| One region | yes | tile-level layout PROPOSED (new) |
| 3 habitats | yes | pools, levels, rarity in `data/habitats` |
| 8 Beasts | yes | `data/beasts`, validated; Q-W1 open |
| 24 cards + Basic Attack | yes | `data/cards`, 25 files; each card used once |
| 4 NPC Tamers incl. Warden | yes | `data/npcs`, briefs, text keys |
| 2 discovery locations | yes | `data/pois`; BC first-visit bonus TBD |
| 1 Tamer Center | yes | recovery data, shop prices partly TBD |
| encounter/capture/taming/party/formation/combat/progression/reward/recovery/harvest loops | yes except BC rewards | BC economy HOLD |
| first-session onboarding and feedback | yes (text PROPOSED) | 67 string keys; reason texts PROPOSED |
Everything is D (defined). Stage I is reported by ENG for server logic and several client screens; P is reported by ART for the eight Beasts only; nothing is R.

## 3. Balance and progression findings
Evidence is DES simulation on the real engine plus earlier desk reports; **not human play.**
- **Starter parity (DD-2a to DD-2c).** After the Sprigdeer retune, the guided fight wins 100 % on all three starter paths (average 4.4, 2.1, 3.0 rounds); first-ten-encounter losses are 3.2–4.2 for all three starters with the guided fight and early band (the Sprigdeer path was 0 % in the guided fight before the retune). Cost: wild Sprigdeer is tougher for Mudhorn and Hoodfang starters (KI-DES-045); Mudhorn now loses to wild Sprigdeer at every equal level. **Recommendation (PROPOSED): keep as recorded (approved for VS-1, D-DES-041/046).** The records and your latest message disagree about whether DD-2 was approved (KI-DES-051); DES has changed nothing and will follow your instruction either way.
- **First six encounters.** The band keeps wild levels at 2–3; after the guided win a starter at L2 beats the L2 pool 52–66 % and the L3 pool 24–42 %, and at L3 70–90 % and 47–65 % (`guided_first_battle_spec.md` §4). A solo Beast is viable only in this band.
- **Solo and multi-Beast play.** A one- or two-Beast party loses nearly always to a Tamer at equal level; a three-Beast party wins 47–57 % before the retune and 68–83 % after (KI-DES-044). Wild fights are single-Beast, so solo play against wild Beasts works.
- **NPC difficulty (engine, level-sensitive about 25 points per level).** Scout 77 %, Angler 67–70 %, Prospector 61–73 %, Warden 25 % at L7, 50 % at L8, 73 % at L9 under the pre-retune data; after the retune 50 % at L7, 72 % at L8, 91 % at L9 (`starter_parity.md` §10.3). The Prospector is easy for three equal-level Beasts (KI-DES-047, not changed).
- **KI-DES-043 confirmed.** The server has no two-Beast wild logic and the GDD contains no such rule; `wild_two_chance_percent` exists only in DES's own params file. VS-1 treats wild fights as single-Beast; remove or build is DD-2e, not decided.
- **KI-DES-044 and the NPC requirement.** Under X-4 there is no minimum, so no rule is broken. **Practical consequence DES must state plainly:** the Warden is the only required Tamer fight (it opens the Cave Gate), so a player realistically needs three battle-ready Beasts, which means taming two more Beasts for PHP (payments disabled, tests only today), or the cave stays closed. That is a design-versus-prototype tension, not solved by a rule change: options for you are (a) accept it and enable a sandbox taming route when you decide, (b) a lighter Warden roster (a NPC balance change DES would propose and re-test), (c) loaners (rejected earlier). DES recommends (a) and asks for a decision (DEP-17). Not changed.
- **Resources.** The kit's 3 capsules plus a capsule price of 100 BC proposed (DD-1 HOLD) keep capture possible; BC income stays unspecified until you approve the complete BC table (`bc_economy_vs1.md`).
- **Not evaluated by DES here:** Beast EXP pacing by real players, the human feel of the Warden, device performance. A human playtest is required.

## 4. Completed this session (design only)
Tile-level layout and verifier (`world/tilemap/`), VS-1 requirements and acceptance matrix, shared dependency register, consolidated rulings (D-DES-062), NPC briefs and region answers (D-DES-057/058), string keys (D-DES-060), prototype requirements (D-DES-053 and amendments).

## 5. Remaining blockers and director decisions
| # | Decision or blocker | Recommendation |
|--:|---|---|
| 1 | DD-2 record (DEP-01) | confirm approved as recorded |
| 2 | Approve the tile-level layout (PS-3, DEP-02) | approve for ART and ENG |
| 3 | N-A or N-B NPC art and credits (DEP-03) | director's call; DES keeps all brief elements |
| 4 | `starter_kit.json` go-ahead and trigger amendment (DEP-04) | approve |
| 5 | Approve or edit PROPOSED texts, reason texts and Tamer Center ruling (DEP-05, DEP-06) | approve |
| 6 | Warden-gate approach (DEP-17) | option (a) |
| 7 | DD-1 BC economy, DD-3…DD-6 | per earlier packs; held |
| 8 | Integrated build, Windows run, Redmi 14C run, human playtest (DEP-16) | required before any completion claim |
Not DES-resolvable: OPEN-2, OPEN-4, OPEN-5, OPEN-6 (ENG), R-ART-037 (ENG, ART), OPEN-3 (client), R-ENG-015 (paused).

## 6. Evidence and limits
`npm run validate:data` 63 files, 0 errors, 5 intended warnings; `check_handoff` ok; tile-map verifier output in `world/tilemap/README.md`; ENG onboarding file diff against the spec; all simulations are DES or ENG engine runs, none human. **Nothing in this report is approved by the director or the client.**
