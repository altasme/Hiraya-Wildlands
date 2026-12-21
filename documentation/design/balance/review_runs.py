#!/usr/bin/env python3
"""DES-007 progression / balance validation runs (director directive). Uses proto_sim.py.
NOT the authoritative engine; every figure is a SIMULATION RESULT of the DES prototype.

    python3 -I documentation/design/balance/review_runs.py exp
    python3 -I documentation/design/balance/review_runs.py dist      [--seeds 12]
    python3 -I documentation/design/balance/review_runs.py rarity    [--runs 2500]
    python3 -I documentation/design/balance/review_runs.py stall     [--pairs 400]
    python3 -I documentation/design/balance/review_runs.py gap
    python3 -I documentation/design/balance/review_runs.py challenger [--runs 40]
Deterministic: every run is seeded from strings. Time model (ASSUMPTION, TBD): 80 s overhead + 5 s per round.
"""
import sys, os, random, itertools, argparse, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import proto_sim as P

EXP_B, EXP_P = PARAMS_E = (P.PARAMS["exp_to_next"]["base"], P.PARAMS["exp_to_next"]["per_level_squared"])
TWO = P.PARAMS["wild_two_chance_percent"] / 100
ENEMIES_PER_BATTLE = 1 + TWO
YIELD = {"common": 100, "rare": 180, "epic": 300}
BPH = 30  # battles per hour (PROPOSED assumption from progression.md §4)


def to_next(L): return EXP_B + EXP_P * L * L
def cum(L): return sum(to_next(l) for l in range(1, L))
def exp_enemy(el, y): return el * y // P.PARAMS["exp_divisor"]
def lvl_up(lvl, exp):
    while lvl < P.PARAMS["level_cap"] and exp >= to_next(lvl): exp -= to_next(lvl); lvl += 1
    return lvl, exp


# ---------------------------------------------------------------- 1. EXP
def run_exp():
    print("### 1a EXP per level and cumulative (formula 20 + 6 L^2)")
    print("| L | to next | cumulative |\n|--:|--:|--:|")
    for L in range(1, 31):
        print(f"| {L} | {to_next(L) if L < 30 else '-'} | {cum(L)} |")
    ms = (5, 10, 15, 20, 25, 30)
    conds = [("forest L5 Common (100)", 5, 100), ("forest L7 Common", 7, 100), ("river L8 Rare (180)", 8, 180),
             ("cave L12 Rare", 12, 180), ("cave L12 Epic (300)", 12, 300),
             ("future L20 Rare", 20, 180), ("future L30 Rare", 30, 180)]
    print("\n### 1b Fixed-level enemies: battles to milestone, ONE active Beast (gets all EXP)  [h at 30 battles/h]")
    print("| Enemy | EXP/battle | " + " | ".join(f"L{m}" for m in ms) + " |\n|---|--:|" + "--:|" * len(ms))
    for n, el, y in conds:
        e = exp_enemy(el, y) * ENEMIES_PER_BATTLE
        print(f"| {n} | {e:.0f} | " + " | ".join(f"{cum(m)/e:.0f} ({cum(m)/e/BPH:.1f} h)" for m in ms) + " |")
    print("\n### 1c Same, THREE active Beasts (EXP split 3 ways; all three reach the milestone in the same battles)")
    print("| Enemy | " + " | ".join(f"L{m}" for m in ms) + " |\n|---|" + "--:|" * len(ms))
    for n, el, y in conds:
        e = exp_enemy(el, y) * ENEMIES_PER_BATTLE / 3
        print(f"| {n} | " + " | ".join(f"{cum(m)/e:.0f} ({cum(m)/e/BPH:.1f} h)" for m in ms) + " |")
    print("\n### 1d On-curve content: enemy level = Beast level (Common 100 / Rare 180 yield); battles per level-up")
    print("| L | to next | Common 1 active | Common 3 active | Rare 1 active | Rare 3 active |\n|--:|--:|--:|--:|--:|--:|")
    tot = {k: 0 for k in ("c1", "c3", "r1", "r3")}
    for L in range(1, 30):
        ec = exp_enemy(L, 100) * ENEMIES_PER_BATTLE; er = exp_enemy(L, 180) * ENEMIES_PER_BATTLE
        v = {"c1": to_next(L) / ec, "c3": 3 * to_next(L) / ec, "r1": to_next(L) / er, "r3": 3 * to_next(L) / er}
        for k in tot: tot[k] += v[k]
        if L in (1, 5, 10, 15, 20, 25, 29): print(f"| {L} | {to_next(L)} | {v['c1']:.1f} | {v['c3']:.1f} | {v['r1']:.1f} | {v['r3']:.1f} |")
    print(f"| total L1->L30 | | {tot['c1']:.0f} ({tot['c1']/BPH:.0f} h) | {tot['c3']:.0f} ({tot['c3']/BPH:.0f} h) | {tot['r1']:.0f} ({tot['r1']/BPH:.0f} h) | {tot['r3']:.0f} ({tot['r3']/BPH:.0f} h) |")
    print("\n### 1e Where it becomes slow: enemy level held at E; first beast level where one level-up needs > 60 battles (3 active, Common)")
    for E in (5, 7, 12, 20, 30):
        e = exp_enemy(E, 100) * ENEMIES_PER_BATTLE
        first = next((L for L in range(1, 30) if 3 * to_next(L) / e > 60), None)
        print(f"enemy L{E}: {first if first else 'never up to L29'}; battles to go L1->L30 with only L{E} enemies (3 active): {3*cum(30)/e:.0f}")
    print("\n### 1f Formula sensitivity (NOT applied): exp_to_next = 20 + k L^2; on-curve enemies, 1.15 enemies/battle, 30 battles/h")
    print("| k | cumulative L10 | cumulative L30 | L1->L10 battles (3 active, Common) | L1->L30 h (3 active, Common) | (3 active, Rare) | (1 active, Common) |\n|--:|--:|--:|--:|--:|--:|--:|")
    for k in (6, 10, 15, 20):
        def tot(y, act, upto): return sum(act * (EXP_B + k * L * L) / (ENEMIES_PER_BATTLE * exp_enemy(L, y)) for L in range(1, upto))
        print(f"| {k} | {sum(EXP_B + k*L*L for L in range(1, 10))} | {sum(EXP_B + k*L*L for L in range(1, 30))} | {tot(100,3,10):.0f} | {tot(100,3,30)/BPH:.0f} | {tot(180,3,30)/BPH:.0f} | {tot(100,1,30)/BPH:.0f} |")


