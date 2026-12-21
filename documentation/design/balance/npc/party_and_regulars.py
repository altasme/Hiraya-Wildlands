import sys, itertools
import os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import review_runs as R, proto_sim as P
def pr(*a): print(*a)
BENCH=["04","06","08","05","07","02","03","01"]
def eval_party(chteam, lc, lp, size, runs=10, ai=("smart","smart")):
    """player party size 3..6; mean over sets and the 6 formations of the active three; bench = first extra species not in the set."""
    vals=[]; best=[]
    for name,ids in R.player_sets().items():
        extra=[b for b in BENCH if b not in ids][:size-3]
        per=[]
        for o in itertools.permutations(ids):
            team=P.team(list(o),lp)+P.team(extra,lp)
            per.append(P.match_teams(team,[("beast_ph_"+b,lc) for b in chteam],runs,f"p:{o}:{size}",(3,3),ai))
        vals+=per; best.append(max(per))
    return sum(vals)/len(vals), sum(1 for b in best if b>=0.55)/len(best)
pr("### N5 Party-size dependence: challenger 03/06/04 + reserves (L8) vs player L8 with 3, 4 or 6 Beasts (A mean win %, share of sets with a winning formation %)")
pr("| challenger Beasts | player 3 Beasts | player 4 | player 6 |\n|---|--:|--:|--:|")
for nm,chteam in (("3 (no reserve)",["03","06","04"]),("4 (+02)",["03","06","04","02"]),("4 (+08)",["03","06","04","08"]),("5 (+02, 08)",["03","06","04","02","08"]),("6 (+02, 08, 01)",["03","06","04","02","08","01"])):
    cells=[]
    for size in (3,4,6):
        a,b=eval_party(chteam,8,8,size); cells.append(f"{a*100:.0f} / {b*100:.0f}")
    pr(f"| {nm} | " + " | ".join(cells) + " |")
pr("\n### N6 Thematic regular NPC Tamers: species from the NPC's own habitat; A mean win vs player 3 Beasts, every formation of 13 sets (P target 60-80 %)")
def search(species,size,lc,lp):
    out=[]
    for c in itertools.permutations(species,size):
        a,b,cc=R.summarize(R.eval_challenger(list(c),lc,(lp,),10,tag="n6")); out.append((c,a,b,cc))
    return sorted(out,key=lambda x:(x[2]<0.9,abs(x[1]-0.70)))[:5]
for nm,sp,size,lc in (("forest scout L4, 2 Beasts (forest species 01,02,03,08)",["01","02","03","08"],2,4),("river angler L6, 2 Beasts (04,05 + forest 01,03)",["04","05","01","03"],2,6),("cave prospector L8, 3 Beasts (02,06,05 + 04)",["02","06","05","04"],3,8)):
    pr(f"\n{nm}"); pr("| team | A | sets with a winning formation | formations won |\n|---|--:|--:|--:|")
    for c,a,b,cc in search(sp,size,lc,lc): pr(f"| {'/'.join(c)} | {a*100:.0f} | {b*100:.0f} | {cc*100:.0f} |")
