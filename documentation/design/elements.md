# Elements — Attack Table and UI Wording (DES-001)

Owner: Game Design (DES). Data: `data/elements/attack_table.json` (validated by `npm run validate:data`).
Rules that use it: `combat_rules.md` CR-09. GDD: §7.1–§7.5.

## 1. Status
| Item | Status |
|---|---|
| The 12 elements, and the +25% / −20% / neutral modifiers | **CLIENT-APPROVED** (GDD §7.1, §7.5, D-08) |
| The strong/weak relationships listed in v1 | **CLIENT-APPROVED**: every one is kept, none removed |
| Fixes E1–E9 (the missing reciprocal entries) | **PROPOSED** (D-07a), approved by the director **for development only** (D-DES-001); client approval pending, **Q-C1** |
| Reading "weak against" as the defender's view; −20% when the defender is strong against the attacker | **PROPOSED** (D-07) |
| UI wording in §5 | **PROPOSED** |
No other matchup was changed (D-DES-001).

## 2. How the table is read (D-07)
`matrix[attacker][defender]`, in percent, for the **card's element** (a card with element `none` is always 100):
1. Defender is in the attacker's *Strong Against* list → **125**.
2. Otherwise, attacker is in the defender's *Strong Against* list (the defender resists it) → **80**.
3. Otherwise → **100**.
Umbra and Lux list each other, so both directions are 125 (CA). Rule 1 comes first, so no pair can be both.
These are the only two mutual-strong pairs in the table: Umbra→Lux and Lux→Umbra.

## 3. The table (GDD §7.4, with E1–E9)
| Element | Strong Against (+25%) | Weak Against (they deal +25% to it) |
|---|---|---|
| Pyro (Fire) | Flora, Cryo | Aqua, Terra |
| Aqua (Water) | Pyro, Mecha, Terra | Volt, Flora, Venom |
| Terra (Earth) | Volt, Venom, Pyro | Aqua, Flora, Arcane |
| Volt (Electric) | Aqua, Aero | Terra, Mecha |
| Aero (Wind) | Venom, Flora | Volt, Cryo, Mecha |
| Cryo (Ice) | Aero, Flora | Pyro, Mecha |
| Umbra (Shadow) | Lux, Arcane | Lux |
| Lux (Light) | Umbra, Venom | Umbra |
| Arcane (Magic) | Mecha, Terra | Umbra |
| Venom (Toxic) | Flora, Aqua | Terra, Aero, Lux |
| Flora (Nature) | Aqua, Terra | Pyro, Cryo, Aero, Venom |
| Mecha (Metal) | Cryo, Aero, Volt | Aqua, Arcane |

### 3.1 Matrix (the data file)
Rows attack columns; 125 strong, 80 resisted, 100 neutral.
| Attacker \ Defender | Pyro | Aqua | Terra | Volt | Aero | Cryo | Umbra | Lux | Arcane | Venom | Flora | Mecha |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Pyro | 100 | 80 | 80 | 100 | 100 | 125 | 100 | 100 | 100 | 100 | 125 | 100 |
| Aqua | 125 | 100 | 125 | 80 | 100 | 100 | 100 | 100 | 100 | 80 | 80 | 125 |
| Terra | 125 | 80 | 100 | 125 | 100 | 100 | 100 | 100 | 80 | 125 | 80 | 100 |
| Volt | 100 | 125 | 80 | 100 | 125 | 100 | 100 | 100 | 100 | 100 | 100 | 80 |
| Aero | 100 | 100 | 100 | 80 | 100 | 80 | 100 | 100 | 100 | 125 | 125 | 80 |
| Cryo | 80 | 100 | 100 | 100 | 125 | 100 | 100 | 100 | 100 | 100 | 125 | 80 |
| Umbra | 100 | 100 | 100 | 100 | 100 | 100 | 100 | 125 | 125 | 100 | 100 | 100 |
| Lux | 100 | 100 | 100 | 100 | 100 | 100 | 125 | 100 | 100 | 125 | 100 | 100 |
| Arcane | 100 | 100 | 125 | 100 | 100 | 100 | 80 | 100 | 100 | 100 | 100 | 125 |
| Venom | 100 | 125 | 80 | 100 | 80 | 100 | 100 | 80 | 100 | 100 | 125 | 100 |
| Flora | 80 | 125 | 125 | 100 | 80 | 80 | 100 | 100 | 100 | 80 | 100 | 100 |
| Mecha | 100 | 80 | 100 | 125 | 125 | 125 | 100 | 100 | 80 | 100 | 100 | 100 |

