"""Abstract (NOT engine) model for the 3x3 formation evaluation.
Identical units (HP 100, dmg 25, SPD random), single-target priority attacks, one action per unit per round.
Compares active counts per side. Purpose: scaling of rounds and player decisions only.
Not authoritative: no AP, cards, elements, statuses. Run: python3 grid_abstract.py"""
import random, statistics as st
def fight(n, rng, aoe_every=0, dmg=25, hp=100):
    side = {s: [hp]*n for s in "AB"}
    spd = {s: [rng.random() for _ in range(n)] for s in "AB"}
    rounds = 0; acts = 0
    while all(any(h > 0 for h in side[s]) for s in "AB") and rounds < 200:
        rounds += 1
        order = sorted([(spd[s][i], s, i) for s in "AB" for i in range(n) if side[s][i] > 0], reverse=True)
        for _, s, i in order:
            if side[s][i] <= 0: continue
            o = "B" if s == "A" else "A"
            alive = [j for j in range(n) if side[o][j] > 0]
            if not alive: break
            acts += 1
            if aoe_every and rounds % aoe_every == 0 and i == 0:
                for j in alive: side[o][j] -= dmg // 2   # one AoE per round per side hitting all at half damage
            else:
                side[o][alive[0]] -= dmg   # priority: first occupied slot Front->Back (row-major)
    return rounds, acts
rng = random.Random(7)
print("n_active | mean rounds | mean actions/side/battle (player decisions) | ")
for n in (1, 3, 4, 6, 9):
    r = [fight(n, rng) for _ in range(2000)]
    print(f"{n:>8} | {st.mean(x[0] for x in r):>11.1f} | {st.mean(x[1] for x in r)/2:>10.1f}")
