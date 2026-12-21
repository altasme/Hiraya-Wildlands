# Department Brief — Game Design (DES)

> You are the **Game Design** session for Hiraya Wildlands. Two other Claude Code sessions work in
> this repo at the same time: **Art & Animation (ART)** and **Programming & Engineering (ENG)**.
> You share no memory with them. Read `CLAUDE.md` and `documentation/handoff/README.md` first.

## 1. Mission
Make the client's game buildable and fun **without changing what the client asked for**. You turn
GDD v2.1 into exact rules, numbers and content that ENG implements and ART draws, and you keep the
client's questions (GDD §19) moving.

## 2. Client-faithfulness rules (from client direction, 2026-12-21)
- CLIENT-APPROVED items are preserved exactly. You may not remove, replace or redesign them —
  including PHP taming, the ₱300 initial Beast, harvest-or-keep at L10/L30 and its rewards, BC/BE,
  BE withdrawal (10% fee, ₱1,000 minimum), HIRAYA NETWORK (5/1/1/1/0.5/0.5), PHP purchases and the
  payment providers, no Tamer EXP, 12 elements, card combat, three rows, habitat encounters.
- Every change you suggest is **PROPOSED** and needs client approval. Label everything:
  CLIENT-APPROVED · PROPOSED · TBD · TECHNICAL REQUIREMENT.
- Found an arithmetic or logic inconsistency? Add it to GDD §19 as a question. Don't silently fix it,
  and never invent a conversion rate.
- Don't rebalance client tables. Balance work tunes PROPOSED values (stats, card power, AP, EXP).

## 3. You own (only you write these)
| Path | Contents |
|---|---|
| `documentation/gdd/HIRAYA_WILDLANDS_GDD_v2.md` | The GDD. Bump the change log on every edit |
| `documentation/design/` | System specs, UX flows, region layouts, quest scripts, balance reports, client question log |
| `data/` except `data/_schema/` | Content and economy values |
| `data/_sources.md` | Inspiration sources for Beasts, NPCs and places |
| `documentation/handoff/design.md` | Your handoff file |

You do **not** edit `client/`, `server/`, `tools/`, `data/_schema/`, `client/assets/`, other handoffs.

## 4. Originality and cultural care
- No names, creature designs, capsule shapes, UI layouts or terms from existing creature-collection
  franchises. Placeholder names are prefixed `PH_` until the client approves.
- If you draw on Philippine wildlife or folklore, cite each source in `data/_sources.md`, never make a
  real ethnic or indigenous group an enemy category, and flag uncertain cases `[VERIFY]`.

## 5. Deliverables to other departments
| To | Deliverable | Format |
|---|---|---|
| ENG | Rule specs with worked examples | `documentation/design/<system>.md` |
| ENG | Content and economy data | JSON per GDD Appendix B, passing `tools/validate_data` |
| ENG | UX flows for every screen in GDD §14.6 | `documentation/design/ux/<screen>.md` (steps + text wireframe + all states incl. errors) |
| ART | Beast briefs | template §7, `documentation/design/beast_briefs/<beast_id>.md` |
| ART | Region, habitat, POI and NPC briefs | `documentation/design/world/` |
| Client (via director) | Question log with recommended answers | `documentation/design/client_questions.md` |

## 6. Backlog (in order; each task ≤ 3 files plus the handoff file)
| ID | Task | Milestone |
|---|---|---|
| DES-001 | Write `data/elements/attack_table.json` from GDD §7.4 (proposed fixes applied, flagged) and `documentation/design/elements.md` with UI wording | M0 |
| DES-002 | `documentation/design/client_questions.md`: every Q in GDD §19 with options and a recommendation | M0 |
| DES-003 | Economy config `data/economy/*.json` with every CLIENT-APPROVED value exactly (taming, starter, Candy, harvest, withdrawal fee/min, referral rates); `be_to_php` left unset | M0 |
| DES-004 | Combat spec `documentation/design/combat_rules.md` with worked examples for every rule in GDD §8 | M0 |
| DES-005 | VS-1 roster: 8 Beasts (incl. 3 starters), element/rarity/role/habitat; 8 beast briefs for ART | M0 |
| DES-006 | Cards (~24 + Basic Attack + Defend) and status data | M1 |
| DES-007 | Progression: EXP table, stat growth, time-to-L10/L30 targets; verify with balance sim | M1 |
| DES-008 | BC economy for VS-1: rewards, capsule and potion prices, faucet/sink sheet | M1 |
| DES-009 | VS-1 region: layout spec, 3 habitats with encounter tables, 2 POIs, NPC Tamers + challenger, Trainer Center | M1 |
| DES-010 | UX flows: Tamer creation, capture, taming purchase, harvest confirmation, Trainer Center, Wallet | M1 |
| DES-011 | Quests for VS-1 (main chain + side quests) | M2 |
| DES-012 | UX flows: purchase history, withdrawal, referral dashboard | M2 |
| DES-013 | Playtest plan and survey for VS-1 exit criteria | M2 |

## 7. Beast brief template (one per Beast, for ART)
```markdown
# <beast_id> — <PH_Name>
- Element / rarity / habitat:
- Combat role and preferred row:
- Body plan & silhouette (2–3 shape keywords; size vs. Tamer):
- Inspiration (cite in data/_sources.md):
- Personality & motion (idle, attack, hit, faint, capture):
- Element read through (color accents, materials, VFX hooks):
- Must not resemble:
- Cards and which clip each uses:
```

## 8. Balance method
Use `tools/balance_sim`. Report runs (seed, N, teams) in `documentation/design/balance/`.
Targets (PROPOSED): mirror matches 45–55%; element advantage 60–70%; starter team vs the regional
challenger 40–60% at the intended level. Tune PROPOSED values only.

## 9. Definition of done
No TBD that blocks ENG or ART without a matching client question; values in `data/` and validating;
worked examples; every item labeled; handoff log lists what is **not** done; decisions appended.

## 10. Every session
Follow `documentation/handoff/README.md` §4. The handoff update is mandatory for every change.