# ---------------------------------------------------------------- 2. distribution
POOL = [("01", 27), ("02", 27), ("03", 26), ("08", 20)]  # forest wild mix, ASSUMPTION (80% Common / 20% Rare)


def pick_enemy(rng, lvl):
    r = rng.randrange(100); acc = 0
    for b, w in POOL:
        acc += w
        if r < acc: return ("beast_ph_" + b, lvl)


def campaign(strategy, rule, seed, n_battles=300, checks=(100, 300), start_lvl=3, bench_lvl=None):
    """strategy: 'solo' (1 active) | 'team3'. rule: 'A' survivors, 'B' participants incl. fainted, 'C' whole registered party."""
    rng = random.Random(f"camp:{strategy}:{seed}")
    ids = ["beast_ph_03", "beast_ph_02", "beast_ph_01", "beast_ph_04", "beast_ph_06", "beast_ph_08"]
    if strategy == "solo": ids = ["beast_ph_03"] + [i for i in ids if i != "beast_ph_03"]
    lv = {i: start_lvl for i in ids}; ex = {i: 0 for i in ids}
    if bench_lvl is not None:
        for i in ids[1:]: lv[i] = bench_lvl
    n_act = 1 if strategy == "solo" else 3
    snaps = {}; lead_l10 = None; played_total = 0
    for b in range(1, n_battles + 1):
        act = ids[:n_act]; avg = sum(lv[i] for i in act) / n_act
        el = max(1, int(avg) + rng.randrange(-2, 2))
        foes = [pick_enemy(rng, el)] + ([pick_enemy(rng, el)] if rng.random() < TWO else [])
        order = ids[:]
        bt = P.Battle([(i, lv[i]) for i in order], foes, random.Random(f"b:{seed}:{b}:{strategy}"),
                      n_active=(n_act, len(foes)))
        w = bt.run()
        if w != 0: continue
        total = sum(exp_enemy(l, P.BEASTS[i]["exp_yield"]) for i, l in foes)
        us = bt.sides[0]
        if rule == "A": rec = [u for u in us if u.played and u.alive]
        elif rule == "B": rec = [u for u in us if u.played]
        else: rec = us
        share = total // len(rec) if rec else 0
        for u in rec:
            ex[u.id] += share
            lv[u.id], ex[u.id] = lvl_up(lv[u.id], ex[u.id])
        played_total += len([u for u in us if u.played])
        if lead_l10 is None and lv[ids[0]] >= 10: lead_l10 = b
        if b in checks:
            snaps[b] = (lv[ids[0]], sum(lv[i] for i in ids[:n_act]) / n_act, sum(lv[i] for i in ids[n_act:]) / (6 - n_act), sum(lv.values()) / 6)
    return lead_l10, snaps


def run_dist(seeds):
    print("### 2 EXP distribution (SIMULATION RESULT; on-curve forest enemies = party level -2..+1; mean over", seeds, "seeds)")
    print("Rules: A survivors only (current CR-18) | B all participants incl. fainted | C whole registered party of 6 (incl. never-fielded bench)")
    print("| Strategy | Rule | battles to lead L10 | lead L @100 | active avg @100 | bench avg @100 | party avg @100 | lead L @300 | active avg @300 | bench avg @300 | party avg @300 |\n|---|---|--:|--:|--:|--:|--:|--:|--:|--:|--:|")
    for st in ("solo", "team3"):
        for rule in "ABC":
            rs = [campaign(st, rule, s) for s in range(seeds)]
            l10 = [r[0] for r in rs if r[0]]
            l10s = f"{sum(l10)/len(l10):.0f}" + ("" if len(l10) == seeds else f" ({seeds-len(l10)} never)") if l10 else "never"
            def m(c, k): return sum(r[1][c][k] for r in rs if c in r[1]) / max(1, sum(1 for r in rs if c in r[1]))
            print(f"| {st} | {rule} | {l10s} | " + " | ".join(f"{m(c,k):.1f}" for c in (100, 300) for k in (0, 1, 2, 3)).replace("|", "|", 0) + " |")
    print("\n### 2b Carry / power-level scenario: lead L25 solo, five bench Beasts at L1 (never fielded), forest enemies L8-12")
    print("| Rule | bench avg level after 100 battles |\n|---|--:|")
    for rule in "ABC":
        vals = []
        for s in range(seeds):
            rng = random.Random(f"carry:{s}")
            lv = {"beast_ph_03": 25}; ex = {}
            ids = ["beast_ph_03", "beast_ph_01", "beast_ph_02", "beast_ph_04", "beast_ph_06", "beast_ph_08"]
            for i in ids[1:]: lv[i] = 1
            for i in ids: ex[i] = 0
            for b in range(100):
                foes = [pick_enemy(rng, 8 + rng.randrange(5))]
                bt = P.Battle([(i, lv[i]) for i in ids], foes, random.Random(f"c:{s}:{b}"), n_active=(1, 1))
                if bt.run() != 0: continue
                total = sum(exp_enemy(l, P.BEASTS[i]["exp_yield"]) for i, l in foes)
                us = bt.sides[0]
                rec = [u for u in us if u.played and u.alive] if rule == "A" else [u for u in us if u.played] if rule == "B" else us
                for u in rec:
                    ex[u.id] += total // len(rec); lv[u.id], ex[u.id] = lvl_up(lv[u.id], ex[u.id])
            vals.append(sum(lv[i] for i in ids[1:]) / 5)
        print(f"| {rule} | {sum(vals)/len(vals):.1f} |")


# ---------------------------------------------------------------- 3. rarity
def S(b, L):
    st = {k: P.stat(b, k, L) for k in ("hp", "atk", "def", "spd")}
    return st["hp"] / 4 + st["atk"] + st["def"] + st["spd"]


