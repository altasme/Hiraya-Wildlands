# VS-1 Roster — 8 Beast species

Owner: Game Design (DES). Task: DES-005a (roster). Briefs for ART: `documentation/design/beast_briefs/`
(DES-005b). Sources: `data/_sources.md`. Answers part of R-ART-001 and R-DES-003 (count).

**Status:** the roster (which species, elements, rarities, roles, habitats) is **PROPOSED** (GDD §2.2
says "8 species", P). Names are placeholders (`PH_`) until the client approves. Rarity prices and
harvest rewards are **CLIENT-APPROVED** values from GDD §4.5 / §6.4 and are quoted, not changed.
Every stat statement here is a *tendency* (Low / Mid / High); numbers come in DES-006/DES-007 and are
tuned with the balance sim.

## 1. IDs and names
`beast_ph_01` … `beast_ph_08` are the **permanent content IDs** (D-DES-008). They match what ART and
ENG already use for placeholders. IDs are never renamed (handoff README §1.5), so the approved name
can change without touching IDs, assets or saves; only `name` in data changes.

## 2. Roster
> **Formation is free (director, 2026-12-21):** the game has no row roles; players place Beasts in any row. "Preferred row" below and in the briefs is only a
> design/art hint (silhouette, default AI placement); it is **not a rule** and no test or balance value may assume it.

| ID | Placeholder name | Element | Rarity | Habitat | Role | Preferred row | Size class | Notes |
|---|---|---|---|---|---|---|---|---|
| `beast_ph_01` | PH_Sprigdeer | Flora | Common | Dense forest | Support | Mid | S | **Starter** |
| `beast_ph_02` | PH_Mudhorn | Terra | Common | Dense forest, Cave | Tank | Front | M | **Starter** |
| `beast_ph_03` | PH_Hoodfang | Venom | Common | Dense forest | Striker (damage over time) | Back | M | **Starter** |
| `beast_ph_04` | PH_Sailback | Aqua | Common | River/lake | Striker (fast) | Front | S | |
| `beast_ph_05` | PH_Sparkeel | Volt | Rare | River/lake | Controller | Mid | M | Habitat depends on **Q-W1** |
| `beast_ph_06` | PH_Scalewall | Mecha | Rare | Cave | Tank (defensive) | Front | M | |
| `beast_ph_07` | PH_Glimmerbat | Arcane | Epic | Cave (deep) + Discovery POI | Caster (bypass) | Back | L | Habitat depends on **Q-W1** |
| `beast_ph_08` | PH_Stinkbloom | Flora | Rare | Dense forest | Support (healer) | Mid | L | |

Rarity mix: 4 Common, 3 Rare, 1 Epic; no Mythic or Legendary in VS-1 (P). Roles are design labels
(P), not a client term.
Habitat coverage (3 habitats, GDD §2.2): forest 01, 02, 03, 08 · river/lake 04, 05 · cave 02, 06, 07.
Roles: 2 Tank, 2 Striker, 2 Support, 1 Controller, 1 Caster. Every row has at least one natural fit.

## 3. Why these choices (design rationale)
1. **Starters (D-23, Q-B1).** The three starter species (01, 02, 03) are Common, so the ₱300 initial
   price equals the Common taming price (CA, GDD §4.5). They form a **closed matchup cycle**:
   Venom → Flora → Terra → Venom, each +25% against the next and −20% against the previous
   (checked by script against GDD §7.4). No starter is strictly best, and the first battle teaches
   the element system.
2. **Starters are all forest Beasts**, so the guided first battle and the first habitat share one
   art set (one battle background, one encounter cue).
3. **Different silhouettes per row** so rows read at a glance: tall Front (02, 06), low Mid (01, 05, 08),
   Back with a wide or reared shape (03, 07). ART's silhouette test is 64 px; see each brief.
4. **Cost of art.** ART's estimate is about 33 generation operations per Beast and 6–14 rig parts.
   Every brief keeps the part count at 7–10, with no fur or scale detail that has to be separated,
   to protect the ₱8,300 art budget (KI-ART-003). This is a PROPOSED constraint, not a quality cut.
5. **Real wildlife only; no folklore creatures** in this roster (§6).

## 4. Stat and combat tendencies (PROPOSED; numbers in DES-006/007)
| ID | HP | ATK | DEF | SPD | Max AP | Card themes (3 per Beast, unlock L1 / L5 / L12) |
|---|---|---|---|---|---|---|
| 01 | Mid | Low | Mid | High | 6 | Flora attack; ally Guard; small heal |
| 02 | High | Mid | High | Low | 6 | Terra attack; Defend-style self Guard; taunt-like row pressure (card effect TBD in DES-006) |
| 03 | Low | High | Low | Mid | 6 | Venom attack applying Poison; ranged `row_back` attack; Empower self |
| 04 | Mid | Mid | Mid | High | 6 | Aqua attack; fast low-cost attack; Slow on target |
| 05 | Low | Mid | Low | High | 6 | Volt attack; Stun; Slow |
| 06 | Mid | Low | High | Low | 6 | Mecha attack; Guard self/ally; reflect-style card (effect TBD) |
| 07 | Low | High | Low | High | 6 | Arcane attack; `any` target (formation bypass); Empower ally |
| 08 | High | Low | Mid | Low | 6 | Flora attack; heal ally; heal all allies |

