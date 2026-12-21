# Game Design (DES): progress report to date

Date: 2026-12-21. Owner: DES session (branch `claude/stoic-bohr-s18sby`, merged into `main` after every task, D-DES-006). Status labels: **CA** CLIENT-APPROVED · **P** PROPOSED · **TBD**. All balance numbers come from the DES prototype sim (`balance/proto_sim.py`) or ENG's `tools/balance_sim`; none from human play.

## 1. Where things stand
| Area | State |
|---|---|
| Client-approved rules | preserved exactly; no CA value changed; no conversion rate invented (`be_to_php` and the four referral fields stay `null`) |
| Data written | 8 Beasts, 25 cards, 6 statuses, 12-element attack table, economy/SKUs/items, combat params, 3 habitats; `data/npcs` and `data/pois` (ENG transcribed, DES owns) |
| Validator | `npm run validate:data`: 61 files, 0 errors, 5 intended warnings (unset economy values) |
| Design documents | combat, elements, cards, economy, roster, progression, region, UX (9 screens), quests, playtest |
| Playable evidence | engine sweeps for NPC and challenger balance; no human playtest yet |
| Biggest blockers | client answers (Q-E1, Q-E2, Q-C1, Q-W1, Q-B4, Q-C2), ENG schemas for BC rewards (R-DES-007), `item_capsule` and a capsule source |

## 2. Task log (DES-001 … DES-013)
| Task | What was delivered | Key files |
|---|---|---|
| DES-002 | client question log with options, recommendation and interim for every GDD §19 item; Q-P2 added | `client_questions.md` |
| DES-004 | combat rules spec CR-01…CR-23 (damage order, targeting, AP, capture, EXP, defeat, test vectors) | `combat_rules.md` |
| DES-001 | element table with the nine inconsistencies resolved as PROPOSED fixes (E1–E9) | `elements.md`, `data/elements/` |
| DES-003 | economy config, every CA value exact (taming, harvest, withdrawal, referral) | `economy_config.md`, `data/economy|skus|items/` |
| DES-005 | VS-1 roster (8 species), 8 Beast briefs for ART, art counts, source notes | `vs1_roster.md`, `beast_briefs/`, `world/vs1_art_counts.md`, `data/_sources.md` |
| DES-006 | 24 cards + Basic Attack, 6 statuses, cost-to-power curve | `cards.md`, `data/cards|statuses/` |
| DES-007 | species stats, EXP curve, `exp_yield`, prototype balance sim | `progression.md`, `balance/`, `data/beasts/`, `data/combat/` |
| Validation review (director directive) | six-item validation: EXP, EXP distribution, rarity, stalemates, level-gap farming, challengers; decision summary; economy impact; duration analysis | `progression_balance_review.md`, `progression_decision_summary.md`, `economy_progression_impact.md`, `combat_duration_analysis.md` |
| DES-008 phase 1 | BC reward structure (proportional to enemy level, gap damping, one-time rewards); approved | `bc_rewards_analysis.md` |
| DES-009 | region `region_ph_01`, 3 habitat data files, 2 discovery POIs, Trainer Center, 3 regular NPC Tamers and the regional challenger as full battle configurations; re-checked on the real engine | `world/vs1_region.md`, `data/habitats/`, `balance/npc/` |
| DES-010 | UX flows: Tamer creation and starter pick, capture, taming purchase, harvest, Trainer Center, Wallet | `ux/` |
| DES-012 | UX flows: purchase history, withdrawal (closed and open modes), referral dashboard | `ux/` |
| DES-011 | 6 main + 6 side + 1 repeatable quest; **design only, quest system deferred** | `quests/vs1_quests.md` |
| DES-013 | playtest plan, survey, desk test and report | `playtest/` |

