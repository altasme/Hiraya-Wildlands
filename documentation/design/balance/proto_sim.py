#!/usr/bin/env python3
"""DES prototype battle simulator (DES-007). NOT the authoritative engine.

Purpose: let Game Design tune PROPOSED values (stats, card power, EXP) before ENG-008/ENG-009 exist.
It reads the real data files (data/beasts, cards, statuses, elements, combat/params.json) and follows
documentation/design/combat_rules.md. It is a separate implementation, so it can differ from the real
engine in details; every number it produces must be re-run with tools/balance_sim once that exists.

Run (Python 3.9+, standard library only, deterministic for a given seed):
    python3 -I documentation/design/balance/proto_sim.py mirror   --level 10 --runs 2000 --seed 1
    python3 -I documentation/design/balance/proto_sim.py element  --level 10 --runs 4000 --seed 1
    python3 -I documentation/design/balance/proto_sim.py challenger --level 8 --runs 2000 --seed 1
    python3 -I documentation/design/balance/proto_sim.py duel A B --level 10 --runs 1000 --seed 1
Uses Python's random.Random(seed) for convenience; the real engine uses named PCG streams (TR).
"""
import json, os, sys, random, glob, argparse, itertools, collections

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
DATA = os.environ.get("HW_DATA", os.path.join(ROOT, "data"))  # override only for tuning experiments
D = lambda *p: os.path.join(DATA, *p)
load = lambda p: json.load(open(p))
PARAMS = load(D("combat", "params.json"))
TABLE = load(D("elements", "attack_table.json"))["matrix"]
CARDS = {c["id"]: c for c in (load(p) for p in glob.glob(D("cards", "*.json")))}
STAT = {s["id"]: s for s in (load(p) for p in glob.glob(D("statuses", "*.json")))}
BEASTS = {b["id"]: b for b in (load(p) for p in sorted(glob.glob(D("beasts", "*.json"))))}
BASIC = CARDS["card_basic_attack"]

# AI value heuristics (damage-equivalents). Same assumptions as documentation/design/cards.md §4.
AI_STATUS = {"status_poison": 8, "status_burn": 8, "status_slow": 3, "status_stun": 16}


def stat(b, k, lvl):
    return b["base"][k] + (b["growth_tenths"][k] * (lvl - 1)) // 10


class U:  # one Beast in a battle
    def __init__(self, bid, lvl, side):
        b = BEASTS[bid]
        self.id, self.side, self.lvl = bid, side, lvl
        self.el = b["element"]
        self.maxhp = self.hp = stat(b, "hp", lvl)
        self.atk, self.df, self.spd = stat(b, "atk", lvl), stat(b, "def", lvl), stat(b, "spd", lvl)
        self.max_ap = b["max_ap"]
        self.ap = PARAMS["starting_ap"]
        self.cards = [CARDS[c["id"]] for c in b["cards"] if c["unlock_level"] <= lvl][: PARAMS["card_slots"]]
        self.st = {}      # status id -> turns left
        self.cd = {}      # card id -> turns left
        self.defending = False
        self.row = None
        self.skip_dec = set()
        self.dealt = 0
        self.played = False   # was active at any point (EXP participant, CR-18)

    @property
    def alive(self):
        return self.hp > 0


def mod(att_el, def_el):
    return 100 if att_el == "none" else TABLE[att_el][def_el]