## 4. Fixes E1–E9 and what a "no" from the client changes
Each fix adds the missing reciprocal entry to a v1 statement. If the client prefers the alternative (the v1
statement was the error), the two cells below become 100 and 100. Only the table cells change; no code does.
| Fix | v1 statement | With the fix (data now) | If the alternative is chosen |
|---|---|---|---|
| E1 | Aero strong vs Flora | Aero→Flora **125**, Flora→Aero **80** | both **100** |
| E2 | Lux strong vs Venom | Lux→Venom **125**, Venom→Lux **80** | both **100** |
| E3 | Arcane strong vs Terra | Arcane→Terra **125**, Terra→Arcane **80** | both **100** |
| E4 | Venom strong vs Flora | Venom→Flora **125**, Flora→Venom **80** | both **100** |
| E5 | Venom strong vs Aqua | Venom→Aqua **125**, Aqua→Venom **80** | both **100** |
| E6 | Mecha strong vs Aero | Mecha→Aero **125**, Aero→Mecha **80** | both **100** |
| E7 | Terra strong vs Pyro | Terra→Pyro **125**, Pyro→Terra **80** | both **100** |
| E8 | Aqua strong vs Terra | Aqua→Terra **125**, Terra→Aqua **80** | both **100** |
| E9 | Mecha strong vs Volt | Mecha→Volt **125**, Volt→Mecha **80** | both **100** |
Consequence for the client to know (Q-C1, unchanged): Flora is weak to four elements (Pyro, Cryo, Aero, Venom) while
Umbra, Lux and Arcane are each weak to one. The v1 note that Umbra/Lux should be reviewed during balancing stands.

## 5. UI wording (PROPOSED)
Strings are data/keys, never baked into images (ART asset spec §8). Terms: use the client's **Strong Against** and
**Weak Against** for lists; for a hit, say what happens to the damage. Avoid wording used by other creature-collection
games ("super effective" and similar).
| Key | Text | Where |
|---|---|---|
| `elem.hint.strong` | `▲ Strong hit +25%` | target highlight and floating damage tag |
| `elem.hint.resisted` | `▼ Resisted −20%` | same |
| `elem.hint.neutral` | `Neutral` (shown only in the card detail, not on every hit) | card detail |
| `elem.hint.none` | `Neutral attack` | Basic Attack and any `none` card |
| `elem.beast.strong` | `Strong against: {list}` | Beast detail, collection |
| `elem.beast.weak` | `Weak against: {list}` | Beast detail, collection |
| `elem.tip.strong` | `{Element} attacks deal +25% to {list}.` | element icon tooltip |
| `elem.tip.weak` | `{list} attacks deal +25% to {Element}.` | element icon tooltip |
| `elem.tip.resist_dealt` | `{Element} attacks deal −20% to {list}.` | element icon tooltip |
| `elem.tip.resist_taken` | `{Element} takes −20% from {list}.` | element icon tooltip |
| `elem.tip.none` | `No special matchups.` (never used today: every element has at least one) | tooltip |
Element names shown with a gloss on first use: Pyro (Fire), Aqua (Water), Terra (Earth), Volt (Electric), Aero (Wind),
Cryo (Ice), Umbra (Shadow), Lux (Light), Arcane (Magic), Venom (Toxic), Flora (Nature), Mecha (Metal) (GDD §7.1).
Rules for the UI: (1) an advantage or a resistance is **never** shown by colour alone: always the ▲/▼ mark and text
(accessibility, Android small screens); (2) before the player picks a target, show the hint per valid target using the
**selected card's** element; (3) for a multi-target card show one hint per target; (4) hints read from
`attack_table.json`, never from client-side copies (TR, GDD §7.4); (5) the capture panel shows no element hint.