## 3. Director decisions recorded
| ID | Decision |
|---|---|
| D-DES-006 | always merge to `main` after every task |
| D-DES-007 | update the ART and ENG handoffs ("From DES" blocks) after every task |
| D-DES-013 | keep the EXP formula; EXP rule A (survivors); rarity bonus kept for testing; round-40 only a candidate; no EXP level-gap scaling; challengers are complete battle configurations |
| D-DES-014 | BC reward structure approved (amounts still TBD) |
| D-DES-016 | NPC Tamer battles use `player_party_cap` 3 |
| D-DES-023 | quest system is built later |
| D-DES-024 | PH_Gate Warden is level 7 |
| (mid-task) | **Formation is free**: no row roles; every evaluation tests all formations |

PROPOSED decisions by DES: D-DES-001…005, 008…012, 015, 017…022 (see `documentation/decisions.md`).

## 4. Main findings
- **Pacing:** on-curve L1→L30 takes about 6.5–12 hours (3 active Beasts). The target hours to L30 is a director decision (KI-DES-015) because L30 harvest is a CA payout rate.
- **Fight length:** fights grow from 6.5 rounds (L1) to 25 rounds (L30) because HP outgrows card power (KI-DES-017). A round-40 limit with an HP% tie-break is only a candidate (KI-DES-012).
- **Determinism:** outcomes are near-deterministic and depend on formation (KI-DES-016). Bench depth is decisive: 3 Beasts vs 6 Beasts swings a challenger fight from 46 % to 100 %, hence the party cap of 3.
- **Warden (L7):** engine: player wins 33 % at L7, 57 % at L8, 79 % at L9. Reached after about 30 battles (≈ 1 hour, model). Level-sensitive (about 25 points per level).
- **Regular NPCs:** Scout 77–78 %, Angler 67–70 %, Prospector 61–73 % (engine, level parity).
- **Desk test:** found and fixed a rate-implying example in the withdrawal wireframe and a potion-text contradiction; the capsule source gap is open.

## 5. Open items
| Item | Needs |
|---|---|
| KI-DES-012, 015, 016, 017 | director decisions (round-40, L30 target, determinism, fight length) |
| KI-DES-018 | BC amounts, `bc_yield`, capsule price: ENG schema (R-DES-007) + playtest calibration |
| KI-DES-019 | cave wild level range 5–12 vs instant tier-10 harvest of captured L10+ Beasts: decision |
| KI-DES-021 | Warden formation/party-size sweeps at L7 not re-run; first-attempt 30–60 % needs the playtest |
| KI-DES-024 | playtest needs the full loop, telemetry (R-DES-009), seeded-account tool |
| KI-DES-025 | referral privacy and possible regulation of multi-level commissions: client and legal |
| KI-DES-026 | capsule source and potion-on-fainted-Beast rule |
| Client questions | all unanswered; first: Q-E2, Q-W1, Q-C1, Q-B4, Q-C2 |
| Requests to ENG | R-DES-005 (card clip), R-DES-007 (`bc_yield`, one-time rewards), R-DES-009 (telemetry); R-DES-008 (quest schema) on hold |

## 6. What has NOT been done
- No human playtest, no measured pacing, nothing run with real players.
- DES-008 phase 2 data (BC amounts, `bc_yield`, capsule price) is not written.
- No quest data or schema; the quest system is deferred.
- Wireframes are text only; no UI mock-ups.
- No translation (Filipino) of survey or UI text.
- `balance/proto_sim.py` is a DES prototype, not the authority; the real engine is `tools/balance_sim`.

## 7. Recommended next task
Re-run the Warden formation and party-size sweeps at L7 on the real engine, then DES-008 phase 2 once ENG delivers the reward schema. Highest value overall: get client answers to Q-E2, Q-W1, Q-C1, Q-B4 and Q-C2, and run the desk-test reading with one non-team person.

## 8. Where to read more
Start with `documentation/handoff/design.md` (state, requests, full log H-DES-0001…0028), then `documentation/decisions.md` (D-DES-*), `documentation/known_issues.md` (KI-DES-*), and `documentation/design/SESSION_HANDOFF.md`.