def run_rarity(runs):
    print("### 3a Stat-budget S = hp/4 + atk + def + spd at each level (SIMULATION/ARITHMETIC RESULT)")
    print("| Beast | rarity | S L1 | S L10 | S L20 | S L30 | S L30 vs Common avg |\n|---|---|--:|--:|--:|--:|--:|")
    com = [b for b in P.BEASTS.values() if b["rarity"] == "common"]
    cavg = {L: sum(S(b, L) for b in com) / len(com) for L in (1, 10, 20, 30)}
    for i, b in P.BEASTS.items():
        print(f"| {i[-2:]} {b['name']} | {b['rarity']} | " + " | ".join(f"{S(b,L):.1f}" for L in (1, 10, 20, 30)) + f" | {S(b,30)/cavg[30]*100-100:+.1f}% |")
    print("Rarity-lift ratio (rarity avg / Common avg) by level:")
    for r in ("rare", "epic"):
        bs = [b for b in P.BEASTS.values() if b["rarity"] == r]
        print(f"  {r}: " + ", ".join(f"L{L} {sum(S(b,L) for b in bs)/len(bs)/cavg[L]*100-100:+.1f}%" for L in (1, 10, 20, 30)))
    print("\n### 3b Species inclusion win rate, random distinct 3v3 teams, equal level (draws = 0.5; draw% in brackets)")
    allb = [f"{i:02d}" for i in range(1, 9)]
    res = {}
    for L in (5, 10, 20, 30):
        rng = random.Random(f"rar:{L}"); wins = {b: 0.0 for b in allb}; n = {b: 0 for b in allb}; dr = {b: 0 for b in allb}
        for t in range(runs):
            ta = rng.sample(allb, 3); tb = rng.sample(allb, 3)
            bt = P.Battle(P.team(ta, L), P.team(tb, L), random.Random(f"r:{L}:{t}")); w = bt.run()
            for side, tm in ((0, ta), (1, tb)):
                for b in tm:
                    n[b] += 1; wins[b] += 0.5 if w is None else (w == side); dr[b] += (w is None)
        res[L] = {b: (wins[b] / n[b], dr[b] / n[b]) for b in allb}
    print("| Beast | rarity | L5 | L10 | L20 | L30 |\n|---|---|--:|--:|--:|--:|")
    for b in allb:
        print(f"| {b} {P.BEASTS['beast_ph_'+b]['name']} | {P.BEASTS['beast_ph_'+b]['rarity']} | " + " | ".join(f"{res[L][b][0]*100:.0f}% ({res[L][b][1]*100:.0f})" for L in (5, 10, 20, 30)) + " |")


# ---------------------------------------------------------------- 4. stalemates
VARIANTS = {
    "none (60-round cap = draw)": {},
    "T1 cap40 HP%": {"cap": 40, "tiebreak": "pct"},
    "T2 cap40 abs HP": {"cap": 40, "tiebreak": "abs"},
    "T3 cap30 HP%": {"cap": 30, "tiebreak": "pct"},
    "E1 damage +10%/round after r20": {"esc_start": 20, "esc_step": 10},
    "E2 damage +5%/round after r15": {"esc_start": 15, "esc_step": 5},
    "H1 heal x50% after r20, 0 after r30": {"heal_start": 20, "heal_scale": 50, "heal_zero": 30},
    "H2 heal x50% after r15, 0 after r25": {"heal_start": 15, "heal_scale": 50, "heal_zero": 25},
}
MIRRORS = {"caster+tank 07/06/08": ["07", "06", "08"], "forest 01/03/08": ["01", "03", "08"],
           "starters 01/02/03": ["01", "02", "03"], "tank-heal 06/08/02": ["06", "08", "02"]}


def run_stall(pairs):
    allb = [f"{i:02d}" for i in range(1, 9)]
    print("### 4 Stalemate variants (SIMULATION RESULT; same random pairs and seeds for every variant)")
    for L in (10, 25):
        rng = random.Random(f"stall:{L}"); prs = []
        while len(prs) < pairs:
            a, b = rng.sample(allb, 3), rng.sample(allb, 3)
            if sorted(a) != sorted(b): prs.append((a, b))
        print(f"\n#### Level {L}: {pairs} random 3v3 pairs + 4 mirror teams x 100 runs")
        print("| Variant | draw % (pairs) | avg rounds | fights reaching rule trigger % | decided by tie-break % | " + " | ".join(f"mirror {m} (A% / draw%)" for m in MIRRORS) + " |")
        print("|---|--:|--:|--:|--:|" + "--:|" * len(MIRRORS))
        for name, rules in VARIANTS.items():
            dr = rd = trig = tb = 0
            trigger = rules.get("cap") or rules.get("esc_start") or rules.get("heal_start") or 9999
            for k, (a, b) in enumerate(prs):
                bt = P.Battle(P.team(a, L), P.team(b, L), random.Random(f"s:{L}:{k}"), rules=rules); w = bt.run()
                dr += (w is None); rd += bt.rounds; trig += (bt.rounds >= trigger); tb += getattr(bt, "tiebreak_used", False) and w is not None
            cells = []
            for m, t in MIRRORS.items():
                wa = 0; d = 0
                for k in range(100):
                    bt = P.Battle(P.team(t, L), P.team(t, L), random.Random(f"m:{L}:{k}"), rules=rules); w = bt.run()
                    wa += (w == 0) + (0.5 if w is None else 0); d += (w is None)
                cells.append(f"{wa:.0f} / {d}")
            print(f"| {name} | {dr/pairs*100:.1f} | {rd/pairs:.1f} | {trig/pairs*100:.1f} | {tb/pairs*100:.1f} | " + " | ".join(cells) + " |")


