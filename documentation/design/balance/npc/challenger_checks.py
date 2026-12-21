import sys, itertools
import os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import review_runs as R, proto_sim as P
def pr(*a): print(*a)
def stats(res):
    a,b,c=R.summarize(res); return f"A {a*100:.0f}%, sets with a winning formation {b*100:.0f}%, formations won {c*100:.0f}%"
ch=["03","06","04"]
pr("### N2 Chosen challenger 03/06/04 (Hoodfang front, Scalewall mid, Sailback back), challenger L8, player L7/8/9, 40 runs per formation")
res=R.eval_challenger(ch,8,(7,8,9),40,tag="n2")
pr("| player team set | best formation | median | worst | mean over its formations |\n|---|--:|--:|--:|--:|")
for k,per in res.items():
    v=sorted(per.values()); bf=max(per,key=per.get)
    pr(f"| {k} | {v[-1]*100:.0f} ({bf}) | {v[len(v)//2]*100:.0f} | {v[0]*100:.0f} | {sum(v)/len(v)*100:.0f} |")
pr("overall:", stats(res))
pr("\n#### the challenger's own formation (same three Beasts, all six orders; player L8)")
pr("| challenger formation | A | sets with a winning formation | formations won |\n|---|--:|--:|--:|")
for o in itertools.permutations(ch):
    a,b,c=R.summarize(R.eval_challenger(list(o),8,(8,),20,tag="n2o")); pr(f"| {'/'.join(o)} | {a*100:.0f} | {b*100:.0f} | {c*100:.0f} |")
pr("\n#### level sensitivity (challenger L8)")
pr("| player level | A | sets with a winning formation | formations won |\n|--:|--:|--:|--:|")
for lp in (6,7,8,9,10,11):
    a,b,c=R.summarize(R.eval_challenger(ch,8,(lp,),30,tag="n2l")); pr(f"| {lp} | {a*100:.0f} | {b*100:.0f} | {c*100:.0f} |")
pr("\n#### challenger AI profile (player AI = smart)")
for ai in (("smart","smart"),("smart","simple")):
    pr(ai[1], stats(R.eval_challenger(ch,8,(7,8,9),30,ai=ai,tag="n2a")))
pr("\n#### bench depth: player starters 01/02/03 (all 6 formations) + 3 bench (04/06/08) vs the challenger")
for lp in (7,8,9):
    w=[P.match_teams(P.team(list(o),lp)+P.team(["04","06","08"],lp), P.team(ch,8), 30, f"n2b:{o}:{lp}", (3,3)) for o in itertools.permutations(["01","02","03"])]
    w3=[P.match_teams(P.team(list(o),lp), P.team(ch,8), 30, f"n2c:{o}:{lp}", (3,3)) for o in itertools.permutations(["01","02","03"])]
    pr(f"player L{lp}: 3 Beasts mean {sum(w3)/6*100:.0f}% (best {max(w3)*100:.0f}); 3 + 3 bench mean {sum(w)/6*100:.0f}% (best {max(w)*100:.0f})")
pr("\n### N4 Regular NPC Tamers (target P: A 60-80 % at equal level, every set has a winning formation); best 3 per slot by closeness to 70 %")
def search(size, lc, lps, runs=8):
    best=[]
    for c in itertools.permutations([f"{i:02d}" for i in range(1,9)],size):
        a,b,cc=R.summarize(R.eval_challenger(list(c),lc,lps,runs,tag="n4")); best.append((c,a,b,cc))
    return sorted([x for x in best if x[2]>=0.9], key=lambda x: abs(x[1]-0.70))
for nm,size,lc,lps in (("forest scout, L4, 2 Beasts",2,4,(4,)),("river angler, L6, 2 Beasts",2,6,(6,)),("cave prospector, L8, 3 Beasts",3,8,(8,))):
    pr(f"\n{nm}"); pr("| team | A | sets with a winning formation | formations won |\n|---|--:|--:|--:|")
    for c,a,b,cc in search(size,lc,lps)[:5]: pr(f"| {'/'.join(c)} | {a*100:.0f} | {b*100:.0f} | {cc*100:.0f} |")