- **3 cards per Beast = 24 cards** (matches "~24", GDD §2.2). GDD §6.2 proposes unlocks at levels 1, 5,
  12 and 20; in VS-1 the level-20 slot stays empty. DES-006 decides whether to add a 4th card per Beast
  (= 32 cards, over the "~24" figure) — flagged, not decided.
- Basic Attack and Defend are always available and not counted (GDD §8.6).
- "TBD in DES-006" card effects are placeholders for the card designer, not rules.

## 5. Matchups inside the roster (computed from GDD §7.4)
Rows attack columns. 125 = +25%, 80 = −20%, 100 = neutral.
| Attacker \ Defender | Aqua | Arcane | Flora | Mecha | Terra | Venom | Volt |
|---|---:|---:|---:|---:|---:|---:|---:|
| Aqua | 100 | 100 | 80 | 125 | 125 | 80 | 80 |
| Arcane | 100 | 100 | 100 | 125 | 125 | 100 | 100 |
| Flora | 125 | 100 | 100 | 100 | 125 | 80 | 100 |
| Mecha | 80 | 80 | 100 | 100 | 100 | 100 | 125 |
| Terra | 80 | 80 | 80 | 100 | 100 | 125 | 125 |
| Venom | 125 | 100 | 125 | 100 | 80 | 100 | 100 |
| Volt | 125 | 100 | 100 | 80 | 80 | 100 | 100 |

**Findings (for the balance work in DES-007; no table was changed):**
1. **Arcane (07) has no counter in the roster.** Only Umbra beats Arcane (GDD §7.4), and Umbra isn't
   in VS-1. It is Epic and rare, so this is acceptable for the slice, but it should be tested in the
   sim and may justify a lower base-stat total for 07 (rarity lift is P, D-22).
2. **Aqua (04) is hit hard** by 3 roster elements (Flora, Venom, Volt) and beats only Mecha and
   Terra. A Common that is easy to counter is fine for a river habitat, but watch its win rate.
3. **Mecha (06) beats only Volt** and is resisted by Aqua and Arcane. Its role is defensive, so
   that suits it.
4. **Flora (01, 08) is weak to 4 elements** in the full table (GDD §7.4, Q-C1); inside the roster only
   Venom beats it.

## 6. Dependencies on client answers
| Item | Question | If the answer differs |
|---|---|---|
| 05 Volt in river/lake, 07 Arcane in cave | Q-W1 (D-25) | If D-25 is not approved, 05 and 07 become **Discovery-only** (POI encounters), keeping the 8 species and their art. 02/06/04/01/03/08 are unaffected |
| Element table | Q-C1 | The starter cycle uses only relationships stated in v1 (Venom strong vs Flora, Flora strong vs Terra, Terra strong vs Venom are all in v1's "strong against" lists), so it survives a "no" on any of E1–E9. The other matchups in §5 should be re-checked in the sim if a fix is rejected |
| Epic harvest reward | Q-E2 (12 BE vs ₱3,750) | 07 is the only Epic. Its L30 harvest uses the unresolved row, so an Epic L30 harvest in the sandbox shows the written value (12 BE) until answered |
| Roster size | R-DES-003 (ART quote) | If the art budget forces fewer than 8, ART raises a [CLIENT] item; DES would then drop in this order: 08, 06, 04 (keeps starters, a river and a cave Beast, and the Epic) |
| Initial Beast flow | Q-B1, Q-B3 | The starter trio is used by D-23; if Q-B1 chooses "guided capture" instead, 01–03 become ordinary forest Commons |

## 7. Taming and harvest values (quoted, CLIENT-APPROVED)
| Rarity | Species | Taming price | L10 harvest | L30 harvest |
|---|---|---:|---:|---:|
| Common | 01, 02, 03, 04 | ₱300 | 1 BE | 2 BE |
| Rare | 05, 06, 08 | ₱600 | 2 BE | 4 BE |
| Epic | 07 | ₱1,500 | 5 BE | 12 BE (**Q-E2**) |
The three starters' ₱300 initial price (CA) and the Common taming price are the same number; whether
they are the same purchase is Q-B1.

## 8. Not decided here
Stat numbers, card data and encounter weights (DES-006, DES-007, DES-009); BC rewards (DES-008);
capture base percentages (DES-006 data; tendencies only: Common high, Rare mid, Epic low); the
approved names (client).

## Change log
| Date | Change |
|---|---|
| 2026-12-21 | DES-005a: created |