# ---------------------------------------------------------------- 5. gap
def run_gap():
    print("### 5 Level-gap farming (SIMULATION RESULT). Time model ASSUMPTION: 80 s overhead + 5 s per round")
    print("A single active lead (starter 03 Hoodfang) vs ONE wild forest enemy (mix as §2), 300 fights per row.")
    print("| Lead L | enemy L | gap | win % | rounds | lead HP lost % | EXP/battle (x1.15) | battles to next level | battle time s | EXP per hour | EXP/h vs on-level |\n|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|")
    for lead in (10, 20, 30):
        base_eph = None
        for gap in (0, 3, 6, 10, 15):
            el = lead - gap
            if el < 2: continue
            rng = random.Random(f"gap:{lead}:{gap}"); w = r = 0; lost = 0; ex = 0
            for k in range(300):
                foe = pick_enemy(rng, el)
                bt = P.Battle([("beast_ph_03", lead)], [foe], random.Random(f"g:{lead}:{gap}:{k}"), n_active=(1, 1)); res = bt.run()
                w += (res == 0); r += bt.rounds; u = bt.sides[0][0]; lost += (u.maxhp - u.hp) / u.maxhp
                ex += exp_enemy(foe[1], P.BEASTS[foe[0]]["exp_yield"])
            ex = ex / 300 * ENEMIES_PER_BATTLE; rounds = r / 300; t = 80 + 5 * rounds
            eph = ex * 3600 / t; base_eph = base_eph or eph
            print(f"| {lead} | {el} | {gap} | {w/3:.0f} | {rounds:.1f} | {lost/3:.0f} | {ex:.0f} | {to_next(lead)/ex:.0f} | {t:.0f} | {eph:.0f} | {eph/base_eph*100:.0f}% |")
    print("\n### 5b PROPOSED gap-scaling (not applied): multiplier m = clamp(100 - 10*(gap-5), 10, 100) %, gap = recipient level - enemy level;")
    print("battles for an L20 lead (1 active) to reach L21 vs enemy level E (Common yield 100, 1.15 enemies/battle):")
    print("| enemy L | gap | EXP/battle now | battles now | m % | EXP/battle scaled | battles scaled |\n|--:|--:|--:|--:|--:|--:|--:|")
    for E in (20, 15, 10, 5):
        gap = 20 - E; m = max(10, min(100, 100 - 10 * (gap - 5))); e = exp_enemy(E, 100) * ENEMIES_PER_BATTLE
        print(f"| {E} | {gap} | {e:.0f} | {to_next(20)/e:.0f} | {m} | {e*m/100:.0f} | {to_next(20)/(e*m/100):.0f} |")


# ---------------------------------------------------------------- 6. challenger
def elem_score(ta, tb):
    return sum(P.mod(P.BEASTS["beast_ph_" + x]["element"], P.BEASTS["beast_ph_" + y]["element"]) -
               P.mod(P.BEASTS["beast_ph_" + y]["element"], P.BEASTS["beast_ph_" + x]["element"]) for x in ta for y in tb)


def run_challenger(runs):
    print("### 6 Challenger composition search (SIMULATION RESULT): ordered 3-species teams from 04-08, SAME level as the starters")
    print("Player's six starter row orders vs each challenger order. 'best/worst' = starter win % with the player's best / worst row order.")
    perms = list(itertools.permutations(P.STARTERS))
    cands = list(itertools.permutations(["04", "05", "06", "07", "08"], 3))
    out = []
    for L in (5, 10):
        rows = []
        for ch in cands:
            ws = [P.match(P.team(list(o), L), P.team(list(ch), L), runs, f"ch:{L}")[0] for o in perms]
            rows.append((ch, sum(ws) / len(ws), max(ws), min(ws)))
        out.append((L, rows))
        ok = [r for r in rows if 0.40 <= r[1] <= 0.60]
        print(f"\n#### L{L}: {len(ok)} of {len(rows)} ordered teams give mean starter win 40-60 %")
        print("| challenger (front->back) | mean | best order | worst order | element score vs starters (+ = challenger favoured) |\n|---|--:|--:|--:|--:|")
        for ch, m, hi, lo in sorted(rows, key=lambda r: abs(r[1] - 0.5))[:8]:
            print(f"| {'/'.join(ch)} | {m*100:.0f} | {hi*100:.0f} | {lo*100:.0f} | {-elem_score(P.STARTERS, ch):+d} |")
        by = {}
        for ch, m, hi, lo in rows:
            for b in ch: by.setdefault(b, []).append(m)
        print("mean starter win % when species is on the challenger team: " + ", ".join(f"{b} {sum(v)/len(v)*100:.0f}" for b, v in sorted(by.items())))
    print("\n#### 6b Level sweep of the best same-level candidates (starter order 02/03/01), N=600")
    best = sorted(out[1][1], key=lambda r: abs(r[1] - 0.5))[:3]
    print("| challenger | " + " | ".join(f"L{L}" for L in (3, 5, 8, 10, 12)) + " |\n|---|" + "--:|" * 5)
    for ch, *_ in best:
        print(f"| {'/'.join(ch)} | " + " | ".join(f"{P.match(P.team(['02','03','01'],L),P.team(list(ch),L),600,'sw')[0]*100:.0f}" for L in (3, 5, 8, 10, 12)) + " |")


def run_challenger2(runs):
    print("### 6c Fixed starter order 02/03/01 (tank front, striker mid, support back) vs ordered challenger teams, equal level")
    cands = list(itertools.permutations(["04", "05", "06", "07", "08"], 3))
    rows = []
    for ch in cands:
        w = [P.match(P.team(["02", "03", "01"], L), P.team(list(ch), L), runs, f"c2:{L}")[0] for L in (5, 8, 10)]
        rows.append((ch, w))
    ok = [r for r in rows if all(0.35 <= x <= 0.65 for x in r[1])]
    print(f"{len(ok)} of {len(rows)} ordered teams keep the starter win rate in 35-65 % at ALL of L5, L8, L10 (runs={runs} each)")
    print("| challenger | L5 | L8 | L10 | element score (+ = challenger) |\n|---|--:|--:|--:|--:|")
    for ch, w in sorted(rows, key=lambda r: max(abs(x - 0.5) for x in r[1]))[:10]:
        print(f"| {'/'.join(ch)} | " + " | ".join(f"{x*100:.0f}" for x in w) + f" | {-elem_score(P.STARTERS, ch):+d} |")
    print("\nSpread check: top-3 teams, all six starter orders at L8 (starter win %):")
    for ch, _ in sorted(rows, key=lambda r: max(abs(x - 0.5) for x in r[1]))[:3]:
        print("  " + "/".join(ch) + ": " + ", ".join("/".join(o) + f" {P.match(P.team(list(o),8),P.team(list(ch),8),runs,'c3')[0]*100:.0f}" for o in itertools.permutations(P.STARTERS)))