### 5.1 Tooltip facts per element (derived from the data)
| Element | Its attacks deal +25% to | Takes +25% from (Weak Against) | Its attacks deal −20% to | Takes −20% from |
|---|---|---|---|---|
| Pyro (Fire) | Flora, Cryo | Aqua, Terra | Aqua, Terra | Flora, Cryo |
| Aqua (Water) | Pyro, Mecha, Terra | Volt, Flora, Venom | Volt, Flora, Venom | Pyro, Mecha, Terra |
| Terra (Earth) | Volt, Venom, Pyro | Aqua, Flora, Arcane | Aqua, Flora, Arcane | Volt, Venom, Pyro |
| Volt (Electric) | Aqua, Aero | Terra, Mecha | Terra, Mecha | Aqua, Aero |
| Aero (Wind) | Venom, Flora | Volt, Cryo, Mecha | Volt, Cryo, Mecha | Venom, Flora |
| Cryo (Ice) | Aero, Flora | Pyro, Mecha | Pyro, Mecha | Aero, Flora |
| Umbra (Shadow) | Lux, Arcane | Lux | Lux | Lux, Arcane |
| Lux (Light) | Umbra, Venom | Umbra | Umbra | Umbra, Venom |
| Arcane (Magic) | Mecha, Terra | Umbra | Umbra | Mecha, Terra |
| Venom (Toxic) | Flora, Aqua | Terra, Aero, Lux | Terra, Aero, Lux | Flora, Aqua |
| Flora (Nature) | Aqua, Terra | Pyro, Cryo, Aero, Venom | Pyro, Cryo, Aero, Venom | Aqua, Terra |
| Mecha (Metal) | Cryo, Aero, Volt | Aqua, Arcane | Aqua, Arcane | Cryo, Aero, Volt |
(Resisted-by and resisted-from are the same two lists seen from either side: element A attacking element B is −20%
exactly when B is Strong Against A; Umbra and Lux have no −20% against each other.)

## 6. Worked examples
| Case | Lookup | Modifier |
|---|---|---:|
| Flora card → Aqua | Aqua in Flora's Strong list | 125 |
| Aqua card → Flora | Aqua is in Flora's Strong list → Flora resists Aqua | 80 |
| Aqua card → Terra (fix E8) | Terra in Aqua's Strong list | 125 |
| Terra card → Aqua | Aqua is strong against Terra | 80 |
| Venom card → Terra | Terra is strong against Venom, so resisted | 80 |
| Umbra card → Lux, Lux card → Umbra | mutual | 125, 125 |
| Volt card → Pyro | no relationship | 100 |
| Basic Attack (`none`) → anything | neutral card, not in the table | 100 |
Damage with these modifiers: `combat_rules.md` CR-10, cards examples X1, X4, X6.

## 7. Verification (2026-12-21)
The strong and weak lists were parsed out of GDD §7.4; for all 12 elements the weak list derived from the strong lists
equals the GDD's weak column (0 differences). The only mutual pair is Umbra/Lux. The nine fixes match GDD §7.3 pair
by pair, with cells 125/80 in the data. The roster matchup table in `vs1_roster.md` §5 matches the data cell by cell.
`npm run validate:data` (including its reciprocity check): 0 errors, no element warnings.

## Change log
| Date | Change |
|---|---|
| 2026-12-21 | DES-001: created |
