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
import sys, os, random, itertools, argparse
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


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("mode")
    ap.add_argument("--seeds", type=int, default=12); ap.add_argument("--runs", type=int, default=2500)
    ap.add_argument("--pairs", type=int, default=400)
    a = ap.parse_args()
    {"exp": run_exp, "dist": lambda: run_dist(a.seeds), "rarity": lambda: run_rarity(a.runs), "stall": lambda: run_stall(a.pairs),
     "gap": run_gap, "challenger2": lambda: run_challenger2(a.pairs // 4), "challenger": lambda: run_challenger(min(a.runs, 40))}[a.mode]()