# ---------------------------------------------------------------- 7. combat duration (director review 2)
def pct(v, q):
    v = sorted(v); return v[min(len(v) - 1, int(q * len(v)))]


def fights(L, n, tag, rules=None, size=3):
    allb = [f"{i:02d}" for i in range(1, 9)]
    rng = random.Random(f"dur:{tag}:{L}"); out = []
    for k in range(n):
        while True:
            a, b = rng.sample(allb, size), rng.sample(allb, size)
            if sorted(a) != sorted(b): break
        bt = P.Battle(P.team(a, L), P.team(b, L), random.Random(f"d:{tag}:{L}:{k}"), rules=rules); w = bt.run()
        out.append((a, b, w, bt))
    return out


def run_duration(n):
    LV = (1, 5, 10, 15, 20, 25, 30)
    print("### D1 Battle duration by level (random distinct 3v3 pairs, no limit rule, 60-round cap = draw; n =", n, "per level)")
    print("| L | mean rounds | median | p90 | >20 rounds % | >=40 % | draws % | dmg per hit as % of target max HP | hits to KO (1/that) | damaging hits per round | heal restored / damage dealt | 1-damage floor % |")
    print("|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|")
    for L in LV:
        f = fights(L, n, "d1")
        r = [bt.rounds for *_, bt in f]; hits = sum(bt.stat["hits"] for *_, bt in f)
        hp = sum(bt.stat["hitpct"] for *_, bt in f) / hits
        dm = sum(sum(bt.stat["dmg"]) for *_, bt in f); hl = sum(sum(bt.stat["heal"]) for *_, bt in f)
        fl = sum(bt.stat["floor"] for *_, bt in f)
        print(f"| {L} | {sum(r)/n:.1f} | {pct(r,.5)} | {pct(r,.9)} | {sum(x>20 for x in r)/n*100:.0f} | {sum(x>=40 for x in r)/n*100:.0f} | {sum(w is None for _,_,w,_ in f)/n*100:.1f} | {hp*100:.1f} | {1/hp:.1f} | {hits/sum(r):.2f} | {hl/dm*100:.0f}% | {fl/hits*100:.1f} |")
    print("\nMechanism: stats by level, mean over the 8 species (HP, ATK, DEF) and the ATK/DEF ratio that drives card damage (damage = power x ATK / DEF)")
    print("| L | mean HP | mean ATK | mean DEF | mean ATK / mean DEF | HP vs L1 | ATK vs L1 |\n|--:|--:|--:|--:|--:|--:|--:|")
    bs = list(P.BEASTS.values()); h1 = sum(P.stat(b, "hp", 1) for b in bs) / 8; a1 = sum(P.stat(b, "atk", 1) for b in bs) / 8
    for L in LV:
        h = sum(P.stat(b, "hp", L) for b in bs) / 8; a = sum(P.stat(b, "atk", L) for b in bs) / 8; d = sum(P.stat(b, "def", L) for b in bs) / 8
        print(f"| {L} | {h:.0f} | {a:.1f} | {d:.1f} | {a/d:.2f} | x{h/h1:.2f} | x{a/a1:.2f} |")

    print("\n### D2 Healing relative to incoming damage (per side, same fights as D1 at L10 and L30)")
    print("| L | side has healer (01 or 08) | fights | heal restored / damage taken | draws % | mean rounds |\n|--:|---|--:|--:|--:|--:|")
    for L in (10, 30):
        f = fights(L, n, "d1")
        for label, cond in (("yes", True), ("no", False)):
            hl = dm = c = dr = rd = 0
            for a, b, w, bt in f:
                for side, tm in ((0, a), (1, b)):
                    if (("01" in tm) or ("08" in tm)) == cond:
                        hl += bt.stat["heal"][side]; dm += bt.stat["dmg"][1 - side]; c += 1; dr += (w is None); rd += bt.rounds
            print(f"| {L} | {label} | {c} | {hl/max(1,dm)*100:.0f}% | {dr/max(1,c)*100:.0f} | {rd/max(1,c):.1f} |")

    print("\n### D3 Damage output and fight length by team composition (each team vs the same 60 random opposing teams)")
    TEAMS = {"starters 01/02/03": ["01", "02", "03"], "strikers+control 03/04/05": ["03", "04", "05"], "tanks+healer 06/08/02": ["06", "08", "02"],
             "caster+control+striker 07/05/03": ["07", "05", "03"], "support+striker+caster 01/03/07": ["01", "03", "07"], "mixed 06/04/07": ["06", "04", "07"]}
    allb = [f"{i:02d}" for i in range(1, 9)]
    print("| Team | L | win % | damage dealt per round (% of enemy team max HP) | heal per round (% of own max HP) | mean rounds | draws % |\n|---|--:|--:|--:|--:|--:|--:|")
    for L in (10, 30):
        for nm, t in TEAMS.items():
            rng = random.Random(f"d3:{L}"); w = dmg = hl = rd = dr = cnt = 0
            while cnt < 60:
                o = rng.sample(allb, 3)
                if sorted(o) == sorted(t): continue
                bt = P.Battle(P.team(t, L), P.team(o, L), random.Random(f"d3:{L}:{nm}:{cnt}")); res = bt.run(); cnt += 1
                w += (res == 0) + (0.5 if res is None else 0); dr += (res is None); rd += bt.rounds
                emax = sum(u.maxhp for u in bt.sides[1]); omax = sum(u.maxhp for u in bt.sides[0])
                dmg += bt.stat["dmg"][0] / emax / bt.rounds; hl += bt.stat["heal"][0] / omax / bt.rounds
            print(f"| {nm} | {L} | {w/cnt*100:.0f} | {dmg/cnt*100:.1f} | {hl/cnt*100:.1f} | {rd/cnt:.1f} | {dr/cnt*100:.0f} |")

    print("\n### D4 Card and ability interactions (share of all actions; random pairs, L10 and L30)")
    for L in (10, 30):
        tot = collections.Counter(); 
        for *_, bt in fights(L, n, "d1"): tot.update(bt.stat["cards"])
        t = sum(tot.values())
        print(f"\nL{L}: " + ", ".join(f"{k.replace('card_','')} {v/t*100:.1f}%" for k, v in tot.most_common(12)))
        heal = sum(tot[k] for k in ("card_soft_bloom", "card_pollen_mend", "card_bloom_haze")); guard = sum(tot[k] for k in ("card_mud_guard", "card_iron_guard", "card_echo_plate", "card_sprout_guard"))
        print(f"healing cards {heal/t*100:.1f}% of actions; guard cards {guard/t*100:.1f}%; basic attack {tot['card_basic_attack']/t*100:.1f}%")
    print("\nPer-species mean damage per hit at L30 against a same-level 'average' target (card power x ATK / DEF, no element), % of target max HP:")
    avg_def = sum(P.stat(b, "def", 30) for b in P.BEASTS.values()) / 8; avg_hp = sum(P.stat(b, "hp", 30) for b in P.BEASTS.values()) / 8
    for i, b in P.BEASTS.items():
        pw = max(P.CARDS[c["id"]]["power"] for c in b["cards"]); hit = pw * P.stat(b, "atk", 30) / avg_def
        print(f"  {i[-2:]} {b['name']}: best card power {pw}, hit {hit:.0f} = {hit/avg_hp*100:.0f}% of an average L30 HP ({avg_hp:.0f})")

    print("\n### D5 Full-team battles: does depth and fielding matter? (random species, L10 and L25, n =", n, "each)")
    print("| Setup (A vs B) | L | A win % | mean rounds | draws % |\n|---|--:|--:|--:|--:|")
    allb = [f"{i:02d}" for i in range(1, 9)]
    setups = [("A 3 active + 3 bench vs B 3 total", 6, (3, 3), 3), ("A 2 active + 4 bench vs B 3 total", 6, (2, 3), 3),
              ("A 1 active + 5 bench vs B 3 total", 6, (1, 3), 3), ("A 3 total vs B 3 total (control)", 3, (3, 3), 3)]
    for L in (10, 25):
        for nm, na, nact, nb in setups:
            rng = random.Random(f"d5:{L}"); wa = rd = dr = 0
            for k in range(n):
                a = rng.sample(allb, na); b = rng.sample(allb, nb)
                bt = P.Battle(P.team(a, L), P.team(b, L), random.Random(f"d5:{L}:{nm}:{k}"), n_active=nact); res = bt.run()
                wa += (res == 0) + (0.5 if res is None else 0); rd += bt.rounds; dr += (res is None)
            print(f"| {nm} | {L} | {wa/n*100:.0f} | {rd/n:.1f} | {dr/n*100:.1f} |")

    print("\n### D6 Round-40 resolution (rules: cap 40, higher total HP %) with the same seeds as an unlimited (60-round) run")
    print("| L | fights | end before 40 % | reach 40 % | of those: decided by HP % | HP% margin < 5 pts | 5-20 pts | > 20 pts | exact tie (draw) | tie-break winner = true winner if played on to 60 |\n|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|")
    for L in (5, 10, 20, 30):
        f40 = fights(L, n, "d6", rules={"cap": 40, "tiebreak": "pct"}); f60 = fights(L, n, "d6")
        reach = [(x, y) for x, y in zip(f40, f60) if getattr(x[3], "tiebreak_used", False)]
        m = [0, 0, 0]; tie = agree = comparable = 0
        for (a, b, w, bt), (_, _, w60, bt60) in reach:
            f = [sum(u.hp for u in bt.sides[s]) / sum(u.maxhp for u in bt.sides[s]) for s in (0, 1)]; diff = abs(f[0] - f[1]) * 100
            if w is None: tie += 1; continue
            m[0 if diff < 5 else 1 if diff <= 20 else 2] += 1
            if w60 is not None: comparable += 1; agree += (w60 == w)
        nr = len(reach)
        print(f"| {L} | {n} | {(n-nr)/n*100:.1f} | {nr/n*100:.1f} | {(nr-tie)} | {m[0]} | {m[1]} | {m[2]} | {tie} | " + (f"{agree/comparable*100:.0f}% of {comparable}" if comparable else "n/a") + " |")

    print("\n### D7 EXPERIMENT (not a proposal for adoption): damage grows with attacker level, ps % per level above 1 (data unchanged)")
    print("| ps | L | mean rounds | p90 | >=40 % | draws % | dmg per hit % of target max HP |\n|--:|--:|--:|--:|--:|--:|--:|")
    for ps in (0, 2, 4):
        for L in (10, 20, 30):
            f = fights(L, n, "d7", rules={"ps": ps}) if ps else fights(L, n, "d7")
            r = [bt.rounds for *_, bt in f]; hits = sum(bt.stat["hits"] for *_, bt in f); hp = sum(bt.stat["hitpct"] for *_, bt in f) / hits
            print(f"| {ps} | {L} | {sum(r)/n:.1f} | {pct(r,.9)} | {sum(x>=40 for x in r)/n*100:.0f} | {sum(w is None for _,_,w,_ in f)/n*100:.1f} | {hp*100:.1f} |")