class Battle:
    def __init__(self, team_a, team_b, rng, rules=None, n_active=(3, 3), ai=("smart", "smart")):
        """rules (DES-007 review, all PROPOSED experiments, none is in combat_rules.md):
        cap + tiebreak ('pct'|'abs'): at round `cap` the side with more remaining HP wins;
        esc_start/esc_step: from round esc_start damage +esc_step % per extra round;
        heal_start/heal_scale/heal_zero: after heal_start heals are heal_scale %, after heal_zero 0."""
        self.rng = rng
        self.ai = ai   # per side: 'smart' (value heuristic) or 'simple' (strongest damage card on the front target; heals an ally below 50 % HP)
        self.stat = {"dmg": [0, 0], "heal": [0, 0], "hits": 0, "hitpct": 0.0, "floor": 0, "cards": collections.Counter()}
        self.rules = rules or {}
        self.n_active = n_active
        self.sides = [[U(b, l, 0) for b, l in team_a], [U(b, l, 1) for b, l in team_b]]
        self.active = [[None] * n_active[0], [None] * n_active[1]]
        for s in (0, 1):
            for i, u in enumerate(self.sides[s][:n_active[s]]):
                self.active[s][i] = u; u.row = i; u.played = True
        self.rounds = 0

    def reserve(self, s):
        act = {id(u) for u in self.active[s] if u}
        return [u for u in self.sides[s] if u.alive and id(u) not in act]

    def enemies(self, s):
        return [u for u in self.active[1 - s] if u and u.alive]

    def allies(self, s):
        return [u for u in self.active[s] if u and u.alive]

    def winner(self):
        for s in (0, 1):
            if not any(u.alive for u in self.sides[1 - s]):
                return s
        return None

    # ---- damage (CR-10)
    def damage(self, att, card, dfn):
        p = card["power"]
        base = (p * att.atk) // max(1, dfn.df)
        el = card["element"]
        x = (base * mod(el, dfn.el)) // 100
        v = PARAMS["variance_min"] + self.rng.randrange(PARAMS["variance_max"] - PARAMS["variance_min"] + 1)
        x = (x * v) // 100
        if "status_empower" in att.st: x = x * STAT["status_empower"]["percent"] // 100
        if "status_guard" in dfn.st: x = x * STAT["status_guard"]["percent"] // 100
        if dfn.defending: x = x * PARAMS["defend_percent"] // 100
        r = self.rules
        if r.get("esc_start") is not None and self.rounds > r["esc_start"]:
            x = x * (100 + r["esc_step"] * (self.rounds - r["esc_start"])) // 100
        if r.get("ps"):   # experiment: card damage scales with attacker level, ps % per level above 1
            x = x * (100 + r["ps"] * (att.lvl - 1)) // 100
        self._floored = x < 1
        return max(1, x)

    def expect(self, att, card, dfn):  # AI estimate, mean variance
        x = (card["power"] * att.atk) // max(1, dfn.df)
        x = x * mod(card["element"], dfn.el) // 100
        if "status_empower" in att.st: x = x * 120 // 100
        if "status_guard" in dfn.st: x = x * 70 // 100
        return x

    def targets(self, u, card):
        t = card["target"]; s = u.side
        en, al = self.enemies(s), self.allies(s)
        if t == "priority": return [en[0]] if en else []
        if t == "row_back": return [en[-1]] if en else []
        if t == "all_enemies": return en
        if t == "all_allies": return al
        if t == "self": return [u]
        return []  # 'any' and 'ally' are chosen by the AI

    def choose(self, u):
        """AI profile 'aggressive/elemental': highest estimated value among legal actions."""
        s = u.side; en, al = self.enemies(s), self.allies(s)
        if not en or not al: return (BASIC, None)   # no legal target this moment (see act)
        if self.ai[s] == "simple":
            ok = [c for c in u.cards if c["cost"] <= u.ap and u.cd.get(c["id"], 0) == 0]
            inj = min(al, key=lambda a: a.hp / a.maxhp)
            heals = [c for c in ok if any(e["type"] == "heal" for e in c.get("effects", []))]
            if heals and inj.hp * 2 < inj.maxhp:
                c = heals[0]; return (c, [inj] if c["target"] == "ally" else self.targets(u, c))
            dmg = [c for c in ok if c["power"] > 0] + [BASIC]
            c = max(dmg, key=lambda c: (c["power"], -c["cost"]))
            return (c, [en[0]] if c["target"] in ("priority", "any") else self.targets(u, c))
        best, best_v = (BASIC, None), -1.0
        options = [BASIC] + [c for c in u.cards if c["cost"] <= u.ap and u.cd.get(c["id"], 0) == 0]
        for c in options:
            tg = []
            if c["target"] == "any": tg = [max(en, key=lambda e: self.expect(u, c, e) * 100 // max(1, e.hp))]
            elif c["target"] == "ally":
                inj = min(al, key=lambda a: a.hp / a.maxhp)
                tg = [inj]
            else: tg = self.targets(u, c)
            if not tg: continue
            v = 0.0
            for t in tg:
                if c["power"]:
                    e = self.expect(u, c, t); v += min(e, t.hp) + (6 if e >= t.hp else 0)
                for ef in c.get("effects", []):
                    if ef["type"] == "heal":
                        who = t
                        v += min(who.maxhp * ef["heal_percent"] // 100, who.maxhp - who.hp)
                    else:
                        sid = ef["status"]; holder = u if ef.get("apply_to") == "self" else t
                        if sid in holder.st: continue
                        if sid == "status_guard":
                            v += 14 if holder.row == 0 or c["target"] == "all_allies" and holder.row == 0 else 4
                        elif sid == "status_empower": v += 6
                        else: v += AI_STATUS.get(sid, 0)
            if c is not BASIC: v -= 0.15 * c["cost"]  # slight AP-saving preference
            if v > best_v + 1e-9 or (abs(v - best_v) < 1e-9 and self.rng.random() < 0.5):
                best, best_v = (c, tg), v
        return best

    def apply_status(self, holder, sid, user):
        holder.st[sid] = STAT[sid]["duration_turns"]
        if holder is user: user.skip_dec.add(sid)

    def act(self, u):
        c, tg = self.choose(u)
        if not tg: return   # no legal target (all enemy actives fainted this round, replacements come next round)
        u.ap -= c["cost"]
        self.stat["cards"][c["id"]] += 1
        if c["cooldown" if "cooldown" in c else "id"] and c.get("cooldown"):
            u.cd[c["id"]] = c["cooldown"] + 1   # +1: it is decremented at the end of this same turn (CR-07.4)
        for t in tg:
            if c["power"] and t.alive:
                d = self.damage(u, c, t); real = min(d, t.hp); t.hp = max(0, t.hp - d); u.dealt += d
                st = self.stat; st["dmg"][u.side] += real; st["hits"] += 1; st["hitpct"] += d / t.maxhp; st["floor"] += self._floored
            for ef in c.get("effects", []):
                if ef["type"] == "heal":
                    if t.alive:
                        pct = ef["heal_percent"]; r = self.rules
                        if r.get("heal_start") is not None and self.rounds > r["heal_start"]:
                            pct = 0 if (r.get("heal_zero") is not None and self.rounds > r["heal_zero"]) else pct * r["heal_scale"] // 100
                        before = t.hp; t.hp = min(t.maxhp, t.hp + t.maxhp * pct // 100); self.stat["heal"][u.side] += t.hp - before
                else:
                    holder = u if ef.get("apply_to") == "self" else t
                    if holder.alive: self.apply_status(holder, ef["status"], u)
        self.cleanup()

    def cleanup(self):
        for s in (0, 1):
            for i, u in enumerate(self.active[s]):
                if u and not u.alive: self.active[s][i] = None

    def run(self, max_rounds=60):
        max_rounds = self.rules.get("cap") or max_rounds
        while self.winner() is None and self.rounds < max_rounds:
            self.rounds += 1
            for s in (0, 1):  # CR-15 replacement
                for i in range(len(self.active[s])):
                    if self.active[s][i] is None and self.reserve(s):
                        u = self.reserve(s)[0]; self.active[s][i] = u; u.row = i; u.played = True
            units = [u for s in (0, 1) for u in self.active[s] if u]
            def eff(u): return u.spd * STAT["status_slow"]["percent"] // 100 if "status_slow" in u.st else u.spd
            order = sorted(units, key=lambda u: (-eff(u), self.rng.random()))
            for u in order:
                if not u.alive or self.winner() is not None: continue
                u.defending = False; u.skip_dec = set()
                u.ap = min(u.max_ap, u.ap + PARAMS["ap_regen"])
                for sid in sorted([k for k in u.st if STAT[k]["kind"] == "dot"], key=lambda k: STAT[k].get("tick_order", 9)):
                    u.hp = max(0, u.hp - max(1, u.maxhp * STAT[sid]["percent"] // 100))
                self.cleanup()
                if u.alive and "status_stun" not in u.st:
                    if self.winner() is None: self.act(u)
                for sid in list(u.st):
                    if sid in u.skip_dec: continue
                    u.st[sid] -= 1
                    if u.st[sid] <= 0: del u.st[sid]
                for cid in list(u.cd):
                    u.cd[cid] -= 1
                    if u.cd[cid] <= 0: del u.cd[cid]
        w = self.winner()
        if w is None and self.rules.get("cap") and self.rules.get("tiebreak"):
            f = (lambda s: sum(u.hp for u in self.sides[s]) / sum(u.maxhp for u in self.sides[s])) if self.rules["tiebreak"] == "pct" \
                else (lambda s: sum(u.hp for u in self.sides[s]))
            a, b = f(0), f(1)
            w = 0 if a > b else 1 if b > a else None
            self.tiebreak_used = True
        return w


def team(spec, level):
    return [(b if b.startswith("beast_") else "beast_ph_" + b, l) for b, l in
            ((x, level) if isinstance(x, str) else x for x in spec)]


def match(a, b, runs, seed):
    wins = rounds = draws = 0
    for i in range(runs):
        bt = Battle(a, b, random.Random(f"{seed}:{i}"))
        w = bt.run(); rounds += bt.rounds
        wins += (w == 0) + (0.5 if w is None else 0)
        draws += (w is None)
    match.last_draws = draws / runs
    return wins / runs, rounds / runs


def match_teams(a, b, runs, seed, n_active=(3, 3), ai=("smart", "smart")):
    """Win rate of team a (list of (id, level)) vs b, with explicit slot counts and AI profiles; draws count 0.5."""
    wins = 0
    for i in range(runs):
        bt = Battle(a, b, random.Random(f"{seed}:{i}"), n_active=n_active, ai=ai); w = bt.run()
        wins += (w == 0) + (0.5 if w is None else 0)
    return wins / runs


STARTERS = ["01", "02", "03"]
CHALLENGER = ["04", "06", "05"]   # PROVISIONAL (DES-009 sets the real regional challenger)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("mode"); ap.add_argument("rest", nargs="*")
    ap.add_argument("--level", type=int, default=10); ap.add_argument("--runs", type=int, default=2000)
    ap.add_argument("--seed", type=int, default=1)
    a = ap.parse_args(); L = a.level
    allb = [f"{i:02d}" for i in range(1, 9)]
    if a.mode == "duel":
        x, y = a.rest; w, r = match(team([x], L), team([y], L), a.runs, a.seed)
        print(f"duel {x} vs {y} L{L}: A wins {w:.1%}, avg rounds {r:.1f}")
    elif a.mode == "mirror":
        teams = {"starters": STARTERS, "river+cave": ["04", "05", "06"], "forest": ["01", "03", "08"],
                 "caster+tank": ["07", "06", "08"]}
        for name, t in teams.items():
            w, r = match(team(t, L), team(t, L), a.runs, a.seed)
            print(f"mirror {name:12s} L{L}: side A wins {w:.1%}  avg rounds {r:.1f}, draws(60-round cap) {match.last_draws:.0%}")
    elif a.mode == "element":
        rng = random.Random(f"sel:{a.seed}")
        rows = {}
        trials = 0
        while trials < a.runs:
            ta = rng.sample(allb, 3); tb = rng.sample(allb, 3)
            if sorted(ta) == sorted(tb): continue
            score = sum(mod(BEASTS["beast_ph_" + x]["element"], BEASTS["beast_ph_" + y]["element"]) -
                        mod(BEASTS["beast_ph_" + y]["element"], BEASTS["beast_ph_" + x]["element"]) for x in ta for y in tb)
            if score == 0: continue
            bt = Battle(team(ta, L), team(tb, L), random.Random(f"b:{a.seed}:{trials}"))
            w = bt.run(); trials += 1
            fav = 0 if score > 0 else 1
            bucket = "small (|score|<=100)" if abs(score) <= 100 else "large (|score|>100)"
            for k in ("all", bucket):
                r = rows.setdefault(k, [0, 0]); r[1] += 1; r[0] += (w == fav)
        for k, (wn, n) in sorted(rows.items()):
            print(f"favored side wins {wn/n:.1%} of {n} ({k})")
    elif a.mode == "challenger":
        w, r = match(team(STARTERS, L), team(CHALLENGER, L), a.runs, a.seed)
        print(f"starter team vs provisional challenger L{L}: starters win {w:.1%}, avg rounds {r:.1f}")
    elif a.mode == "roster":  # 1v1 round robin win matrix, same level
        print("1v1 at same level: row Beast win % vs column Beast")
        print("      " + " ".join(f"{b:>5}" for b in allb))
        for x in allb:
            print(f"{x:>5} " + " ".join(f"{match(team([x],L),team([y],L),a.runs,a.seed)[0]*100:5.0f}" if x != y else "    -" for y in allb))
        print()
        tot = {x: 0.0 for x in allb}
        for x in allb:
            for y in allb:
                if x != y: tot[x] += match(team([x], L), team([y], L), a.runs, a.seed)[0]
        print("average 1v1 win rate:", {x: f"{tot[x]/7:.0%}" for x in allb})


if __name__ == "__main__":
    main()