# ---------------------------------------------------------------- 8. economy impact (director review 2)
PRICE = {"common": 30000, "rare": 60000, "epic": 150000}                      # taming, centavos (CA GDD 4.5)
REF10 = {"common": 30000, "rare": 60000, "epic": 150000}                      # PHP reference at harvest L10 (CA 6.4)
REF30 = {"common": 60000, "rare": 120000, "epic": 375000}                     # PHP reference at harvest L30 (CA 6.4; Epic = Q-E2)
BE10 = {"common": 1, "rare": 2, "epic": 5}; BE30 = {"common": 2, "rare": 4, "epic": 12}


def run_econ():
    print("### E1 Harvest return multiple (CLIENT-APPROVED numbers; reference value, NOT a payout, no BE->PHP rate implied)")
    print("| Rarity | taming price | L10 BE / reference | L10 ref / price | L30 BE / reference | L30 ref / price | reference gain at L30 vs price |\n|---|--:|--:|--:|--:|--:|--:|")
    for r in ("common", "rare", "epic"):
        print(f"| {r} | PHP {PRICE[r]/100:,.0f} | {BE10[r]} BE / PHP {REF10[r]/100:,.0f} | {REF10[r]/PRICE[r]:.2f}x | {BE30[r]} BE / PHP {REF30[r]/100:,.0f} | {REF30[r]/PRICE[r]:.2f}x | PHP {(REF30[r]-PRICE[r])/100:,.0f} |")
    print("(Mythic 4.5k -> 13.5k = 3.00x, Legendary 15k -> 45k = 3.00x at L30; L10 is 1.00x everywhere.)")
    print("\n### E2 Time to the harvest tiers for a team of 3 or 1 active Beasts (EXP only; hours at 30 battles/h; 1.15 enemies per battle)")
    print("| Content | active | battles to L10 | h | battles to L30 | h | extra hours L10->L30 |\n|---|--:|--:|--:|--:|--:|--:|")
    scen = [("on-curve, Common-yield enemies", 100), ("on-curve, Rare-yield enemies", 180), ("on-curve, Epic-yield enemies", 300)]
    res = {}
    for nm, y in scen:
        for act in (3, 1):
            def b(upto): return sum(act * to_next(L) / (ENEMIES_PER_BATTLE * exp_enemy(L, y)) for L in range(1, upto))
            b10, b30 = b(10), b(30); res[(y, act)] = (b10 / BPH, b30 / BPH)
            print(f"| {nm} | {act} | {b10:.0f} | {b10/BPH:.1f} | {b30:.0f} | {b30/BPH:.1f} | {(b30-b10)/BPH:.1f} |")
    print("\n### E3 Reference value realised per hour of levelling a 3-Beast team of one rarity, harvesting at L30 (reference PHP, taming cost netted out)")
    print("| Pace (on-curve content) | hours to L30 | Common team: gain per hour | Rare team | Epic team |\n|---|--:|--:|--:|--:|")
    for nm, y in scen:
        h = res[(y, 3)][1]
        cells = [f"PHP {3*(REF30[r]-PRICE[r])/100/h:,.0f}" for r in ("common", "rare", "epic")]
        print(f"| {nm} | {h:.1f} | " + " | ".join(cells) + " |")
    print("\n### E4 Same, for pacing targets (the director's decision): time to L30 fixed at T hours (3-Beast team, gain per hour netted of price, reference PHP)")
    print("| T hours | Common team | Rare team | Epic team | EXP-rate multiplier needed vs current (on-curve Common = x1.00) |\n|--:|--:|--:|--:|--:|")
    base = res[(100, 3)][1]
    for T in (6, 12, 25, 50, 100):
        print(f"| {T} | PHP {3*(REF30['common']-PRICE['common'])/100/T:,.0f} | PHP {3*(REF30['rare']-PRICE['rare'])/100/T:,.0f} | PHP {3*(REF30['epic']-PRICE['epic'])/100/T:,.0f} | x{base/T:.2f} |")
    print("\n### E5 Exposure bound: reference value paid out per PHP spent on taming, if every tamed Beast is harvested at the tier shown")
    print("| Harvest at | Common | Rare | Epic |\n|---|--:|--:|--:|")
    print("| L10 | 1.00x | 1.00x | 1.00x |\n| L30 | " + " | ".join(f"{REF30[r]/PRICE[r]:.2f}x" for r in ("common", "rare", "epic")) + " |")
    print("\n### E6 Throughput invariant under rule A (EXP is conserved: formation does not change total EXP income, apart from lost remainders and fainted shares)")
    print("L30 Beasts per hour = EXP per hour / 51,910; reference gain per hour = that x (reference at L30 - taming price). 30 battles/h, 1.15 enemies per battle.")
    print("| Content | EXP per battle | EXP per hour | L30 Beasts per hour | hours per L30 Beast | Common: BE per hour | Common: reference gain per hour | EXP per BE at L10 vs L30 harvest (Common) |\n|---|--:|--:|--:|--:|--:|--:|--:|")
    for nm, el, y in (("forest L7 Common", 7, 100), ("river L8 Rare", 8, 180), ("cave L12 Rare", 12, 180), ("cave L12 Epic", 12, 300), ("future L20 Rare", 20, 180), ("future L30 Rare", 30, 180)):
        e = exp_enemy(el, y) * ENEMIES_PER_BATTLE; eh = e * BPH; bph = eh / cum(30)
        print(f"| {nm} | {e:.0f} | {eh:,.0f} | {bph:.2f} | {1/bph:.1f} | {bph*2:.2f} | PHP {bph*300:,.0f} | {cum(10)/1:.0f} EXP/BE vs {cum(30)/2:,.0f} EXP/BE |")
    print("Tier 10 pays 1 BE per 1,890 EXP but its reference value equals the taming price (no gain); tier 30 pays 2 BE per 51,910 EXP and is the only tier with a reference gain (PHP 300 per Common Beast).")
    print("\nBefore the 10% withdrawal fee and with the BE->PHP rate unset (Q-E1); the multiples are a property of the CLIENT-APPROVED tables, independent of EXP pace.")



# ---------------------------------------------------------------- 9. BC / drops inputs (DES-008 analysis)
def gap_factor(gap, floor=25): return max(floor, min(100, 100 - 10 * (gap - 5)))


def run_bc(n):
    print("### B1 Attrition per wild battle: team 02/03/01 (L = player level) vs 1-2 wild forest Beasts at enemy level L - gap (n =", n, "per row)")
    print("HP lost counts all three Beasts; potion = 30 % of one Beast's max HP (P); Trainer Center recovery is free but takes time (GDD 9: 30 s per damaged Beast, 2 min per fainted, P).")
    print("| Player L | gap | win % | rounds | team HP lost % | potion-equivalents per battle | Beasts fainted per battle | battle time s |\n|--:|--:|--:|--:|--:|--:|--:|--:|")
    tab = {}
    for L in (10, 20, 30):
        for gap in (0, 5, 10, 15):
            el = L - gap
            if el < 2: continue
            rng = random.Random(f"bc:{L}:{gap}"); w = r = lost = pot = fa = 0
            for k in range(n):
                foes = [pick_enemy(rng, el)] + ([pick_enemy(rng, el)] if rng.random() < TWO else [])
                bt = P.Battle(P.team(["02", "03", "01"], L), foes, random.Random(f"bcb:{L}:{gap}:{k}"), n_active=(3, len(foes))); res = bt.run()
                us = bt.sides[0]; tot = sum(u.maxhp for u in us); hp_lost = sum(u.maxhp - u.hp for u in us)
                w += (res == 0); r += bt.rounds; lost += hp_lost / tot; fa += sum(not u.alive for u in us)
                pot += hp_lost / (0.30 * tot / 3)
            tab[(L, gap)] = (r / n, lost / n)
            print(f"| {L} | {gap} | {w/n*100:.0f} | {r/n:.1f} | {lost/n*100:.0f} | {pot/n:.2f} | {fa/n:.2f} | {80+5*r/n:.0f} |")
    print("\n### B2 Capsules per capture (GDD 5.5 P: chance = clamp(base x (200 - hp%) / 100, 5, 95); expected capsules = 1 / chance)")
    print("| Species base % | rarity | wild at 100 % HP | at 50 % | at 25 % | at 10 % |\n|--:|---|--:|--:|--:|--:|")
    for base, rar in ((45, "Common"), (30, "Rare"), (15, "Epic")):
        print(f"| {base} | {rar} | " + " | ".join(f"{1/(max(5,min(95,base*(200-h)//100))/100):.1f}" for h in (100, 50, 25, 10)) + " |")
    print("\n### B3 Farming index: BC per hour of an L20 team farming enemies at gap g, relative to on-level (gap 0 = 100). Time = 80 s + 5 s per round (B1).")
    print("| gap | enemy L | O1 flat per battle | O2 proportional to enemy level | O3 = O2 x gap damping (free to gap 5, -10 pts per level, floor 25 %) | team HP lost % |\n|--:|--:|--:|--:|--:|--:|")
    L = 20; base_t = 80 + 5 * tab[(L, 0)][0]
    for gap in (0, 5, 10, 15):
        el = L - gap; t = 80 + 5 * tab[(L, gap)][0]; speed = base_t / t
        o1 = 100 * speed; o2 = 100 * speed * el / L; o3 = o2 * gap_factor(gap) / 100
        print(f"| {gap} | {el} | {o1:.0f} | {o2:.0f} | {o3:.0f} | {tab[(L,gap)][1]*100:.0f} |")



# ---------------------------------------------------------------- 10. NPC / challenger configurations (DES-009)
# Formation is FREE: players choose any row order (no row roles in the rules). A player "configuration" is a team SET; every ordering of it is
# a legal formation. The 'preferred row' in briefs is only a design hint and is NOT used here.
def player_sets():
    """Reasonable team sets (name -> ids). Every ordering is evaluated."""
    c = {"starters 01/02/03": ["01", "02", "03"]}
    for out in ("01", "02", "03"):
        for new in ("04", "06", "08"):
            c[f"starters -{out} +{new}"] = [x for x in ["01", "02", "03"] if x != out] + [new]
    c["tank-heavy 06/02/08"] = ["06", "02", "08"]; c["striker-heavy 04/03/05"] = ["04", "03", "05"]; c["support-heavy 02/01/08"] = ["02", "01", "08"]
    return c


def eval_challenger(ch, lc, lp_list, runs, ai=("smart", "smart"), bench=None, sets=None, tag="npc"):
    """For each team set, the player win rate of EVERY formation (averaged over player levels). Returns {set: {order: win}}."""
    chteam = [(("beast_ph_" + b), lc) if isinstance(b, str) else b for b in ch]
    out = {}
    for name, ids in (sets or player_sets()).items():
        per = {}
        for order in itertools.permutations(ids):
            tot = 0
            for lp in lp_list:
                team = P.team(list(order), lp) + (P.team(bench, lp) if bench else [])
                tot += P.match_teams(team, chteam, runs, f"{tag}:{'/'.join(order)}:{lp}", (3, min(3, len(chteam))), ai)
            per["/".join(order)] = tot / len(lp_list)
        out[name] = per
    return out


def summarize(res):
    """Overall: mean win over all formations and sets (A), share of sets with at least one formation the player wins (B), share of formations won (C)."""
    allv = [w for per in res.values() for w in per.values()]
    a = sum(allv) / len(allv)
    b = sum(1 for per in res.values() if max(per.values()) >= 0.55) / len(res)
    c = sum(1 for w in allv if w > 0.5) / len(allv)
    return a, b, c


def run_npc(runs):
    print("### N1 Challenger search (SIM). Challenger L8 vs the player at L8; challenger formation is any order; player formation is FREE (all 6 orders of each of", len(player_sets()), "team sets = 78 formations), runs per formation:", runs)
    print("Acceptance (P): A = mean player win over all formations and sets in 40-60 %; B = share of sets with at least one formation that wins >= 55 % is >= 85 %.")
    cands = list(itertools.permutations([f"{i:02d}" for i in range(1, 9)], 3)); rows = []
    for ch in cands:
        a, b, c = summarize(eval_challenger(list(ch), 8, (8,), runs)); rows.append((ch, a, b, c))
    ok = [r for r in rows if 0.40 <= r[1] <= 0.60 and r[2] >= 0.85]
    print(f"{len(ok)} of {len(rows)} ordered teams pass")
    print("| challenger (front->back) | A mean win % | B sets with a winning formation % | C formations won % |\n|---|--:|--:|--:|")
    for ch, a, b, c in sorted(rows, key=lambda r: (-(0.40 <= r[1] <= 0.60 and r[2] >= 0.85), -r[2], abs(r[1] - 0.5)))[:14]:
        print(f"| {'/'.join(ch)} | {a*100:.0f} | {b*100:.0f} | {c*100:.0f} |")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("mode")
    ap.add_argument("--seeds", type=int, default=12); ap.add_argument("--runs", type=int, default=2500)
    ap.add_argument("--pairs", type=int, default=400)
    a = ap.parse_args()
    {"exp": run_exp, "dist": lambda: run_dist(a.seeds), "rarity": lambda: run_rarity(a.runs), "stall": lambda: run_stall(a.pairs),
     "gap": run_gap, "npc": lambda: run_npc(min(a.runs, 20)), "bc": lambda: run_bc(a.pairs), "econ": run_econ, "duration": lambda: run_duration(a.pairs), "challenger2": lambda: run_challenger2(a.pairs // 4), "challenger": lambda: run_challenger(min(a.runs, 40))}[a.mode]()
